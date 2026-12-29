"""Thin wrappers around the ffmpeg / ffprobe binaries."""
import json
import subprocess

from .. import config


class FFmpegError(RuntimeError):
    pass


def run(args, cwd=None, timeout=900):
    """Run ffmpeg and return stderr (where filters print their reports)."""
    exe = config.ffmpeg_path()
    if not exe:
        raise FFmpegError("ffmpeg not found. Install it (or set FFMPEG_PATH) and run: python autopilot.py doctor")
    proc = subprocess.run([exe, "-hide_banner", "-nostdin", "-y", *map(str, args)], cwd=cwd,
                          capture_output=True, text=True, errors="replace", timeout=timeout)
    if proc.returncode != 0:
        raise FFmpegError("ffmpeg failed:\n" + "\n".join(proc.stderr.strip().splitlines()[-15:]))
    return proc.stderr


def probe(path):
    exe = config.ffprobe_path()
    if not exe:
        raise FFmpegError("ffprobe not found")
    proc = subprocess.run([exe, "-v", "error", "-show_format", "-show_streams", "-of", "json", str(path)],
                          capture_output=True, text=True, errors="replace", timeout=60)
    if proc.returncode != 0:
        raise FFmpegError(f"ffprobe failed: {proc.stderr.strip()}")
    return json.loads(proc.stdout)


def duration(path):
    return float(probe(path)["format"]["duration"])
