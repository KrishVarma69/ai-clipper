"""Parable storyboard: beats keyed by (sentence, word-in-sentence) -> story/shots.json"""
import json, sys, subprocess
from pathlib import Path
proj = Path(sys.argv[1])
sent = json.load(open(proj / "timeline/sentences.json")); words = json.load(open(proj / "timeline/words.json"))["words"]
cfg = json.load(open(proj / "config.json"))
VO = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(proj / cfg["voiceover"])], capture_output=True, text=True).stdout)
# word index of each sentence start
wi, k = [], 0
for s in sent:
    wi.append(k); k += len(s["text"].split())
def at(si, w=0): return words[min(wi[si] + w, len(words) - 1)]["start"]
C = lambda w, x, **k: dict(w=w, x=x, **{"s": 1.95, **k})
SC, AM = "#8fc8ff", "#e9b949"
