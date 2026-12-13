import subprocess as sp,json
from pathlib import Path
here=Path(__file__).resolve().parent
out=here.parent/'exports/world01'
shots=json.loads((here/'shots.json').read_text())
clips=[f"{s['track']}-{s['style']}-{s['seed']}.mp4" for s in shots]
(out/'cuts.txt').write_text(''.join(f"file '{c}'\nduration {s['duration']}\n" for s,c in zip(shots,clips)))
args=['ffmpeg','-v','error','-n','-f','concat','-safe','1','-i','cuts.txt']
filters=[]
for j,s in enumerate(shots,1):
    args+=['-ss',str(s['start']),'-t',str(s['duration']),'-i',f"../turning01/{s['track']}_Turning.wav"]
    filters.append(f"[{j}:a]afade=in:d=0.08,afade=out:st={s['duration']-.15}:d=0.15[a{j}]")
filters.append('[a1][a2][a3]concat=n=3:v=0:a=1[a]')
sp.run(args+['-filter_complex',';'.join(filters),'-map','0:v','-map','[a]','-c:v','copy','-c:a','aac','-b:a','256k','-movflags','+faststart','Return.mp4'],cwd=out,check=True)
