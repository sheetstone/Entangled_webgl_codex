"""Render comparison sheet and assemble the brief reel without recompressing video."""
from pathlib import Path
import sys,json,subprocess as sp
import numpy as np
from PIL import Image
here=Path(__file__).resolve().parent
out=here.parents[1]/'exports/prism01'
config=json.loads((here/'scenes.json').read_text())
group=sys.argv[1] if len(sys.argv)>1 else 'first'
ids={'first':[1,3,5,6],'second':[2,4,7,8],'all':list(range(1,9))}[group]
suffix={'first':'','second':'-II','all':'-All'}[group]
clips=[config[str(i)]['file']+'.mp4' for i in ids]
canvas=Image.new('RGB',(1440,206*len(ids)),'#111421')
for row,i in enumerate(ids):
    for col in range(4):
        p=Image.open(out/f'0{i}-{col}.png').resize((356,200),Image.Resampling.LANCZOS)
        canvas.paste(p,(360*col+2,206*row+3))
canvas.save(out/f'Studies{suffix}.jpg',quality=94)
def probe(path):
    return json.loads(sp.check_output(['ffprobe','-v','error','-show_entries','stream=codec_type,width,height,nb_frames,duration,r_frame_rate','-of','json',path]))['streams']
playlist=out/f'reel{suffix}.txt';playlist.write_text(''.join(f"file '{c}'\nduration 30\n" for c in clips))
reel=out/f'EMERGENCE-Prism{suffix}.mp4'
if not reel.exists():
    sources=[];filters=[]
    for i,key in enumerate(ids,1):
        mix=out.parent/'full05'
        name=json.loads((mix/f'0{key}/qa.json').read_text())['wav']
        sources.extend(['-ss',str(config[str(key)]['start']),'-t','30','-i',mix/name])
        filters.append(f'[{i}:a]afade=t=in:d=0.12,afade=t=out:st=29.65:d=0.35[a{i}]')
    sp.run(['ffmpeg','-v','error','-n','-f','concat','-safe','0','-i',playlist,*sources,'-filter_complex',';'.join(filters)+';'+''.join(f'[a{j+1}]' for j in range(len(ids)))+f'concat=n={len(ids)}:v=0:a=1[a]','-map','0:v','-map','[a]','-c:v','copy','-c:a','aac','-b:a','256k','-movflags','+faststart',reel],check=True)
report={}
for i,c in zip(ids,clips):
    info=json.loads((out/f'0{i}-qa.json').read_text())
    buf=sp.check_output(['ffmpeg','-v','error','-i',out/c,'-an','-vf','scale=160:90,format=gray','-f','rawvideo','-'])
    y=np.frombuffer(buf,np.uint8).reshape(-1,90,160).astype(np.float32)
    yavg=y.mean((1,2));changes=abs(np.diff(yavg));mae=abs(np.diff(y,axis=0)).mean((1,2))
    assert len(y)==900 and yavg.min()>6 and mae.min()>0
    info.update(internal_width=1600 if i==5 else 1920,mean_luma_range=[float(yavg.min()),float(yavg.max())],
        adjacent_luma_max_change=float(changes.max()),min_delta=float(mae.min()),max_delta=float(mae.max()))
    print(i,info['mean_luma_range'],info['adjacent_luma_max_change'],info['max_delta'])
    report[c]=info
report['reel']=probe(reel)
print(report['reel'])
v,a=report['reel']
assert int(v['nb_frames'])==900*len(ids) and abs(float(v['duration'])-float(a['duration']))<1/30
(here/f'results{suffix}.json').write_text(json.dumps(report,indent=2)+'\n')
