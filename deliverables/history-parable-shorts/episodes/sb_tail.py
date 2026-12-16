def fix(d):
    if isinstance(d, dict): return {("from" if k == "from_" else k): fix(v) for k, v in d.items()}
    if isinstance(d, list): return [fix(x) for x in d]
    return d
AMBG = {"wind": -24, "murmur": -24, "city": -26, "roomtone": -27, "hum": -26}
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
