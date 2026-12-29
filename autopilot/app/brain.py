"""Loads a channel's brain/*.md files. Every stage calls load() before it does anything.

Each file is free-form Markdown for humans (and the LLM) plus one fenced ```yaml
block that the code enforces. Editing the YAML changes the pipeline's behaviour.
"""
import hashlib
import re

import yaml

from . import config, db

FILES = ("lane.md", "style.md", "hooks.md", "sources.md", "feedback_log.md")
_YAML_BLOCK = re.compile(r"^```ya?ml\s*$(.*?)^```\s*$", re.M | re.S)


class BrainError(RuntimeError):
    pass


class Brain:
    def __init__(self, channel, texts, rules):
        self.channel = channel
        self.texts = texts
        self.lane = rules["lane.md"]
        self.style = rules["style.md"]
        self.hooks = rules["hooks.md"]
        self.sources = rules["sources.md"]
        self.feedback = rules["feedback_log.md"]
        digest = hashlib.sha256("\x00".join(texts[f] for f in FILES).encode())
        self.hash = digest.hexdigest()[:12]

    def prompt_text(self):
        return "\n\n".join(f"===== brain/{f} =====\n{self.texts[f]}" for f in FILES)


def brain_dir(channel):
    return config.channel_dir(channel) / "brain"


def load(channel, stage=None, video_id=None):
    texts, rules = {}, {}
    for name in FILES:
        path = brain_dir(channel) / name
        if not path.is_file() or not path.read_text(encoding="utf-8").strip():
            raise BrainError(f"{channel}: brain/{name} is missing or empty; refusing to run")
        texts[name] = path.read_text(encoding="utf-8")
        merged = {}
        for block in _YAML_BLOCK.findall(texts[name]):
            try:
                data = yaml.safe_load(block) or {}
            except yaml.YAMLError as exc:
                raise BrainError(f"{channel}: bad YAML in brain/{name}: {exc}") from exc
            if not isinstance(data, dict):
                raise BrainError(f"{channel}: the YAML block in brain/{name} must be key: value pairs")
            merged.update(data)
        rules[name] = merged
    brain = Brain(channel, texts, rules)
    if stage:
        db.log(stage, channel, "read brain files", video_id=video_id, brain_hash=brain.hash)
    return brain


def append_feedback(channel, decision, title, reason=""):
    path = brain_dir(channel) / "feedback_log.md"
    reason = " ".join(reason.split()).replace("```", "'''")
    title = " ".join(title.split()).replace("```", "'''")
    line = f"- {db.now()[:10]} | {decision.upper()} | {title}"
    if reason:
        line += f" | reason: {reason}"
    with path.open("a", encoding="utf-8") as fh:
        fh.write(line + "\n")
