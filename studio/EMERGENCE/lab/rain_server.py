from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote
import mimetypes
root=Path(__file__).resolve().parent
class Preview(BaseHTTPRequestHandler):
    def do_GET(self):
        name=unquote(self.path[1:])
        if not name:p=root/'rain.html'
        elif name in ('score.json','Original.wav','Stem.wav','Three Notes After Rain.mid'):
            p=root.parent/'exports/sprout03'/name
        else:return self.send_error(404)
        data=p.read_bytes()
        self.send_response(200)
        self.send_header('Content-Type',mimetypes.guess_type(str(p))[0])
        self.send_header('Content-Length',str(len(data)))
        self.end_headers()
        self.wfile.write(data)
if __name__=='__main__':ThreadingHTTPServer(('127.0.0.1',4194),Preview).serve_forever()
