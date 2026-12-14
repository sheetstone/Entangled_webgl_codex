from pathlib import Path
from PIL import Image
root=Path(__file__).resolve().parents[3]/'exports'
sheet=Image.new('RGB',(1920,8*540))
for i in range(8):
    for j,v in enumerate(('film','opal')):
        with Image.open(root/('prism-'+v)/f't{i}-1.jpg') as frame:
            sheet.paste(frame.resize((960,540),Image.Resampling.LANCZOS),(960*j,540*i))
sheet.save(root/'prism-opal/Compare.jpg',quality=96)
sheet.resize((640,1440)).save(root/'prism-opal/small.jpg',quality=93)
