from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
import mimetypes,re,shutil
root=Path(__file__).resolve().parent
class Preview(BaseHTTPRequestHandler):
    def do_GET(self):
        name=self.path[1:]
        if not name:p=root/'chamber.html'
        elif re.fullmatch(r'index\.json|0[1-8][abc]?/(score\.json|Original\.wav|(Upper|Middle|Lower)\.(wav|mid))',name):
            p=root.parent/'exports/ensemble04'/name
        else:return self.send_error(404)
        if not p.is_file():return self.send_error(404)
        self.send_response(200)
        self.send_header('Content-Type',mimetypes.guess_type(str(p))[0])
        self.send_header('Content-Length',str(p.stat().st_size))
        self.end_headers()
        try:
            with p.open('rb') as f:shutil.copyfileobj(f,self.wfile)
        except (BrokenPipeError,ConnectionResetError):pass
if __name__=='__main__':ThreadingHTTPServer(('127.0.0.1',4195),Preview).serve_forever()
