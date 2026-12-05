#!/usr/bin/env python3
import argparse
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageOps

parser=argparse.ArgumentParser()
parser.add_argument('--input',required=True)
parser.add_argument('--output',required=True)
parser.add_argument('--seeds',required=True)
parser.add_argument('--preset',required=True)
parser.add_argument('--time',required=True,type=float)
args=parser.parse_args()
seeds=[int(s) for s in args.seeds.split(',')]
cols=4;thumb_w=420;thumb_h=236;label_h=28;pad=16;header=48
rows=(len(seeds)+cols-1)//cols
sheet=Image.new('RGB',(pad+cols*(thumb_w+pad),header+pad+rows*(thumb_h+label_h+pad)),(12,12,11))
draw=ImageDraw.Draw(sheet)
try:font=ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf',14)
except OSError:font=ImageFont.load_default()
draw.text((pad,14),f"V2 · LIVING FIELD     {args.preset}     t = {args.time:.2f}s",font=font,fill=(218,199,167))
for i,seed in enumerate(seeds):
    x=pad+(i%cols)*(thumb_w+pad);y=header+pad+(i//cols)*(thumb_h+label_h+pad)
    file=Path(args.input)/f'seed-{seed:05d}.png'
    im=Image.open(file).convert('RGB')
    sheet.paste(ImageOps.fit(im,(thumb_w,thumb_h),method=Image.Resampling.LANCZOS),(x,y))
    draw.text((x,y+thumb_h+5),f'SEED  {seed:05d}',font=font,fill=(193,177,149))
sheet.save(args.output,optimize=True)
