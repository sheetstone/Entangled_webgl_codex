import sys,json
from pathlib import Path
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
from analysis import inspect,audio,SR
selected=json.loads((ROOT/'selection.json').read_text())
catalog=json.loads((ROOT/'candidates.json').read_text())
def source(name):
    config=selected[name]
    row,=[i for i in catalog if i['id']==config['id'] and i['take']==config['take']]
    p=ROOT/row['local']
    if audio.digest(p)!=row['sha256']: raise ValueError(p)
    return p
if __name__=='__main__':
    out=ROOT/'exports/analysis'
    out.mkdir(exist_ok=True,parents=True)
    for n in ('Thunder','Wind'):
        a,_=inspect(source(n),dict(selected[n],downbeat_seconds=None,start=None))
        (out/f'{n}.json').write_text(json.dumps(a,indent=2))
        print(n,{k:a[k] for k in ['bpm','first_downbeat','phase','coherence','key','lufs','dbtp','start']},flush=True)
