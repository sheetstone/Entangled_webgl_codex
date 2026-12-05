import { chromium } from 'playwright';
import { spawn, execFileSync } from 'node:child_process';
import { mkdir, writeFile } from 'node:fs/promises';
import { createHash } from 'node:crypto';
import { fileURLToPath } from 'node:url';
import path from 'node:path';
const root=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..');
const args=Object.fromEntries(process.argv.slice(2).map((a,i,list)=>a.startsWith('--')?[a.slice(2),list[i+1]&&!list[i+1].startsWith('--')?list[i+1]:true]:null).filter(Boolean));
const duration=Number(args.duration??8),fps=Number(args.fps??15),width=Number(args.width??640),height=Number(args.height??360),seed=Number(args.seed??101);
const presets=['A — Warped Backbone','B — Interwoven Field','C — Drift and Crosslinks'];
const out=path.join(root,'exports','v2-previews');await mkdir(out,{recursive:true});
const port=4180,server=spawn('npm',['run','dev','--','--port',String(port),'--strictPort'],{cwd:root,stdio:'ignore'});
const wait=ms=>new Promise(resolve=>setTimeout(resolve,ms));
try{
  let ready=false;for(let i=0;i<80;i++){try{const r=await fetch(`http://127.0.0.1:${port}`);if(r.ok){ready=true;break;}}catch{}await wait(250);}if(!ready)throw Error('Vite did not start.');
  const browser=await chromium.launch({headless:true,args:['--use-gl=angle','--use-angle=metal','--enable-webgl','--ignore-gpu-blocklist']});
  const page=await browser.newPage({viewport:{width,height},deviceScaleFactor:1});
  page.on('pageerror',e=>console.error('page error:',e.message));page.on('console',m=>{if(m.type()==='error')console.error('browser error:',m.text());});
  await page.goto(`http://127.0.0.1:${port}`,{waitUntil:'networkidle'});await page.waitForFunction(()=>typeof window.renderAtTime==='function');
  const shaderError=await page.locator('#error').textContent();if(shaderError?.trim())throw Error(shaderError);
  await page.evaluate(()=>{document.body.classList.add('clean');window.setResolutionScale(1);});
  await page.addStyleTag({content:'#panel{display:none!important}'});
  const total=Math.round(duration*fps),manifest=[];
  for(let pi=0;pi<presets.length;pi++){
    const preset=presets[pi],slug=['A-warped-backbone','B-interwoven-field','C-drift-crosslinks'][pi];
    const frames=path.join(out,`${slug}-frames`);await mkdir(frames,{recursive:true});
    await page.evaluate(({preset,seed})=>{window.setPreset(preset);window.setSeed(seed);},{preset,seed});
    for(let n=0;n<total;n++){
      await page.evaluate(t=>window.renderAtTime(t),n/fps);
      await page.locator('#field').screenshot({path:path.join(frames,`${String(n).padStart(6,'0')}.png`)});
    }
    const video=path.join(out,`${slug}.mp4`);
    const ff=['-y','-framerate',String(fps),'-i',path.join(frames,'%06d.png'),'-c:v','libx264','-pix_fmt','yuv420p','-crf','19','-preset','fast',video];
    execFileSync('ffmpeg',ff,{cwd:root,stdio:'inherit'});
    manifest.push({name:preset,seed,durationSeconds:duration,fps,frames:total,resolution:`${width}x${height}`,video:path.basename(video),ffmpeg:ff.join(' ')});
    console.log(`Rendered ${video}`);
  }
  await browser.close();
  const hash=createHash('sha256').update(await (await import('node:fs/promises')).readFile(path.join(root,'src/shaders/field.frag.glsl'))).digest('hex');
  await writeFile(path.join(out,'preview-manifest.json'),JSON.stringify({generatedAt:new Date().toISOString(),branch:'V2-Living-Field',fieldShaderSha256:hash,previews:manifest},null,2));
}finally{server.kill('SIGTERM');}
