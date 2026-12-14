"""Local 4/4 pulse and harmony estimates. No edits to the audio."""
from pathlib import Path
import sys,json
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root))
from pilot import audio,np,RATE as R
from inventory import catalog,verify
out=root/'exports/full05'
analysis=out/'analysis'
lab=root/'exports/ensemble04'
tracks=json.loads(catalog.read_text())['tracks']
def save(p,d):p.write_text(json.dumps(d,ensure_ascii=False,indent=1,allow_nan=False)+'\n')
def load(p):return json.loads(p.read_text())
def beats(x,bpm,anchor):
    # Multi-band onset evidence at 200 Hz, weighted towards low frequency attacks.
    a=x[:len(x)//240*240].reshape(-1,240)
    onset=np.zeros(len(a))
    for y,w in [(a,1),(np.diff(a,axis=1),.27),(a.reshape(-1,4,60).mean(2),1.5)]:
        env=np.sqrt(np.mean(y*y,axis=1))
        d=np.maximum(0,np.diff(env,prepend=0))
        onset+=w*np.minimum(d/np.percentile(d,97),1.8)
    step=60/bpm
    def run(sign):
        last=anchor;points=[]
        for j in range(800):
            guess=last+sign*step
            if guess<0 or guess>=len(x)/R:break
            i=max(0,round(guess*200)-1600);a=onset[i:i+3200]
            t=(np.arange(len(a))+i)/200-guess
            w=np.exp(-.5*(t/2.08)**2)*a
            z=(w*np.exp(2j*np.pi*t/step)).sum()/(w.sum()+1e-7)
            delta=np.angle(z)*step/(2*np.pi)
            last=guess+np.clip(delta*.52,-.018,.018)*min(1,abs(z)*7)
            points.append(last)
        return points
    pre=run(-1);times=pre[::-1]+[anchor]+run(1)
    samples=np.rint(np.array(times)*R).astype(int)
    return samples,len(pre)
def estimate(i):
    v=tracks[i-1];assert verify(v)==v['selected_version']
    x=audio.decode(root/v['source_path'],length=360).mean(1)
    ref=load(lab/('05b' if i==5 else f'{i:02d}')/'score.json')['source']
    bpm=ref['global_bpm']
    b,k=beats(x,bpm,ref['start']/R)
    pitches=np.arange(35,88);ff=np.fft.rfftfreq(32768,1/R)
    h=np.hanning(16384);chroma=[];levels=[];tuning=[]
    bins=69+12*np.log2(np.maximum(1,ff)/440)
    for j,s in enumerate(b):
        mid=s+9600
        y=x[max(0,mid-8192):mid+8192]
        if len(y)<16384:y=np.pad(y,(0,16384-len(y)))
        spec=abs(np.fft.rfft(y*h,32768))
        peaks=(spec>np.roll(spec,1))&(spec>np.roll(spec,-1))&(bins>34.5)&(bins<87.5)
        f=bins[peaks];amp=spec[peaks]
        weight=amp**.84
        tuning.extend(zip(f[amp>24],weight[amp>24]))
        row=[]
        for mask in [f<48,f>=48]:
            p=np.bincount(np.rint(f[mask]).astype(int)%12,weights=weight[mask],minlength=12)
            row.append((p/(p.sum()+1e-8)).round(5).tolist())
        chroma.append(row);levels.append(round(audio.rms(y),5))
    f,w=np.array(tuning).T
    cents=np.angle(np.sum(w*np.exp(2j*np.pi*f)))*100/(2*np.pi)
    data=dict(n=len(x),bpm_prior=bpm,anchor=k,beats=b.tolist(),chroma=chroma,rms=levels,cents=float(cents),sha256=v['source_sha256'])
    save(analysis/f'{i:02d}.json',data)
    names='CcDeEFfGaAbB'
    c=np.array(chroma)
    def phrase(j):
        a=c[j:j+4].mean(0)
        return names[a[0].argmax()]+''.join(names[v] for v in a[1].argsort()[::-1][:2])
    print(i,round(cents,2),k,len(b),round(b[0]/R,2),round(b[-1]/R,2),flush=True)
    print(' '.join(phrase(j) for j in range(k%4,len(b)-2,8)),flush=True)
if __name__=='__main__':
    analysis.mkdir(parents=True,exist_ok=True)
    for i in range(1,9):estimate(i)
