import {chromium} from 'playwright';
import {createServer} from 'node:http';
import {randomBytes,createHash} from 'node:crypto';
import {mkdirSync,readFileSync,writeFileSync,renameSync,existsSync,statSync} from 'node:fs';
import {execFileSync} from 'node:child_process';
import {fileURLToPath} from 'node:url';
import {src} from './source.mjs';
process.chdir(fileURLToPath(new URL('.',import.meta.url)));
const root='../../../exports',out=root+'/prism-veil',music=root+'/full05';
const json=p=>JSON.parse(readFileSync(p,'utf8')),album=json(music+'/album.json'),shots=json('../scenes.json');
const tracks=album.parts.map((_,j)=>({...json(music+'/0'+(j+1)+'/score.json'),id:j+1,start:shots[j+1].start}));
const total=Math.round(album.frames/1600),span=900;
const mode=process.argv[2]||'render';
const fingerprint=createHash('sha256').update(JSON.stringify({src,tracks,album})).digest('hex');
const folder=out+'/segments-'+fingerprint.slice(0,10);mkdirSync(folder,{recursive:true});
const token='/'+randomBytes(20).toString('hex');
let payload;
const srv=createServer((q,r)=>{
 if(q.url!==token){r.writeHead(404);r.end();return}
 if(q.method==='GET'){r.writeHead(200,{'Content-Type':'text/html'});r.end('<canvas width="1920" height="1080"></canvas>');return}
 const chunks=[];q.on('data',a=>chunks.push(a));q.on('end',()=>{payload=Buffer.concat(chunks);r.end('ok')});
});
await new Promise(resolve=>srv.listen(0,'127.0.0.1',resolve));
const browser=await chromium.launch({channel:'chrome',args:['--use-gl=angle','--use-angle=metal','--ignore-gpu-blocklist','--mute-audio','--disable-background-timer-throttling','--disable-renderer-backgrounding']});
try{
const page=await browser.newPage();page.on('console',m=>console.log(m.text()));page.on('pageerror',e=>console.error(e));await page.goto('http://127.0.0.1:'+srv.address().port+token);
for(const content of [src.engine,src.arrange])await page.addScriptTag({content});
console.log(await page.evaluate(({files,tracks,album})=>{
 const c=document.querySelector('canvas');installFilm(c,files,tracks,album);
 window.make=async(start,n)=>{
  let chunks=[],error=null;
  const enc=new VideoEncoder({output:(chunk,meta)=>{
    if(chunk.timestamp!==Math.round(chunks.length*1e6/30))error='out of sequence '+chunk.timestamp+' '+chunks.length;
    const bytes=new Uint8Array(chunk.byteLength);chunk.copyTo(bytes);chunks.push(bytes)
  },error:e=>error=e.message});
  enc.configure({codec:'avc1.640029',width:1920,height:1080,bitrate:32000000,framerate:30,bitrateMode:'variable',hardwareAcceleration:'prefer-hardware',avc:{format:'annexb'},latencyMode:'quality'});
  for(let i=0;i<n;i++){
   paint(start+i);
   const f=new VideoFrame(c,{timestamp:Math.round(i*1e6/30),duration:Math.round((i+1)*1e6/30)-Math.round(i*1e6/30)});
   enc.encode(f,{keyFrame:i%60===0});f.close();
   if(enc.encodeQueueSize>5)await new Promise(r=>enc.ondequeue=r);
   if(error)throw Error(error)
  }
  await enc.flush();enc.close();
  if(error||chunks.length!==n||gpuError())throw Error(error||'frame count or GPU');
  await fetch(location.href,{method:'POST',body:new Blob(chunks)});
 };
 return renderer
},{files:src.files,tracks,album}),folder,total);
const sample=async (f,name)=>{
 const data=await page.evaluate(f=>{paint(f);if(gpuError())throw Error('gpu');return document.querySelector('canvas').toDataURL('image/jpeg',.94).split(',')[1]},f);
 writeFileSync(out+'/'+name+'.jpg',Buffer.from(data,'base64'))
};
if(mode==='clips'){
 for(let i of [0,1,2,3,4,5,6,7,8,9]){
  let k=i%8;if(i===9)k=0;
  let start=Math.round(album.parts[k].start/1600+(shots[k+1].start+3)*30);
  let name=out+'/'+(i===8?'Overlay':i===9?'Lighten':'0'+(i+1)),seconds=k===0?15:8;
  await page.evaluate(([f,n,m])=>{window.lighten=m;return make(f,n)},[start,seconds*30,i===8?0:i===9?1:.23]);
  execFileSync('ffmpeg',['-y','-loglevel','error','-f','h264','-r','30','-i','pipe:0','-ss',String(start/30),'-t',String(seconds),'-i',music+'/EMERGENCE - Continuous.wav','-map','0:v','-map','1:a','-c:v','copy','-af','afade=in:d=0.24,afade=out:st='+(seconds-.4)+':d=0.4','-c:a','aac','-b:a','256k','-movflags','+faststart',name+'.mp4'],{input:payload});
  console.log(name)
 }
}else if(mode==='stills'){
 for(let i=0;i<8;i++){
  let p=album.parts[i];
  for(let j of [0,1,2,3])await sample(Math.round((p.start+[19,95,173,232][j]*48000)/1600),'t'+i+'-'+j);
  if(i)await sample(Math.round(p.chapter/1600),'x'+i)
 }
 await sample(total-105,'return')
}else{
const test=mode==='test',list=[];
for(let start=0;start<(test?150:total);start+=span){
 const n=test?150:Math.min(span,total-start),label=test?'test':String(start).padStart(6,'0'),name=label+'.h264',file=folder+'/'+name;
 list.push(name);
 if(!test&&existsSync(file)&&statSync(file).size>500)continue;
 const tm=performance.now();payload=null;
 await page.evaluate(async ([start,n])=>await make(start,n),[start,n]);
 if(!payload?.length)throw Error('missing encoded bytes');
 writeFileSync(file+'.part',payload);payload=null;
 const count=Number(execFileSync('ffprobe',['-v','error','-f','h264','-count_packets','-show_entries','stream=nb_read_packets','-of','csv=p=0',file+'.part']).toString().trim());
 if(count!==n)throw Error('input frames '+count+' vs '+n);
 renameSync(file+'.part',file);
 const elapsed=(performance.now()-tm)/1000;
 console.log(new Date().toISOString(),start+n,'/',total,elapsed.toFixed(2),'s',Math.round(n/elapsed),'fps');
 if(!test)writeFileSync(out+'/progress.json',JSON.stringify({fingerprint,done:start+n,total,elapsed,folder},null,2));
}
if(!test){
 writeFileSync(folder+'/list.json',JSON.stringify(list));
 writeFileSync(out+'/job.json',JSON.stringify({total,folder,fingerprint,renderer:await page.evaluate(()=>renderer),browser:browser.version()},null,2))
}
}
}finally{await browser.close();srv.close()}
