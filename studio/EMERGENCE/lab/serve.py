"""Serve only listening assets on loopback."""
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
import sys, re, shutil, mimetypes
root=Path(__file__).resolve().parent
flow="--flow" in sys.argv
class App(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path=='/':p=root/'index.html'
        elif flow and re.fullmatch(r'/(grid\.json|0[1-8]/(score\.json|(Original|Flow|Echo|Solo)\.wav))',self.path):
            p=root.parent/'exports/flow02'/self.path[1:]
        elif not flow and re.fullmatch(r'/(grid\.json|0[1-8]/(score\.json|(Original|Recomposed|Difference|Instrument)\.wav))',self.path):
            p=root.parent/'exports/memory01'/self.path[1:]
        else:return self.send_error(404)
        if not p.is_file():return self.send_error(404)
        self.send_response(200)
        self.send_header('Content-Type',mimetypes.guess_type(str(p))[0])
        self.send_header('Content-Length',str(p.stat().st_size))
        self.end_headers()
        with p.open('rb') as f:shutil.copyfileobj(f,self.wfile)
if __name__=='__main__':ThreadingHTTPServer(('127.0.0.1',4193 if flow else 4192),App).serve_forever()
