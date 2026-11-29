# Per-line Kokoro voiceover so every visual beat can sync to an exact time.
import json, wave, numpy as np, sys
from kokoro_onnx import Kokoro
W='/tmp/claude-0/-home-user-ai-clipper/132bc003-409b-5da2-9270-129522500363/scratchpad'
K=Kokoro(f'{W}/kokoro/kokoro-v1.0.onnx', f'{W}/kokoro/voices-v1.0.bin')
lines=json.load(open('lines.json'))
SR=24000; out=[]; t=0.0; marks=[]
for i,(txt,gap) in enumerate(lines):
    a,sr=K.create(txt, voice='am_michael', speed=1.08, lang='en-us')
    a=a.astype(np.float32)
    # trim leading/trailing near-silence
    nz=np.where(np.abs(a)>0.01)[0]
    if len(nz): a=a[max(0,nz[0]-240):nz[-1]+1200]
    marks.append({'i':i,'start':round(t,3),'dur':round(len(a)/SR,3)})
    out.append(a); t+=len(a)/SR
    out.append(np.zeros(int(SR*gap),np.float32)); t+=gap
x=np.concatenate(out); x=x/np.max(np.abs(x))*0.9
with wave.open('vo.wav','wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x*32767).astype('<i2').tobytes())
json.dump({'total':round(t,3),'marks':marks},open('marks.json','w'),indent=1)
print(t)
