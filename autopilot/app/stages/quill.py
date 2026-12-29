"""Script & shot sheet: brain files + topic -> script.json and shot_sheet.md."""
import json

from .. import brain as brain_mod
from .. import config, db, llm, rules
from ..media import art, motion
from . import kestrel


def script_path(video_id):
    return config.video_dir(video_id) / "script.json"


def load_script(video_id):
    return json.loads(script_path(video_id).read_text(encoding="utf-8"))


def shot_sheet(script):
    def cell(value):
        return str(value).replace("|", "\\|").replace("\n", " ")

    lines = [f"# Shot sheet: {script.get('title', '')}", "",
             "| # | Sentence | Renderer | Shot / Camera Action | Prompt / Params |",
             "|---|----------|----------|----------------------|-----------------|"]
    for i, s in enumerate(script.get("shots", []), 1):
        lines.append(f"| {i} | {cell(s.get('sentence', ''))} | {cell(s.get('renderer', ''))} | "
                     f"{cell(s.get('shot', ''))} ({cell(s.get('camera', ''))}) | "
                     f"{cell(json.dumps(s.get('params', {})))} |")
    lines += ["", "## Sources"] + [f"- {s}" for s in script.get("source_notes", [])]
    return "\n".join(lines) + "\n"


def save_script(video_id, script):
    script_path(video_id).write_text(json.dumps(script, indent=2, ensure_ascii=False), encoding="utf-8")
    (config.video_dir(video_id) / "shot_sheet.md").write_text(shot_sheet(script), encoding="utf-8")


def seed_script(channel, title):
    for seed in kestrel.seeds(channel):
        if seed["title"].lower() == title.lower() and seed.get("script"):
            script = json.loads(json.dumps(seed["script"]))
            script["source_notes"] = list(seed["sources"])
            return script
    return None


def scriptable(channel, topic):
    return llm.available() or seed_script(channel, topic["title"]) is not None


def _draft(channel, brain, topic):
    if llm.available():
        kit = brain.style.get("art_kit", config.channel_config(channel)["art_kit"])
        problems = []
        for _ in range(2):
            script = llm.write_script(brain, topic, sorted(art.SCENES[kit]), motion.CAMERAS, problems)
            script["sources"] = topic["source_links"]
            problems = rules.script_problems(script, brain)
            if not problems:
                break
        return script, "llm"
    script = seed_script(channel, topic["title"])
    if script:
        return script, "offline"
    skeleton = {"title": topic["title"], "caption": "", "hashtags": [], "source_notes": topic["source_links"],
                "shots": [{"sentence": "", "highlight": [], "renderer": "ffmpeg", "shot": "", "camera": "push_in",
                           "params": {"scene": "prop"}}]}
    return skeleton, "skeleton"


def run(channel, topic_id=None, video_id=None):
    brain = brain_mod.load(channel, "quill", video_id)
    if topic_id is None:
        queued = db.query("SELECT * FROM topics WHERE channel=? AND status='queued' ORDER BY id", (channel,))
        queued = [t for t in queued if scriptable(channel, t)] or queued
        if not queued:
            raise ValueError(f"{channel}: no queued topic. Run kestrel first (or pass --topic-id).")
        topic = queued[0]
    else:
        found = db.query("SELECT * FROM topics WHERE id=? AND channel=?", (topic_id, channel))
        if not found:
            raise ValueError(f"{channel}: no topic {topic_id}")
        topic = found[0]
        if topic["status"] == "rejected_off_lane":
            raise ValueError(f"topic was rejected: {topic['note']}")

    script, mode = _draft(channel, brain, topic)
    script.update(channel=channel, topic=topic["title"], writer=mode)
    script["sources"] = topic["source_links"]
    video_id = db.insert("videos", channel=channel, topic_id=topic["id"], title=script["title"], status="scripted")
    save_script(video_id, script)
    db.update("topics", topic["id"], status="used")

    problems = rules.script_problems(script, brain)
    if problems:
        note = ("No LLM is configured and there is no offline script for this topic. Edit script.json, then run snip."
                if mode == "skeleton" else "; ".join(problems))
        db.update("videos", video_id, status="needs_script", step="script needs edits", error=note)
        db.log("quill", channel, note, "error", video_id, brain.hash)
    else:
        db.update("videos", video_id, step="script ready")
        db.log("quill", channel, f"script written ({mode}), {len(script['shots'])} shots", "ok", video_id, brain.hash)
    return video_id
