#!/usr/bin/env python3
"""Faceless Shorts autopilot CLI. Run `python autopilot.py --help`."""
import argparse
import subprocess
import sys

from app import brain, config, db, pipeline
from app.stages import chief, kestrel, pilot, quill, snip


def doctor():
    ok = True
    exe = config.ffmpeg_path()
    print(f"ffmpeg   {exe or 'MISSING - install ffmpeg (with libass)'}")
    print(f"ffprobe  {config.ffprobe_path() or 'MISSING'}")
    if exe:
        filters = subprocess.run([exe, "-hide_banner", "-filters"], capture_output=True, text=True).stdout
        for name in ("ass", "loudnorm", "sidechaincompress", "zoompan"):
            if f" {name} " not in filters:
                print(f"         missing filter: {name}")
                ok = False
    ok = ok and bool(exe and config.ffprobe_path())
    blender = config.blender_path()
    print(f"blender  {blender or 'not found (optional): blender shots will use FFmpeg motion shots'}")
    for module, why in (("faster_whisper", "word timing for real voiceovers"), ("anthropic", "LLM scripts"),
                        ("yt_dlp", "competitor scanning")):
        try:
            __import__(module)
            print(f"{module:<14} installed ({why})")
        except ImportError:
            print(f"{module:<14} not installed (optional: {why})")
    for channel in config.CHANNELS:
        loaded = brain.load(channel)
        print(f"{channel}: brain ok ({loaded.hash})")
    print(f"autopost {'ON (upload adapters are still stubs)' if config.autopost_enabled() else 'off'}")
    print("ready" if ok else "NOT READY")
    return 0 if ok else 1


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("doctor", help="check ffmpeg, Blender and the brain files")

    def stage(name, help_text):
        p = sub.add_parser(name, help=help_text)
        p.add_argument("--channel", required=True, choices=config.CHANNELS)
        return p

    p = stage("kestrel", "research topics")
    p.add_argument("--topic", help="add this topic by hand instead of scanning")
    p.add_argument("--source", action="append", default=[], help="source link (repeatable)")
    p = stage("quill", "write script.json and the shot sheet")
    p.add_argument("--topic-id", type=int)
    p = stage("snip", "voice, shots, captions, final video")
    p.add_argument("--video-id", type=int, required=True)
    p.add_argument("--voice", help="your own voiceover .mp3/.wav")
    p = stage("chief", "run the QA gate")
    p.add_argument("--video-id", type=int, required=True)
    stage("pilot", "export scheduled videos")
    p = stage("unschedule", "move a scheduled video back to review")
    p.add_argument("--video-id", type=int, required=True)
    p = stage("batch", "research, script, render and QA the next video(s)")
    p.add_argument("--count", type=int, default=1)
    stage("test-shot", "render one sample Blender shot")
    stage("status", "list this channel's videos")
    p = sub.add_parser("serve", help="start the dashboard")
    p.add_argument("--port", type=int, default=8765)
    args = parser.parse_args()

    if args.command == "doctor":
        return doctor()
    if args.command == "serve":
        import uvicorn
        from app.server import app
        print(f"Dashboard: http://127.0.0.1:{args.port}")
        uvicorn.run(app, host="127.0.0.1", port=args.port, log_level="warning")
        return 0
    channel = args.channel
    if args.command == "kestrel":
        for t in kestrel.run(channel, args.topic, args.source):
            print(f"topic {t['id']}: {t['status']:<18} {t['title']}  ({t['note']})")
    elif args.command == "quill":
        video = db.get_video(quill.run(channel, args.topic_id))
        print(f"video {video['id']}: {video['status']} {video['error']}")
        print(quill.script_path(video["id"]))
    elif args.command == "snip":
        snip.run(channel, args.video_id, args.voice)
        print(config.video_dir(args.video_id) / "final.mp4")
    elif args.command == "chief":
        for c in chief.run(channel, args.video_id):
            print(f"{c['status'].upper():<5} {c['name']}: {c['detail']}")
        return 0 if db.get_video(args.video_id)["status"] == "needs_you" else 2
    elif args.command == "unschedule":
        db.get_video(args.video_id, channel)
        pilot.unschedule(args.video_id)
        print(f"video {args.video_id} is back in 'Needs you'")
    elif args.command == "pilot":
        for video_id, when, note in pilot.run(channel):
            print(f"video {video_id} @ {when}: {note}")
    elif args.command == "batch":
        for video_id in pipeline.next_batch(channel, args.count):
            video = db.get_video(video_id)
            print(f"video {video_id}: {video['status']} {video['error']}")
            for c in video["qa"]:
                print(f"  {c['status'].upper():<5} {c['name']}: {c['detail']}")
    elif args.command == "test-shot":
        print(pipeline.test_shot(channel))
    elif args.command == "status":
        for v in db.videos(channel):
            print(f"{v['id']:>4} {v['status']:<12} {v['title']}")
    return 0


if __name__ == "__main__":
    # Windows pipes default to the ANSI code page: titles with curly quotes print as
    # mojibake, and characters outside it (emoji, other scripts) raise UnicodeEncodeError.
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    try:
        sys.exit(main())
    except (ValueError, RuntimeError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        sys.exit(1)
