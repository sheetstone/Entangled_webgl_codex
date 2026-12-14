from map_song import *
import subprocess as sp,re
def measure(path):
    r=sp.run(['ffmpeg','-nostats','-hide_banner','-i',path,'-vn','-af','ebur128=peak=true','-f','null','-'],stderr=sp.PIPE,check=True).stderr.decode()
    summary=r.rsplit('Summary:',1)[1]
    def value(key):return float(re.search(key+r':\s+(-?[0-9.]+)',summary)[1])
    short=np.array([float(v) for v in re.findall(r' S:\s*(-?[0-9.]+)',r)])
    short=short[short>-60]
    return dict(lufs=value('I'),peak=value('Peak'),lra=value('LRA'),s10_s50_s90=np.percentile(short,[10,50,90]).round(2).tolist())
def stats(x):
    return dict(dc=np.mean(x,axis=0,dtype=np.float64).tolist(),sample_peak=float(abs(x).max()),
          clips=int((abs(x)>=1).sum()),correlation=round(float(np.corrcoef(x.T)[0,1]),4))
def encode(src,dst,filters='anull',codec='aac',i=0):
    args=['ffmpeg','-v','error','-n','-i',src,'-vn','-map_metadata','-1','-af',filters,'-c:a',codec]
    if codec=='aac':args+=['-b:a','320k','-movflags','+faststart']
    name=tracks[i-1]['title'] if i else 'EMERGENCE — Continuous Workout'
    args+=['-metadata','title='+name,'-metadata','artist=theMoon follower','-metadata','album=EMERGENCE']
    if i:args+=['-metadata',f'track={i}/8']
    sp.run([*args,dst],check=True)
