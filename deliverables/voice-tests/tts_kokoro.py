"""Human-sounding multi-voice voiceover with Kokoro (free, local). Same tag format as tts_cast.py:
{P}..{/} {R}..{/} {G}..{/} {K}..{/} {A}..{/} {F}..{/} {C}..{/} pick a character voice; untagged text = narrator (am_michael).
'...' = dramatic pause. Pacing is varied per sentence (questions and short lines slower, long lines a touch quicker)
and real pauses are inserted between sentences, so it sounds like a person telling a story.
python tts_kokoro.py voiced.txt out.wav [--rate 1.0]"""
import re, sys, wave
import numpy as np
from kokoro_onnx import Kokoro

W = '/tmp/claude-0/-home-user-ai-clipper/132bc003-409b-5da2-9270-129522500363/scratchpad'
K = Kokoro(f'{W}/kokoro/kokoro-v1.0.onnx', f'{W}/kokoro/voices-v1.0.bin')
# tag: (voice, base speed, lang)
V = {'N': ('am_michael', 0.96, 'en-us'), 'P': ('am_puck', 1.0, 'en-us'), 'R': ('bm_george', 0.98, 'en-gb'),
     'G': ('af_heart', 1.0, 'en-us'), 'K': ('af_sky', 1.08, 'en-us'), 'A': ('bm_lewis', 1.0, 'en-gb'),
     'F': ('am_adam', 1.0, 'en-us'), 'C': ('bm_daniel', 1.0, 'en-gb')}
RATE = float(sys.argv[sys.argv.index('--rate') + 1]) if '--rate' in sys.argv else 1.0
SR = 24000
text = ' '.join(open(sys.argv[1]).read().split())
segs, pos = [], 0
for m in re.finditer(r'\{([PRGKAFC])\}(.*?)\{/\}', text):
    if m.start() > pos: segs.append(('N', text[pos:m.start()]))
    segs.append((m.group(1), m.group(2))); pos = m.end()
segs.append(('N', text[pos:]))
sil = lambda s: np.zeros(int(SR * s), dtype=np.float32)

def pace(sentence, base):
    n = len(sentence.split())
    sp = base
    if n <= 4: sp -= 0.06             # short punchy lines land slower
    elif n >= 18: sp += 0.03          # long explanatory lines flow a bit quicker
    if sentence.rstrip().endswith('?'): sp -= 0.03
    return max(0.75, min(1.2, sp * RATE))

def gap(sentence):
    s = sentence.rstrip()
    if s.endswith('?'): return 0.45
    if s.endswith('!'): return 0.4
    return 0.32 if len(s.split()) > 8 else 0.42

out = []
for tag, chunk in segs:
    voice, base, lang = V[tag]
    parts = [p.strip() for p in chunk.split('...')]
    for i, part in enumerate(parts):
        for sent in [s for s in re.split(r'(?<=[.!?])\s+', part) if s.strip()]:
            a, sr = K.create(sent, voice=voice, speed=pace(sent, base), lang=lang)
            out += [a.astype(np.float32), sil(gap(sent))]
        if i < len(parts) - 1: out.append(sil(0.7))
    out.append(sil(0.1 if tag == 'N' else 0.2))
audio = np.concatenate(out)
pcm = (np.clip(audio, -1, 1) * 32767).astype(np.int16)
with wave.open(sys.argv[2], 'w') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
d = len(audio) / SR; n = len(re.sub(r'\{.\}|\{/\}', '', text).replace('...', ' ').split())
print(f'{sys.argv[2]}: {d:.1f}s ({d/60:.1f} min), {n} words, {n/d*60:.0f} wpm, {sum(1 for v,_ in segs if v != "N")} character lines')
