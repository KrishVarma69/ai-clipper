"""The retention SOP as code. quill checks scripts with it, chief audits the result."""
import re

from .media import voice

YOU = re.compile(r"\b(you|your|you're|you've|you'll|yourself)\b", re.I)
MONTHS = "january|february|march|april|may|june|july|august|september|october|november|december"
DATE_OPENER = re.compile(rf"^\s*(in|on|by|during)?\s*(the\s+)?((year\s+)?\d{{3,4}}\b|({MONTHS})\b\s*\d|\d{{1,2}}(st|nd|rd|th)?\s+of\b)", re.I)
BAIT = re.compile(r"\b(comment|subscribe|follow (me|for|us)|like (and|&)|share this|let me know|tell (me|us)|"
                  r"what would you|would you have|drop a|smash that|part (two|2))\b", re.I)
EXPOSITION = re.compile(r"^\s*(history|historically|for context|to understand|first, some|let's|let us|in this)", re.I)
RENDERERS = ("ffmpeg", "blender", "ai_clip")


def sentences(script):
    return [s["sentence"].strip() for s in script.get("shots", [])]


def opener_problems(first, brain):
    problems = []
    lower = first.lower().lstrip("\"' ")
    if not YOU.search(first):
        problems.append("line 1 does not address the viewer as 'you'")
    if DATE_OPENER.search(first):
        problems.append("line 1 opens on a date")
    for opener in brain.hooks.get("banned_openers", []):
        opener = str(opener).lower()
        # "in " bans "In 1919 ..." / "In this video"; it is only a prefix match.
        if lower.startswith(opener):
            problems.append(f"line 1 uses a banned opener: {opener.strip()!r}")
    return problems


def outro_problems(last_lines, caption, title, brain):
    problems = []
    tail = " ".join(last_lines)
    banned = [str(p).lower() for p in brain.hooks.get("banned_endings", [])]
    if tail.rstrip("\"' ").endswith("?"):
        problems.append("the video ends on a question")
    for label, text in (("ending", tail), ("caption", caption), ("title", title)):
        hits = [p for p in banned if re.search(rf"\b{re.escape(p)}\b", text.lower())]
        match = BAIT.search(text)
        if hits or match:
            problems.append(f"{label} contains a call to action: {(hits or [match.group(0)])[0]!r}")
    return problems


def claim_problems(script, brain):
    text = " ".join([*sentences(script), script.get("caption", ""), script.get("title", "")]).lower()
    banned = [*brain.sources.get("banned_claims", []), *(brain.feedback.get("banned_phrases") or [])]
    return [f"banned claim or phrase: {p!r}" for p in banned if str(p).lower() in text]


def script_problems(script, brain):
    shots = script.get("shots") or []
    if not shots:
        return ["the script has no shots"]
    problems = []
    if not all(isinstance(s, dict) and str(s.get("sentence", "")).strip() for s in shots):
        return ["every shot needs a sentence"]
    lines = sentences(script)
    problems += opener_problems(lines[0], brain)
    problems += outro_problems(lines[-2:], script.get("caption", ""), script.get("title", ""), brain)
    problems += claim_problems(script, brain)
    seen = set()
    for i, shot in enumerate(shots, 1):
        if shot.get("renderer") not in RENDERERS:
            problems.append(f"shot {i}: renderer must be one of {', '.join(RENDERERS)}")
        if len(voice.tokens(shot["sentence"])) > 20:
            problems.append(f"shot {i}: more than 20 words for one shot; split it")
        if EXPOSITION.search(shot["sentence"]):
            problems.append(f"shot {i}: pure exposition; cut it or make it something we can see")
        key = repr((shot.get("renderer"), shot.get("camera"), sorted((shot.get("params") or {}).items(), key=str)))
        if key in seen:
            problems.append(f"shot {i}: repeats an earlier shot; every sentence needs its own")
        seen.add(key)
    if len(script.get("sources") or []) < int(brain.sources.get("min_sources", 1)):
        problems.append("not enough sources for brain/sources.md")
    for field in ("title", "caption", "hashtags", "source_notes"):
        if not script.get(field):
            problems.append(f"missing {field}")
    return problems
