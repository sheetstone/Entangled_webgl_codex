"""Edit the two studies and final-to-first match cut. Use the original float WAV audio."""
from pathlib import Path
import json, subprocess as sp, io
from PIL import Image
root=Path(__file__).resolve().parents[1]
out=root/'exports/echo01'
audio=root/'exports/full02'
tracks={'Thunder':'03_The_First_Knock','Wind':'04_The_Long_Reply'}
cuts=[('Thunder','162',25),('Wind','73',19),('Wind','249.07866666666666',10),('Thunder','0',8)]

def check(path,duration):
    v,a=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',path]))['streams']
    assert (v['width'],v['height'],int(v['nb_frames']))==(1920,1080,duration*24)
    assert abs(float(a['duration'])-duration)<1/24
    print(path.name,v['nb_frames'],a['duration'],flush=True)

def edit(indices,title):
    args=['ffmpeg','-v','error','-n']
    filters=[]
    duration=0
    for i,j in enumerate(indices):
        track,start,length=cuts[j]
        duration+=length
        path=out/f'{track}-{start}.mp4'
        check(path,length)
        args+=['-i',path,'-ss',start,'-t',str(length),'-i',audio/(tracks[track]+'_Transformed.wav')]
        fades='' if j==3 else ',afade=in:d=0.12'
        if j!=2:fades+=f',afade=out:st={length-.2}:d=0.2'
        filters.append(f'[{2*i+1}:a]asetpts=PTS-STARTPTS{fades}[a{i}]')
    filters.append(''.join(f'[{i*2}:v][a{i}]' for i in range(len(indices)))+f'concat=n={len(indices)}:v=1:a=1[v][a]')
    dest=out/title
    sp.run(args+['-filter_complex',';'.join(filters),'-map','[v]','-map','[a]','-c:v','libx264',
        '-preset','fast','-crf','21','-pix_fmt','yuv420p','-c:a','aac','-b:a','256k','-movflags','+faststart',dest],check=True)
    check(dest,duration)

edit([2,3],'The-Reply.mp4')
edit([0,1,2,3],'The-Infinite-Room.mp4')
im=Image.new('RGB',(1440,810))
for j,t in enumerate([2,5,22.8,27.5,36,41,49.7,54,57]):
    frame=sp.check_output(['ffmpeg','-v','error','-ss',str(t),'-i',out/'The-Infinite-Room.mp4','-frames:v','1','-vf','scale=480:270','-f','image2pipe','-c:v','png','-'])
    im.paste(Image.open(io.BytesIO(frame)),(480*(j%3),270*(j//3)))
im.save(out/'Contact.jpg',quality=96)
