"""Build a contact sheet and verify the samples before joining the reel."""
from pathlib import Path
import json, subprocess as sp
from PIL import Image
out=Path(__file__).resolve().parents[3]/'exports/prism-veil'
sheet=Image.new('RGB',(1600,1800))
names=[f'{i:02}' for i in range(1,9)]
for i,name in enumerate(names+['Overlay','Lighten']):
    p=out/(name+'.mp4')
    streams=json.loads(sp.check_output(['ffprobe','-v','error','-of','json','-show_streams',p]))['streams']
    v,a=streams[:2]
    assert (int(v['nb_frames']),v['avg_frame_rate'],v['width'],v['height'],a['sample_rate'])==((450 if i in (0,8,9) else 240),'30/1',1920,1080,'48000')
    if i<8:
        frame=sp.check_output(['ffmpeg','-v','error','-ss','4','-i',p,'-frames:v','1','-vf','scale=800:450','-pix_fmt','rgb24','-f','rawvideo','-'])
        sheet.paste(Image.frombytes('RGB',(800,450),frame),(800*(i%2),450*(i//2)))
sheet.save(out/'Eight.jpg',quality=95)
(out/'list.txt').write_text(''.join(f"file '{n}.mp4'\nduration {15 if i==0 else 8}\n" for i,n in enumerate(names)))
sp.run(['ffmpeg','-v','error','-y','-f','concat','-i','list.txt','-c:v','copy','-af','aresample=async=1:first_pts=0','-c:a','aac','-b:a','256k','-movflags','+faststart','Veil.mp4'],cwd=out,check=True)
