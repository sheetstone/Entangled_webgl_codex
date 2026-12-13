"""Local V4 B pilot. Reuse the pair score, interleave real calls and harmonic tails."""
from pair import CFG, N, SR, ROOT, audio, score, render, match, dump, alpha, fluid, level, np, json
from voices import read
from analysis import describe

PLAN=json.loads((ROOT/'returns.json').read_text())


def taper(x,attack,release):
    t=np.arange(len(x))/SR
    envelope=np.sin(np.minimum(1,t/attack)*np.pi/2)**2
    envelope*=np.sin(np.minimum(1,(len(x)/SR-t)/release)*np.pi/2)**2
    return x*envelope


def upper(x,hz):
    # Keep the moving harmonics of the original performance, reject bass leakage.
    f=np.fft.rfftfreq(len(x),1/SR)
    response=sum(np.exp(-.5*((f-hz*k)/(.046*k*hz))**2)/k**.45 for k in range(2,8))
    return np.fft.irfft(np.fft.rfft(x)*response,len(x))


def vocal_mask(vocal):
    blocks=np.sqrt((vocal.reshape(-1,960)**2).mean(axis=1))
    peak=np.max(np.lib.stride_tricks.sliding_window_view(np.pad(blocks,9),19),axis=1)
    gain=np.interp(peak,[.001,.012,.032],[1,.48,.12])
    gain=np.convolve(np.pad(gain,6,mode='edge'),np.hanning(13)/6,'valid')
    return np.interp(np.arange(N),np.arange(len(blocks))*960+480,gain).astype('f')


def arrange(name,out,plan):
    record=json.loads((ROOT/f'exports/analysis/{name}.json').read_text())
    path=ROOT/record['path']
    if not audio.digest(path)==plan['sha256']==record['sha256']:
        raise ValueError('Unexpected original')
    start=round(plan['start']*SR)
    x=audio.decode(path,length=270)[start:start+N]
    vocal=read(name)
    mask=vocal_mask(vocal[start:start+N])
    record.update(start=start/SR,stop=start/SR+60,pre_roll=0,
        limitations='Estimated harmony and meter. Vocal RMS includes separation bleed. Vowel names tentative.')
    record['vocal_rms_100ms']=[round(audio.rms(vocal[i:i+4800]),6) for i in range(0,len(vocal),4800)]
    dump(out/f'{name}_analysis.json',record)
    cfg=CFG['tracks'][name]
    cfg.update(take='B',study_midi=plan['root'],start=start/SR)
    scoredata=score(name,record,None)
    buses=render(scoredata,None)
    scoredata['voice']=dict(**describe(ROOT/f'exports/separation/{name}.wav'),
        model='mel-roformer-zfturbo-vocals-v1-mlx',labels='tentative',clips=plan['clips'])
    beat=scoredata['beat_seconds']
    natural=np.zeros_like(x)
    tail=np.zeros_like(x)
    dry={}
    for label,(l,r,u,v,hz) in plan['clips'].items():
        clip=taper(vocal[round(l*SR):round(r*SR)],.09,.16)
        dry[label]=clip
        audio.save(out/'clips'/f'{name}_{label}.wav',np.repeat(clip[:,None],2,axis=1))
    for j,(pulse,label,velocity) in enumerate(plan['entries']):
        pos=round(pulse*beat*SR)
        a=alpha(pos/SR,name=='Sky')
        l,r,u,v,hz=plan['clips'][label]
        clip=dry[label]
        e=dict(instrument='FluidVoice',id=f'{name}-return-{j}',label=label,
            seconds=(start+pos)/SR,sample=pos,alpha=a,seed=4951+j,
            beat=((start+pos)/SR-record['first_downbeat'])/beat,
            duration=(3.25+3*a)*beat,width=.23+.58*a,density=26+15*a,
            spread_cents=3+10*a,amplitude=velocity,hz=hz,
            natural_seconds=len(clip)/SR,envelope='tapered phrase + delayed Hann cloud')
        e['bar']=int(e['beat']//4)
        g=level(clip)*velocity*(1-.6*a)
        natural[pos:pos+len(g)]+=g[:,None]
        grain=vocal[round(u*SR):round(v*SR)]
        high=upper(taper(grain,.025,.04),hz)
        # Use only the original vowel when its upper modes are too weak.
        e['partial_mix']=.34 if audio.rms(high)>.035*audio.rms(grain) else 0
        y=fluid(e,SR,level(grain)+e['partial_mix']*level(high))
        e['tail_sample']=pos+round(.54*len(clip))
        i=e['tail_sample']
        if i+len(y)>N: raise ValueError('Incomplete release')
        tail[i:i+len(y)]+=level(y)*velocity*(.27+.57*a)
        scoredata['events'].append(e)
    scoredata['events'].sort(key=lambda e:e['sample'])
    scoredata['mapping']['mask']='100 ms values in voice_gain, full resolution via vocal_mask'
    scoredata['voice_gain']=mask[::4800].tolist()
    dump(out/f'timeline_{name}.json',scoredata)
    bed_rms=audio.rms(x)
    buses['Chant']=natural*mask[:,None]*bed_rms*.25
    buses['FluidVoice']=tail*mask[:,None]*bed_rms*.25
    for label,y in buses.items():
        audio.save(out/'stems'/f'{name}_{label}.wav',y)
    audio.save(out/f'{name}_raw.wav',x)
    versions={name+'_Original':x}
    stats={}
    beats=(np.arange(N)/SR+record['start']-record['phase'])/beat
    duck=1-.38*np.exp(-((beats-np.round(beats))/.115)**2)
    for mode,db in CFG['wet_relative_db'].items():
        subtle=mode=='Integrated'
        wet=(buses['Organism']+buses['NoiseOrgan']*(.55 if subtle else 1))
        wet*=(duck*(.19+.81*mask))[:,None]
        scale=bed_rms*audio.gain(db)/audio.rms(wet)
        wet*=scale
        voice=buses['Chant']*(.66 if subtle else 1)+buses['FluidVoice']*(.32 if subtle else 1)
        stats[mode]=dict(instrument_gain=float(scale),chant_and_tail_db=float(20*np.log10(audio.rms(voice)/bed_rms)),
            wet_peak=float(abs(wet+voice).max()),voice_peak=float(abs(voice).max()))
        wet+=voice
        audio.save(out/'stems'/f'{name}_{mode}_wet.wav',wet)
        versions[name+'_'+mode]=x+wet
    return versions,stats


def analyze():
    from analysis import inspect
    folder=ROOT/'exports/analysis'
    folder.mkdir(exist_ok=True)
    for n,c in CFG['tracks'].items():
        path,=(ROOT/'originals').glob('*'+n+'*.mp3')
        record,_=inspect(path,dict(c,downbeat_seconds=.145 if n=='Ground' else None))
        dump(folder/f'{n}.json',record)


if __name__=='__main__':
    import sys
    if '--analyze' in sys.argv: analyze()
    out=ROOT/'exports'/'voice01'
    out.mkdir()
    for sub in ('stems','clips'): (out/sub).mkdir()
    versions,report={},{}
    for name,plan in PLAN.items():
        mixes,report[name]=arrange(name,out,plan)
        versions.update(mixes)
        print(name,report[name],flush=True)
    dump(out/'settings.json',dict(config=CFG,arrangement=PLAN))
    report['measurements']=match(out,versions)
    dump(out/'manifest.json',report)
