"""Offline pair pilot. No argument renders instrument studies only."""
import argparse
import json
import numpy as np
from analysis import ROOT, SR, audio, inspect, select, describe
from instruments import RATIOS, organism, organ, fluid, vowel, level

CFG = json.loads((ROOT/'settings.json').read_text())
assert SR == CFG['rate'] and CFG['duration']==60
N = SR*60
VOICES = ('Organism','NoiseOrgan','FluidVoice')


def dump(path, obj):
    path.write_text(json.dumps(obj, indent=2, allow_nan=False)+'\n')


def alpha(t, sky):
    u = np.clip(t/60,0,1)
    a = u*u*(3-2*u)+.062*np.sin(8*np.pi*u)*np.sin(np.pi*u)
    return float(np.clip(a if sky else 1-a,0,1))


def score(name, record, source_voice):
    cfg = CFG['tracks'][name]
    sky = name=='Sky'
    start = record['start'] if record else 0
    beat = 60/(record['bpm'] if record else cfg['study_bpm'])
    origin = record['first_downbeat'] if record else 0
    first = int(np.ceil((start-origin)/(4*beat)-1e-7))
    seed = CFG['seed']+int(sky)
    rng = np.random.default_rng(seed)
    events = []
    if record:
        bars = record['bars']
        presence = np.array([b['center_presence'] for b in bars])
    for j in range(0,32,2):
        bar = first+j
        t = origin+bar*4*beat-start
        if t>=60: break
        # Pick a quieter call/response slot within this pair of bars.
        offset = (.5,2.5,1.5,.5)[j//2%4]
        if record:
            nearby = bars[max(0,bar):bar+2]
            if len(nearby)==2 and nearby[1]['center_presence']<nearby[0]['center_presence']:
                offset = 3.5
        for k, pos in enumerate(CFG['motif_beats']+[4.25,3.25,6.75-offset]):
            kind = VOICES[0 if k<4 or k==6 else k-3]
            if k==6 and (record or offset>2 or j%6==2): continue
            if k==5 and (not source_voice or j%6!=2): continue
            sample = round((t+(offset+pos)*beat)*SR)
            if sample<-1 or sample>=N-SR//3: continue
            sample = max(0,sample)
            local = sample/SR
            a = alpha(local,sky)
            midi = cfg['study_midi']+CFG['intervals'][k%4 if k!=6 else 1]+12*(a>(.72,.54,.39,.58,.49,.5,.65)[k])
            strength = 1
            if record:
                b = min(bars,key=lambda b:abs(b['seconds']+2*beat-start-local))
                c = np.array(b['chroma'])
                strength = 1-.68*np.mean(presence<b['center_presence'])
                candidates = np.arange(midi-4,midi+5)
                midi = int(candidates[np.argmax(c[candidates%12]-.026*abs(candidates-midi))])
            f = float(440*2**((midi-69)/12))
            length = CFG['length_beats'][k%4]
            tau = (.115+.52*a)*(.66+.53*length)
            duration = min(60-local,[min(4.8*tau,beat*length*(1.4+2*a)),.68+1.72*a,1.15+1.95*a][VOICES.index(kind)])
            ev = dict(id=f'{name}-{j//2:02}-{k}',instrument=kind,sample=sample,
                seconds=start+local,beat=(start+local-origin)/beat,bar=int((start+local-origin)/(beat*4)),
                seed=int(rng.integers(2**31)),alpha=a,width=.16+.74*a,
                duration=duration,amplitude=float(strength*[.76,.52,1,.73,.46,.35,.33][k]*rng.uniform(.9,1.07)))
            if k<4 or k==6:
                ev.update(hz=f,modes_hz=(RATIOS*f).tolist(),decay=tau,
                    attack=.002+.048*a*a,pan=(-1)**k*(.06+.34*a),envelope='modal exponential')
            elif k==4:
                ev.update(bands_hz=[f,1.5*f,2*f,3*f],q=20-16*a,envelope='sine^1.6')
            else:
                ev.update(density=23+21*a,spread_cents=3+24*a,envelope='Hann')
            events.append(ev)
    return dict(schema_version='1.0',track=name,seed=seed,sample_rate=SR,
        source_id=cfg['ids'][cfg['take']] if record else None,
        source_sha256=record['sha256'] if record else None,
        source_start=start,grid='estimated' if record else 'composed study',
        beat_seconds=beat,voice=source_voice,
        mapping={'alpha':'0 matter, 1 field. Cubic easing with four internal swells',
        'beat_bar':'zero based from grid origin','seconds':'absolute, sample is excerpt-relative',
        'width':'stereo spread','density':'grains/s','decay':'fundamental e-fold seconds',
        'amplitude':'relative before bus calibration','intelligibility':'artistic target only, dry mix unattenuated'},
        controls=[dict(seconds=start+i/10,alpha=alpha(i/10,sky),intelligibility=1-alpha(i/10,sky))
                  for i in range(601)],events=sorted(events,key=lambda e:e['sample']))


def synth(e, src, dry=False):
    kind = e['instrument']
    if kind==VOICES[0]: y = organism(e,SR,dry)
    elif kind==VOICES[1]: y = organ(e,SR,dry)
    else: y = fluid(e,SR,src,dry)
    ramp = np.linspace(0,1,min(len(y)//2,int(.012*SR)))**2
    y[:len(ramp)] *= ramp[:,None] if not dry else 1
    y[-len(ramp):] *= ramp[::-1,None]
    return y-y.mean(axis=0)*np.hanning(len(y))[:,None]*2


def render(timeline, src):
    buses = {}
    for kind in VOICES:
        notes = [e for e in timeline['events'] if e['instrument']==kind]
        if not notes: continue
        bus = np.zeros((N,2),np.float32)
        for e in notes:
            y = synth(e,src)
            i = e['sample']
            e['gain'] = float(e['amplitude']*.095/max(np.max(abs(y)),1e-9))
            bus[i:i+len(y)] += y*e['gain']
        buses[kind] = bus
    return buses


def demos(out,timeline,src):
    clips = {}
    for kind in VOICES:
        events = [e for e in timeline['events'] if e['instrument']==kind]
        choices = [events[0],events[len(events)//2],events[-1]]
        for dry in [True,False]:
            excerpts = []
            for e in choices:
                y = synth(e,src,dry)
                excerpts.extend([y*.46/np.max(abs(y)),np.zeros((SR//3,2))])
            clips[kind+('_input' if dry else '_output')] = np.vstack(excerpts)
    return clips


def match(out, mixes):
    measured = {n:audio.measure(x) for n,x in mixes.items()}
    target = min(CFG['target_lufs'],*(l+CFG['ceiling_dbtp']-p for l,p in measured.values()))
    results = {}
    for name,x in mixes.items():
        gain = target-measured[name][0]
        path = out/(name+'.wav')
        audio.save(path,x*audio.gain(gain))
        y = audio.decode(path,length=61)
        l,p = audio.measure(y)
        if len(y)!=N or abs(l-target)>.23 or p>-1 or not np.isfinite(y).all():
            raise ValueError(f'Output check failed {name}: {len(y)}, {l}, {p}')
        results[name] = dict(lufs=l,dbtp=p,comparison_gain_db=gain,samples=len(y),
            peak=float(np.max(abs(y))),correlation=float(np.corrcoef(y.T)[0,1]),
            mono_rms=audio.rms(y.mean(axis=1)),dc=y.mean(axis=0).tolist(),
            max_step=float(np.max(abs(np.diff(y,axis=0)))),
            silent_seconds=int(sum(not np.any(s) for s in np.split(y,60))))
    return results


def run(out, real=False):
    sources = {n:select(n+'_V4_'+cfg['take']) for n,cfg in CFG['tracks'].items()}
    if real and not all(sources.values()):
        raise FileNotFoundError('Need both V4 audio files in originals/. See README.')
    out.mkdir(parents=True,exist_ok=False)
    (out/'stems').mkdir()
    dump(out/'settings.json',CFG)
    manifest = dict(kind='provisional V4' if real else 'synthesis only',tracks={})
    mixes = {}
    for name,cfg in CFG['tracks'].items():
        record = src = voice = None
        if real:
            record,bed = inspect(sources[name],cfg)
            dump(out/(name+'_analysis.json'),record)
            audio.save(out/(name+'_raw.wav'),bed)
            if cfg['vowel_seconds']:
                path = select(name+'_V4_'+cfg['take']+'_vocals')
                if not path: raise FileNotFoundError('No approved isolated stem')
                a,b = cfg['vowel_seconds']
                src = audio.decode(path,start=a,length=b-a).mean(axis=1)
                if audio.rms(src)<1e-5: raise ValueError('Silent vowel')
                voice = dict(**describe(path),excerpt=[a,b])
        else:
            voice = 'synthetic vowel, no singer'
            src = vowel(440*2**((cfg['study_midi']-69)/12),SR)
        timeline = score(name,record,voice)
        buses = render(timeline,src)
        for k,x in buses.items():
            audio.save(out/'stems'/f'{name}_{k}.wav',x)
        dump(out/f'timeline_{name}.json',timeline)
        details = dict(events=len(timeline['events']),voice=voice,
            source=record['path'] if record else None)
        manifest['tracks'][name] = details
        if not real:
            mixes[name+'_study'] = sum(buses.values())
            if name=='Sky':
                (out/'demos').mkdir()
                for k,x in demos(out,timeline,src).items():
                    audio.save(out/'demos'/(k+'.wav'),x)
            continue
        mixes[name+'_Original'] = bed
        for mode,db in CFG['wet_relative_db'].items():
            wet = buses['Organism']+buses['NoiseOrgan']*(.55 if mode=='Integrated' else 1)
            if mode=='Transformed' and 'FluidVoice' in buses:
                wet += buses['FluidVoice']
            # Preserve kick attack. Smoothly duck the wet signal only.
            beats = (np.arange(N)/SR+record['start']-record['phase'])/timeline['beat_seconds']
            wet *= (1-.43*np.exp(-((beats-np.round(beats))/.115)**2))[:,None]
            gain = audio.gain(db)*audio.rms(bed)/audio.rms(wet)
            wet *= gain
            details[mode] = dict(wet_gain=float(gain),wet_db=db)
            audio.save(out/'stems'/f'{name}_{mode}_wet.wav',wet)
            mixes[name+'_'+mode] = bed+wet
    manifest['measurements'] = match(out,mixes)
    dump(out/'manifest.json',manifest)
    print(json.dumps(manifest,indent=2))


if __name__=='__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--pair',action='store_true',help='Use both local V4 takes')
    p.add_argument('--label',help='New directory name under exports/')
    args = p.parse_args()
    label = args.label or ('pair01' if args.pair else 'study01')
    if not label.replace('_','').replace('-','').isalnum(): p.error('Invalid label')
    run(ROOT/'exports'/label,args.pair)
