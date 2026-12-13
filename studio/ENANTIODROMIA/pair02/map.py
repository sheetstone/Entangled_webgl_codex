from sources import *
import numpy as np
for file in sorted((ROOT/'exports/analysis').glob('*.json')):
    a=json.loads(file.read_text())
    s=ROOT/f'exports/separation/{file.stem}.wav'
    v=audio.decode(s,length=270) if s.exists() else None
    print(file.stem)
    for i in range(0,len(a['bars']),4):
        bars=a['bars'][i:i+4]
        t=bars[0]['seconds']
        acts=''
        if v is not None:
            for j in range(15):
                x=v[round((t+j*.5)*SR):round((t+j*.5+.5)*SR)]
                if len(x):acts+='.#X'[int(np.searchsorted([.009,.035],audio.rms(x)))]
        print(i,round(t,1),' '.join(''.join('CcDdEFfGgAaB'[k] for k in np.argsort(b['chroma'])[::-1][:3]) for b in bars),acts)
