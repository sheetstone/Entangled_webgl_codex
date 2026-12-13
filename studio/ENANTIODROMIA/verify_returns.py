"""Check gain-only original, stem reconstruction, alignment and source integrity."""
from reprise import ROOT, PLAN, audio, json, SR, N, np
out=ROOT/'exports/voice01'
stats=json.loads((out/'manifest.json').read_text())['measurements']
for name,plan in PLAN.items():
    src,=(ROOT/'originals').glob('*'+name+'*.mp3')
    assert audio.digest(src)==plan['sha256']
    start=round(plan['start']*SR)
    raw=audio.decode(src,length=270)[start:start+N]
    np.testing.assert_array_equal(raw,audio.decode(out/f'{name}_raw.wav',length=61))
    for variant in ('Original','Integrated','Transformed'):
        key=name+'_'+variant
        y=audio.decode(out/(key+'.wav'),length=61)
        wet=0 if variant=='Original' else audio.decode(out/'stems'/(key+'_wet.wav'),length=61)
        meta=stats[key]
        np.testing.assert_allclose(y,(raw+wet)*audio.gain(meta['comparison_gain_db']),atol=2e-7)
        assert meta['dbtp']<=-1 and meta['silent_seconds']==0
        print(key,meta['lufs'],meta['dbtp'],round(meta['correlation'],3))
for p in (out/'stems').glob('*.wav'):
    x=audio.decode(p,length=61)
    assert len(x)==N and np.isfinite(x).all() and 0<np.max(abs(x))<1
assert np.ptp([v['lufs'] for v in stats.values()])<.5
