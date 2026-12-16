import json, wave, numpy as np
from kokoro_onnx import Kokoro
W='/tmp/claude-0/-home-user-ai-clipper/132bc003-409b-5da2-9270-129522500363/scratchpad/kokoro'
K=Kokoro(f'{W}/kokoro-v1.0.onnx',f'{W}/voices-v1.0.bin'); SR=24000
beats=json.load(open('beats.json'))
for i,b in enumerate(beats):
    out=[]
    parts=[p.strip() for p in b['vo'].split('...')]
    for j,p in enumerate(parts):
        a,_=K.create(p,voice='am_michael',speed=0.94,lang='en-us'); out.append(a.astype(np.float32))
        if j<len(parts)-1: out.append(np.zeros(int(SR*.45),np.float32))
    a=np.concatenate(out); b['vo_dur']=len(a)/SR
    with wave.open(f'vo{i}.wav','w') as w: w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((np.clip(a,-1,1)*32767).astype(np.int16).tobytes())
    print(i,round(b['vo_dur'],2))
json.dump(beats,open('beats.json','w'),indent=1)
