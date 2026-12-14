"""Stream verified frame chunks into a fast-start MP4 and check the mux."""
from pathlib import Path
import json,shutil,subprocess as sp,os
base=Path(__file__).resolve().parent
os.chdir(base)
exports=base.parents[2]/'exports'
music=exports/'full05';out=exports/'prism-film'
def load(p):return json.loads(p.read_text())
job=load(out/'job.json');folder=Path(job['folder']);names=load(folder/'list.json')
album=load(music/'album.json')
file=out/'EMERGENCE-1080p30.mp4'
work=file.with_suffix('.part.mp4')
if not file.exists():
    # Source is already AAC 48 kHz, with verified gapless timing and chapter metadata.
    cmd=['ffmpeg','-y','-loglevel','error','-f','h264','-r','30','-i','pipe:0','-i',music/'EMERGENCE - Continuous.m4a',
        '-map','0:v:0','-map','1:a:0','-map_chapters','1','-map_metadata','1','-metadata','title=EMERGENCE — The Mathematics of Being',
        '-c','copy','-video_track_timescale','90000','-movflags','+faststart',work]
    with sp.Popen(cmd,stdin=sp.PIPE) as p:
        for name in names:
            with (folder/name).open('rb') as f:shutil.copyfileobj(f,p.stdin,1048576)
        p.stdin.close()
        if p.wait()!=0:raise RuntimeError('mux failed')
else:work=file
report=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-show_chapters','-of','json',work]))
v,a=report['streams'][:2]
assert (v['codec_name'],v['width'],v['height'],v['avg_frame_rate'],v['r_frame_rate'],v['pix_fmt'])==('h264',1920,1080,'30/1','30/1','yuv420p')
assert int(v['nb_frames'])==job['total'] and a['codec_name']=='aac' and int(a['sample_rate'])==48000
assert abs(float(v['duration'])-float(a['duration']))<1/30
assert len(report['chapters'])==8 and all(abs(float(c['start_time'])-part['chapter']/48000)<.002 for c,part in zip(report['chapters'],album['parts']))
chapter_text=''.join(f"{round(part['chapter']/48000)//60:02d}:{round(part['chapter']/48000)%60:02d} {part['title']}\n" for part in album['parts'])
(out/'Chapters.txt').write_text(chapter_text)
(out/'streams.json').write_text(json.dumps(report,indent=2))
if work!=file:work.rename(file)
print(file,file.stat().st_size,v['nb_frames'],v['duration'],a['duration'],flush=True)
