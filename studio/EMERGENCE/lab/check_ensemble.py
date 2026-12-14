from ensemble import out, json, np, audio, R, save, sp
from zipfile import ZipFile,ZIP_DEFLATED
def check(v):
    p=out/v['tag'];s=json.loads((p/'score.json').read_text());q=s['levels']
    def read(k):
        y=audio.decode(p/(k+'.wav'),length=33)
        assert y.shape==(v['n'],2) and np.isfinite(y).all()
        return y/audio.gain(q[k]['gain']) if k in q else y
    dry=read('Original');mix=read('Ensemble');added=read('Solo')
    total=sum(read(k) for k in v['parts'])
    err=float(max(abs(added-total).max(),abs(mix-dry-total).max()))
    assert err<1e-6
    for k in v['parts']:
        assert (p/(k+'.mid')).read_bytes().startswith(b'MThd')
        ends={}
        for e in s['events']:
            if e['part']!=k:continue
            assert 0<=e['sample']<e['sample']+e['frames']<=len(dry)
            assert e['beat']>=ends.get(e['note'],0)
            ends[e['note']]=e['end']
    d=abs(q['Original']['lufs']-q['Ensemble']['lufs'])
    assert d<=.1
    return dict(tag=v['tag'],max_error=err,match_lu=round(d,3),peak=q['Ensemble']['peak'],events=v['events'])
if __name__=='__main__':
    entries=json.loads((out/'index.json').read_text())
    report=[check(v) for v in entries]
    print(report)
    save(out/'qa.json',report)
    with ZipFile(out/'Chamber-MIDI.zip','w',compression=ZIP_DEFLATED) as z:
        for v in entries:
            for name in ['score.json']+[k+'.mid' for k in v['parts']]:
                z.write(out/v['tag']/name,v['tag']+'/'+name)
