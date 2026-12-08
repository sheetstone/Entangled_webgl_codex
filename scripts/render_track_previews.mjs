import { chromium } from 'playwright';
import { spawn, execFileSync } from 'node:child_process';
import { mkdir, readFile, writeFile } from 'node:fs/promises';
import { createHash } from 'node:crypto';
import { fileURLToPath } from 'node:url';
import path from 'node:path';

const root=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..');
const solo=process.argv.includes("--language");
const duration=solo?12:8,fps=solo?24:12,width=960,height=540;
const tracks=JSON.parse(await readFile(path.join(root,'config/tracks.json'),'utf8')).tracks;
const out=path.join(root,'exports',solo?'language-ink':'v2-track-previews');
await mkdir(out,{recursive:true});
const port=4183,server=spawn('npm',['run','dev','--','--port',String(port),'--strictPort'],{cwd:root,stdio:'ignore'});
const wait=ms=>new Promise(resolve=>setTimeout(resolve,ms));
function analyzeEnvelope(audioPath){
  const pcm=execFileSync('ffmpeg',['-v','error','-i',audioPath,'-ac','1','-ar','4000','-f','s16le','pipe:1'],{maxBuffer:32*1024*1024});
  const hop=1000,raw=[];
  for(let start=0;start+1<pcm.length;start+=hop*2){
    const end=Math.min(pcm.length,start+hop*2);let sum=0,count=0;
    for(let i=start;i+1<end;i+=2){const x=pcm.readInt16LE(i)/32768;sum+=x*x;count++;}
    raw.push(Math.sqrt(sum/Math.max(count,1)));
  }
  const smooth=raw.map((_,i)=>{let sum=0,n=0;for(let j=Math.max(0,i-3);j<=Math.min(raw.length-1,i+3);j++){sum+=raw[j];n++;}return sum/n;});
  const sorted=[...smooth].sort((a,b)=>a-b),low=sorted[Math.floor(sorted.length*0.12)]??0,high=sorted[Math.floor(sorted.length*0.94)]??1;
  return smooth.map(x=>Math.max(0,Math.min(1,(x-low)/Math.max(0.00001,high-low))));
}
function energyAt(envelope,seconds){
  const x=Math.max(0,seconds*4),i=Math.floor(x),f=x-i;
  const a=envelope[Math.min(i,envelope.length-1)]??0,b=envelope[Math.min(i+1,envelope.length-1)]??a;
  return a+(b-a)*f;
}
try{
  let ready=false;for(let i=0;i<100;i++){try{const r=await fetch(`http://127.0.0.1:${port}`);if(r.ok){ready=true;break;}}catch{}await wait(250);}if(!ready)throw Error('Vite did not start.');
  const browser=await chromium.launch({headless:true,args:['--use-gl=angle','--use-angle=metal','--enable-webgl','--ignore-gpu-blocklist']});
  const page=await browser.newPage({viewport:{width,height},deviceScaleFactor:1});
  page.on('pageerror',e=>console.error('page error:',e.message));
  await page.goto(`http://127.0.0.1:${port}?preset=${encodeURIComponent('B — Interwoven Field')}`,{waitUntil:'networkidle'});
  await page.waitForFunction(()=>typeof window.renderAtTime==='function'&&typeof window.setTrack==='function');
  const shaderError=await page.locator('#error').textContent();if(shaderError?.trim())throw Error(shaderError);
  await page.evaluate(()=>{document.body.classList.add('clean');window.setResolutionScale(1);});
  await page.addStyleTag({content:'#panel{display:none!important}'});
  const manifest=[];
  for(const track of tracks){
    if(solo && track.index!==2)continue;
    const frameDir=path.join(out,`${track.slug}-frames`);await mkdir(frameDir,{recursive:true});
    const set=await page.evaluate(index=>window.setTrack(index),track.index);if(!set)throw Error(`Could not activate ${track.title}`);
    const audioPath=path.join(root,'music',track.audioFile);const envelope=analyzeEnvelope(audioPath);
    const total=duration*fps;
    for(let n=0;n<total;n++){
      const energy=energyAt(envelope,track.previewStartSeconds+n/fps);
      await page.evaluate(({t,energy})=>{window.setAudioEnergy(energy);window.renderAtTime(t);},{t:n/fps,energy});
      await page.locator('#field').screenshot({path:path.join(frameDir,`${String(n).padStart(6,'0')}.jpg`),type:'jpeg',quality:92});
    }
    const video=path.join(out,`${track.slug}-24fps.mp4`);
    const ff=['-y','-framerate',String(fps),'-i',path.join(frameDir,'%06d.jpg'),'-ss',String(track.previewStartSeconds),'-i',audioPath,'-t',String(duration),'-map','0:v:0','-map','1:a:0',...(solo?[]:['-vf','minterpolate=fps=24:mi_mode=mci:mc_mode=obmc:me=epzs:vsbmc=1']),'-c:v','libx264','-pix_fmt','yuv420p','-crf','18','-preset','fast','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',video];
    execFileSync('ffmpeg',ff,{cwd:root,stdio:'ignore'});
    const source=track.index===2?"language":"field";
    const hash=createHash("sha256").update(await readFile(path.join(root,"src/shaders",source+".frag.glsl"))).digest("hex");
    manifest.push({...track,shader:source,shaderSha256:hash,preset:track.mode,frameCount:Number(execFileSync("ffprobe",["-v","error","-select_streams","v:0","-show_entries","stream=nb_frames","-of","csv=p=0",video]).toString().trim()),durationSeconds:duration,sourceFps:fps,outputFps:24,resolution:`${width}x${height}`,video:path.basename(video)});
    console.log(`Rendered ${track.title} (${manifest.length}/${tracks.length})`);
  }
  await browser.close();
  const shader=await readFile(path.join(root,'src/shaders/field.frag.glsl'));
  await writeFile(path.join(out,'track-preview-manifest.json'),JSON.stringify({generatedAt:new Date().toISOString(),branch:'V2-Living-Field',fieldShaderSha256:createHash('sha256').update(shader).digest('hex'),previews:manifest},null,2)+'\n');
}finally{server.kill('SIGTERM');}
