"""QA gate. A video only reaches "Needs you" when nothing here fails."""
import json
import re

from PIL import Image
from spellchecker import SpellChecker

from .. import brain as brain_mod
from .. import config, db, rules
from ..media import assemble, captions, ffmpeg
from . import quill


def check(name, ok, detail, level="fail"):
    return {"name": name, "status": "pass" if ok else level, "detail": detail}


def spec_check(path, seconds):
    info = ffmpeg.probe(path)
    video = next((s for s in info["streams"] if s["codec_type"] == "video"), {})
    audio = next((s for s in info["streams"] if s["codec_type"] == "audio"), {})
    got = (f"{video.get('width')}x{video.get('height')} @ {video.get('r_frame_rate')} "
           f"{video.get('codec_name')}/{audio.get('codec_name')} {video.get('pix_fmt')}")
    ok = (video.get("width") == config.WIDTH and video.get("height") == config.HEIGHT
          and video.get("r_frame_rate") == "30/1" and video.get("codec_name") == "h264"
          and audio.get("codec_name") == "aac" and video.get("pix_fmt") == "yuv420p")
    return [check("Video spec", ok, got),
            check("Length 25-55s", config.MIN_SEC <= seconds <= config.MAX_SEC, f"{seconds:.1f}s")]


def loudness_check(path):
    report = ffmpeg.run(["-i", str(path), "-vn", "-af", "ebur128=peak=true", "-f", "null", "-"])
    summary = report[report.rindex("Summary:"):]
    lufs = float(re.search(r"I:\s+(-?[\d.]+) LUFS", summary).group(1))
    peak = float(re.search(r"Peak:\s+(-?[\d.]+|-inf) dBFS", summary).group(1))
    return [check("Loudness -14 LUFS", abs(lufs - assemble.TARGET_LUFS) <= 1.5, f"{lufs:.1f} LUFS"),
            check("No clipping", peak <= -0.5, f"true peak {peak:.1f} dBTP")]


def motion_check(path):
    report = ffmpeg.run(["-i", str(path), "-an", "-vf", "scale=270:480,freezedetect=n=0.001:d=1.0", "-f", "null", "-"])
    frozen = re.findall(r"freeze_start: ([\d.]+)", report)
    return check("Nothing sits still", not frozen,
                 f"frozen picture from {', '.join(frozen)}s" if frozen else "no frozen second found")


def safe_zone_check(work, seconds, zone):
    """Render only the captions on black and measure where the pixels really land."""
    out = work / "cap_probe.gray"
    ffmpeg.run(["-f", "lavfi", "-i", f"color=black:s={config.WIDTH}x{config.HEIGHT}:r=5:d={seconds:.3f}",
                "-vf", "ass=captions.ass:fontsdir=fonts,format=gray", "-f", "rawvideo", out.name], cwd=work)
    size = config.WIDTH * config.HEIGHT
    box = None
    with out.open("rb") as fh:
        while len(frame := fh.read(size)) == size:
            found = Image.frombytes("L", (config.WIDTH, config.HEIGHT), frame).point(lambda v: 255 if v > 60 else 0).getbbox()
            if found:
                box = found if box is None else (min(box[0], found[0]), min(box[1], found[1]),
                                                 max(box[2], found[2]), max(box[3], found[3]))
    out.unlink()
    if box is None:
        return check("Captions in safe zone", False, "no caption pixels were rendered")
    ok = (box[0] >= zone["left"] and box[1] >= zone["top"]
          and box[2] <= config.WIDTH - zone["right"] and box[3] <= config.HEIGHT - zone["bottom"])
    return check("Captions in safe zone", ok, f"pixels span x {box[0]}-{box[2]}, y {box[1]}-{box[3]}")


def spelling_check(script, cues, brain):
    said = " ".join(rules.sentences(script)).split()
    shown = " ".join(c["text"] for c in cues).split()
    checker = SpellChecker()
    checker.word_frequency.load_words([str(w).lower() for w in brain.style.get("spelling_allow", [])])
    text = " ".join([*rules.sentences(script), script.get("title", ""), script.get("caption", "")])
    words = {w.lower().replace("’", "'") for w in re.findall(r"[A-Za-z][A-Za-z'’]+", text)}
    words = {w[:-2] if w.endswith("'s") else w for w in words}
    unknown = sorted(w for w in checker.unknown(words) if "'" not in w)
    return [check("Captions match script", said == shown, "identical" if said == shown else "caption text differs: re-run snip"),
            check("Spelling", not unknown, "ok" if not unknown else
                  f"unknown: {', '.join(unknown)} (fix, or add to spelling_allow in style.md)")]


def audit(channel, video_id):
    brain = brain_mod.load(channel, "chief", video_id)
    video = db.get_video(video_id, channel)
    render, script = video["render"], quill.load_script(video_id)
    work = config.video_dir(video_id)
    final = work / render.get("file", "final.mp4")
    if not render or not final.is_file():
        raise ValueError(f"video {video_id} has not been rendered; run snip first")
    words = json.loads((work / "words.json").read_text(encoding="utf-8"))
    lines = rules.sentences(script)
    stale = [w["word"] for w in words] != " ".join(lines).split()

    checks = [check("Render matches script", not stale, "ok" if not stale else "script.json changed: re-run snip")]
    checks += spec_check(final, render["seconds"])
    checks += loudness_check(final)

    hook = rules.opener_problems(lines[0], brain)
    limit = float(brain.hooks.get("hook_max_seconds", 2.0))
    you_at = next((w["start"] for w in words if w["sentence"] == 0 and rules.YOU.search(w["word"])), None)
    if you_at is None or you_at > limit:
        hook.append(f"'you' is not spoken in the first {limit:g}s")
    checks.append(check("Hook audit", not hook, "; ".join(hook) or f"'you' at {you_at:.2f}s: “{lines[0]}”"))

    outro = rules.outro_problems(lines[-2:], script.get("caption", ""), script.get("title", ""), brain)
    checks.append(check("Outro audit (hard cut)", not outro, "; ".join(outro) or "no CTA or question"))
    other = [p for p in rules.script_problems(script, brain) if p not in hook and p not in outro]
    checks.append(check("Script rules & sources", not other, "; ".join(other) or "ok"))
    checks.append(safe_zone_check(work, render["seconds"], captions.safe_zone(brain.style)))
    checks += spelling_check(script, render["captions"], brain)
    checks.append(motion_check(final))

    audio = render["audio"]
    checks.append(check("Real voiceover", audio["source"] != "placeholder",
                        "PLACEHOLDER tones, not publishable" if audio["source"] == "placeholder" else audio["source"], "warn"))
    if audio["source"] != "placeholder":
        checks.append(check("Word timing", audio["timing"] == "whisper",
                            "Whisper" if audio["timing"] == "whisper" else "estimated: pip install faster-whisper", "warn"))
        if audio["match"] is not None:
            # Below 70% it is the wrong or a cut-off file. Up to 85% is usually digits
            # ("50" for "fifty") or a few misheard words: shown, not blocked.
            checks.append(check("Voiceover matches script", audio["match"] >= 0.85, f"{audio['match']:.0%} of words heard",
                                "warn" if audio["match"] >= 0.7 else "fail"))
    fell_back = [s for s in render["shots"] if s["fallback_reason"]]
    counts = {}
    for shot in render["shots"]:
        counts[shot["used"]] = counts.get(shot["used"], 0) + 1
    detail = ", ".join(f"{n} {k}" for k, n in sorted(counts.items()))
    if fell_back:
        detail += "; fallback on shot " + ", ".join(f"{s['shot']} ({s['fallback_reason'][:80]})" for s in fell_back)
    checks.append(check("Shot renderers", not fell_back, detail, "warn"))
    return checks


def run(channel, video_id):
    video = db.get_video(video_id, channel)
    if video["status"] in ("scheduled", "posted", "rejected"):
        raise ValueError(f"video {video_id} is already {video['status']}")
    db.update("videos", video_id, status="producing", step="QA checks", error="")
    try:
        checks = audit(channel, video_id)
    except Exception as exc:
        db.update("videos", video_id, status="failed", error=str(exc)[-800:])
        db.log("chief", channel, str(exc)[-800:], "error", video_id)
        raise
    failed = [c["name"] for c in checks if c["status"] == "fail"]
    db.update("videos", video_id, qa=checks, status="qa_failed" if failed else "needs_you",
              step="QA failed" if failed else "ready for review", error=", ".join(failed))
    db.log("chief", channel, f"failed: {', '.join(failed)}" if failed else "passed",
           "error" if failed else "ok", video_id)
    return checks
