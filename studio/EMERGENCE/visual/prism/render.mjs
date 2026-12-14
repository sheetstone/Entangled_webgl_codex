import {chromium} from 'playwright';
import {spawn,execFileSync} from 'node:child_process';
import {once} from 'node:events';
import {readFile,writeFile,mkdir} from 'node:fs/promises';
import {existsSync} from 'node:fs';
import {fileURLToPath} from 'node:url';
process.chdir(fileURLToPath(new URL('.',import.meta.url)));
const base='../../exports/full05',out='../../exports/prism01';
await mkdir(out,{recursive:true})
const txt=f=>readFile(f,'utf8'),json=async f=>JSON.parse(await txt(f));
const files={};for(let f of ['cut.glsl','response.glsl','branch.vert','branch.frag'])if(existsSync(f))files[f]=await txt(f);
const browser=await chromium.launch({args:['--use-gl=angle','--use-angle=metal','--ignore-gpu-blocklist','--mute-audio']});
try{
const page=await browser.newPage();
await page.setContent('<canvas></canvas>');await page.addScriptTag({content:await txt('engine.js')});
console.log(await page.evaluate(f=>{build(document.querySelector('canvas'),f);return window.renderer},files));
const [action='still',arg='5,3',size='800',variant='0']=process.argv.slice(2);
const w=Number(size),h=w*9/16;
const cfg=await json('scenes.json');
for(let id of arg.split(',').map(Number)){
 const tag='0'+id,sc=cfg[id],q=await json(base+'/'+tag+'/qa.json'),score=await json(base+'/'+tag+'/score.json');
 const seed=variant==='pick'?sc.seed:Number(variant);
 await page.evaluate(({id,score,w,h,start,seed})=>{let c=document.querySelector('canvas');c.width=w;c.height=h;selectScene({id,...score,start});setSeed(seed)}, {id,score,w,h,start:sc.start,seed});
 const capture=async (dt,png=false)=>Buffer.from(await page.evaluate(({s,png})=>{renderAtTime(s);return document.querySelector('canvas').toDataURL(png?'image/png':'image/jpeg',.965).split(',')[1]},{s:sc.start+dt,png}),'base64');
 if(action!=='movie'){
 for(let j of action==='board'?[0,1,2,3]:[seed]){
 await page.evaluate(j=>setSeed(j),j);
 const shot=await capture(action==='board'?6+j*4:sc.still,true);
 if(!shot.equals(await capture(action==='board'?6+j*4:sc.still,true)))throw Error('non-deterministic frame');
 await writeFile(out+'/'+tag+'-'+j+'.png',shot)
 }
 continue
 }
 const fps=30,total=fps*sc.duration,path=out+'/'+sc.file+'.mp4';
 const video=spawn('ffmpeg',['-n','-loglevel','error','-f','image2pipe','-c:v','mjpeg','-framerate',String(fps),'-i','pipe:0','-ss',String(sc.start),'-t',String(sc.duration),'-i',base+'/'+q.wav,'-map','0:v','-map','1:a','-vf','scale=1280:720:flags=lanczos:in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p','-c:v','libx264','-crf','16','-preset','veryfast','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709','-af','afade=t=in:d=0.12,afade=t=out:st='+(sc.duration-.35)+':d=0.35','-c:a','aac','-b:a','256k','-movflags','+faststart',path],{stdio:['pipe','inherit','inherit']});
 const done=once(video,'exit');let t=performance.now();
 try{for(let j=0;j<total;j++){
   const frame=await capture(j/fps);
   if(!video.stdin.write(frame))await once(video.stdin,'drain');
   if(j%150===0)console.log(id,j,(performance.now()-t)/1000)
 }}finally{video.stdin.end()}
 if((await done)[0])throw Error('Encoder failed');
 const probe=JSON.parse(execFileSync('ffprobe',['-v','error','-show_entries','stream=codec_type,width,height,nb_frames,duration,r_frame_rate','-of','json',path]));
 if(+probe.streams[0].nb_frames!==total||Math.abs(+probe.streams[1].duration-sc.duration)>1/fps)throw Error('frame count');
 await writeFile(out+'/'+tag+'-qa.json',JSON.stringify({...sc,seed,internalWidth:w,internalHeight:h,probe,renderer:await page.evaluate(()=>window.renderer),browser:browser.version(),elapsed:(performance.now()-t)/1000},null,2))
}
}finally{await browser.close()}
