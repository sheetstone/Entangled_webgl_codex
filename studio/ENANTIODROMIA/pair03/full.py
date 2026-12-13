from sources import ROOT,read,dump,audio,source,SR,np,sys
from glass import atmosphere,rim,radiate,bubble,organ,pitch,fluid
from instruments import pan
OUT=ROOT/'exports/full02'
NAMES={'Water':'05_A_Finger_of_Water','Fire':'06_The_Breath_I_Left'}
catalog=read(ROOT/'candidates.json')
FORM=read(ROOT/'score.json')

def arc(points,b):
    x,y=np.array(points).T
    i=np.clip(np.searchsorted(x,b)-1,0,len(x)-2)
    u=np.clip((b-x[i])/(x[i+1]-x[i]),0,1)
    return float(y[i]+(y[i+1]-y[i])*u*u*(3-2*u))

def run(name):
    info=read(ROOT/f'exports/{name}_analysis.json')
    p=source(name)
    assert info['sha256']==audio.digest(p)
    x=audio.decode(p,length=270)
    n=len(x)
    origin=info['first_downbeat']
    beat=60/info['bpm']
    water=name=='Water'
    cfg=FORM[name]
    def voice(key):return ROOT/f'exports/separation/{key}.wav'
    mask=atmosphere(x,audio.decode(voice(name),length=270),beat,info['phase'])
    buses={label:np.zeros_like(x) for label in ['Rim','Radiance','Vowels','Bubble']}
    events=[]
    def put(label,bar,y,volume,**kw):
        k=round((origin+bar*beat*4)*SR)
        assert k>=0 and k+len(y)<=n,(name,label,k/SR,len(y)/SR)
        g=float(volume/max(abs(y).max(),1e-7))
        buses[label][k:k+len(y)]+=g*y
        events.append(dict(sample=k,seconds=k/SR,bar=bar,instrument=label,frames=len(y),
                           heat=arc(cfg['arcs'],bar),gain=g,**kw))
    for j,b in enumerate(cfg['phrases']):
        f=arc(cfg['arcs'],b)
        c=np.mean([v['chroma'] for v in info['bars'][b:b+2]],axis=0)
        seed=FORM['seed']+j
        offset=[.5,1.25,.75,2.,.5,1.5][j%6]
        accent=[1,.72,.88,.68,.98,.81][j%6]
        targets=cfg['motif'].copy()
        if j%4==1:targets=targets[1:]+targets[:1]
        if j%4==2:targets=[x-5 for x in targets]
        if j%7==4:targets=targets[::-1]
        if f>.81:targets[2]+=12
        tones=[]
        for i,k in enumerate(targets):
            note=pitch(k,c)
            if i and note==tones[-1]:note=pitch(k+(-5 if i==1 else 5),c)
            tones.append(note)
        hz=[440*2**((m-69)/12) for m in tones]
        for i,pos in enumerate([0,.5,1.,2.5]):
            if j%5==2 and i==1 or j%8==4 and i<2:continue
            angle=j*1.21+i*(1.57 if water else -1.57)
            y=rim(hz[i],beat*[1.5,1.8,3.4,3.7][i],f,seed+i,angle)
            put('Rim',b+(offset+pos)/4,y,accent*[.77,.48,1,.68][i]*(1-.35*f),
                hz=hz[i],angle=angle,seed=seed+i,cell=j)
        if j%3!=2:
            z,rays=radiate(hz[0]/(2 if hz[0]>245 else 1),beat,f,seed)
            put('Radiance',b+(offset+1.1)/4,z,accent*(.24+.72*f),rays=rays,seed=seed,cell=j)
        if j%3==0:
            g=dict(seed=seed+99,q=17-10*f,width=.29+.46*f,duration=beat*4.8,
                   bands_hz=[hz[0],hz[1],2*hz[0],2*hz[1]])
            put('Radiance',b+.75,organ(g,SR),.35*accent,noise=g,cell=j)
    for b,w in cfg['cadences']:
        y=bubble(beat,arc(cfg['arcs'],b),water)
        put('Bubble',b+.125,y,.46*w,voices=7,direction=1 if water else -1)
    for j,(b,label,w) in enumerate(cfg['calls']):
        src,l,r=FORM['clips'][label]
        grain=audio.decode(voice(src),start=l,length=r-l).mean(axis=1)
        assert audio.rms(grain)>.009
        f=arc(cfg['arcs'],b)
        grain[:1000]*=np.linspace(0,1,1000)
        grain[-1200:]*=np.linspace(1,0,1200)
        e=dict(duration=beat*(4.9-1.55*f),density=31+11*f,spread_cents=3+12*f,
               width=.41+.38*f,seed=6720+j)
        put('Vowels',b,fluid(e,SR,grain),.42*w,source=label,**e)
        if j%3!=1:
            put('Vowels',b+(.02 if water else .52),grain[:,None]*pan((-1)**j*.19),.24*w,
                source=label,kind='direct')
    # One captured rim excitation shared exactly between the tracks.
    y=rim(293.664768,1.9,.21,5977,0.)
    for b in cfg['seal']:
        put('Bubble',b,y,.67,hz=293.664768,kind='signature',seed=5977)
    for s in buses.values():s*=mask[:,None]
    # Thin the opening without attenuating the tucked-in answering voices.
    intro=audio.gain(np.interp(np.arange(n)/SR,[0,12,24,36],
                                [-4,-3,-1,0] if water else [-2,-1,0,0]))
    buses['Rim']*=intro[:,None]
    buses['Radiance']*=intro[:,None]
    buses['Vowels']*=audio.gain(2.)
    gain=audio.gain(-13)*audio.rms(x)/audio.rms(sum(buses.values()))
    timeline=dict(schema_version='glass.1',source_id=read(ROOT/'selection.json')[name]['id'],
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
