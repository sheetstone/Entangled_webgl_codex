"""Only the eight shader studies and their local audio excerpts are available."""
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
import json,mimetypes,subprocess
base=Path(__file__).resolve().parent
out=base.parents[1]/'exports'
(out/'prism01').mkdir(exist_ok=True,parents=True)
cfg=json.loads((base/'scenes.json').read_text())
paths={'/'+n:base/n for n in ['scenes.json','engine.js','response.glsl','branch.frag','branch.vert','cut.glsl']}
paths['/']=base/'index.html'
for i,c in cfg.items():
    paths[f'/{i}.json']=out/'full05'/('0'+i)/'score.json'
    src=out/'full05'/json.loads((out/'full05'/('0'+i)/'qa.json').read_text())['wav']
    dst=out/'prism01'/(c['file']+'.wav')
    if not dst.exists():
        subprocess.run(['ffmpeg','-v','error','-n','-ss',str(c['start']),'-t','30','-i',src,'-af','afade=t=in:d=0.12,afade=t=out:st=29.65:d=0.35','-c:a','pcm_s16le',dst],check=True)
    paths[f'/{i}.wav']=dst
class Player(BaseHTTPRequestHandler):
    def do_GET(self):
        path=paths.get(self.path.split('?',1)[0])
        if not path or not path.is_file():return self.send_error(404)
        n=path.stat().st_size
        self.send_response(200)
        self.send_header('Content-Type',mimetypes.guess_type(str(path))[0] or 'text/plain')
        self.send_header('Cache-Control','no-cache');self.send_header('Content-Length',str(n));self.end_headers()
        try:
            with path.open('rb') as f:
                while b:=f.read(131072):self.wfile.write(b)
        except (BrokenPipeError,ConnectionResetError):pass
if __name__=='__main__':ThreadingHTTPServer(('127.0.0.1',4197),Player).serve_forever()
