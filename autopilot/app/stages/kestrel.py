"""Research: find topic ideas, gate them against brain/lane.md, queue them."""
import json
import re
import shutil
import statistics
import subprocess
import sys

import yaml

from .. import brain as brain_mod
from .. import config, db


def seeds(channel):
    path = config.channel_dir(channel) / "seeds.yaml"
    if not path.is_file():
        return []
    return (yaml.safe_load(path.read_text(encoding="utf-8")) or {}).get("topics", [])


def gate(brain, title):
    """Return (accepted, reason)."""
    text = title.lower()

    def has(word):
        return re.search(rf"\b{re.escape(str(word).lower())}s?\b", text)

    rejected = [w for w in brain.lane.get("reject_keywords", []) if has(w)]
    if rejected:
        return False, f"off lane: matches reject keyword {rejected[0]!r}"
    matched = [w for w in brain.lane.get("allow_keywords", []) if has(w)]
    if not matched:
        return False, "off lane: no allow keyword from brain/lane.md"
    return True, f"on lane ({matched[0]})"


def add_topic(channel, title, sources, origin, brain=None):
    brain = brain or brain_mod.load(channel, "kestrel")
    title = " ".join(title.split())
    existing = db.query("SELECT * FROM topics WHERE channel=? AND lower(title)=lower(?)", (channel, title))
    if existing:
        return existing[0]
    ok, reason = gate(brain, title)
    status = "queued" if ok else "rejected_off_lane"
    topic_id = db.insert("topics", channel=channel, title=title, source_links=list(sources),
                         origin=origin, status=status, note=reason)
    db.log("kestrel", channel, f"{title}: {reason}", "ok" if ok else "info", brain_hash=brain.hash)
    return db.query("SELECT * FROM topics WHERE id=?", (topic_id,))[0]


def scan(channel, brain):
    """Outliers = Shorts whose views are >= 3x that competitor's median (needs yt-dlp)."""
    urls = config.channel_config(channel).get("competitors") or []
    exe = [shutil.which("yt-dlp")] if shutil.which("yt-dlp") else [sys.executable, "-m", "yt_dlp"]
    found = []
    for url in urls:
        proc = subprocess.run([*exe, "--flat-playlist", "--playlist-end", "40", "-J", "--", url],
                              capture_output=True, text=True, errors="replace", timeout=180)
        if proc.returncode != 0:
            db.log("kestrel", channel, f"scan failed for {url}: {proc.stderr.strip()[-200:]}", "error")
            continue
        entries = [e for e in json.loads(proc.stdout).get("entries", []) if e.get("view_count")]
        if len(entries) < 5:
            continue
        median = statistics.median(e["view_count"] for e in entries)
        for entry in entries:
            if entry["view_count"] >= 3 * median:
                link = entry.get("url") or f"https://www.youtube.com/shorts/{entry['id']}"
                found.append(add_topic(channel, entry["title"], [link], "scan", brain))
    return found


def run(channel, topic=None, sources=()):
    brain = brain_mod.load(channel, "kestrel")
    if topic:
        seed = next((s for s in seeds(channel) if s["title"].lower() == topic.strip().lower()), None)
        links = list(sources) or (seed or {}).get("sources", [])
        return [add_topic(channel, topic, links, "manual", brain)]
    found = scan(channel, brain)
    if not found:
        db.log("kestrel", channel, "no live outliers (no competitors configured or scan unavailable); "
               "queueing the built-in seed topics", brain_hash=brain.hash)
        found = [add_topic(channel, s["title"], s.get("sources", []), "seed", brain) for s in seeds(channel)]
    return found
