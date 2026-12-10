import { chromium } from 'playwright';
import { spawn, execFileSync } from 'node:child_process';
import { mkdir, writeFile, readFile } from 'node:fs/promises';
import { createHash } from 'node:crypto';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
const root=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..');
const args=Object.fromEntries(process.argv.slice(2).map((a,i,list)=>a.startsWith('--')?[a.slice(2),list[i+1]&&!list[i+1].startsWith('--')?list[i+1]:true]:null).filter(Boolean));
const seeds=(args.seeds?String(args.seeds).split(',').map(Number):[17,101,203,307,409,521,631,743,857,967,1081,1201,1327,1451,1597,1777]);
const preset=String(args.preset??'B — Interwoven Field'),time=Number(args.time??8),width=Number(args.width??640),height=Number(args.height??360);
const out=path.resolve(root,String(args.out??path.join('exports','v2-contact')));await mkdir(out,{recursive:true});
const port=4179,server=spawn('npm',['run','dev','--','--port',String(port),'--strictPort'],{cwd:root,stdio:'ignore'});
const wait=ms=>new Promise(resolve=>setTimeout(resolve,ms));
try{
  let ready=false;for(let i=0;i<80;i++){try{const r=await fetch(`http://127.0.0.1:${port}`);if(r.ok){ready=true;break;}}catch{}await wait(250);}if(!ready)throw Error('Vite did not start.');
  const browser=await chromium.launch({headless:true,args:['--use-gl=angle','--use-angle=metal','--enable-webgl','--ignore-gpu-blocklist']});
  const page=await browser.newPage({viewport:{width,height},deviceScaleFactor:1});
  page.on('pageerror',e=>console.error('page error:',e.message));page.on('console',m=>{if(m.type()==='error')console.error('browser error:',m.text());});
  await page.goto(`http://127.0.0.1:${port}?preset=${encodeURIComponent(preset)}&seed=${seeds[0]}`,{waitUntil:'networkidle'});
  await page.waitForFunction(()=>typeof window.renderAtTime==='function');
  const shaderError=await page.locator('#error').textContent();if(shaderError?.trim())throw Error(shaderError);
  await page.evaluate(()=>{document.body.classList.add('clean');window.setResolutionScale(1);});
  await page.addStyleTag({content:'#panel{display:none!important}'});
  for(const seed of seeds){
    await page.evaluate(({seed,time})=>{window.setSeed(seed);window.renderAtTime(time);},{seed,time});
    await page.locator('#field').screenshot({path:path.join(out,`seed-${String(seed).padStart(5,'0')}.png`)});
    console.log(`Captured seed ${seed}`);
  }
  await browser.close();
  execFileSync('python3',['scripts/contact_sheet.py','--input',out,'--output',path.join(out,'contact-sheet.png'),'--seeds',seeds.join(','),'--preset',preset,'--time',String(time)],{cwd:root,stdio:'inherit'});
  const shader=await readFile(path.join(root,'src/shaders/field.frag.glsl'));
  const config=await readFile(path.join(root,'config/presets.json'));
  await writeFile(path.join(out,'contact-manifest.json'),JSON.stringify({generatedAt:new Date().toISOString(),preset,timeSeconds:time,seeds,resolution:`${width}x${height}`,fieldShaderSha256:createHash('sha256').update(shader).digest('hex'),presetsSha256:createHash('sha256').update(config).digest('hex')},null,2));
  console.log(`Contact sheet: ${path.join(out,'contact-sheet.png')}`);
}finally{server.kill('SIGTERM');}
