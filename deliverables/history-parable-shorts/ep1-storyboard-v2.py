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
HOOK = dict(type="split", left=dict(set="icefield", setOpts=dict(ship=0, ridges=True), chars=[C("scott", .5, pose="crossArms", expr="determined", s=1.75)], label="SCOTT", col=SC),
               right=dict(set="icefield", setOpts=dict(ship=0, ridges=True), chars=[C("amund", .5, pose="stand", expr="neutral", s=1.75)], label="AMUNDSEN", col=AM), pill="SAME PLACE")
B = [
 ((0, 0), HOOK, "wind", []),
 ((1, 0), dict(type="race", aTo=0.0, sTo=0.0, pill="THE SOUTH POLE"), "wind", [(0.05, "pop", -10)]),
 ((2, 0), dict(type="race", aTo=0.0, sTo=0.0, pill="SAME ICE", aAt=0, sAt=0), "wind", [(0.05, "pop", -10)]),
 ((3, 0), dict(type="num", top="THE RACE BEGINS", big="1911", pill="SAME YEAR"), None, [(0.05, "pop", -10)]),
 ((4, 0), dict(type="split", left=dict(set="ridge", setOpts=dict(night=True, slope=True), chars=[C("scott", .5, pose="sit", dy=-10, expr="sad", s=1.75)], col=SC, big="?", bigAt=0.3),
               right=dict(set="ridge", setOpts=dict(slope=False), chars=[C("amund", .5, pose="cheer", expr="joy", s=1.75)], col=AM, big="?", bigAt=0.5), pill="ONLY ONE CAME HOME", pillColor="#ff6f61"), "wind", [(0.0, "stinger", -8), (0.1, "heartbeat", -10)]),
 ((5, 0), dict(type="scene", set="camp", setOpts=dict(tents=True, dogs=False, dogloos=False), chars=[C("scott", .3, pose="explain", expr="determined"), C("brit", .7, f=-1, expr="neutral")], pill="ROBERT SCOTT · BRITAIN", pillColor=SC), "wind", [(0.2, "whoosh", -10)]),
 ((5, 3), dict(type="scene", set="camp", setOpts=dict(tents=False, dogs=False, dogloos=False), chars=[], extras=[["pony", .3, 1.0], ["pony", .62, 0.9], ["motor", .82, 0.8]], pill="PONIES + MOTORS", pillColor=SC, cam=dict(z0=1.05, z1=1.12)), "wind", [(0.1, "pop", -10), (0.6, "pop", -12)]),
 ((5, 9), dict(type="scene", set="camp", setOpts=dict(tents=True, dogs=False, dogloos=False), chars=[C("scott", .5, pose="cheer", expr="smile")], extras=[["flag", .66, "gb", 0.2]], pill="EMPIRE PRIDE", pillColor=SC), "wind", [(0.2, "shimmer", -12)]),
 ((6, 0), dict(type="scene", set="camp", setOpts=dict(tents=True, dogs=True, dogloos=False), chars=[C("amund", .32, pose="explain", expr="smile")], pill="ROALD AMUNDSEN · NORWAY", pillColor=AM), "wind", [(0.2, "whoosh", -10)]),
 ((6, 3), dict(type="scene", set="camp", setOpts=dict(tents=False, dogs=False, dogloos=False), chars=[], extras=[["huskies", .4, 3]], pill="DOGS + SKIS", pillColor=AM, cam=dict(z0=1.05, z1=1.12)), "wind", [(0.1, "pop", -10)]),
 ((6, 7), dict(type="scene", set="camp", setOpts=dict(tents=True, dogs=False, dogloos=True), chars=[C("amund", .4, pose="holdFront", expr="smile"), C("norsk", .66, f=-1, expr="happy")], pill="INUIT FURS", pillColor=AM), "wind", [(0.2, "ding", -14)]),
 ((7, 0), dict(type="scene", set="station", chars=[C("brit", .3, pose="point", expr="smirk", talk=True), C("brit", .55, pose="crossArms", expr="smirk"), C("amund", .8, f=-1, expr="neutral")], pill="LAUGHED AT"), None, [(0.3, "murmur", -14)]),
 ((8, 0), dict(type="num", top="PEOPLE SAID", big="TOO SIMPLE", color=AM), None, [(0.05, "hit", -10)]),
 ((9, 0), dict(type="scene", set="ridge", setOpts=dict(night=True, slope=True), chars=[], cam=dict(z0=1.0, z1=1.15), pill="THE ICE TESTS THEM", pillColor="#ff6f61"), "wind", [(0.0, "thunder", -8)]),
 ((10, 0), dict(type="scene", set="icefield", setOpts=dict(ship=0, ridges=True, night=True), chars=[C("scott", .3, expr="shocked")], extras=[["motor", .66, 1.0, 1]], pill="BROKEN", pillColor=SC), "wind", [(0.4, "glitch", -10), (0.9, "hit", -10)]),
 ((11, 0), dict(type="scene", set="icefield", setOpts=dict(ship=0, night=True), chars=[], extras=[["pony", .5, 1.1, 1]], pill="FROZEN", pillColor=SC, cam=dict(z0=1.1, z1=1.2)), "wind", [(0.3, "slowmo", -10)]),
 ((12, 0), dict(type="scene", set="icefield", setOpts=dict(ship=0, ridges=True, night=True), chars=[C("brit", .22, walk=dict(from_=.2, to=.3), expr="worried"), C("scott", .4, walk=dict(from_=.38, to=.48), expr="sad"), C("brit", .56, walk=dict(from_=.54, to=.64), expr="cry")], extras=[["sledge", .78, 1.0]], pill="MAN-HAULING", pillColor=SC), "wind", [(0.2, "footstep", -12), (1.0, "footstep", -12)]),
 ((13, 0), dict(type="num", top="DRAGGING SLEDGES FOR", big="HUNDREDS OF MILES", color=SC, size=110), None, [(0.05, "hit", -10)]),
 ((14, 0), dict(type="split", left=dict(set="icefield", setOpts=dict(ship=0, night=True), chars=[C("scott", .5, pose="kneel", expr="cry", s=1.7)], label="STUCK", col=SC),
               right=dict(set="camp", setOpts=dict(tents=False, dogloos=False, dogs=False), chars=[C("amund", .4, walk=dict(from_=.3, to=.6, run=True), expr="joy", s=1.7)], extras=[["huskies", .55, 2]], label="RUNNING", col=AM)), "wind", [(0.2, "whoosh", -10)]),
 ((15, 0), dict(type="race", aAt=0.1, aDur=2.6, sAt=0.1, sDur=2.6, sTo=0.72, pill="14 DECEMBER 1911"), None, [(0.1, "riser", -12)]),
 ((16, 0), dict(type="scene", set="ridge", setOpts=dict(slope=False), chars=[C("amund", .32, pose="cheer", expr="joy"), C("norsk", .62, pose="cheer", expr="joy")], extras=[["pole", .48], ["flag", .78, "nor", 0.3]], pill="FIRST TO THE POLE", pillColor=AM), "wind", [(0.3, "stinger", -10), (0.4, "cheer", -16)]),
 ((17, 0), dict(type="num", top="SCOTT ARRIVED", big="34 DAYS LATE", color="#ff6f61", count=dict(from_=0, to=34, pre="", post=" DAYS LATE", dur=1.2)), None, [(0.05, "counter", -12)]),
 ((18, 0), dict(type="scene", set="ridge", setOpts=dict(night=True), chars=[C("scott", .28, expr="shocked"), C("brit", .14, expr="sad")], extras=[["ntent", .66, 1.0]], pill="A NORWEGIAN TENT", pillColor="#ff6f61"), "wind", [(0.4, "hit", -8)]),
 ((19, 0), dict(type="race", amund=False, sTo=1.0, sAt=-3, back=True, backAt=0.1, pill="THE WAY BACK", pillColor="#ff6f61"), None, [(0.1, "heartbeat", -10)]),
 ((20, 0), dict(type="num", top="THEY DIED JUST", big="11 MILES", sub="FROM A SUPPLY DEPOT", color="#ff6f61"), None, [(0.05, "impact", -8)]),
 ((21, 0), dict(type="race", scott=False, aAt=0.1, aDur=3.0, depots=True, depotAt=0.3, pill="FLAGGED DEPOTS", pillColor=AM), None, [(0.3, "tick", -12), (1.2, "tick", -12), (2.0, "tick", -12)]),
 ((21, 9), dict(type="scene", set="icefield", setOpts=dict(ship=0, ridges=True), chars=[C("amund", .2, pose="point", expr="smile")], extras=[["flag", .42, "nor", 0.1], ["flag", .58, "nor", 0.35], ["flag", .74, "nor", 0.6], ["depot", .88, "nor", 0.8]], pill="IMPOSSIBLE TO MISS", pillColor=AM), "wind", [(0.2, "pop", -12), (0.45, "pop", -12), (0.7, "pop", -12), (0.9, "ding", -12)]),
 ((22, 0), dict(type="concept", at=1.3), None, [(0.1, "riser", -14), (1.3, "impact", -8)]),
 ((24, 0), dict(type="doc", title="THE PLANNING FALLACY", sub="KAHNEMAN & TVERSKY, 1979", lines=["We plan for the trip we hope for", "Not the one we actually get"]), None, [(0.2, "pop", -12)]),
 ((25, 0), dict(type="scene", set="street", chars=[C("max", .3, expr="neutral"), C("ned", .55, expr="neutral"), C("archie", .78, f=-1, expr="neutral")], pill="WE ALL DO IT"), "city", [(0.2, "whoosh", -10)]),
 ((26, 0), dict(type="scene", set="bedroom", chars=[C("max", .42, pose="sit", dy=-10, expr="scared")], extras=[["book", .6, 160]], readout=dict(label="DUE AT 9 AM", value="11:58 PM", at=0.3), pill="THE ESSAY"), "roomtone", [(0.2, "tick", -10), (0.8, "tick", -10)]),
 ((27, 0), dict(type="bars", top="", rows=[dict(label="THE PLAN", value="NO SURPRISES", frac=0.35), dict(label="REALITY", value="3 SURPRISES", frac=0.8, you=True, at=0.8)], pill="THE BUDGET"), None, [(0.2, "pop", -12), (0.9, "hit", -10)]),
 ((28, 0), dict(type="scene", set="street", chars=[C("max", 0, walk=dict(from_=.2, to=.5), expr="worried")], pill="NO PLAN B", pillColor="#ff6f61"), "city", [(0.2, "footstep", -12)]),
 ((29, 0), dict(type="split", left=dict(set="ridge", setOpts=dict(night=True, slope=True), chars=[C("scott", .5, pose="sit", dy=-10, expr="sad", s=1.7)], label="BEST DAY", col=SC),
               right=dict(set="ridge", setOpts=dict(night=True, slope=True), chars=[C("amund", .5, pose="crossArms", expr="determined", s=1.7)], label="WORST DAY", col=AM), pill="WHAT THEY PLANNED FOR"), "wind", [(0.2, "whoosh", -10)]),
 ((31, 0), dict(HOOK, pill=None), "wind", [(0.1, "riser", -14)]),
]
def fix(d):
    if isinstance(d, dict): return {("from" if k == "from_" else k): fix(v) for k, v in d.items()}
    if isinstance(d, list): return [fix(x) for x in d]
    return d
AMBG = {"wind": -24, "murmur": -24, "city": -26, "roomtone": -27}
shots = []
for (si, w), p, amb, sfx in B:
    st = 0 if not shots else round(max(0, at(si, w) - 0.12), 3)
    sh = dict(id=f"s{len(shots)+1:03d}", start=st, line="", scene=p["type"], params=fix(p), bars=None, **{"in": {"type": "cut"}},
              sfx=[dict(at=a, name=n, gain=g) for a, n, g in sfx], notes="")
    if amb: sh["amb"] = dict(name=amb, gain=AMBG[amb])
    if p["type"] == "line": sh["in"] = {"type": "flash", "dur": 0.25}
    shots.append(sh)
dur = round(sent[-1]["end"] + 0.35, 3)
for a, b in zip(shots, shots[1:]): a["end"] = b["start"]
shots[-1]["end"] = dur
for s in shots: s["sfx"].insert(0, dict(at=0.0, name="swish", gain=-16)) if s["id"] != "s001" else None
music = [dict(start=0, end=dur, mood="calm", intensity=.45)]
json.dump(dict(title=cfg["title"], duration=dur, shots=shots, music=music), open(proj / "story/shots.json", "w"), indent=1)
cfg["duration"] = dur; cfg["captionStyle"] = {"y": 1490, "size": 80}; cfg["fadeIn"] = 0; cfg["fadeOut"] = 0; json.dump(cfg, open(proj / "config.json", "w"), indent=1)
L = [s["end"] - s["start"] for s in shots]; print(len(shots), "shots; median", round(sorted(L)[len(L)//2], 2), "max", round(max(L), 2), "dur", dur)
