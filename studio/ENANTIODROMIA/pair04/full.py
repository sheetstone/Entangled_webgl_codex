from sources import ROOT,read,dump,audio,source,SR,np,sys
from stone import atmosphere, strike,flight,pitch,fluid,organ
OUT=ROOT/'exports/full01'
NAMES={'Mountain':'07_One_Stone_Higher','Lake':'08_How_Far_a_Stone_Can_Dance'}
catalog=read(ROOT/'candidates.json')
FORM=read(ROOT/'score.json')

def run(name):
    cfg=FORM[name]
    info=read(ROOT/f'exports/{name}_analysis.json')
    x=audio.decode(source(name),length=270)
    n=len(x)
    origin=info['first_downbeat']
    beat=60/info['bpm']
    lake=name=='Lake'
    def voice(key):return ROOT/f'exports/separation/{key}.wav'
    mask=atmosphere(x,audio.decode(voice(name),length=270),beat,info['phase'])
    buses={label:np.zeros_like(x) for label in ['Stone','Skips','Vowels','Horizon']}
    events=[]
    def openness(b):return float(np.interp(b,*np.array(cfg['arcs']).T))
    def put(label,bar,y,volume,**kw):
        k=round((origin+bar*beat*4)*SR)
        assert k>=0 and k+len(y)<=n,(name,label,k/SR,len(y)/SR)
        g=float(volume/max(abs(y).max(),1e-7))
        buses[label][k:k+len(y)]+=g*y
        events.append(dict(sample=k,seconds=k/SR,bar=bar,instrument=label,frames=len(y),
                           openness=openness(bar),gain=g,**kw))
    for j,b in enumerate(cfg['phrases']):
        f=openness(b)
        c=np.mean([v['chroma'] for v in info['bars'][b:b+2]],axis=0)
        seed=FORM['seed']+j*11
        notes=cfg['motif'].copy()
        if j%5==2:notes=notes[::-1]
        if j%4==1:notes[2]+=5
        hz=[440*2**((pitch(k,c)-69)/12) for k in notes]
        if j%3==(1 if lake else 2) or (lake and f>.73 and j%2):
            y,hits=flight(hz,beat,f,seed,lake)
            put('Skips',b+.125,y,.88,hits=hits,seed=seed)
        else:
            for i,k in enumerate([0,.75,1.5,2.5] if lake else [0,1.5,2,3.25]):
                if i>1 and j%4==0:continue
                delay=.5+k if lake else .5+k*(1-f*.89)
                pos=(-1)**i*(.11+f*.47)
                y=strike(hz[i],beat*(2.4+2*f),f,seed+i,pos)
                put('Stone',b+delay/4,y,[.85,.49,.68,.44][i],hz=hz[i],pan=pos,seed=seed+i)
        if j%3!=0:
            e=dict(seed=seed+9,q=23-13*f,width=.26+.51*f,duration=beat*(5.8+f),
                bands_hz=[hz[0],hz[2],2*hz[1],2*hz[3]])
            put('Horizon',b+.25,organ(e,SR),.27+.32*f,**e)
    if lake:
        for b in [98,101,104,107]:
            e=dict(seed=7100+b,q=26,width=.68,duration=beat*10,bands_hz=[196,293.66,392,587.33])
            put("Horizon",b,organ(e,SR),.37,**e)
    for j,(b,label) in enumerate(cfg['calls']):
        src,l,r,f0=FORM['clips'][label]
        grain=audio.decode(voice(src),start=l,length=r-l).mean(axis=1)
        assert audio.rms(grain)>.009
        c=np.array(info['bars'][b]['chroma'])
        midi=round(69+12*np.log2(f0/440))
        delta=pitch(midi,c)-midi
        grain=np.interp(np.arange(0,len(grain)-1,2**(delta/12)),np.arange(len(grain)),grain)
        f=openness(b)
        e=dict(duration=beat*(3.6+2.5*f),density=32+10*f,spread_cents=3+9*f,
               width=.35+.56*f,seed=7901+j)
        put('Vowels',b+.125,fluid(e,SR,grain),.61,source=label,semitones=delta,**e)
    # The same D appears on both sides of the edit.
    put('Stone',cfg['seal'],strike(293.664768,1.65,.61,804,0),.76,hz=293.664768,seed=804,kind='shared')
    for s in buses.values():s*=mask[:,None]
    gain=audio.gain(-13)*audio.rms(x)/audio.rms(sum(buses.values()))
    timeline=dict(schema_version='stone.1',source_id=read(ROOT/'selection.json')[name]['id'],
        sha256=info['sha256'],sample_rate=SR,frames=n,bpm=info['bpm'],bar_zero=origin,
        voice_hashes={s:audio.digest(voice(s)) for s in NAMES},score=cfg,vowels=FORM['clips'],
        mask_20ms=mask[::960].tolist(),bus_gain=float(gain),events=sorted(events,key=lambda e:e['sample']))
    dump(OUT/f'{name}_timeline.json',timeline)
    for k,s in buses.items():
        s*=gain
        assert np.isfinite(s).all() and abs(s).max()<1
        audio.save(OUT/'stems'/f'{name}_{k}.wav',s)
    wet=sum(buses.values())
    print(name,len(events),abs(wet).max(),[round(20*np.log10(audio.rms(w)/audio.rms(y)+1e-8)) for w,y in zip(np.array_split(wet,26),np.array_split(x,26))],flush=True)
    l,p=audio.measure(x+wet)
    dump(OUT/f'{name}_levels.json',dict(lufs=l,dbtp=p,relative=float(20*np.log10(audio.rms(wet)/audio.rms(x)))))
    print(name,l,p,flush=True)

if __name__=='__main__':
    (OUT/'stems').mkdir(parents=True,exist_ok=True)
    run(sys.argv[1])
