"""Compare local candidates and analyze the selected full-length takes."""
from pathlib import Path
import json,sys
import numpy as np
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
from analysis import audio,SR,inspect,describe,chroma,harmony
OUT=ROOT/'exports'
def read(p):return json.loads(p.read_text())
def dump(p,d):p.write_text(json.dumps(d,ensure_ascii=False,indent=2,allow_nan=False)+'\n')
def source(name):
    item=read(ROOT/'selection.json')[name]
    p=ROOT/item['local']
    if audio.digest(p)!=item['sha256']:raise ValueError(p)
    return p

def survey():
    rows=read(ROOT/'candidates.json')
    for item in rows:
        if item['status']!='ready':continue
        p=ROOT/item['local']
        md=describe(p)
        x=audio.decode(p,length=310)
        mono=x.mean(axis=1)
        band=audio.decode(p,length=310,filters='lowpass=f=145').mean(axis=1)
        def flux(y):
            w=np.sqrt((y[:len(y)//240*240].reshape(-1,240)**2).mean(axis=1))
            return np.maximum(0,np.diff(w,prepend=0))
        def tempo(y):
            z=abs(np.fft.rfft(y,524288))
            b=np.fft.rfftfreq(524288,.005)*60
            k=np.argmax(z*((b>92)&(b<150)))
            return [round(float(b[k]),3),round(float(z[k]/y.sum()),4)]
        w=flux(band)
        high=flux(np.diff(mono))
        grid=tempo(w)
        chunks=[tempo(w[i:i+6000]) for i in range(0,len(w)-4000,6000)]
        seconds=[round(20*np.log10(1e-9+audio.rms(y)),1) for y in np.array_split(x,26)]
        c=np.mean([chroma(mono[i:i+SR]) for i in range(0,len(mono)-SR,SR*3)],axis=0)
        notes=' '.join('C C# D Eb E F F# G Ab A Bb B'.split()[i] for i in np.argsort(-c)[:5])
        item.update(sha256=md['sha256'],metadata=md['metadata'],seconds=len(x)/SR,bass=grid,treble=tempo(high),
                    local_tempi=chunks,section_rms_db=seconds,chroma=c.tolist(),strong_notes=notes,key=harmony(c,True))
        print(p.name,len(x)/SR,grid,tempo(high),chunks,notes,seconds,flush=True)
    dump(ROOT/'candidates.json',rows)

if __name__=='__main__':
    if sys.argv[1]=='survey':survey()
    else:
        name=sys.argv[1]
        info=read(ROOT/'selection.json')[name]
        cfg=dict(study_bpm=info['bass'][0],downbeat_seconds=None,start=0)
        a,_=inspect(source(name),cfg)
        dump(OUT/(name+'_analysis.json'),a)
        print(name,{k:a[k] for k in ['bpm','first_downbeat','key','lufs','dbtp']})
