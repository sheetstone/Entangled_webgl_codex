"""Estimate the center vocal of each excerpt with cached MLX weights, without touching masters."""
from grid import *
from mlx_audio_separator import Separator
import mlx.core as mx
import tempfile,subprocess as sp
model='mel-roformer-zfturbo-vocals-v1-mlx'
cache=Path(sys.argv[1]).resolve()
assert (cache/model/'model.safetensors').exists()
with tempfile.TemporaryDirectory(dir=OUT) as tmp:
    sep=Separator(model_file_dir=str(cache),output_dir=tmp,output_single_stem='Vocals',normalization_threshold=1.)
    sep.load_model(model)
    for v in json.loads((OUT/'grid.json').read_text()):
        tag=v['id']; dst=OUT/(tag+'-voice.wav')
        if dst.exists():continue
        raw=Path(tmp)/(tag+'.wav')
        sp.run(['ffmpeg','-v','error','-ss',str(v['start']/R-2),'-i',ROOT/v['file'],'-t',str(v['n']/R+4),'-vn','-ar','44100',raw],check=True)
        result,=sep.separate(str(raw))
        sp.run(['ffmpeg','-v','error','-i',result,'-af',f'aresample=48000,atrim=start_sample=96000:end_sample={96000+v["n"]}', '-c:a','pcm_f32le',dst],check=True)
        mx.clear_cache()
        print(tag,flush=True)
