"""Forward-only, beat-following answers. Requires Memory 01 source windows."""
from memory import *
DEST=OUT.parent/'flow02'
# Note sets per eight beats, chosen from the accompaniment (MIDI).
harmony=[
[[62,69,77],[65,70,74],[65,69,72],[62,65,70],[67,70,74],[63,67,70],[65,70,72],[65,69,72]],
[[64,67,71],[64,67,72],[67,71,74],[63,66,71],[64,71,76],[64,67,72],[67,71,74],[67,71,74]],
[[65,69,72],[64,67,72],[63,67,70],[67,70,74],[65,70,72],[64,67,72],[63,67,70],[63,67,70]],
[[63,70,75],[60,67,72],[65,68,75],[63,70,75],[63,70,75],[63,70,75],[63,70,75],[63,67,70]],
[[67,70,77],[67,70,74],[67,70,77],[67,74,77],[65,70,72],[67,71,74],[67,70,74],[63,67,70]],
[[63,70,75],[60,67,72]]+[[67,70,74]]*6,
[[64,67,71],[64,67,72],[67,71,76],[64,71,74],[64,71,74],[64,71,74],[64,71,76],[64,66,71]],
[[67,69,74],[67,70,74],[60,67,72],[65,72,75],[63,69,74],[62,66,69],[67,70,74],[67,70,74]]]
# Half-beat slots. First half of each phrase belongs to the recording.
cells=[
 [(8,0),(11,2),(13,1),(14,0)],
 [(6,0),(10,1),(13,2)],
 [(7,0),(10,2),(13,1)],
 [(5,0),(8,1),(11,2),(13,1),(14,0)],
 [(4,0),(7,1),(9,2),(11,1),(12,0),(13,1),(14,2),(15,1)],
 [(5,0),(8,2),(10,1),(12,0),(13,2),(14,1)],
 [(5,0),(8,2),(11,1),(14,0)],
 [(4,0),(7,2),(9,1),(12,0)]]
def grid(x):
    lo=band(x,32,138).mean(1)
    env=np.sqrt(np.mean(lo[:len(lo)//240*240].reshape(-1,240)**2,axis=1))
    onset=np.maximum(0,np.diff(env,prepend=0))
    t=np.arange(len(env))*240*64/len(x)
    raw=[]
    for b in range(0,65,4):
        w=onset*np.maximum(0,1-abs(t-b)/6)
        z=np.sum(w*np.exp(2j*pi*t))/(w.sum()+1e-10)
        raw.append(np.clip(np.angle(z)/(2*pi),-.11,.11)*np.clip((abs(z)-.09)/.2,0,1))
    drift=np.convolve(np.pad(raw,1,mode='edge'),[.2,.6,.2],'valid')
    return np.rint((np.arange(129)/2+np.interp(np.arange(129)/8,np.arange(17),drift))*len(x)/64).astype(int)

def answer(bed,src,n,f):
    # Retain the original stereo phase and speed. Smooth partial bands suppress hats and kick.
    z=bed[src:src+n]
    z=np.pad(z,((0,n-len(z)),(0,0)))
    m=1<<(n+4095).bit_length()
    bins=np.fft.rfftfreq(m,1/R)
    mask=sum(a*np.exp(-.5*((bins-f*k)/(f*k*.036+4))**2) for k,a in [(1,1),(2,.63),(3,.34),(4,.16)])
    return np.fft.irfft(np.fft.rfft(z*fade(n,.025)[:,None],m,axis=0)*mask[:,None],m,axis=0)[:n]

def make(i,v):
    x=decode(v); voice=vocal(v); bed=x-voice; marks=grid(x)
    lead=follow(voice); echoes=np.zeros_like(x); notes=np.zeros_like(x)
    events=[]
    for j,chord in enumerate(harmony[i]):
        seq=cells[i]
        if i==4:seq=seq[:[1,2,3,5,8,5,3,1][j]]
        if i==6:seq=seq[:2]+[seq[2+j%2]]
        if j==0:seq=seq[-2:]
        for k,(slot,degree) in enumerate(seq):
            h=j*16+slot; s=int(marks[h])
            span=seq[k+1][0]-slot if k+1<len(seq) else 16-slot
            n=min(len(x)-s,round(min(span+.42,2.8)*len(x)/128))
            if np.mean(lead[s:s+n])>.068:continue
            f=hz(chord[degree])
            # Earlier beats only. Prefer the strongest in-tune response among nearby notes.
            opts=[]
            for lag in [2,4,6,8,12,16]:
                if h-lag<0:continue
                src=max(0,int(marks[h-lag]))
                y=answer(bed,src,n,f)
                opts.append((audio.rms(y),src,y,lag))
            rms,src,y,lag=max(opts,key=lambda a:a[0])
            t=np.arange(n)/R
            pan=(-1)**(j+k)*.26
            stereo=np.sqrt([1-pan,1+pan])
            weight=[.76,.92,.8,1,.93,1,.81,.72][j]*(1 if not k else .83)
            level=np.clip(audio.rms(x[s:s+n]),.055,.24)*weight
            contour=(1-np.exp(-t/.011))*np.exp(-t/.245)*fade(n,.048)
            echoes[s:s+n]+=y*min(1.55,level*.245/max(rms,1e-6))*contour[:,None]*stereo
            # Soft mallet with an octave that decays before the fundamental.
            p=2*pi*f*t
            a=[.18,.07,.33,.14,.26,.21,.32,.12][i]
            tone=np.sin(p)+a*np.sin(2*p)*np.exp(-t/.105)+.082*np.sin(3*p)*np.exp(-t/.058)
            notes[s:s+n]+=(level*.285*contour*tone)[:,None]*stereo[::-1]
            events.append(dict(sample=s,frames=n,beat=h/2,source=src,delay_beats=lag/2,note=chord[degree],pan=pan,amp=weight))
    tick=np.interp(np.arange(len(x)),marks,np.arange(129)/2)
    gain=np.interp(lead,[.004,.025,.065,.12],[1,.71,.2,.06])*(1-.68*np.exp(-((tick-np.round(tick))/.115)**2))
    return x,echoes*gain[:,None],notes*gain[:,None],dict(events=events,half_beats=marks.tolist())

def render(i,v):
    x,e,p,score=make(i,v)
    dest=DEST/f'{i+1:02d}'; dest.mkdir()
    fadeout=fade(len(x),.055)[:,None]
    a=x*fadeout
    solo=(e*.8+p)*fadeout
    tracks={'Original':a,'Echo':a+e*fadeout,'Flow':a+solo}
    levels={k:audio.measure(y) for k,y in tracks.items()}
    target=min(-15,*[l-peak-1.5 for l,peak in levels.values()])
    info={}
    for name,y in tracks.items():
        g=target-levels[name][0]
        path=dest/(name+'.wav')
        audio.save(path,y*audio.gain(g))
        check=audio.decode(path,length=34)
        l,peak=audio.measure(check)
        assert check.shape==a.shape and abs(l-target)<.1 and peak<=-1 and np.isfinite(check).all()
        info[name]=dict(lufs=l,peak=peak,gain=g)
    audio.save(dest/'Solo.wav',solo)
    score['measurements']=info
    save(dest/'score.json',score)
    stats=dict(track=v['title'],events=len(score['events']),echo_db=round(float(20*np.log10(audio.rms(e)/audio.rms(x))),2),flow_db=round(float(20*np.log10(audio.rms(solo)/audio.rms(a))),2),levels=info)
    print(stats,flush=True)
    return stats

if __name__=='__main__':
    DEST.mkdir(exist_ok=False)
    save(DEST/'grid.json',rows)
    save(DEST/'qa.json',[render(i,v) for i,v in enumerate(rows)])
    for name in ['Original','Echo','Flow']:
        args=[]
        for i in range(1,9):args+=['-i',DEST/f'{i:02d}'/(name+'.wav')]
        sp.run(['ffmpeg','-v','error','-n',*args,'-filter_complex',''.join(f'[{i}:a]' for i in range(8))+'concat=n=8:v=0:a=1[sum]','-map','[sum]','-c:a','aac','-b:a','320k','-movflags','+faststart',DEST/(name+'.m4a')],check=True)
