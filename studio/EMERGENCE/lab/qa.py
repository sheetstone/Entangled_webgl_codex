from grid import *
import subprocess as sp
def inspect():
    rows=json.loads((OUT/'grid.json').read_text())
    stats=[]
    for i,v in enumerate(rows,1):
        p=OUT/f'{i:02d}'
        d=json.loads((p/'score.json').read_text())
        def read(name):
            x=audio.decode(p/(name+'.wav'),length=34)
            assert len(x)==v['n'] and np.isfinite(x).all()
            return x
        a,b,y=map(read,['Original','Recomposed','Difference'])
        err=float(abs(b/audio.gain(d['measurements']['Recomposed']['gain'])-a/audio.gain(d['measurements']['Original']['gain'])-y).max())
        assert err<1e-6
        l0,p0=audio.measure(a);l1,p1=audio.measure(b)
        assert abs(l0-l1)<.12 and max(p0,p1)<=-1
        for e in d['events']:assert 0<=e['sample']<e['sample']+e['frames']<=len(a)
        stats.append(dict(track=v['title'],start=v['start']/R,seconds=v['n']/R,bpm=v['bpm'],coherence=v['coherence'],events=len(d['events']),
             original_lufs=l0,recomposed_lufs=l1,peak_dbtp=p1,relative_db=float(20*np.log10(audio.rms(y)/audio.rms(a))),max_error=err))
        print(i,l0,l1,p1,err,flush=True)
    save(OUT/'qa.json',stats)
    for name in ['Recomposed','Original']:
        args=[]
        for i in range(1,9):args+=['-i',OUT/f'{i:02d}'/(name+'.wav')]
        sp.run(['ffmpeg','-v','error','-n',*args,'-filter_complex',''.join(f'[{i}:a]' for i in range(8))+'concat=n=8:v=0:a=1[sum]','-map','[sum]','-c:a','aac','-b:a','320k','-movflags','+faststart',OUT/(name+'.m4a')],check=True)
if __name__=='__main__':inspect()
