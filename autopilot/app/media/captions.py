"""Word-timed .ass captions with a yellow keyword, kept inside the safe zone."""
import re

from .. import config

STOPWORDS = {"the", "a", "an", "and", "or", "but", "of", "to", "in", "on", "at", "is", "it", "its", "you", "your",
             "that", "this", "with", "than", "more", "their", "them", "they", "have", "has", "just", "even", "only", "over", "down", "into", "for", "so", "as", "was", "are", "be", "not", "no", "by", "from", "then"}


def safe_zone(style):
    zone = {"top": 220, "bottom": 420, "left": 70, "right": 160}
    zone.update(style.get("safe_zone") or {})
    return zone


def chunk(words, size):
    group = []
    for w in words:
        if group and (w["sentence"] != group[-1]["sentence"] or len(group) >= size
                      or sum(len(x["word"]) for x in group) + len(w["word"]) > 18):
            yield group
            group = []
        group.append(w)
    if group:
        yield group


def _keyword(group, highlights):
    bare = [re.sub(r"[^\w]", "", w["word"]).lower() for w in group]
    for i, word in enumerate(bare):
        if word in highlights:
            return i
    candidates = [(len(word), i) for i, word in enumerate(bare) if word not in STOPWORDS and len(word) > 3]
    return max(candidates)[1] if candidates else None


def _stamp(seconds):
    cs = max(0, round(seconds * 100))
    return f"{cs // 360000}:{cs // 6000 % 60:02d}:{cs // 100 % 60:02d}.{cs % 100:02d}"


def _ass_color(value):
    value = value.lstrip("#")
    return f"&H00{value[4:6]}{value[2:4]}{value[0:2]}&".upper()


def build(words, style, font_family, highlights, path, end_time):
    zone = safe_zone(style)
    size = int(style.get("font_size", 82))
    yellow = _ass_color(style.get("highlight_color", "#FFD400"))
    header = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {config.WIDTH}
PlayResY: {config.HEIGHT}
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,{font_family},{size},&H00FFFFFF,&H000000FF,&H00000000,&H80000000,-1,0,0,0,100,100,0,0,1,7,2,2,{zone['left'] + 12},{zone['right'] + 12},{zone['bottom'] + 90},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    groups = list(chunk(words, int(style.get("words_per_caption", 3))))
    events, captions = [], []
    for i, group in enumerate(groups):
        start = group[0]["start"] if i else 0.0
        end = groups[i + 1][0]["start"] if i + 1 < len(groups) else end_time
        hot = _keyword(group, highlights)
        parts = []
        for k, w in enumerate(group):
            text = re.sub(r"[{}\\]", "", w["word"]).upper()
            parts.append(f"{{\\c{yellow}}}{text}{{\\c&HFFFFFF&}}" if k == hot else text)
        pop = r"{\fscx86\fscy86\t(0,90,\fscx100\fscy100)}"
        events.append(f"Dialogue: 0,{_stamp(start)},{_stamp(end)},Cap,,0,0,0,,{pop}{' '.join(parts)}")
        captions.append({"start": round(start, 3), "end": round(end, 3), "text": " ".join(w["word"] for w in group)})
    path.write_text(header + "\n".join(events) + "\n", encoding="utf-8")
    return captions
