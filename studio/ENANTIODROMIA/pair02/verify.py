from room import *
from sources import catalog
out=ROOT/'exports/room01'
stats=json.loads((out/'measurements.json').read_text())
for item in catalog:
    assert audio.digest(ROOT/item['local'])==item['sha256']
assert len(stats)==6 and np.ptp([v['lufs'] for v in stats.values()])<.5
for name in ('Thunder','Wind'):
    timeline=json.loads((out/f'{name}_timeline.json').read_text())
    start=timeline['start_sample']
    orig=audio.decode(source(name),length=270)[start:start+N]
    wood,air,wet=[audio.decode(out/'stems'/f'{name}_{label}.wav',length=61) for label in ('Room','Air','Solo')]
    np.testing.assert_allclose(wood+air,wet,atol=1e-6)
    print(name,'Air/room dB by third', [round(20*np.log10(audio.rms(a)/audio.rms(w)),2) for a,w in zip(np.split(air,3),np.split(wood,3))])
    for label,g in [('Original',0),('Integrated',audio.gain(-6)),('Transformed',1)]:
        key=f'{name}_{label}'
        report=stats[key]
        y=audio.decode(out/f'{key}.wav',length=61)
        np.testing.assert_allclose(y,(orig+wet*g)*audio.gain(report['comparison_gain_db']),atol=2e-7)
        assert report['silent_seconds']==0 and report['dbtp']<=-1 and len(y)==N
        print(label,report['lufs'],report['dbtp'])
