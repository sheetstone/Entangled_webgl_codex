"""Render the counterpoint studies from the artist's verified stereo masters."""
from sprout import *
from counterpoint import compose
from duo_windows import dest
from grid import json,verify,catalog
from concurrent.futures import ThreadPoolExecutor
out=OUT.parent/'ensemble04'
tags='01 02 03 04 05a 05b 05c 06 07 08'.split()
def instrument(e,n,gate):
    voice=e['voice'];pitch=e['note'];vel=e['velocity']
    if voice=='felt':return felt(pitch,n,gate,vel)*(hz(pitch)/392)**.3
    t=np.arange(n)/R;f=hz(pitch);u=vel/90
    bowed=voice in ('bow','reed','glass')
    attack={'bow':.085,'reed':.052,'glass':.047,'silk':.012,'wood':.005,'vibes':.008}[voice]
    length={'wood':.23,'vibes':.47,'silk':.58}.get(voice,2.3)
    env=(1-np.exp(-t/attack))*np.exp(-t/length-np.maximum(0,t-gate)/(.138 if bowed else .1))*fade(n,.006)
    ph=2*pi*f*t
    vib=.0023*f/5*np.minimum(1,t*2)*np.sin(2*pi*5*t)
    channels=[]
    for sign in [-1,1]:
        p=ph+sign*(pi*t*e.get('split',.0013*f))+vib*(1 if bowed else .15)
        if voice=='bow':
            p-=.32*(1-np.exp(-t/.032))
            y=.7*(np.sin(p)+.53*np.sin(2*p+.12)+.31*np.sin(3*p+.7)+.15*np.sin(4*p)+.09*np.sin(5*p))
        elif voice=='reed':
            y=.72*(np.sin(p)+.22*np.sin(3*p)+.1*np.sin(2*p))
        elif voice=='glass':
            y=.66*(np.sin(p)+.2*np.sin(2*p)+.095*np.sin(3*p)*np.exp(-t/.42))
        elif voice=='wood':
            y=1.36*(np.sin(p)+.33*np.exp(-t/.071)*np.sin(3.97*p)+.21*np.sin(2*p)*np.exp(-t/.14))
        elif voice=='silk':
            y=np.sin(p+e['index']*np.sin(2*p)*np.exp(-t/.3))
        else:
            y=1.12*(np.sin(p+.14*np.sin(p)*np.exp(-t/.22))+.135*np.sin(4.006*p)*np.exp(-t/.128))
        channels.append(y*env*u)
    return np.stack(channels,1)*(392/f)**.22

def write(tag):
    idx=int(tag[:2])-1
    v=rows[idx]
    if tag in ('05a','05c'):
        v=next(v for v in json.loads((dest/'grid.json').read_text()) if v['id']==tag)
        lead=audio.decode(dest/(tag+'-voice.wav'),length=34)
    else:lead=vocal(v)
    x=decode(v);marks=grid(x);marks[0]=0;marks[-1]=len(x)
    assert len(x)==len(lead)==v['n']
    at=lambda b:round(np.interp(b*2,np.arange(129),marks))
    score,control=compose(tag)
    stems={};d=out/tag;d.mkdir()
    for e in score:
        s=at(e['beat']);off=at(e['end']);n=min(len(x)-s,off-s+round(.7*R))
        e.update(sample=s,frames=n,hz=hz(e['note']))
        part=e['part']
        if part not in stems:stems[part]=np.zeros_like(x)
        y=instrument(e,n,(off-s)/R)
        pan={'Upper':.22,'Middle':-.03,'Lower':-.24}[part]
        stems[part][s:s+n]+=y*np.sqrt([1-pan,1+pan])
    duck=np.interp(follow(lead),[.002,.017,.052,.11],[1,.89,.46,.25])
    env=fade(len(x),.055)[:,None]
    dry=x*env
    for k,y in stems.items():
        # Diffuse decaying response, no repeated rhythmic copies.
        rng=np.random.default_rng(4100+len(k))
        for c in range(2):
            t=np.arange(R)/R
            ir=rng.normal(size=R)*np.exp(-t/.21)*(1-np.exp(-t/.047))*(t>.023)
            ir*=.137/np.linalg.norm(ir)
            m=1<<(len(x)+R).bit_length()
            y[:,c]+=np.fft.irfft(np.fft.rfft(y[:,c],m)*np.fft.rfft(ir,m),m)[:len(x)]
        y*=duck[:,None]*env
        if k=='Lower' and tag!='05b':y*=.82
        if k=='Middle' and tag=='08':y*=.82
    solo=sum(stems.values())
    # Avoid boosting the low-energy ending of the original Rain window.
    local=np.interp(np.arange(len(x)),np.arange(64)*len(x)/64+len(x)/128,[audio.rms(z) for z in np.array_split(x,64)])
    scale=np.clip(local/audio.rms(x),.44,1.1)[:,None]
    g=audio.rms(dry)*audio.gain(-17.5)/audio.rms(solo*scale)
    for k in stems:
        stems[k]*=g*scale
        audio.save(d/(k+'.wav'),stems[k])
        midi(d/(k+'.mid'),[e for e in score if e['part']==k],marks)
    solo=sum(stems.values())
    group={'Original':dry,'Ensemble':dry+solo,'Solo':solo}
    levels={k:audio.measure(y) for k,y in group.items()}
    target=min(-15,*[l-p-1.4 for l,p in levels.values()])
    qa={}
    for k,y in group.items():
        gain=target-levels[k][0];path=d/(k+'.wav')
        audio.save(path,y*audio.gain(gain))
        check=audio.decode(path,length=34)
        l,p=audio.measure(check)
        assert np.isfinite(check).all() and check.shape==x.shape and abs(l-target)<.11 and p<=-1
        qa[k]=dict(lufs=l,peak=p,gain=gain)
    save(d/'score.json',dict(source=v,events=score,control=control,levels=qa,half_beats=marks.tolist()))
    print(tag,len(score),qa['Ensemble'],flush=True)
    return dict(tag=tag,title=v['title'],start=v['start']/R,n=len(x),parts=list(stems),levels=qa,events=len(score))
def reel(name,take,ids):
    args=[]
    for k in ids:args+=['-i',out/k/(take+'.wav')]
    sp.run(['ffmpeg','-v','error','-n',*args,'-filter_complex',''.join(f'[{i}:a]' for i in range(len(ids)))+f'concat=n={len(ids)}:v=0:a=1[sum]','-map','[sum]','-c:a','aac','-b:a','320k','-movflags','+faststart',out/(name+'.m4a')],check=True)
if __name__=='__main__':
    for v in json.loads(catalog.read_text())['tracks']:assert verify(v)==v['selected_version']
    out.mkdir()
    with ThreadPoolExecutor(2) as pool:manifest=list(pool.map(write,tags))
    save(out/'index.json',manifest)
    with ThreadPoolExecutor(2) as pool:
        tasks=[pool.submit(reel,k,k,tags) for k in ['Original','Ensemble','Solo']]
        tasks.append(pool.submit(reel,'Rain','Ensemble',tags[4:7]))
        for job in tasks:job.result()
