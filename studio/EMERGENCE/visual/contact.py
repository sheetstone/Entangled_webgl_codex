"""Assemble the same-time shader seeds into a comparison sheet."""
import argparse
import json
from pathlib import Path
from PIL import Image, ImageDraw

root=Path(__file__).resolve().parents[1]
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument("--out",type=Path,default=root/"exports/pilot")
out=parser.parse_args().out
config=json.loads((root/"config/pilot.json").read_text())
sheet=Image.new("RGB",(1280,670),"#080e18")
draw=ImageDraw.Draw(sheet)
draw.text((12,13),"EMERGENCE  /  THE GEOMETRY OF RHYTHM  /  8.10 s",fill="#cbddef")
for index,seed in enumerate(config["visual_seeds"]):
    x,y=(index%4)*320,(index//4)*209+38
    with Image.open(out/"stills"/f"{seed}.png") as frame:
        sheet.paste(frame.resize((312,176),Image.Resampling.LANCZOS),(x+4,y))
    draw.text((x+10,y+183),f"Seed {seed}",fill="#cbddef")
sheet.save(out/"contact-sheet.png")
