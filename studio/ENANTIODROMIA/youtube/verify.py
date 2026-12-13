"""Decode the release, check each second, and extract reference frames."""
from package import *
import numpy as np
targets=[141,82,176,82,96,105,174,247]
thumbs=[]
for song,offset in zip(plan,targets):
    stamp=song['start']/48000+offset
    img=out/(song['key']+'.jpg')
    sp.run(['ffmpeg','-loglevel','error','-y','-ss',str(stamp),'-i',movie,'-frames:v','1','-q:v','2',img],check=True)
    thumbs+=['-i',img]
sp.run(['ffmpeg','-v','error','-y',*thumbs,'-filter_complex',''.join('[%d:v]scale=576:324[s%d];'%(i,i) for i in range(8))+''.join('[s%d]'%i for i in range(8))+'xstack=inputs=8:layout=0_0|576_0|0_324|576_324|0_648|576_648|0_972|576_972','-frames:v','1','-q:v','2',out/'Eight.jpg'],check=True)
with sp.Popen(['ffmpeg','-v','error','-xerror','-hwaccel','videotoolbox','-i',movie,'-map','0:v','-vf','fps=1,scale=96:54:flags=area,format=gray','-f','rawvideo','pipe:1','-map','0:a','-f','null','-'],stdout=sp.PIPE) as p:
    raw=p.stdout.read()
    assert p.wait()==0
frames=np.frombuffer(raw,dtype=np.uint8).reshape(-1,54,96)
dark=np.where(frames.max(axis=(1,2))<12)[0].tolist()
frozen=np.where((frames[1:]==frames[:-1]).all(axis=(1,2)))[0].tolist()
assert len(frames)==round(plan[-1]['end']/30)
print(len(frames),'dark',dark[:20],'frozen',frozen[:20],flush=True)
with movie.open('rb') as src:
    digest=hashlib.file_digest(src,'sha256').hexdigest()
(out/'QC.json').write_text(json.dumps(dict(sha256=digest,seconds_checked=len(frames),dark=dark,identical=frozen),indent=2))
