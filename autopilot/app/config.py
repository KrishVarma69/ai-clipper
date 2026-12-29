"""Paths, .env settings and channel configuration."""
import glob
import os
import re
import shutil
from pathlib import Path

import yaml
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")

CHANNELS_DIR = Path(os.getenv("AUTOPILOT_CHANNELS_DIR") or ROOT / "channels")
DATA_DIR = Path(os.getenv("AUTOPILOT_DATA_DIR") or ROOT / "data")
EXPORTS_DIR = Path(os.getenv("AUTOPILOT_EXPORTS_DIR") or ROOT / "exports")
FONTS_DIR = ROOT / "assets" / "fonts"

CHANNELS = ("powerthroughtimetv", "firestartfiles")
WIDTH, HEIGHT, FPS = 1080, 1920, 30
MIN_SEC, MAX_SEC = 25.0, 55.0


def env(name, default=""):
    return (os.getenv(name) or default).strip()


def autopost_enabled():
    return env("ENABLE_AUTOPOST", "false").lower() == "true"


def channel_dir(slug):
    if slug not in CHANNELS:
        raise ValueError(f"unknown channel: {slug!r} (expected one of {', '.join(CHANNELS)})")
    return CHANNELS_DIR / slug


def channel_config(slug):
    path = channel_dir(slug) / "channel.yaml"
    return yaml.safe_load(path.read_text(encoding="utf-8")) or {}


def video_dir(video_id):
    path = DATA_DIR / "videos" / str(int(video_id))
    path.mkdir(parents=True, exist_ok=True)
    return path


def find_binary(env_name, name, extra_globs=()):
    """Env override first, then PATH, then common install locations."""
    override = env(env_name)
    if override:
        return override if Path(override).is_file() else None
    found = shutil.which(name)
    if found:
        return found
    for pattern in extra_globs:
        hits = sorted(glob.glob(pattern), key=_version_key)
        if hits:
            return hits[-1]
    return None


def _version_key(path):
    return [int(n) for n in re.findall(r"\d+", path)]


def ffmpeg_path():
    return find_binary("FFMPEG_PATH", "ffmpeg")


def ffprobe_path():
    return find_binary("FFPROBE_PATH", "ffprobe")


def blender_path():
    return find_binary("BLENDER_PATH", "blender", (
        r"C:\Program Files\Blender Foundation\Blender*\blender.exe",
        "/Applications/Blender*.app/Contents/MacOS/Blender",
    ))
