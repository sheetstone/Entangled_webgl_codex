"""The Infinite Room · the two full arrangements. No network or source writes."""
from room import ROOT, N, SR, room, selected, source, audio, pitch_set, organ, dump, np, json
from instruments import fluid, pan
from sources import catalog
import subprocess as sp
import sys

FORM=json.loads((ROOT/'full_score.json').read_text())
PILOT=ROOT/'exports/room01'
OUT=ROOT/'exports/full02'
NAMES={'Thunder':'03_The_First_Knock','Wind':'04_The_Long_Reply'}

def protect(x,v,beat,phase):
    m=len(x)//960
    def energy(y):
        return np.sqrt((y[:960*m].reshape(m,-1)**2).mean(axis=1))
    def smooth(y,n):
        w=np.hanning(n*2+1)
        return np.convolve(np.pad(y,n,mode='edge'),w/w.sum(),'valid')
    peak=np.max(np.lib.stride_tricks.sliding_window_view(np.pad(energy(v),(10,7)),18),axis=1)
    clear=smooth(np.interp(peak,[.002,.015,.045],[1,.56,.15]),8)
    bed=smooth(np.interp(energy(x),[0,.045,.125,.23],[0,.4,.81,1.03]),30)
    t=np.arange(len(x))/SR
    mask=np.interp(t,np.arange(m)*.02+.01,bed*clear)
    ticks=(t-phase)/beat
    mask*=1-.38*np.exp(-((ticks-np.round(ticks))/.112)**2)
    mask*=np.interp(t,[0,.65,t[-1]-1.25,t[-1]],[0,1,1,0])
    return mask.astype('f')

def fade(x,attack,release):
    t=np.arange(len(x))/SR
    return x*np.sin(np.minimum(1,t/attack)*np.pi/2)**2*np.sin(np.minimum(1,(t[-1]-t)/release)*np.pi/2)**2

def arc(points,b):
    k,v=np.array(points).T
    i=np.clip(np.searchsorted(k,b)-1,0,len(k)-2)
    u=np.clip((b-k[i])/(k[i+1]-k[i]),0,1)
    return float(v[i]+(v[i+1]-v[i])*u*u*(3-2*u))

def mouth(grain,e):
    # Sustain the captured vowel, keeping the original pitch and vibrato.
    return fluid(e,SR,grain)

def duet(clips,e,thunder):
    # Two voices trade places across the stereo image. The tremolo carries
    # the same half, half, one-and-a-half beat spacings as the room.
    g1,g2=[mouth(clips[k],dict(e,seed=e['seed']+i)).mean(axis=1)
           for i,k in enumerate(['ThunderG','WindG'])]
    t=np.arange(len(g1))/SR
    u=t/t[-1] if thunder else 1-t/t[-1]
    phi=u*np.pi/2
    tick=t/e['beat_length']%3.5
    strikes=sum(np.exp(-((tick-pos)%3.5)/.24)*(1-np.exp(-((tick-pos)%3.5)/.009))
                for pos in [0,.5,1,2.5])
    rhythm=.35+.65*(u+(1-u)*np.minimum(strikes,1))
    angle=.65*np.cos(2*phi)
    a=g1/audio.rms(g1)*np.cos(phi)
    b=g2/audio.rms(g2)*np.sin(phi)
    return np.column_stack([a*np.sqrt(1-angle)+b*np.sqrt(1+angle),
                            a*np.sqrt(1+angle)+b*np.sqrt(1-angle)])*rhythm[:,None]

def arrange(name):
    up=name=='Thunder'
    params=FORM[name]
    path=source(name)
    info=json.loads((ROOT/f'exports/analysis/{name}.json').read_text())
    old=json.loads((PILOT/f'{name}_timeline.json').read_text())
    assert info['sha256']==old['sha256']==audio.digest(path)
    x=audio.decode(path,length=270)
    n=len(x)
    start=old['start_sample']
    end=start+N
    bpm=info['bpm']
    beat=60/bpm
    origin=info['first_downbeat']
    mask=protect(x,audio.decode(ROOT/f'exports/separation/{name}.wav',length=270),beat,info['phase'])
    # Leave the lighter opening of Wind transparent, then grow into the full room.
    if not up:
        mask*=audio.gain(np.interp(np.arange(len(x))/SR,[0,12,26,41,59,71],[0,-4,-4,-1.6,-1.6,0]))
    clips={}
    for label,(src,l,r,hz) in FORM['vowels'].items():
        c=audio.decode(ROOT/f'exports/separation/{src}.wav',start=l,length=r-l).mean(axis=1)
        assert audio.rms(c)>.01
        clips[label]=fade(c,.035,.05)
    tracks={k:np.zeros_like(x) for k in ['Room','Air','Voices','Answer']}
    events=[]
    def pos(bar):return round((origin+bar*4*beat)*SR)
    def add(bus,k,y,amp):
        assert k>=0 and k+len(y)<=n,(name,bus,k/SR,len(y)/SR)
        assert k>=end or k+len(y)<=start,(bus,k/SR)
        scale=float(amp/np.max(abs(y)))
        tracks[bus][k:k+len(y)]+=y*scale
        return scale
    def event(kind,k,**kw):
        e=dict(instrument=kind,sample=k,seconds=k/SR,bar=(k/SR-origin)/(beat*4),**kw)
        events.append(e)
        return e
    for j,bar in enumerate(params['phrases']):
        f=arc(params['arcs'],bar)
        profile=np.mean([b['chroma'] for b in info['bars'][bar:bar+2]],axis=0)
        midis=pitch_set(profile,up)
        if j%4==1:midis[2]+=12
        if j%7==5:midis=midis[1:]+midis[:1]
        hz=[440*2**((m-69)/12) for m in midis]
        seed=FORM['seed']+100+j
        offset=[.5,1.75,1,.5,.75,1.25][j%6]
        k=pos(bar+offset/4)
        y,tr=room(hz,beat,f,np.random.default_rng(seed),not up)
        e=event('Room',k,alpha=f,seed=seed,notes=midis,frequencies=hz,transfers=tr)
        g=dict(duration=beat*(2.6+3.6*f),q=19-13*f,width=.2+.72*f,seed=seed,
               bands_hz=[hz[0],hz[1],2*hz[0],2*hz[1]])
        z=organ(g,SR)
        scale=old['wet_gain']*[.86,.73,.98,.81,.91,1][j%6]
        e['gain']=add('Room',k,y,scale*(1-.48*f))
        i=k+round((.95 if up else -.48)*beat*SR)
        event('Air',i,alpha=f,gain=add('Air',i,z,scale*(.05+.84*f**1.8)),**g)

    # One identical G3 attack from the first 210 ms of Thunder's approved room instrument.
    lead=json.loads((PILOT/'Thunder_timeline.json').read_text())['events'][0]['sample']
    knock=audio.decode(PILOT/'stems/Thunder_Room.wav',length=2)[lead:lead+round(.21*SR)].copy()
    knock[-1600:]*=np.linspace(1,0,1600)[:,None]**2
    for bar,velocity in params['knocks']:
        k=pos(bar)
        e=event('Knock',k,gain=add('Answer',k,knock,.38*velocity),source='Thunder_Room',source_sample=lead,frames=len(knock))
    for j,(bar,label,w) in enumerate(params['calls']):
        k=pos(bar)
        f=arc(params['arcs'],bar)
        e=event('FluidVoice',k,source=label,alpha=f,duration=(2.4+3.7*f)*beat,
                density=27+16*f,spread_cents=3+10*f,width=.24+.6*f,seed=730+j)
        grain=clips[label]
        e['gain']=add('Voices',k,mouth(grain,e),.117*w)
        direct=k if up else k+round((e['duration']-.36)*SR)
        event('Vowel',direct,source=label,gain=add('Voices',direct,grain[:,None]*pan(.18*(-1)**j),.079*w))
    for j,(bar,beats,w) in enumerate(params['duets']):
        k=pos(bar)
        e=event('Exchange',k,sources=['ThunderG','WindG'],duration=beats*beat,
                beat_length=beat,density=37,spread_cents=6,width=.83,seed=881+j*2)
        e['gain']=add('Answer',k,duet(clips,e,up),.164*w)
    for stem in tracks.values():
        stem*=mask[:,None]
    for label in ['Room','Air']:
        tracks[label][start:end]=audio.decode(PILOT/f'stems/{name}_{label}.wav',length=61)
    for item in old['events']:
        e=dict(item,instrument='Room+Air',pilot=True)
        for key in ('sample','air_sample'):e[key]+=start
        events.append(e)
    wet=sum(tracks.values())
    np.testing.assert_array_equal(wet[start:end],audio.decode(PILOT/f'stems/{name}_Solo.wav',length=61))
    for key,y in tracks.items():
        assert np.isfinite(y).all() and np.max(abs(y))<1
        audio.save(OUT/'stems'/f'{name}_{key}.wav',y)
    timeline=dict(schema_version='room.2',source_id=selected[name]['id'],sha256=info['sha256'],
        sample_rate=SR,frames=n,bpm=bpm,bar_zero=origin,score=params,vowels=FORM['vowels'],
        vocal_hashes={s:audio.digest(ROOT/f'exports/separation/{s}.wav') for s in NAMES},
        pilot_samples=[start,end],pilot_gain=old['wet_gain'],pilot_mask=old['mask_20ms'],
        mask_20ms=mask[::960].tolist(),events=sorted(events,key=lambda e:e['sample']))
    dump(OUT/f'{name}_timeline.json',timeline)
    raw=x+wet
    print(name,'preview verified, wet dB',20*np.log10(audio.rms(wet)/audio.rms(x)),flush=True)
    l,tp=audio.measure(raw)
    dump(OUT/f'{name}_levels.json',dict(lufs=l,dbtp=tp,relative=float(20*np.log10(audio.rms(wet)/audio.rms(x)))))
    print(name,l,tp,flush=True)

if __name__=='__main__':
    (OUT/'stems').mkdir(parents=True,exist_ok=True)
    arrange(sys.argv[1])
