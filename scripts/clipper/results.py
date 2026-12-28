"""What worked: compare views across posted clips, from post_queue.csv files with "views" filled in."""
from __future__ import annotations

import csv
import re
from pathlib import Path
from statistics import median

from .util import ClipperError

ENOUGH = 20  # fewer posts than this and one lucky clip decides everything


def _views(text) -> float | None:
    """'1,234', '12.5k' or '1.2M' -> a number. Empty -> None."""
    t = str(text or "").strip().lower().replace(",", "").replace(" ", "")
    if not t:
        return None
    m = re.fullmatch(r"(\d+(?:\.\d+)?)([km]?)", t)
    if not m:
        raise ClipperError(f"Can't read the views value '{text}'. Use a number such as 1234, 12.5k or 1.2M.")
    return float(m[1]) * {"": 1, "k": 1e3, "m": 1e6}[m[2]]


def _load(files: list[Path]) -> list[dict]:
    posts = []
    for f in files:
        if not f.exists():
            raise ClipperError(f"File not found: {f}")
        with open(f, encoding="utf-8-sig", newline="") as fh:
            for r in csv.DictReader(fh):
                v = _views(r.get("views"))
                if v is None:
                    continue
                try:
                    score, seconds = float(r["score"]), float(r["seconds"])
                except (KeyError, TypeError, ValueError):
                    raise ClipperError(f"{f} has no score and seconds columns. Render the clips again to get a new queue.")
                posts.append({"title": r.get("title") or r.get("file"), "platform": r.get("platform") or "?",
                              "views": v, "score": score, "seconds": seconds})
    if not posts:
        raise ClipperError("No views found. Fill in the views column for the clips you posted, then run this again.")
    # Platforms differ a lot in size, so compare each post with the usual post on its own platform.
    usual = {p: median(x["views"] for x in posts if x["platform"] == p) or 1 for p in {x["platform"] for x in posts}}
    for x in posts:
        x["times"] = x["views"] / usual[x["platform"]]
    return posts


def _group(posts: list[dict], label: str, groups: list[tuple[str, list[dict]]]) -> list[str]:
    out = ["", label]
    for name, g in groups:
        out.append(f"  {name:<16} {median(x['times'] for x in g):.1f}x the usual views  ({len(g)} posts)" if g
                   else f"  {name:<16} no posts yet")
    return out


def report(files: list[Path]) -> str:
    posts = _load(files)
    n = len(posts)
    out = [f"{n} posts with views. 1.0x = the middle post on the same platform."]
    if n < ENOUGH:
        out.append(f"Too few to draw conclusions: wait for at least {ENOUGH} before changing how clips are picked.")
    out += _group(posts, "By score", [("8 and up", [x for x in posts if x["score"] >= 8]),
                                      ("6 to 8", [x for x in posts if 6 <= x["score"] < 8]),
                                      ("under 6", [x for x in posts if x["score"] < 6])])
    out += _group(posts, "By length", [("under 30 s", [x for x in posts if x["seconds"] < 30]),
                                       ("30 to 45 s", [x for x in posts if 30 <= x["seconds"] < 45]),
                                       ("45 s and up", [x for x in posts if x["seconds"] >= 45])])
    out += ["", "Best posts"]
    for x in sorted(posts, key=lambda x: -x["times"])[:3]:
        out.append(f"  {x['times']:.1f}x  {x['title']} ({x['platform']}, {x['views']:,.0f} views)")
    return "\n".join(out)
