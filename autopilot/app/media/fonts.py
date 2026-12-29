"""Find a real font file for the first available family in style.md.

The same file is used by Pillow (art, safe-zone maths) and libass (captions).
Drop .ttf/.otf files into assets/fonts/ to use your own.
"""
import os
from functools import lru_cache
from pathlib import Path

from PIL import ImageFont

from .. import config


def _font_dirs():
    home = Path.home()
    dirs = [config.FONTS_DIR, home / ".fonts", home / ".local/share/fonts", home / "Library/Fonts",
            Path("/usr/share/fonts"), Path("/usr/local/share/fonts"), Path("/Library/Fonts"),
            Path("/System/Library/Fonts")]
    if os.name == "nt":
        dirs += [Path(os.environ.get("WINDIR", r"C:\Windows")) / "Fonts",
                 home / "AppData/Local/Microsoft/Windows/Fonts"]
    return [d for d in dirs if d.is_dir()]


@lru_cache(maxsize=1)
def _index():
    fonts = {}
    for folder in _font_dirs():
        for path in sorted(folder.rglob("*")):
            if path.suffix.lower() not in (".ttf", ".otf"):
                continue
            try:
                family, style = ImageFont.truetype(str(path), 20).getname()
            except OSError:
                continue
            fonts.setdefault(family.lower(), []).append((style.lower(), path, family))
    return fonts


def _rank(style):
    if "italic" in style or "oblique" in style or "condensed" in style:
        return 9
    return {"extrabold": 0, "black": 1, "bold": 2}.get(style.replace(" ", ""), 5)


def find(families):
    """Return (family_name, path) for the first family that is installed."""
    index = _index()
    for wanted in families:
        hits = index.get(str(wanted).lower())
        if hits:
            _, path, family = sorted(hits, key=lambda h: (_rank(h[0]), str(h[1])))[0]
            return family, path
    for hits in index.values():
        style, path, family = sorted(hits, key=lambda h: _rank(h[0]))[0]
        if _rank(style) <= 2:
            return family, path
    raise RuntimeError("no usable bold font found; put a .ttf file in autopilot/assets/fonts/")
