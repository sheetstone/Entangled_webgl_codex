"""Find a steady sixteen-bar performance window, with a change of energy inside."""
import sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from inventory import catalog,verify
from pilot import audio,ROOT,RATE as R,np
OUT=ROOT/'exports/memory01'
def save(p,d):p.write_text(json.dumps(d,ensure_ascii=False,indent=2,allow_nan=False)+'\n')
def estimate(track):
    take=verify(track)
    if take!=track['selected_version']:raise ValueError(track['title'])
    path=ROOT/track['source_path']
    x=audio.decode(path,length=300,filters='lowpass=f=145').mean(axis=1)
    w=np.sqrt((x[:len(x)//240*240].reshape(-1,240)**2).mean(1))
    a=np.maximum(0,np.diff(w,prepend=0))
    def pulse(y):
        z=np.fft.rfft(y,524288)
        f=np.fft.rfftfreq(524288,.005)*60
        k=np.argmax(abs(z)*((f>105)&(f<149)))
        return float(f[k]),float(abs(z[k])/y.sum()),float(-np.angle(z[k])/(2*np.pi)%1)
    bpm,conf,_=pulse(a)
    choices=[]
    for s in range(44,int(len(x)/R)-40,5):
        b,q,p=pulse(a[s*200:(s+30)*200])
        if abs(b-bpm)>2:continue
        step=60/b
        energy=np.array([w[round((s+(p+i)*step)*200):round((s+(p+i+.28)*step)*200)].mean() for i in range(68)])
        strengths=energy.reshape(-1,4).mean(0)
        start=round((s+(p+np.argmax(strengths))*step)*R)
        shape=energy[:64].reshape(4,-1).mean(1)
        score=q**.6*(np.mean(energy)**.4)*(1+min(.28,np.std(shape)/np.mean(shape)))*(1 if s>75 else .9)
        choices.append((float(score),s,start,b,q))
    _,s,start,b,q=max(choices)
    return dict(title=track['title'],take=take,id=track['experiment'],file=track['source_path'],sha256=track['source_sha256'],bpm=b,coherence=q,global_bpm=bpm,global_coherence=conf,search_second=s,start=start,n=round(R*3840/b))
if __name__=='__main__':
    OUT.mkdir(parents=True,exist_ok=False)
    rows=[]
    for v in json.loads(catalog.read_text())['tracks']:
        d=estimate(v);rows.append(d);print(d['title'],round(d['start']/R,2),round(d['bpm'],3),round(d['coherence'],2),round(d['global_bpm'],3),flush=True)
    save(OUT/'grid.json',rows)
