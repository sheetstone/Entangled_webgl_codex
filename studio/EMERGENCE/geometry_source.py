"""Audition the existing M1 score against the supplied E02 performance."""
from pilot import audio,ROOT,RATE,score,metal,fade,audition,np,json
from inventory import verify,catalog

def render(out):
    track=next(t for t in json.loads(catalog.read_text())['tracks'] if t['experiment']=='E02')
    take=verify(track)
    if take!=track['selected_version']:raise ValueError('Check selected take')
    path=ROOT/track['source_path']
    data=score()
    # Fit the low-band pulse over a transition. This is a beat, not a certified bar line.
    low=audio.decode(path,length=100,filters='lowpass=f=145').mean(axis=1)
    power=np.sqrt(np.mean(low.reshape(-1,240)**2,axis=1))
    flux=np.maximum(0,np.diff(power,prepend=0))[67*200:98*200]
    t=np.arange(len(flux))/200+67
    bpms=np.arange(119,137.001,.01)
    projection=np.array([flux@np.exp(2j*np.pi*t*b/60) for b in bpms])
    k=np.argmax(abs(projection))
    bpm=float(bpms[k])
    coherence=float(abs(projection[k])/flux.sum())
    if coherence<.15 or abs(bpm-data['tempo_bpm'])>.1:
        raise ValueError('Review tempo before using the unchanged M1 grid')
    beat=60/data['tempo_bpm']
    phase=np.angle(flux@np.exp(2j*np.pi*t/beat))/(2*np.pi)%1
    start=round((round(67.5/beat-phase)+phase)*beat*RATE)
    n=round(data['duration_seconds']*RATE)
    original=audio.decode(path,length=100)[start:start+n]*fade(n,.008)[:,None]
    data.update(source_sha256=track['source_sha256'],kind='E02 artist source audition',
                take=take,excerpt_start_sample=start,estimated_bpm=bpm,coherence=coherence)
    stems=np.zeros((2,n,2))
    for e in data['events']:
        i=e['sample']
        v=e['voice_index']
        hit=metal(e,data['voices'][v])
        stems[v,i:min(i+len(hit),n)]+=hit[:n-i]
    stems*=fade(n,.008)[None,:,None]
    stems*=audio.rms(original)/audio.rms(stems.sum(axis=0))
    out.mkdir(parents=True,exist_ok=False)
    mixes={'Original':original}
    gains={'Subtle':-25,'Integrated':-17}
    for name,db in gains.items():
        mixes[name]=original+stems.sum(axis=0)*audio.gain(db)
    for v,stem in enumerate(stems):
        audio.save(out/(data['voices'][v]['id']+'.wav'),stem*audio.gain(gains['Integrated']))
    audio.save(out/'Math Stem.wav',mixes['Integrated']-original)
    qa=audition(out,mixes)
    for name,obj in [('geometry-events',data),('audio-qa',dict(source_start=start/RATE,relative_db=gains,results=qa))]:
        (out/(name+'.json')).write_text(json.dumps(obj,indent=2)+'\n')
    print(start/RATE,bpm,coherence,[(k,v['lufs'],v['dbtp']) for k,v in qa.items()])

if __name__=='__main__':
    import argparse
    from pathlib import Path
    parser=argparse.ArgumentParser()
    parser.add_argument('--out',type=Path,default=ROOT/'exports/source01')
    render(parser.parse_args().out)
