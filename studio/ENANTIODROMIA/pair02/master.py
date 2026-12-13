"""Gain-match both full mixes. Keep independent samples and produce a gapless listening copy."""
from full import OUT, ROOT, FORM, PILOT, NAMES, N, SR, audio, json, np, dump, source, catalog, sp
import sys

def master(name):
    levels={key:json.loads((OUT/f'{key}_levels.json').read_text()) for key in NAMES}
    target=min(-15.,*(v['lufs']-1.45-v['dbtp'] for v in levels.values()))
    gain=target-levels[name]['lufs']
    x=audio.decode(source(name),length=270)
    t=json.loads((OUT/f'{name}_timeline.json').read_text())
    stems=[audio.decode(OUT/'stems'/f'{name}_{k}.wav',length=270) for k in ['Room','Air','Voices','Answer']]
    for s in stems:
        assert len(s)==len(x) and np.isfinite(s).all()
    wet=sum(stems)
    assert np.max(abs(wet))<1
    audio.save(OUT/'stems'/f'{name}_Solo.wav',wet)
    final=OUT/(NAMES[name]+'_Transformed.wav')
    audio.save(final,(x+wet)*audio.gain(gain))
    y=audio.decode(final,length=270)
    assert len(y)==len(x)==t['frames'] and np.isfinite(y).all()
    diff=float(np.max(np.abs(y/audio.gain(gain)-x-wet)))
    assert diff<5e-7
    start,end=t['pilot_samples']
    pilot=json.loads((PILOT/'measurements.json').read_text())[name+'_Transformed']
    old=audio.decode(PILOT/f'{name}_Transformed.wav',length=61)
    error=float(np.max(abs(y[start:end]-old*audio.gain(gain-pilot['comparison_gain_db']))))
    assert error<5e-7
    assert np.array_equal(wet[start:end],audio.decode(PILOT/f'stems/{name}_Solo.wav',length=61))
    l,p=audio.measure(y)
    assert p<=-1 and abs(l-target)<.17
    stats=dict(title=final.name,sample_rate=SR,frames=len(y),duration=len(y)/SR,sha256=audio.digest(final),
        integrated_lufs=l,true_peak_dbtp=p,linear_gain_db=gain,added_relative_db=levels[name]['relative'],
        stereo_correlation=float(np.corrcoef(y.T)[0,1]),dc=y.mean(axis=0,dtype=np.float64).tolist(),
        peak=float(abs(y).max()),pilot_wet_identical=True,pilot_scaled_max_error=error,
        reconstruction_max_error=diff,events=len(t['events']))
    dump(OUT/f'{name}_report.json',stats)
    print(stats,flush=True)

def pair():
    for item in catalog:assert audio.digest(ROOT/item['local'])==item['sha256']
    reports=[json.loads((OUT/f'{key}_report.json').read_text()) for key in NAMES]
    assert abs(reports[0]['integrated_lufs']-reports[1]['integrated_lufs'])<.2
    a,b=[OUT/v['title'] for v in reports]
    dest=OUT/'The_Infinite_Room.m4a'
    sp.run(['ffmpeg','-n','-v','error','-i',a,'-i',b,'-filter_complex',
        '[0:a][1:a]concat=n=2:v=0:a=1[pair]','-map','[pair]','-c:a','aac','-b:a','320k',
        '-metadata','artist=theMoon follower','-metadata','album=ENANTIODROMIA',
        '-metadata','title=The Infinite Room · The First Knock / The Long Reply',
        '-movflags','+faststart',dest],check=True)
    decoded=audio.decode(dest,length=530)
    assert abs(len(decoded)-sum(r['frames'] for r in reports))<2048
    assert np.isfinite(decoded).all()
    print('Pair seconds',len(decoded)/SR,'peak',abs(decoded).max())

if __name__=='__main__':
    if sys.argv[1]=='pair':pair()
    else:master(sys.argv[1])
