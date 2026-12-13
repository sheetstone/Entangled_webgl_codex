"""Prepare audio and chapter data, then join frame-accurate WebGL renders."""
import json,subprocess as sp,sys,shutil,hashlib
from pathlib import Path
root=Path(__file__).resolve().parents[1]
out=root/'exports/youtube01'
plan=json.loads((out/'plan.json').read_text())
movie=out/'ENANTIODROMIA_1080p30.mp4'
audio=out/'Album.m4a'
meta=out/'chapters.ffmeta'
def write_listing(tracks):
    template=(root/'youtube/listing.txt').read_text(encoding='utf-8')
    listing=template.format(*tracks)
    title,description=listing.split('\n\n',1)
    for filename,content in [('YouTube.txt',listing),('Title.txt',title+'\n'),('Description.txt',description)]:
        (out/filename).write_text(content,encoding='utf-8')

def prepare():
    tracks=[]
    text=[';FFMETADATA1','title=ENANTIODROMIA','artist=theMoon follower','album=ENANTIODROMIA']
    inputs=[]
    for i,s in enumerate(plan):
        inputs+=['-i',str(root/s['file'])]
        sec=s['start']//48000
        title='乾坤震巽坎離艮兌'[i]+' · '+s['title']
        tracks.append(f'{sec//60:02d}:{sec%60:02d} {title}')
        text+=['[CHAPTER]','TIMEBASE=1/48000','START='+str(s['start']),'END='+str(s['start']+s['length']),'title='+title]
    meta.write_text('\n'.join(text)+'\n')
    (out/'Chapters.txt').write_text('\n'.join(tracks)+'\n')
    write_listing(tracks)
    if not audio.exists():
        temp=out/'encode.m4a'
        sp.run(['ffmpeg','-y','-v','error',*inputs,'-filter_complex',''.join('[%d:a]'%i for i in range(8))+'concat=n=8:v=0:a=1[all]','-map','[all]','-c:a','aac','-b:a','320k','-ar','48000','-movflags','+faststart',temp],check=True)
        temp.replace(audio)

def assemble():
    paths=[out/'segments'/f'{k:06}.h264' for s in plan for k in range(s['first'],s['end'],150)]
    assert all(p.is_file() and p.stat().st_size>0 for p in paths)
    temp=out/'mux.mp4'
    with sp.Popen(['ffmpeg','-y','-v','error','-r','30','-f','h264','-i','pipe:0','-i',audio,'-f','ffmetadata','-i',meta,'-map','0:v','-map','1:a','-map_metadata','2','-map_chapters','2','-c','copy','-bsf:v','h264_metadata=tick_rate=60','-video_track_timescale','30000','-movflags','+faststart',temp],stdin=sp.PIPE) as p:
        for path in paths:
            with path.open('rb') as src:shutil.copyfileobj(src,p.stdin,1024*1024)
        p.stdin.close()
        assert p.wait()==0
    info=json.loads(sp.check_output(['ffprobe','-v','error','-of','json','-show_streams','-show_chapters','-show_format',temp]))
    v,a=info['streams'][:2]
    assert v['codec_name']=='h264' and v['width']==1920 and v['height']==1080 and v['pix_fmt']=='yuv420p'
    assert v['avg_frame_rate']==v['r_frame_rate']=='30/1' and int(v['nb_frames'])==plan[-1]['end']
    assert a['codec_name']=='aac' and a['sample_rate']=='48000' and a['channels']==2
    assert len(info['chapters'])==8 and abs(float(v['duration'])-float(a['duration']))<.034
    assert all(abs(float(ch['start_time'])-s['start']/48000)<.002 for ch,s in zip(info['chapters'],plan))
    (out/'verification.json').write_text(json.dumps(info,ensure_ascii=False,indent=2))
    temp.replace(movie)
    print(movie, v['nb_frames'], v['duration'], a['duration'], movie.stat().st_size,flush=True)
if __name__=='__main__':
    prepare()
    if 'mux' in sys.argv:assemble()
