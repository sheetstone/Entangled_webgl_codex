import {statSync,createReadStream} from 'node:fs';
import {createServer} from 'node:http';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
const root=fileURLToPath(new URL('../../',import.meta.url));
const server=createServer((req,res)=>{
 const file=path.resolve(root,'.'+new URL(req.url,'http://localhost').pathname);
 if(!(file.startsWith(path.join(root,'visual')+path.sep)||file.startsWith(path.join(root,'pair04/visual')+path.sep)||['exports/turning01/Sky_timeline.json','pair04/exports/full01/Lake_timeline.json','pair04/exports/full01/Mountain_timeline.json','pair04/exports/still01/Return.m4a'].includes(path.relative(root,file)))||!statSync(file,{throwIfNoEntry:false})?.isFile()){res.writeHead(404);res.end();return}
 const type={'.js':'application/javascript','.html':'text/html','.m4a':'audio/mp4'}[path.extname(file)]||'text/plain';
 const len=statSync(file).size;
 const [a,z]=(req.headers.range||'bytes=0-').slice(6).split('-');
 const start=Number(a),end=z?Number(z):len-1;
 const h={'Content-Type':type,'Content-Length':end-start+1,'Accept-Ranges':'bytes'};
 if(req.headers.range)h['Content-Range']='bytes '+start+'-'+end+'/'+len;
 res.writeHead(req.headers.range?206:200,h);
 const f=createReadStream(file,{start,end});res.on('close',()=>f.destroy());f.pipe(res);
});
await new Promise(ok=>server.listen(Number(process.env.PORT||0),'127.0.0.1',ok));
export {server};
console.log('http://127.0.0.1:'+server.address().port+'/pair04/visual/index.html');
