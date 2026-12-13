import {chromium} from 'playwright';
import {readFile,writeFile,rename,access} from 'node:fs/promises';
import {fileURLToPath} from 'node:url';
import {execFileSync} from 'node:child_process';
process.chdir(fileURLToPath(new URL('..',import.meta.url)));
const out='exports/youtube01/',read=f=>readFile(f,'utf8'),plan=JSON.parse(await read(out+'plan.json'));
const scores={};for(const v of plan)scores[v.key]=JSON.parse(await read(v.folder+'/'+v.key+'_timeline.json'));
const browser=await chromium.launch({args:['--use-gl=angle','--use-angle=metal','--ignore-gpu-blocklist','--disable-background-timer-throttling']});
let start=Date.now();
try{
for(let j=0;j<4;j++){
 const page=await browser.newPage();
 await page.route('http://localhost/**',r=>r.fulfill({contentType:'text/html',body:'<canvas width="1920" height="1080"></canvas>'}));await page.goto('http://localhost/');
 let dir=['visual','pair02/visual','pair03/abstract','visual'][j]+'/';
 let src={};for(let f of [['matter.vert','matter.frag','screen.vert','light.frag'],['strata.vert','surface.frag','eddies.vert','eddies.frag','screen.vert','light.frag'],['veil.vert','veil.frag','screen.vert','light.frag'],['matter.vert','matter.frag','screen.vert','light.frag','strata.glsl','fold.glsl']][j])src[f]=await read((f.endsWith('.glsl')?'pair04/visual/':dir)+f);
 let code=await read(dir+(j===2?'film.js':'world.js'));
 if(j===2){
  const len=plan[4].length/48000;
  code=code.replace(/^const shots=.*$/m,'const shots=[["Water",0,'+len+'],["Fire",0,'+plan[5].length/48000+']];').replace('Object.entries({t,h,','Object.entries({t:t-'+(len-24)+',h,');
  src['light.frag']=src['light.frag'].replace('c*smoothstep(0.,1.,min(t,48.-t))','c');
 }
 await page.addScriptTag({content:code});
 if(j===3)await page.addScriptTag({content:await read('pair04/visual/return.js')});
 await page.evaluate(async({src,scores,j,plan})=>{
  const c=document.querySelector('canvas');
  const paint=j===3?await film(c,src,scores,true):j===2?makeFilm(c,src,scores):await makeWorld(c,src);
  window.block=async(first,count,i)=>{
   let parts=[],err,last=-1;
   const enc=new VideoEncoder({output:chunk=>{
    if(chunk.timestamp<=last)err='order';last=chunk.timestamp;
    const a=new Uint8Array(chunk.byteLength);chunk.copyTo(a);parts.push(a);
   },error:e=>err=String(e)});
   enc.configure({codec:'avc1.640028',width:1920,height:1080,framerate:30,bitrate:21000000,latencyMode:'realtime',hardwareAcceleration:'prefer-hardware',avc:{format:'annexb'}});
   for(let k=0;k<count;k++){
    const at=(first+k)*1600,t=Math.max(0,(at-plan[i].start)/48000);
    if(j===0)paint(scores[plan[i].key],t,i,i+1,1850000);
    else if(j===1)paint(scores[plan[i].key],t,i-2,i===2?4:3);
    else paint((at-plan[2*j].start)/48000);
    const f=new VideoFrame(c,{timestamp:Math.round(k*1e6/30),duration:33333});
    enc.encode(f,{keyFrame:k%60===0});f.close();
    if(enc.encodeQueueSize>4)await new Promise(r=>enc.addEventListener('dequeue',r,{once:true}));
    if(err)throw Error(err);
   }
   await enc.flush();enc.close();
   if(err||parts.length!==count||c.getContext('webgl2').isContextLost())throw Error([err,parts.length,count]);
   return new Promise(r=>{let reader=new FileReader();reader.onload=()=>r(reader.result.split(',')[1]);reader.readAsDataURL(new Blob(parts))});
  };
 },{src,scores,j,plan});
 for(let i=j*2;i<j*2+2;i++){
  const track=plan[i];
  for(let first=track.first;first<track.end;first+=150){
   const path=out+"segments/"+String(first).padStart(6,'0')+'.h264';
   try{await access(path);continue}catch{}
   const count=Math.min(150,track.end-first);
   const bytes=Buffer.from(await page.evaluate(a=>block(...a),[first,count,i]),'base64');
   await writeFile(path+'.part',bytes);await rename(path+'.part',path);
   if(first===track.first||(first-track.first)%1500===0)console.log(track.key,first,count,bytes.length,(Date.now()-start)/1000);
  }
 }
 await page.close();
}
}finally{await browser.close();}
