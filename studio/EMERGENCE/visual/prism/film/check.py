"""Decode every checkpoint and check adjacent frames including segment boundaries."""
from pathlib import Path
import sys,time,subprocess as sp,json
import numpy as np
from PIL import Image
out=Path(__file__).resolve().parents[3]/'exports/prism-film'
p=json.loads((out/'progress.json').read_text())
folder=out/Path(p['folder']).name
assert folder.exists()
total=p['total']
results=[];last=None
thumb=Image.new('RGB',(1280,180*((total+3599)//3600)))
for i,start in enumerate(range(0,total,900)):
    f=folder/f'{start:06d}.h264'
    for _ in range(600):
        if f.exists():break
        time.sleep(2)
    raw=sp.check_output(['ffmpeg','-v','error','-xerror','-f','h264','-r','30','-threads','4','-i',f,'-vf','scale=160:90:flags=area,format=rgb24','-f','rawvideo','-'])
    frames=np.frombuffer(raw,dtype=np.uint8).reshape(-1,90,160,3)
    assert len(frames)==min(900,total-start)
    thumb.paste(Image.fromarray(frames[len(frames)//2]).resize((320,180)),(320*(i%4),180*(i//4)))
    y=np.einsum('...k,k->...',frames,np.array([.2126,.7152,.0722],np.float32))
    if last is not None:y=np.concatenate((last[None],y))
    last=y[-1]
    light=y.mean(axis=(1,2));delta=abs(np.diff(y,axis=0)).mean((1,2))
    m=dict(start=start,count=len(frames),min_luma=round(float(min(light)),3),
      max_luma=round(float(max(light)),3),max_step=round(float(max(abs(np.diff(light)))),3),
      max_delta=round(float(max(delta)),3),min_delta=round(float(min(delta)),4),
      peak_motion_frame=int(np.argmax(delta))+start,
      near_black=int((light<3).sum()),duplicate=int((delta==0).sum()))
    results.append(m)
    (out/'visual-check.json').write_text(json.dumps(results,indent=1))
    thumb.save(out/'contact.jpg',quality=92)
    if m['max_step']>8 or m['duplicate'] or m['near_black']:print(m,flush=True)
print('Frames checked',sum(k['count'] for k in results),flush=True)
