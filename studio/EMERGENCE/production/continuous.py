"""One continuous sequence with per-transition overlap, untouched individual masters."""
from lab_utils import *
import time,wave
from concurrent.futures import ThreadPoolExecutor
album=out/'EMERGENCE - Continuous'
def plan():
    maps=[load(analysis/f'{i:02d}.json') for i in range(1,9)]
    starts=[0];parts=[]
    for j,m in enumerate(maps):
        n=m['n']
        if j:
            prev=maps[j-1];a=[10,9,10,8,10,8,10][j-1]
            overlap=prev['n']-prev['beats'][-a]+m['beats'][0]
            starts.append(starts[-1]+prev['n']-overlap)
        else:overlap=0
        parts.append(dict(title=tracks[j]['title'],start=starts[-1],overlap=overlap,
                          chapter=starts[-1]+overlap//2,frames=n))
    return parts
def metadata(parts,path):
    text=';FFMETADATA1\ntitle=EMERGENCE — Continuous Workout\nartist=theMoon follower\nalbum=EMERGENCE\n'
    for j,v in enumerate(parts):
        end=parts[j+1]['chapter'] if j<7 else v['start']+v['frames']
        text+=f"[CHAPTER]\nTIMEBASE=1/{R}\nSTART={v['chapter']}\nEND={end}\ntitle={v['title']}\n"
    path.write_text(text)
def run():
    parts=plan()
    meta=out/'chapters.ffmeta';metadata(parts,meta)
    wav=album.with_suffix('.wav');aac=album.with_suffix('.m4a')
    cmd=['ffmpeg','-nostdin','-nostats','-v','error','-n','-f','f32le','-ac','2','-ar',str(R),'-i','pipe:0','-i',meta]
    for p,opts in [(wav,['-c:a','pcm_s24le']),(aac,['-c:a','aac','-aac_coder','fast','-b:a','320k','-movflags','+faststart'])]:
        cmd+=['-map','0:a','-map_metadata','1','-map_chapters','1',*opts,p]
    with sp.Popen(cmd,stdin=sp.PIPE) as proc:
        frames=0;prev=None
        def submit(y):
            nonlocal frames
            for start in range(0,len(y),R*5):proc.stdin.write(audio.pcm(y[start:start+R*5]))
            frames+=len(y)
        for j,p in enumerate(parts):
            tag=f'{j+1:02d}';report=out/tag/'qa.json'
            for _ in range(360):
                if report.exists():break
                time.sleep(3)
            q=load(report);x=audio.decode(out/q['wav'],length=360)
            assert len(x)==p['frames']
            # Reduce the louder tracks only. No time stretching, limiting or change of pitch.
            p['trim_db']=min(0,-15.15-q['master']['lufs'])
            x=x*audio.gain(p['trim_db'])
            n=p['overlap']
            if j:
                assert frames==p['start'] and len(prev)==n
                t=np.linspace(0,1,n)[:,None]
                # Short on the side with a natural fade. Keep the outgoing kick until the changeover.
                pivot=[.48,.5,.71,.43,.61,.59,.71][j-1]
                phase=np.interp(t,[0,pivot,1],[0,np.pi/4,np.pi/2])
                cross=prev*np.cos(phase)+x[:n]*np.sin(phase)
                p['transition_peak']=float(abs(cross).max())
                p['transition_rms_db']=[round(20*np.log10(audio.rms(a)),1) for a in np.array_split(cross,8)]
                assert p['transition_peak']<.85
                submit(cross)
            m=parts[j+1]['overlap'] if j<7 else 0
            submit(x[n:len(x)-m]);prev=x[len(x)-m:]
            print(tag,round(frames/R,3),p.get('transition_rms_db'),flush=True)
        proc.stdin.close();assert proc.wait()==0
    assert frames==parts[-1]['start']+parts[-1]['frames']
    with ThreadPoolExecutor(2) as pool:results=list(pool.map(measure,[wav,aac]))
    probes=[]
    for f in [wav,aac]:
        p=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-show_chapters','-of','json',f]))
        stream=p['streams'][0]
        assert abs(float(stream['duration'])-frames/R)<.03 and stream['channels']==2
        if f==aac:
            assert len(p['chapters'])==8
            assert max(abs(float(ch['start_time'])-s['chapter']/R) for ch,s in zip(p['chapters'],parts))<.003
        probes.append(dict(codec=stream['codec_name'],duration=stream['duration'],chapters=len(p['chapters'])))
    save(out/'album.json',dict(rate=R,frames=frames,parts=parts,wav=results[0],aac=results[1],probes=probes))
    print(results,probes,flush=True)
    assert max(x['peak'] for x in results)<=-1
if __name__=='__main__':run()
