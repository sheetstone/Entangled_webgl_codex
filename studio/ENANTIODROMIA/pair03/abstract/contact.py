"""Compare the three diptychs using the existing contact sheets and new film."""
from pathlib import Path
import subprocess, io
from PIL import Image

root = Path(__file__).resolve().parents[2]
out = root / 'pair03/exports/breath02'
def frame(t):
    return Image.open(io.BytesIO(subprocess.check_output([
        'ffmpeg','-loglevel','error','-ss',str(t),'-i',str(out/'The-Hollow.mp4'),
        '-frames:v','1','-f','image2pipe','-vcodec','png','-'
    ])))
def sheet(rows, name):
    im = Image.new('RGB', (1440, 270*len(rows)))
    for y,row in enumerate(rows):
        for x,img in enumerate(row):
            im.paste(img.resize((480,270),Image.Resampling.LANCZOS),(480*x,270*y))
    im.save(out/name,quality=95)
sheet([[frame(t) for t in times] for times in [(2,7,11),(15,19,23),(26,29,33),(37,41,46)]],'Frames.jpg')
rows=[]
for path,indices in [('exports/world01',[0,2,5]),('pair02/exports/echo01',[0,7,4])]:
    img=Image.open(root/path/'Contact.jpg')
    w,h=img.width//3,img.height//3
    rows.append([img.crop((i%3*w,i//3*h,(i%3+1)*w,(i//3+1)*h)) for i in indices])
rows.append([frame(t) for t in [7,24,37]])
sheet(rows,'Triptych.jpg')
