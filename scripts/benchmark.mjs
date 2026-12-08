import { chromium } from 'playwright';
import { spawn } from 'node:child_process';
import { mkdir, writeFile } from 'node:fs/promises';
import path from 'node:path';
const args=Object.fromEntries(process.argv.slice(2).map((a,i,list)=>a.startsWith('--')?[a.slice(2),list[i+1]&&!list[i+1].startsWith('--')?list[i+1]:true]:null).filter(Boolean));
const width=Number(args.width??1920),height=Number(args.height??1080),frames=Number(args.frames??12),seed=Number(args.seed??409),preset=String(args.preset??'B — Interwoven Field');
const out=path.resolve('exports/v2-final-1080');await mkdir(out,{recursive:true});
const port=4181,server=spawn('npm',['run','dev','--','--port',String(port),'--strictPort'],{stdio:'ignore'});
const wait=ms=>new Promise(resolve=>setTimeout(resolve,ms));
try{
  let ready=false;for(let i=0;i<80;i++){try{const r=await fetch(`http://127.0.0.1:${port}`);if(r.ok){ready=true;break;}}catch{}await wait(250);}if(!ready)throw Error('Vite did not start.');
  const browser=await chromium.launch({headless:true,args:['--use-gl=angle','--use-angle=metal','--enable-webgl','--ignore-gpu-blocklist']});
  const page=await browser.newPage({viewport:{width,height},deviceScaleFactor:1});
  page.on('pageerror',e=>console.error('page error:',e.message));
  await page.goto(`http://127.0.0.1:${port}?preset=${encodeURIComponent(preset)}&seed=${seed}`,{waitUntil:'networkidle'});
  await page.waitForFunction(()=>typeof window.renderAtTime==='function');
  const shaderError=await page.locator('#error').textContent();if(shaderError?.trim())throw Error(shaderError);
  await page.evaluate(()=>{document.body.classList.add('clean');window.setResolutionScale(1);window.renderAtTime(8);});
  await page.addStyleTag({content:'#panel{display:none!important}'});
  const still=path.join(out,`still-1080p-seed-${String(seed).padStart(5,'0')}.png`);await page.locator('#field').screenshot({path:still});
  const renderer=await page.evaluate(()=>window.getWebGLInfo());
  const started=performance.now();
  for(let i=0;i<frames;i++){
    await page.evaluate(t=>window.renderAtTime(t),8+i/30);
    await page.locator('#field').screenshot();
  }
  const elapsedSeconds=(performance.now()-started)/1000;
  await browser.close();
  const result={generatedAt:new Date().toISOString(),preset,seed,timeSeconds:8,resolution:`${width}x${height}`,renderer,benchmark:{frames,elapsedSeconds,frameCaptureFps:frames/elapsedSeconds,method:'Sequential exact-time render plus 1920x1080 canvas screenshot/readback for every frame; includes PNG encode and automation overhead.'},still:path.basename(still)};
  await writeFile(path.join(out,'performance.json'),JSON.stringify(result,null,2));
  console.log(JSON.stringify(result,null,2));
}finally{server.kill('SIGTERM');}
