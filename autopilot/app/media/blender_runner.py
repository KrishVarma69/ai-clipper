"""Headless Blender shot renderer. Only used for shots tagged renderer: "blender".

render() returns (True, note) or (False, reason). It never raises for Blender
problems, so the caller can fall back to an FFmpeg motion shot.
"""
import hashlib
import json
import re
import shutil
import subprocess
from pathlib import Path

from .. import config
from . import ffmpeg, motion

SCRIPTS = config.ROOT / "blender"
TEMPLATE = "prop_reveal"


def manifest(channel):
    path = config.channel_dir(channel) / "blender_templates" / "manifest.json"
    return json.loads(path.read_text(encoding="utf-8"))["templates"]


def clean_params(channel, template, params):
    """Keep only manifest-approved parameters, type-checked and clamped."""
    spec = manifest(channel)[template]["parameters"]
    assets = (config.channel_dir(channel) / "assets").resolve()
    out = {}
    for name, rule in spec.items():
        value = params.get(name, rule.get("default"))
        kind = rule["type"]
        if kind == "string":
            value = str(value or "")[: rule.get("max_length", 80)]
        elif kind == "enum":
            value = value if value in rule["values"] else rule["default"]
        elif kind == "color":
            value = value if re.fullmatch(r"#[0-9a-fA-F]{6}", str(value)) else rule["default"]
        elif kind == "number":
            value = min(rule["max"], max(rule["min"], float(value)))
        elif kind == "image_path":
            if value:
                path = (assets / str(value)).resolve()
                if assets not in path.parents or not path.is_file():
                    raise ValueError(f"texture_path must be a file inside {assets}")
                value = str(path)
            else:
                value = ""
        out[name] = value
    return out


def _run(binary, args, timeout):
    cmd = [binary, "--background", "--factory-startup", "--disable-autoexec", "--python-exit-code", "1", *args]
    proc = subprocess.run(cmd, capture_output=True, text=True, errors="replace", timeout=timeout)
    if proc.returncode != 0:
        tail = "\n".join((proc.stdout + proc.stderr).strip().splitlines()[-8:])
        raise RuntimeError(f"Blender exited with {proc.returncode}: {tail}")


def _file_hash(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def ensure_template(channel, template, binary, timeout):
    folder = config.channel_dir(channel) / "blender_templates"
    blend = folder / manifest(channel)[template]["blend"]
    if not blend.is_file():
        _run(binary, ["--python", str(SCRIPTS / "make_template.py"), "--", str(blend.resolve())], timeout)
        if not blend.is_file():
            raise RuntimeError("template generation produced no .blend file")
    return blend


def render(channel, params, duration, out, template=TEMPLATE, card=None):
    """`card` is a pipeline-generated image for the hero plane, used when params has no texture_path."""
    binary = config.blender_path()
    if not binary:
        return False, "Blender is not installed (set BLENDER_PATH if it is)"
    timeout = float(config.env("BLENDER_TIMEOUT_SEC", "600"))
    try:
        values = clean_params(channel, template, {**params, "duration_sec": duration})
        if card and not values["texture_path"]:
            values["texture_path"] = str(Path(card).resolve())
        blend = ensure_template(channel, template, binary, timeout)
        hashed = {k: v for k, v in values.items() if k != "texture_path"}
        key_data = json.dumps([hashed, _file_hash(blend), _file_hash(SCRIPTS / "render_shot.py"),
                               values["texture_path"] and _file_hash(values["texture_path"]),
                               config.WIDTH, config.HEIGHT, config.FPS], sort_keys=True)
        key = hashlib.sha256(key_data.encode()).hexdigest()[:20]
        cache = config.DATA_DIR / "blender_cache" / f"{key}.mp4"
        note = "cached"
        if not cache.is_file():
            cache.parent.mkdir(parents=True, exist_ok=True)
            # A plain mkdir, not tempfile: on Windows, mkdtemp's owner-only ACL can stop the
            # ffmpeg child process from reading the frames Blender wrote there.
            tmp = cache.parent / f"{key}.work"
            shutil.rmtree(tmp, ignore_errors=True)
            tmp.mkdir()
            try:
                job = tmp / "job.json"
                job.write_text(json.dumps({**values, "objects": manifest(channel)[template]["objects"],
                                           "frames": max(1, round(values["duration_sec"] * config.FPS)),
                                           "fps": config.FPS, "width": config.WIDTH, "height": config.HEIGHT,
                                           "out_dir": str(tmp)}), encoding="utf-8")
                _run(binary, [str(blend), "--python", str(SCRIPTS / "render_shot.py"), "--", str(job)], timeout)
                partial = cache.with_suffix(".part.mp4")
                ffmpeg.run(["-framerate", config.FPS, "-i", tmp / "f%04d.png", *motion.ENCODE, partial])
                partial.replace(cache)
            finally:
                shutil.rmtree(tmp, ignore_errors=True)
            note = "rendered"
        shutil.copyfile(cache, out)
        return True, f"{note} with {Path(binary).name} ({key})"
    except subprocess.TimeoutExpired:
        return False, f"Blender timed out after {timeout:.0f}s"
    except Exception as exc:  # any Blender-side problem means: use the fallback
        return False, str(exc)
