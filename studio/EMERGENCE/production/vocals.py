"""Extract vocal estimates solely for arranging and sidechain envelopes."""
from pathlib import Path
import sys,subprocess as sp,json,tempfile
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root))
from inventory import verify,catalog
from mlx_audio_separator import Separator
import mlx.core as mx
cache=Path(sys.argv[1]).resolve()
out=root/'exports/full05/analysis'
out.mkdir(exist_ok=True,parents=True)
with tempfile.TemporaryDirectory(dir=out) as tmp:
    sep=Separator(model_file_dir=str(cache),output_dir=tmp,output_single_stem='Vocals',normalization_threshold=1.)
    sep.load_model('mel-roformer-zfturbo-vocals-v1-mlx')
    for i,v in enumerate(json.loads(catalog.read_text())['tracks'],1):
        assert verify(v)==v['selected_version']
        dst=out/f'{i:02d}-voice.wav'
        if dst.exists():continue
        raw=Path(tmp)/f'{i:02d}.wav'
        sp.run(['ffmpeg','-v','error','-i',root/v['source_path'],'-vn','-ar','44100',raw],check=True)
        result,=sep.separate(str(raw))
        sp.run(['ffmpeg','-v','error','-i',result,'-ar','48000','-ac','1','-c:a','pcm_f32le',Path(tmp)/'voice.wav'],check=True)
        (Path(tmp)/'voice.wav').rename(dst)
        print('Done',dst,flush=True)
        mx.clear_cache()
