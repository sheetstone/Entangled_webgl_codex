import json,subprocess as sp
from pathlib import Path
root=Path(__file__).resolve().parents[1]
out=root/'exports/youtube01'
(out/'segments').mkdir(exist_ok=True,parents=True)
tracks=[]
samples=0
for i,(key,title) in enumerate(zip("Sky Ground Thunder Wind Water Fire Mountain Lake".split(),['The Open Sky','The Ground Beneath','The First Knock','The Long Reply','A Finger of Water','The Breath I Left','One Stone Higher','How Far a Stone Can Dance'])):
    folder=['exports/turning01','pair02/exports/full02','pair03/exports/full02','pair04/exports/full01'][i//2]
    path=next((root/folder).glob(key+'_Turning.wav' if i<2 else f'{i+1:02d}_*_Transformed.wav'))
    info=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',path]))['streams'][0]
    assert info['time_base']=='1/48000' and info['channels']==2
    n=info['duration_ts']
    tracks.append(dict(key=key,title=title,folder=folder,file=str(path.relative_to(root)),start=samples,length=n,first=round(samples/1600),end=round((samples+n)/1600)))
    samples+=n
print(samples/48000,tracks[-1]['end'])
(out/'plan.json').write_text(json.dumps(tracks,indent=2))
