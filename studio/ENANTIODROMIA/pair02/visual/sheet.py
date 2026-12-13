from PIL import Image
from pathlib import Path
out=Path(__file__).resolve().parents[1]/'exports/echo01'
im=Image.new('RGB',(1296,972))
for i in range(12):
 im.paste(Image.open(out/f'study{i}.jpg').resize((432,243)),(i%3*432,i//3*243))
im.save(out/'Seeds.jpg',quality=94)
