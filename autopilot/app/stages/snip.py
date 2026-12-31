"""Media: voiceover, word timings, shot clips (FFmpeg / Blender), captions, final mix."""
import json
import shutil
from pathlib import Path

from .. import brain as brain_mod
from .. import config, db, rules
from ..media import assemble, blender_runner, captions, ffmpeg, fonts, motion, voice
from . import quill

IMAGE_TYPES = (".png", ".jpg", ".jpeg", ".webp")
VIDEO_TYPES = (".mp4", ".mov", ".mkv", ".webm")


def shot_spans(words, count, end):
    """Each shot runs from its sentence's first word to the next one's, on frame boundaries."""
    starts = [0.0] + [next(w["start"] for w in words if w["sentence"] == i) for i in range(1, count)]
    edges = [round(t * config.FPS) for t in [*starts, end]]
    return [((b - a) / config.FPS, a / config.FPS) for a, b in zip(edges, edges[1:])]


def channel_asset(channel, name, suffixes):
    base = (config.channel_dir(channel) / "assets").resolve()
    path = (base / str(name)).resolve()
    if base in path.parents and path.is_file() and path.suffix.lower() in suffixes:
        return path
    raise ValueError(f"{name!r} is not a usable file inside {base}")


def render_shot(channel, shot, duration, kit, accent, font_path, out, work):
    """Returns (renderer_used, fallback_reason)."""
    params = dict(shot.get("params") or {})
    move = shot.get("camera") or "push_in"
    wanted, reason = shot.get("renderer", "ffmpeg"), ""
    if wanted == "blender":
        scene = params.get("card_scene") or ("tank" if kit == "history" else "voxel_wall")
        card = motion.card_image(kit, scene, {}, accent, font_path, work / f"{out.stem}_card.png")
        ok, note = blender_runner.render(channel, {"accent_color": accent, **params}, duration, out, card=card)
        if ok:
            return "blender", ""
        reason = note
    elif wanted == "ai_clip":
        reason = "no AI clip provider connected"
    if params.get("footage"):
        motion.render_footage(channel_asset(channel, params["footage"], VIDEO_TYPES), params.get("start", 0), duration, out)
    elif params.get("image"):
        motion.render_still(channel_asset(channel, params["image"], IMAGE_TYPES), move, duration, out)
    else:
        motion.render_art(kit, params.get("scene"), params, accent, font_path, move, duration, out, work)
    return "ffmpeg", reason


def run(channel, video_id, voice_file=None):
    brain = brain_mod.load(channel, "snip", video_id)
    video = db.get_video(video_id, channel)
    if video["status"] in ("scheduled", "posted", "rejected"):
        raise ValueError(f"video {video_id} is already {video['status']}; it will not be re-rendered")
    script = quill.load_script(video_id)
    problems = rules.script_problems(script, brain)
    blocking = [p for p in problems if "sentence" in p or "renderer" in p or "no shots" in p]
    if blocking:
        raise ValueError("fix script.json first: " + "; ".join(blocking))

    if voice_file and not Path(voice_file).is_file():
        raise ValueError(f"voice file not found: {voice_file}")

    def step(text):
        db.update("videos", video_id, status="producing", step=text, error="")
        db.log("snip", channel, text, video_id=video_id, brain_hash=brain.hash)

    work = config.video_dir(video_id)
    # A re-render keeps the recording you gave this video earlier.
    voice_file = voice_file or next(iter(sorted(work.glob("voice_input.*"))), None)
    try:
        step("voiceover and word timings")
        channel_cfg = config.channel_config(channel)
        lines = rules.sentences(script)
        audio = voice.produce(channel, lines, work, Path(voice_file) if voice_file else None,
                              channel_cfg.get("placeholder_voice_pitch", 150))
        words = audio["words"]
        seconds = round((words[-1]["end"] + 0.12) * config.FPS) / config.FPS
        (work / "words.json").write_text(json.dumps(words, indent=1), encoding="utf-8")

        family, font_path = fonts.find(brain.style.get("font_family", ["Arial Black"]))
        (work / "fonts").mkdir(exist_ok=True)
        shutil.copyfile(font_path, work / "fonts" / font_path.name)

        kit = brain.style.get("art_kit", channel_cfg["art_kit"])
        accent = channel_cfg.get("accent_color", "#FFD400")
        shots_dir = work / "shots"
        shutil.rmtree(shots_dir, ignore_errors=True)
        shots_dir.mkdir()
        clips, shot_report = [], []
        for i, (shot, (duration, start)) in enumerate(zip(script["shots"], shot_spans(words, len(lines), seconds))):
            step(f"rendering shot {i + 1}/{len(lines)} ({shot.get('renderer')})")
            out = shots_dir / f"shot{i + 1:02d}.mp4"
            used, reason = render_shot(channel, shot, duration, kit, accent, font_path, out, shots_dir)
            if reason:
                db.log("snip", channel, f"shot {i + 1}: {shot['renderer']} fell back to ffmpeg: {reason}",
                       video_id=video_id)
            clips.append(out)
            shot_report.append({"shot": i + 1, "requested": shot.get("renderer"), "used": used,
                                "fallback_reason": reason, "start": round(start, 3), "seconds": round(duration, 3)})

        step("captions and audio mix")
        highlights = {w.lower() for s in script["shots"] for w in s.get("highlight", []) if w.lower() != "you"}
        cues = captions.build(words, brain.style, family, highlights, work / "captions.ass", seconds)
        music_cfg = brain.style.get("music") or {}
        music = config.channel_dir(channel) / "assets" / "music.mp3"
        if not music.is_file():
            music = work / "music.wav"
            assemble.make_music(music_cfg.get("mood", "drone"), seconds, music)
        assemble.mix_audio(work, seconds, music, music_cfg.get("level_db", -18))

        step("final assembly")
        final = assemble.final_video(work, clips, seconds)
        render = {"file": final.name, "seconds": round(ffmpeg.duration(final), 2), "shots": shot_report,
                  "audio": {k: audio[k] for k in ("source", "timing", "match")},
                  "captions": cues, "font": family, "brain_hash": brain.hash}
        db.update("videos", video_id, render=render, step="rendered, waiting for QA", title=script["title"])
        db.log("snip", channel, f"rendered {render['seconds']}s", "ok", video_id, brain.hash)
    except Exception as exc:
        db.update("videos", video_id, status="failed", error=str(exc)[-800:])
        db.log("snip", channel, str(exc)[-800:], "error", video_id, brain.hash)
        raise
    return video_id
