"""Two reciprocal, full-length arrangements. All positions in turning.json are fractional bars."""
import sys
from reprise import ROOT, SR, PLAN, CFG, audio, dump, json, np, taper, upper, read, fluid, level
from instruments import RATIOS, organism, organ, pan

FORM=json.loads((ROOT/'turning.json').read_text())
NOTES={'F':[53,60,65,57],'C':[48,55,60,53],'D':[50,57,60,53],
       'G':[55,62,65,58],'E':[51,58,63,55],'A':[57,60,65,60],'B':[56,63,67,60]}
F0=440*2**(-9/12)
TAU=2*np.pi


def field(points,bar):
    x,y=np.array(points).T
    i=np.clip(np.searchsorted(x,bar)-1,0,len(x)-2)
    u=np.clip((bar-x[i])/(x[i+1]-x[i]),0,1)
    return y[i]+(y[i+1]-y[i])*u*u*(3-2*u)


def envelope(x,v):
    # 20 ms control blocks. Lead protection opens slowly after consonants.
    n=len(x)//960
    energy=np.sqrt((v[:n*960].reshape(n,960)**2).mean(axis=1))
    loud=np.sqrt((x[:n*960].reshape(n,-1)**2).mean(axis=1))
    peak=np.max(np.lib.stride_tricks.sliding_window_view(np.pad(energy,(14,9)),24),axis=1)
    clear=np.interp(peak,[.001,.012,.032],[1,.5,.13])
    depth=np.interp(loud,[0,.04,.14,.22],[0,.43,.93,1.04])
    def smooth(a,k):
        w=np.hanning(k*2+1)
        return np.convolve(np.pad(a,k,mode='edge'),w/w.sum(),'valid')
    mask=smooth(clear,9)*smooth(depth,40)
    mask*=np.interp(np.arange(n),[0,80,n-190,n-1],[0,1,1,0])
    return np.interp(np.arange(len(x)),np.arange(n)*960+480,mask).astype('f')


def voice_table(x):
    # Extract the phase-registered periodic part of a singer's C, ignoring transient leakage.
    frames=np.lib.stride_tricks.sliding_window_view(x,4800)[::960]
    ks=np.arange(1,10)
    kernel=np.exp(-1j*TAU*F0*ks[:,None]*np.arange(4800)/SR)
    c=(frames*np.hanning(4800))@kernel.T
    c*=np.exp(-1j*np.angle(c[:,0:1])*ks)
    return np.mean(c,axis=0)/np.mean(abs(c[:,0]))


def turn(tables,sky,duration,beat):
    # Converge from separated phases to one waveform, then let it split at the other pole.
    n=round(SR*duration)
    t=np.arange(n)/SR
    u=t/duration
    p=.5-.5*np.cos(np.pi*u)
    spread=1-p if sky else p
    wave=np.zeros((n,2))
    grid=np.arange(4096)/4096
    basis=np.exp(1j*TAU*np.outer(grid,np.arange(1,10)))
    w1,w2=[(basis@c).real for c in tables]
    for j in range(-4,5):
        # Slowly beating partials coincide exactly at the point of condensation.
        phase=F0*t+spread*(j*.117+.44*j*(t-duration*sky)+.18*np.sin(3*t+j))
        idx=(phase*4096).astype(int)%4096
        y=(1-p)*w1[idx]+p*w2[idx]
        wave+=y[:,None]*pan(.20*j)
    # Keep the coherent crest finite and let the pulse itself become a sustained breath.
    wave/=np.sqrt(9+72*(1-spread)**6)[:,None]
    pulse=(.5+.5*np.cos(TAU*t/beat))**4
    wave*=((.32+.68*(spread+(1-spread)*pulse))*np.sin(np.pi*u)**.67)[:,None]
    return wave


def render(name,out):
    sky=name=='Sky'
    params=FORM[name]
    info=json.loads((ROOT/f'exports/analysis/{name}.json').read_text())
    src=ROOT/info['path']
    assert info['sha256']==audio.digest(src)==PLAN[name]['sha256']
    x=audio.decode(src,length=270)
    n=len(x)
    beat=60/info['bpm']
    origin=info['first_downbeat']
    barlen=4*beat
    notes=[]
    def event(kind,bar,**kwargs):
        sample=round((origin+bar*barlen)*SR)
        e=dict(instrument=kind,id=len(notes),sample=sample,seconds=sample/SR,
               bar=bar,alpha=float(field(params['arcs'],bar)),**kwargs)
        notes.append(e)
        return e
    def put(bus,e,y,amp):
        k=e['sample']
        if k<0 or k+len(y)>n: raise ValueError(e)
        e['gain']=float(amp/max(np.max(abs(y)),1e-8))
        e['frames']=len(y)
        bus[k:k+len(y)]+=y*e['gain']
    voices={s:read(s) for s in PLAN}
    mask=envelope(x,voices[name])
    timbre={}
    for s,label in [('Sky','Ah'),('Ground','Hmm')]:
        u,v=PLAN[s]['clips'][label][2:4]
        timbre[s]=voice_table(voices[s][round(u*SR):round(v*SR)])
    other='Ground' if sky else 'Sky'
    stems={s:np.zeros_like(x) for s in ('Resonance','Breath','Turns')}
    rng=np.random.default_rng(113042+int(sky))
    for j,(bar,chord,weight) in enumerate(params['phrases']):
        a=field(params['arcs'],bar)
        # The same contour crosses through its inversion at high dispersion.
        pitches=NOTES[chord].copy()
        if a>.64: pitches=[pitches[2],pitches[1],pitches[0]+12,pitches[3]+12]
        if not sky: pitches=[pitches[k] for k in [1,0,3,2]]
        if j%4==2: pitches[2],pitches[3]=pitches[3],pitches[2]
        offset=[.5,1.5,.75,2.5][j%4]
        for k,delay in enumerate([0,.5,1,2.5]):
            if j%5==1 and k==1: continue
            if j%7==2 and k<2: continue
            hz=440*2**((pitches[k]-69)/12)
            tau=(.132+.44*a)*[.64,.72,1.25,1.56][k]
            e=event('Organism',bar+(offset+delay)/4,hz=hz,modes_hz=(hz*RATIOS).tolist(),
                duration=min(4.7*tau,beat*(1.25+2*a+.66*k)),decay=tau,
                width=.18+.71*a,pan=(-1)**(k+j)*(.06+.30*a),attack=.003+.039*a*a)
            y=organism(e,SR)
            y[-960:]*=np.linspace(1,0,960)[:,None]
            put(stems['Resonance'],e,y,.255*weight*[.79,.51,1,.72][k]*rng.uniform(.92,1.06))
        if j%3!=1:
            f=440*2**((NOTES[chord][0]-69)/12)
            e=event('NoiseOrgan',bar+(offset+3.25)/4,seed=3150+j,
                    bands_hz=[f,1.5*f,2*f,3*f],q=20-15*a,width=.18+.7*a,duration=.76+1.67*a)
            put(stems['Resonance'],e,organ(e,SR),.105*weight)
    for j,(bar,label,w) in enumerate(params['calls']):
        source='Sky' if label in PLAN['Sky']['clips'] else 'Ground'
        l,r,u,v,hz=PLAN[source]['clips'][label]
        vocal=voices[source]
        clip=taper(vocal[round(l*SR):round(r*SR)],.103,.19)
        grain=vocal[round(u*SR):round(v*SR)]
        high=upper(taper(grain,.025,.04),hz)
        a=field(params['arcs'],bar)
        e=event('Chant',bar,source=source,label=label)
        put(stems['Breath'],e,clip[:,None],w*.145*(1-.52*a))
        # Ground comes into focus out of a grain cloud. Sky leaves one behind.
        length=(3.25+3*a)*beat
        lead=.54*len(clip)/SR if sky else -.73*length
        e=event('FluidVoice',bar+lead/barlen,source=source,label=label,seed=4951+j,
                duration=length,width=.23+.58*a,density=26+15*a,spread_cents=3+10*a,
                partial_mix=.34 if audio.rms(high)>.035*audio.rms(grain) else 0)
        y=fluid(e,SR,level(grain)+e['partial_mix']*level(high))
        put(stems['Breath'],e,y,w*(.038+.116*a))
    for bar,end,w in params['folds']:
        length=(end-bar)*barlen
        e=event('Phase return',bar,duration=length,from_voice=name,to_voice=other,
                phase_count=9,shared_hz=F0)
        put(stems['Turns'],e,turn([timbre[name],timbre[other]],sky,length,beat),.185*w)
        # The opposite state starts on the same C. Sky strikes it, Ground releases it.
        e=event('Organism',end,hz=F0,modes_hz=(F0*RATIOS).tolist(),duration=2.8,
                decay=.45 if sky else 1.1,width=.14 if sky else .88,pan=0,attack=.003 if sky else .22)
        y=organism(e,SR)
        y[-2400:]*=np.linspace(1,0,2400)[:,None]
        put(stems['Turns'],e,y,.205*w)
    for label,y in stems.items():
        y*=mask[:,None]
    wet=sum(stems.values())
    # Keep the original dynamics and reserve headroom by linear gain only.
    stats=dict(name=name,source=info['sha256'],frames=n,source_lufs=info['lufs'],
               wet_relative_db=float(20*np.log10(audio.rms(wet)/audio.rms(x))))
    print(name,stats,flush=True)
    timeline=dict(schema_version='turning.1',source_id=CFG['tracks'][name]['ids']['B'],
        sample_rate=SR,source_sha256=info['sha256'],bpm=info['bpm'],bar_zero=origin,
        sources={s:dict(**PLAN[s],vocal_hash=audio.digest(ROOT/f'exports/separation/{s}.wav')) for s in PLAN},
        controls=params,alpha_interpolation='cubic smoothstep, fractional bars',
        gain_20ms=mask[::960].tolist(),events=sorted(notes,key=lambda e:e['sample']))
    dump(out/f'{name}_timeline.json',timeline)
    for label,y in stems.items():
        assert np.max(abs(y))<1
        audio.save(out/'stems'/f'{name}_{label}.wav',y)
    audio.save(out/'stems'/f'{name}_All.wav',wet)
    mix=x+wet
    l,p=audio.measure(mix)
    gain=min(-15-l,-1.35-p)
    print(name,l,p,gain,flush=True)
    dest=out/f'{name}_Turning.wav'
    audio.save(dest,mix*audio.gain(gain))
    check=audio.decode(dest,length=270)
    assert len(check)==n and np.isfinite(check).all()
    assert np.max(abs(check/audio.gain(gain)-x-wet))<1e-6
    l,p=audio.measure(check)
    assert p<=-1
    stats.update(lufs=l,dbtp=p,gain_db=gain,correlation=float(np.corrcoef(check.T)[0,1]),
                 seconds=n/SR,events=len(notes),peak=float(np.max(abs(check))))
    dump(out/f'{name}_report.json',stats)
    print(stats,flush=True)


if __name__=='__main__':
    name=sys.argv[1]
    folder=ROOT/'exports/turning01'
    (folder/'stems').mkdir(parents=True,exist_ok=True)
    render(name,folder)
