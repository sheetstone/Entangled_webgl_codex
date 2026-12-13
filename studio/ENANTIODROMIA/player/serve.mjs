import {createServer} from 'node:http';
import {readFile,stat} from 'node:fs/promises';
import {createReadStream} from 'node:fs';
import {fileURLToPath} from 'node:url';
import path from 'node:path';
const root=fileURLToPath(new URL('../',import.meta.url));
const base='exports/youtube01/';
const read=p=>readFile(path.join(root,p),'utf8');
const plan=JSON.parse(await read(base+'plan.json'));
const routes=new Map([['/',['player/index.html','text/html']],['/app.js',['player/app.js','text/javascript']],['/style.css',['player/style.css','text/css']],['/album.m4a',[base+'Album.m4a','audio/mp4']],['/album.mp4',[base+'ENANTIODROMIA_1080p30.mp4','video/mp4']],['/plan.json',[base+'plan.json','application/json']]]);
for(const v of plan)routes.set('/'+v.key+'.json',[v.folder+'/'+v.key+'_timeline.json','application/json']);
// Isolate the legacy scripts in ES modules so the different makeWorld / shots names cannot clash.
async function engine(j){
 const dir=['visual','pair02/visual','pair03/abstract','visual'][j]+'/';
 const sky=['matter.vert','matter.frag','screen.vert','light.frag'];
 const files=[sky,['strata.vert','surface.frag','eddies.vert','eddies.frag','screen.vert','light.frag'],['veil.vert','veil.frag','screen.vert','light.frag'],[...sky,'strata.glsl','fold.glsl']][j];
 const src={};
 for(const file of files)src[file]=await read((file.endsWith('.glsl')?'pair04/visual/':dir)+file);
 let code=await read(dir+(j===2?'film.js':'world.js'));
 if(j===2){
  const len=plan[4].length/48000;
  if(!code.includes('Object.entries({t,h,')||!src['light.frag'].includes('min(t,48.-t)'))throw Error('Update Water/Fire adapter');
  code=code.replace(/^const shots=.*$/m,'const shots='+JSON.stringify(plan.slice(4,6).map(v=>[v.key,0,v.length/48000]))+';')
    .replace('Object.entries({t,h,','Object.entries({t:t-'+(len-24)+',h,');
  src['light.frag']=src['light.frag'].replace('c*smoothstep(0.,1.,min(t,48.-t))','c');
 }
 if(j===3)code+='\n'+await read('pair04/visual/return.js');
 const factory=['makeWorld(c,src)','makeWorld(c,src)','makeFilm(c,src,scores)','film(c,src,scores,true)'][j];
 return code+'\nconst src='+JSON.stringify(src)+';\nexport const init=(c,scores)=>'+factory+';';
}
export const server=createServer(async(req,res)=>{
 try{
  const url=new URL(req.url,'http://localhost').pathname;
  res.setHeader('Cache-Control','no-store');
  if(/^\/engine[0-3]\.js$/.test(url)){
   const body=await engine(Number(url[7]));
   res.writeHead(200,{'Content-Type':'text/javascript; charset=utf-8'});return res.end(body);
  }
  if(!routes.has(url)){res.writeHead(404);return res.end()}
  const [file,type]=routes.get(url),f=path.join(root,file),{size}=await stat(f);
  const range=req.headers.range;
  const m=range?.match(/^bytes=(\d*)-(\d*)$/);
  let start=0,end=size-1;
  if(m){
   start=m[1]?Number(m[1]):Math.max(0,size-Number(m[2]));
   if(m[1]&&m[2])end=Math.min(end,Number(m[2]));
  }
  if(range&&(!m||start>end)){res.writeHead(416,{'Content-Range':'bytes */'+size});return res.end()}
  const h={'Content-Type':type,'Content-Length':end-start+1,'Accept-Ranges':'bytes'};
  if(range)h['Content-Range']='bytes '+start+'-'+end+'/'+size;
  res.writeHead(range?206:200,h);
  if(req.method==='HEAD')return res.end();
  const s=createReadStream(f,{start,end});res.on('close',()=>s.destroy());s.on('error',()=>res.destroy());s.pipe(res);
 }catch(e){console.error(e.message);res.writeHead(500);res.end('Missing local album resource')}
});
await new Promise(ok=>server.listen(Number(process.env.PORT??5188),'127.0.0.1',ok));
console.log('http://127.0.0.1:'+server.address().port+'/');
