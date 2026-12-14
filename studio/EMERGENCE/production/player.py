"""Local, range-enabled album playback. Only rendered music and the small index are served."""
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
import json,re
here=Path(__file__).resolve().parent
out=here.parents[0]/'exports/full05'
def load(p):return json.loads(p.read_text())
def listing():
    items=[]
    for i in range(1,9):
        d=out/f'{i:02d}'
        if not (d/'qa.json').exists():continue
        q=load(d/'qa.json');s=load(d/'score.json')
        parts=[part for part in ['Upper','Middle','Lower'] if (d/(part+'.wav')).exists()]
        items.append(dict(i=i,title=q['title'],duration=q['frames']/48000,parts=parts,
            cues=[dict(t=a['start']/48000,end=a['end']/48000,name=a.get('tag',a['mode'])) for a in s['sections']]))
    return dict(items=items,album=load(out/'album.json')['parts'] if (out/'album.json').exists() else [])
class App(BaseHTTPRequestHandler):
    def do_HEAD(self):self.do_GET(head=True)
    def do_GET(self,head=False):
        m=re.fullmatch(r'/([1-8])/(Master|Instruments|Upper|Middle|Lower)\.wav',self.path)
        if self.path=='/' or self.path=='/index.json':
            is_html=self.path=='/'
            data=(here/'player.html').read_bytes() if is_html else json.dumps(listing()).encode()
            self.send_response(200);self.send_header('Content-Type','text/html; charset=utf-8' if is_html else 'application/json')
            self.send_header('Cache-Control','no-cache');self.send_header('Content-Length',str(len(data)));self.end_headers()
            if not head:self.wfile.write(data)
            return
        elif self.path=='/full.wav' and (out/'album.json').exists():path=out/'EMERGENCE - Continuous.wav'
        elif m:
            d=out/('0'+m[1])
            if not (d/'qa.json').exists():return self.send_error(404)
            path=out/load(d/'qa.json')['wav'] if m[2]=='Master' else d/(m[2]+'.wav')
        else:return self.send_error(404)
        if not path.is_file():return self.send_error(404)
        n=path.stat().st_size
        a,b=0,n-1
        if 'Range' in self.headers:
            r=re.fullmatch(r'bytes=(\d*)-(\d*)',self.headers['Range'])
            if not r or not any(r.groups()):return self.send_error(416)
            if not r[1]:a=max(0,n-int(r[2]))
            else:
                a=int(r[1])
                if r[2]:b=min(b,int(r[2]))
            if a>b:return self.send_error(416)
            self.send_response(206);self.send_header('Content-Range',f'bytes {a}-{b}/{n}')
        else:self.send_response(200)
        self.send_header('Accept-Ranges','bytes');self.send_header('Content-Type','audio/wav')
        self.send_header('Content-Length',str(b-a+1));self.end_headers()
        if head:return
        try:
            with path.open('rb') as f:
                f.seek(a)
                while a<=b:
                    buf=f.read(min(131072,b-a+1))
                    if not buf:break
                    self.wfile.write(buf);a+=len(buf)
        except (BrokenPipeError,ConnectionResetError):pass
if __name__=='__main__':ThreadingHTTPServer(('127.0.0.1',4196),App).serve_forever()
