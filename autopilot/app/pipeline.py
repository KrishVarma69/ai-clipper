"""Run Next Batch and the Blender test shot, shared by the CLI and the dashboard."""
import json

from . import config, db
from .media import blender_runner
from .stages import chief, kestrel, quill, snip


def produce(channel, video_id, voice_file=None):
    snip.run(channel, video_id, voice_file)
    chief.run(channel, video_id)
    return video_id


def next_batch(channel, count=1):
    def queued():
        rows = db.query("SELECT * FROM topics WHERE channel=? AND status='queued' ORDER BY id", (channel,))
        return [t for t in rows if quill.scriptable(channel, t)]

    if len(queued()) < count:
        kestrel.run(channel)
    topics = queued()[:count]
    if not topics:
        message = ("nothing new to script: every offline topic is used. Add ANTHROPIC_API_KEY and LLM_MODEL "
                   "to .env, or add a topic with a script to seeds.yaml")
        db.log("batch", channel, message, "error")
        raise ValueError(message)
    done = []
    for topic in topics:
        video_id = quill.run(channel, topic["id"])
        if db.get_video(video_id)["status"] == "scripted":
            produce(channel, video_id)
        done.append(video_id)
    return done


def test_shot(channel):
    """Render one Blender sample, or the FFmpeg stand-in if Blender can't."""
    out_dir = config.DATA_DIR / "test_shots"
    out_dir.mkdir(parents=True, exist_ok=True)
    out = out_dir / f"{channel}.mp4"
    accent = config.channel_config(channel).get("accent_color", "#FFD400")
    params = {"text": "TEST SHOT", "camera_move": "orbit", "accent_color": accent}
    ok, note = blender_runner.render(channel, params, 2.0, out)
    if not ok:
        from .media import fonts
        _, font_path = fonts.find(["Montserrat", "Arial Black", "DejaVu Sans"])
        snip.render_shot(channel, {"renderer": "ffmpeg", "camera": "push_in", "params": {"scene": "prop", "text": "TEST SHOT"}},
                         2.0, config.channel_config(channel)["art_kit"], accent, font_path, out, out_dir)
    result = {"renderer": "blender" if ok else "ffmpeg", "note": note, "file": out.name}
    db.log("test-shot", channel, json.dumps(result), "ok" if ok else "info")
    return result
