import { chromium } from 'playwright';
import { spawn, execFileSync } from 'node:child_process';
import { mkdir, writeFile } from 'node:fs/promises';
import { fileURLToPath } from 'node:url';
import path from 'node:path';

const root=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..');
const duration=12,fps=12,width=960,height=540,seed=101,preset='B — Interwoven Field';
const out=path.join(root,'exports','v2-camera-voyage');
const frames=path.join(out,'frames');
await mkdir(frames,{recursive:true});
const port=4182,server=spawn('npm',['run','dev','--','--port',String(port),'--strictPort'],{cwd:root,stdio:'ignore'});
const wait=ms=>new Promise(resolve=>setTimeout(resolve,ms));
try{
  let ready=false;for(let i=0;i<100;i++){try{const r=await fetch(`http://127.0.0.1:${port}`);if(r.ok){ready=true;break;}}catch{}await wait(250);}if(!ready)throw Error('Vite did not start.');
  const browser=await chromium.launch({headless:true,args:['--use-gl=angle','--use-angle=metal','--enable-webgl','--ignore-gpu-blocklist']});
  const page=await browser.newPage({viewport:{width,height},deviceScaleFactor:1});
  page.on('pageerror',e=>console.error('page error:',e.message));
  await page.goto(`http://127.0.0.1:${port}?preset=${encodeURIComponent(preset)}&seed=${seed}`,{waitUntil:'networkidle'});
  await page.waitForFunction(()=>typeof window.renderAtTime==='function');
  const shaderError=await page.locator('#error').textContent();if(shaderError?.trim())throw Error(shaderError);
  await page.evaluate(()=>{document.body.classList.add('clean');window.setResolutionScale(1);});
  await page.addStyleTag({content:'#panel{display:none!important}'});
  for(let n=0;n<duration*fps;n++){
    await page.evaluate(t=>window.renderAtTime(t),n/fps);
    await page.locator('#field').screenshot({path:path.join(frames,`${String(n).padStart(6,'0')}.jpg`),type:'jpeg',quality:92});
    if((n+1)%24===0)console.log(`Captured ${n+1}/${duration*fps} frames`);
  }
  await browser.close();
  const video=path.join(out,'B-deep-voyage-preview-24fps.mp4');
  const ff=['-y','-framerate',String(fps),'-i',path.join(frames,'%06d.jpg'),'-vf','minterpolate=fps=24:mi_mode=mci:mc_mode=obmc:me=epzs:vsbmc=1','-c:v','libx264','-pix_fmt','yuv420p','-crf','18','-preset','fast','-movflags','+faststart',video];
  execFileSync('ffmpeg',ff,{cwd:root,stdio:'inherit'});
  await writeFile(path.join(out,'manifest.json'),JSON.stringify({preset,seed,durationSeconds:duration,sourceFps:fps,outputFps:24,resolution:`${width}x${height}`,cameraCruiseMultiplier:5,video:path.basename(video)},null,2)+'\n');
  console.log(`Rendered ${video}`);
}finally{server.kill('SIGTERM');}
