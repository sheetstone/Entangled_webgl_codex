from pathlib import Path
from subprocess import run
root=Path(__file__).resolve().parents[1]
out=root/'exports/still01'
out.mkdir(exist_ok=True,parents=True)
inputs=root/'exports/full01'
run(['ffmpeg','-v','error','-n','-i',inputs/'07_One_Stone_Higher_Transformed.wav',
     '-i',inputs/'08_How_Far_a_Stone_Can_Dance_Transformed.wav',
     '-t','6','-i',root.parent/'exports/turning01/Sky_Turning.wav',
     '-filter_complex','[2:a]afade=out:st=5:d=1[end];[0:a][1:a][end]concat=n=3:v=0:a=1[m]',
     '-map','[m]','-c:a','aac','-b:a','288k','-movflags','+faststart',out/'Return.m4a'],check=True)
