"""Reuse the pilot crystal renders only when the timing and events are identical."""
import json,subprocess as sp
from pathlib import Path

root=Path(__file__).resolve().parents[1]
base=root/'exports/pilot'
out=root/'exports/source01'
old,new=[json.loads((d/'geometry-events.json').read_text()) for d in (base,out)]
for field in ['sample_rate_hz','tempo_bpm','duration_seconds','seed','voices','events']:
    if old[field]!=new[field]:raise ValueError(f'New render required: {field}')
for seed in [731,757,797]:
    file=f'Geometry - Crystal {seed}.mp4'
    sp.run(['ffmpeg','-v','error','-n','-i',base/file,'-i',out/'Integrated.wav',
            '-map','0:v:0','-map','1:a:0','-c:v','copy','-c:a','aac','-b:a','256k',
            '-movflags','+faststart',out/file],check=True)
    streams=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',out/file]))['streams']
    video,sound=streams
    if int(video['nb_frames'])!=720 or max(abs(float(v['duration'])-30) for v in streams)>1/24:
        raise ValueError('Check streams')
    print(file,video['width'],video['height'],video['duration'],sound['duration'])
