"""Offline, cached MLX model. Run with the local audio environment."""
import sys, tempfile, subprocess
from pathlib import Path
from mlx_audio_separator import Separator
import mlx.core as mx

root=Path(__file__).resolve().parent
out=root/'exports'/'separation'
out.mkdir(exist_ok=True,parents=True)
model='mel-roformer-zfturbo-vocals-v1-mlx'
cache=Path(sys.argv[1])
assert (cache/model/'model.safetensors').exists()
with tempfile.TemporaryDirectory(dir=out) as tmp:
    engine=Separator(model_file_dir=str(cache),output_dir=tmp,
                     output_single_stem='Vocals',normalization_threshold=1.0)
    engine.load_model(model)
    from sources import source
    for name in ('Mountain','Lake'):
        src=source(name)
        dest=out/(name+'.wav')
        if dest.exists(): continue
        wav=Path(tmp)/(name+'.wav')
        subprocess.run(['ffmpeg','-v','error','-i',src,'-vn','-ar','44100',wav],check=True)
        result,=engine.separate(str(wav))
        subprocess.run(['ffmpeg','-v','error','-i',result,'-ar','48000','-c:a','pcm_f32le',dest],check=True)
        mx.clear_cache()
        print(dest,flush=True)
