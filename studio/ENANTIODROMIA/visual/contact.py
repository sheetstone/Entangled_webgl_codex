from PIL import Image
import io,json,subprocess as sp
from pathlib import Path
here=Path(__file__).resolve().parent
out=here.parent/'exports/world01'
sheet=Image.new('RGB',(1440,810))
for i,(s,times) in enumerate(zip(json.loads((here/'shots.json').read_text()),[[4,8,12],[3,8,12],[3,6,9]])):
    path=out/f"{s['track']}-{s['style']}-{s['seed']}.mp4"
    v,a=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',path]))['streams']
    assert (v['width'],v['height'],int(v['nb_frames']))==(1920,1080,24*s['duration'])
    assert abs(float(a['duration'])-s['duration'])<1/24
    for j,t in enumerate(times):
        frame=sp.check_output(['ffmpeg','-v','error','-ss',str(t),'-i',path,'-frames:v','1','-vf','scale=480:270','-f','image2pipe','-c:v','png','-'])
        sheet.paste(Image.open(io.BytesIO(frame)),(480*j,270*i))
sheet.save(out/'Contact.jpg',quality=96)
