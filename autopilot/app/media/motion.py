"""Turn one shot (art layers, a still, or a footage file) into a 1080x1920 clip."""
import hashlib
import json
import math

from .. import config
from . import art, ffmpeg

W, H, FPS = config.WIDTH, config.HEIGHT, config.FPS
CAMERAS = ("push_in", "pull_out", "pan_left", "pan_right", "tilt_up", "tilt_down", "shake")
ENCODE = ["-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-r", str(FPS), "-an"]


def camera_filter(move, frames):
    """A moving camera over an upscaled frame (upscaling keeps zoompan from jittering)."""
    k = f"(on/{max(frames - 1, 1)})"
    cx, cy = "(iw-iw/zoom)/2", "(ih-ih/zoom)/2"
    z, x, y = {
        "push_in": (f"1.02+0.14*{k}", cx, cy),
        "pull_out": (f"1.18-0.15*{k}", cx, cy),
        "pan_left": ("1.14", f"(iw-iw/zoom)*(1-{k})", cy),
        "pan_right": ("1.14", f"(iw-iw/zoom)*{k}", cy),
        "tilt_up": ("1.14", cx, f"(ih-ih/zoom)*(1-{k})"),
        "tilt_down": ("1.14", cx, f"(ih-ih/zoom)*{k}"),
        "shake": (f"1.10+0.06*{k}", f"{cx}+26*sin(on*1.9)", f"{cy}+20*sin(on*2.7)"),
    }.get(move, (f"1.02+0.14*{k}", cx, cy))
    return (f"scale={W * 3 // 2}:{H * 3 // 2}:flags=bicubic,"
            f"zoompan=z='{z}':x='{x}':y='{y}':d=1:s={W}x{H}:fps={FPS},format=yuv420p")


def card_image(kit, scene, params, accent, font_path, out):
    """Flatten a scene's layers (at t=0) into a square illustration for 3D image planes."""
    canvas = None
    for image, x, y in art.build(kit, scene, 7, accent, {**params, "_d": 3, "_font": font_path}):
        place = {"sin": math.sin, "abs": abs, "min": min, "max": max, "mod": math.fmod, "t": 0.0}
        position = tuple(int(eval(expr, {"__builtins__": {}}, place)) for expr in (x, y))  # our own expressions
        if canvas is None:
            canvas = image.copy()
        else:
            canvas.alpha_composite(image.crop((max(0, -position[0]), max(0, -position[1]), image.width, image.height)),
                                   (max(0, position[0]), max(0, position[1])))
    canvas.crop((0, 380, W, 380 + W)).convert("RGB").save(out)
    return out


def render_art(kit, scene, params, accent, font_path, move, duration, out, work):
    frames = max(1, round(duration * FPS))
    seed_text = json.dumps([kit, scene, params], sort_keys=True, default=str)
    seed = int(hashlib.sha256(seed_text.encode()).hexdigest()[:8], 16)
    layers = art.build(kit, scene, seed, accent, {**params, "_d": duration, "_font": font_path})
    inputs, graph, last = [], [], "0:v"
    for i, (image, x, y) in enumerate(layers):
        name = f"{out.stem}_layer{i}.png"
        image.save(work / name, compress_level=1)
        inputs += ["-loop", "1", "-framerate", str(FPS), "-i", name]
        if i:
            graph.append(f"[{last}][{i}:v]overlay=x='{x}':y='{y}':eval=frame:format=auto[v{i}]")
            last = f"v{i}"
    graph.append(f"[{last}]{camera_filter(move, frames)}[out]")
    ffmpeg.run([*inputs, "-filter_complex", ";".join(graph), "-map", "[out]", "-frames:v", frames, *ENCODE, out.name], cwd=work)
    for i in range(len(layers)):
        (work / f"{out.stem}_layer{i}.png").unlink(missing_ok=True)


def render_still(image, move, duration, out):
    frames = max(1, round(duration * FPS))
    vf = f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},setsar=1,{camera_filter(move, frames)}"
    ffmpeg.run(["-loop", "1", "-framerate", FPS, "-i", image.resolve(), "-vf", vf, "-frames:v", frames, *ENCODE, out.resolve()])


def render_footage(video, start, duration, out):
    frames = max(1, round(duration * FPS))
    vf = f"fps={FPS},scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},setsar=1,format=yuv420p"
    ffmpeg.run(["-stream_loop", "-1", "-ss", float(start), "-i", video.resolve(), "-vf", vf, "-frames:v", frames, *ENCODE, out.resolve()])
