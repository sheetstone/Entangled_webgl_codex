"""Float stems, integrated masters and album-ready measurements."""
from score import *
import subprocess as sp,re,time,hashlib
from lab_utils import measure,stats,encode
def dynamics(x,stride=2400):
    a=x[:len(x)//stride*stride].reshape(len(x)//stride,-1)
    return np.sqrt(np.mean(a*a,axis=1))
def room(y,part):
    # Overlap-add across 5 s blocks, finite stereo decay, no feedback.
    rng=np.random.default_rng(4100+len(part))
    chunk=R*5;size=1<<(chunk+R).bit_length()
    for c in range(2):
        t=np.arange(R)/R
        ir=rng.normal(size=R)*np.exp(-t/.21)*(1-np.exp(-t/.047))*(t>.023)
        hf=np.fft.rfft(ir*.137/np.linalg.norm(ir),size)
        z=np.zeros(len(y)+R,dtype=np.float32)
        for s in range(0,len(y),chunk):
            block=y[s:s+chunk,c]
            if np.max(abs(block))<1e-9:continue
            n=len(block)+R-1
            z[s:s+n]+=np.fft.irfft(np.fft.rfft(block,size)*hf,size)[:n]
        y[:,c]+=z[:len(y)]
def render(i):
    tag=f'{i:02d}';v=tracks[i-1];assert verify(v)==v['selected_version']
    d=out/tag
    if (d/'qa.json').exists():return
    info=load(analysis/(tag+'.json'))
    assert info['sha256']==v['source_sha256']
    x=audio.decode(root/v['source_path'],length=360)
    assert len(x)==info['n']
    lead=audio.decode(analysis/(tag+'-voice.wav'),length=360).mean(1)
    assert abs(len(lead)-len(x))<100
    lead=np.pad(lead,(0,max(0,len(x)-len(lead))))[:len(x)]
    composer=Composer(i,info,lead);events=composer.arrange()
    d.mkdir(exist_ok=False)
    print(tag,'arranging',len(events),flush=True)
    original=measure(root/v['source_path'])
    # Smooth 50 ms control windows, and a wider 0.8 s measure of musical density.
    vox=np.convolve(dynamics(lead),np.hanning(7)/3,'same')
    base=np.convolve(dynamics(x),np.hanning(33)/16,'same')
    attenuation=np.interp(vox,[.002,.017,.052,.11],[1,.87,.44,.21])
    contour=np.clip(base/audio.rms(x),.20,1.15)*attenuation
    automation=np.interp(np.arange(len(x)),np.arange(len(contour))*2400+1200,contour).astype('f')
    pieces=anchors(i);extra=np.zeros_like(x)
    for part in ['Lower','Middle','Upper']:
        layer=np.zeros_like(x)
        for e in events:
            if e['part']!=part:continue
            s=e['sample'];n=e['frames']
            e['hz']=440*2**((e['note']-69)/12)
            y=instrument(e,n,e['gate']/R)
            pan={'Lower':-.24,'Middle':-.035,'Upper':.22}[part]
            layer[s:s+n]+=y*np.sqrt([1-pan,1+pan])
        room(layer,part)
        # Running stem is in source gain; keep the chord change and dynamics of each phrase intact.
        layer*=automation[:,None]*dict(Lower=.85,Upper=1,Middle=.78)[part]
        if not np.any(layer) and not any((lab/t/(part+'.wav')).exists() for t,_ in pieces):continue
        audio.save(d/(part+'.wav'),layer)
        extra+=layer
    section_gain=np.zeros(len(x),np.float32)
    for s in composer.sections:
        mode=s['mode']
        if mode=='chamber':continue
        a,b=s['start'],s['end']
        # Include tails, but keep loudness calibration independent of silent gaps between sections.
        target=dict(seed=-20.8,mirror=-19.0,bass=-19.4,answer=-18.7,air=-21,canon=-17.9,
                    summit=-17.25,home=-20,reprise=-17.7)[mode]
        target-=min(3.8,s['voice_rms']*62)
        g=min(.23,audio.rms(x[a:b])*audio.gain(target)/max(audio.rms(extra[a:b]),1e-7))
        # Bound the loudest note even when a phrase is otherwise quiet.
        g=min(g,.185/max(float(abs(extra[a:b]).max()),1e-7))
        s['gain']=g
        section_gain[a:b+R]=g
    del extra,automation
    total=np.zeros_like(x)
    for part in ['Lower','Middle','Upper']:
        path=d/(part+'.wav')
        if not path.exists():continue
        layer=audio.decode(path,length=360)*section_gain[:,None]
        for key,piece in pieces:
            src=lab/key/(part+'.wav')
            if not src.exists():continue
            y=audio.decode(src,length=35);start=piece['source']['start']
            assert len(y)==piece['source']['n']
            assert not np.any(layer[start:start+len(y)])
            layer[start:start+len(y)]=y
        total+=layer
        # Write final part separately; replace only this run's scratch file.
        final=d/('mix-'+part+'.wav')
        audio.save(final,layer);final.replace(path)
    for key,piece in pieces:
        for ev in piece['events']:
            e=ev.copy();e['sample']+=piece['source']['start']
            e['role']='chamber';e['excerpt']=key
            e['local_beat']=e.pop('beat');e['local_end']=e.pop('end')
            events.append(e)
    events.sort(key=lambda e:e['sample'])
    for e in events:e['time_s']=round(e['sample']/R,7)
    for s in composer.sections:
        a,b=s['start'],s['end']
        s['relative_db']=round(float(20*np.log10(audio.rms(total[a:b])/audio.rms(x[a:b]))),2)
    save(d/'score.json',dict(title=v['title'],source=v['source_sha256'],rate=R,frames=len(x),sections=composer.sections,
        events=events,control=composer.trace,lorenz=composer.model,beat_samples=info['beats'],
        chamber_controls={k:p['control'] for k,p in pieces},vocal_envelope_50ms=vox.round(5).tolist()))
    audio.save(d/'Instruments.wav',total)
    save(d/'source.json',dict(original=original,stats=stats(x),added_rms_db=round(float(20*np.log10(audio.rms(total)/audio.rms(x))),3)))
    audio.save(d/'Sum.wav',x+total)
    mix=measure(d/'Sum.wav')
    gain=min(-14-mix['lufs'],-1.8-mix['peak'])
    name=tag+' '+v['title']
    wav=out/'WAV'/(name+'.wav')
    aac=out/'Listen'/(name+'.m4a')
    for p in [wav,aac]:p.parent.mkdir(exist_ok=True)
    encode(d/'Sum.wav',wav,filters=f'volume={gain}dB:precision=double',codec='pcm_s24le',i=i)
    encode(wav,aac,codec='aac',i=i)
    master=audio.decode(wav,length=360)
    assert len(master)==len(x)
    err=float(np.max(np.abs(master-(x+total)*audio.gain(gain))))
    assert err<1e-6
    # Full linear reconstruction was checked above. Sum.wav remains a local scratch-free mix reference.
    qa=dict(title=v['title'],number=i,frames=len(master),gain=gain,unscaled=mix,
            master=measure(wav),aac=measure(aac),stats=stats(master),error=err,
            notes=len(events),sections=len(composer.sections),wav=str(wav.relative_to(out)),listen=str(aac.relative_to(out)))
    assert max(qa[t]['peak'] for t in ['master','aac'])<=-1 and qa['stats']['clips']==0
    save(d/'qa.json',qa);print(tag,'done',qa['master'],qa['aac']['peak'],flush=True)
if __name__=='__main__':
    for i in [int(a) for a in sys.argv[1:]] or range(1,9):
        p=analysis/f'{i:02d}-voice.wav'
        for tries in range(180):
            if p.exists():break
            time.sleep(4)
        render(i)
