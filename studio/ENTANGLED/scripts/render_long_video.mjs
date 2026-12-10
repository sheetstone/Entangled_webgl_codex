import { chromium } from 'playwright';
import { spawn, execFileSync } from 'node:child_process';
import { mkdir, writeFile } from 'node:fs/promises';
import { createHash } from 'node:crypto';
import { fileURLToPath } from 'node:url';
import path from 'node:path';

const root=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..');
const args=Object.fromEntries(process.argv.slice(2).map((a,i,list)=>a.startsWith('--')?[a.slice(2),list[i+1]&&!list[i+1].startsWith('--')?list[i+1]:true]:null).filter(Boolean));
const duration=Number(args.duration??120),fps=Number(args.fps??4),width=Number(args.width??1920),height=Number(args.height??1080),seed=Number(args.seed??101);
const preset=String(args.preset??'B — Interwoven Field');
const slug=String(args.name??'B-interwoven-field-2min-1080p');
const out=path.join(root,'exports','v2-long-renders'),frames=path.join(out,`${slug}-frames`),video=path.join(out,`${slug}.mp4`);
await mkdir(frames,{recursive:true});
const port=4181,server=spawn('npm',['run','dev','--','--port',String(port),'--strictPort'],{cwd:root,stdio:'ignore'});
const wait=ms=>new Promise(resolve=>setTimeout(resolve,ms));
try{
  let ready=false;for(let i=0;i<120;i++){try{const r=await fetch(`http://127.0.0.1:${port}`);if(r.ok){ready=true;break;}}catch{}await wait(250);}if(!ready)throw Error('Vite did not start.');
  const browser=await chromium.launch({headless:true,args:['--use-gl=angle','--use-angle=metal','--enable-webgl','--ignore-gpu-blocklist']});
  const page=await browser.newPage({viewport:{width,height},deviceScaleFactor:1});
  page.on('pageerror',e=>console.error('page error:',e.message));page.on('console',m=>{if(m.type()==='error')console.error('browser error:',m.text());});
  await page.goto(`http://127.0.0.1:${port}`,{waitUntil:'networkidle'});await page.waitForFunction(()=>typeof window.renderAtTime==='function');
  const shaderError=await page.locator('#error').textContent();if(shaderError?.trim())throw Error(shaderError);
  await page.evaluate(()=>{document.body.classList.add('clean');window.setResolutionScale(1);});
  await page.addStyleTag({content:'#panel{display:none!important}'});
  await page.evaluate(({preset,seed})=>{window.setPreset(preset);window.setSeed(seed);},{preset,seed});
  const total=Math.round(duration*fps),started=Date.now();
  for(let n=0;n<total;n++){
    await page.evaluate(t=>window.renderAtTime(t),n/fps);
    await page.locator('#field').screenshot({path:path.join(frames,`${String(n).padStart(6,'0')}.jpg`),type:'jpeg',quality:92});
    if((n+1)%12===0||n+1===total)console.log(`Captured ${n+1}/${total} frames (${((Date.now()-started)/1000/60).toFixed(1)} min elapsed)`);
  }
  await browser.close();
  const ff=['-y','-framerate',String(fps),'-i',path.join(frames,'%06d.jpg'),'-c:v','libx264','-pix_fmt','yuv420p','-crf','18','-preset','fast','-movflags','+faststart',video];
  execFileSync('ffmpeg',ff,{cwd:root,stdio:'inherit'});
  const shader=await (await import('node:fs/promises')).readFile(path.join(root,'src/shaders/field.frag.glsl'));
  const manifest={generatedAt:new Date().toISOString(),branch:'V2-Living-Field',preset,seed,durationSeconds:duration,fps,frames:total,resolution:`${width}x${height}`,video:path.relative(root,video),fieldShaderSha256:createHash('sha256').update(shader).digest('hex'),ffmpeg:ff.join(' ')};
  await writeFile(path.join(out,`${slug}-manifest.json`),JSON.stringify(manifest,null,2)+'\n');
  console.log(`Rendered ${video}`);
}finally{server.kill('SIGTERM');}
