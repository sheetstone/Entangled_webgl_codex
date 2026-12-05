import { chromium } from 'playwright';
import { spawn } from 'node:child_process';
import { mkdir, writeFile, rm } from 'node:fs/promises';
import { createHash } from 'node:crypto';
import { execFileSync } from 'node:child_process';
import path from 'node:path';

const args=Object.fromEntries(process.argv.slice(2).map((a,i,all)=>a.startsWith('--')?[a.slice(2),all[i+1]&&!all[i+1].startsWith('--')?all[i+1]:true]:null).filter(Boolean));
const preview=Boolean(args.preview), duration=Number(args.duration??(preview?8:45)), fps=Number(args.fps??(preview?8:30));
const width=Number(args.width??(preview?640:1920)),height=Number(args.height??(preview?360:1080));
const outDir=path.resolve('exports'),frames=path.join(outDir,'frames'); await rm(frames,{recursive:true,force:true});await mkdir(frames,{recursive:true});
const port=4178, server=spawn('npm',['run','dev','--','--port',String(port),'--strictPort'],{stdio:'ignore'});
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
try{
 let ready=false;for(let i=0;i<80;i++){try{const r=await fetch(`http://127.0.0.1:${port}`);if(r.ok){ready=true;break;}}catch{}await sleep(250);}if(!ready)throw Error('Vite server did not start');
 const browser=await chromium.launch({headless:true,args:['--use-gl=angle','--use-angle=metal','--enable-webgl','--ignore-gpu-blocklist']});
 const page=await browser.newPage({viewport:{width,height},deviceScaleFactor:1});
 page.on('pageerror',e=>console.error('page error:',e.message));page.on('console',m=>{if(m.type()==='error'||m.type()==='warning')console.error(`browser ${m.type()}:`,m.text());}); await page.goto(`http://127.0.0.1:${port}`,{waitUntil:'networkidle'});
 await page.waitForFunction(()=>typeof window.renderAtTime==='function');
 // Hide playback controls for clean artwork; canvas is rendered to target physical dimensions.
 await page.addStyleTag({content:'#hud{display:none!important}'});
 const total=Math.round(duration*fps);
 for(let i=0;i<total;i++){await page.evaluate(t=>window.renderAtTime(t),i/fps);if(i===0||i===Math.floor(total/2)||i===total-1){const name=i===0?'still-01.png':i===Math.floor(total/2)?'still-02.png':'still-end.png';await page.screenshot({path:path.join(outDir,name)});}await page.locator('canvas').screenshot({path:path.join(frames,`${String(i).padStart(6,'0')}.png`)});}
 await browser.close();
 const mp4=path.join(outDir,'entangled-preview.mp4');const audio=args.audio?path.resolve(String(args.audio)):null;
 const ff=['-y','-framerate',String(fps),'-i',path.join(frames,'%06d.png')];if(audio)ff.push('-i',audio);
 ff.push('-c:v','libx264','-pix_fmt','yuv420p','-crf',preview?'22':'18','-preset','medium');if(audio)ff.push('-c:a','copy','-shortest');ff.push(mp4);
 let muxCommand=[...ff];
 try{execFileSync('ffmpeg',muxCommand,{stdio:'inherit'});}catch(error){
  if(!audio)throw error;
  muxCommand=['-y','-framerate',String(fps),'-i',path.join(frames,'%06d.png'),'-i',audio,'-c:v','libx264','-pix_fmt','yuv420p','-crf',preview?'22':'18','-preset','medium','-c:a','aac','-b:a','256k','-shortest',mp4];
  console.warn('Audio stream copy was incompatible with MP4; retrying with AAC at 256 kb/s.');
  execFileSync('ffmpeg',muxCommand,{stdio:'inherit'});
 }
 let commit=null;try{commit=execFileSync('git',['rev-parse','HEAD'],{encoding:'utf8',stdio:['ignore','pipe','ignore']}).trim();}catch{}
 const config=await (await import('node:fs/promises')).readFile('config/visual.json');
 const manifest={project:'ENTANGLED — Living Network',generatedAt:new Date().toISOString(),commit,seed:240681,visualConfigSha256:createHash('sha256').update(config).digest('hex'),durationSeconds:duration,fps,frameCount:total,resolution:`${width}x${height}`,audio:audio??null,audioSha256:audio?createHash('sha256').update(await (await import('node:fs/promises')).readFile(audio)).digest('hex'):null,ffmpegCommand:`ffmpeg ${muxCommand.join(' ')}`,files:{video:mp4,stills:['still-01.png','still-02.png']}};
 await writeFile(path.join(outDir,'render-manifest.json'),JSON.stringify(manifest,null,2));
 console.log(`Rendered ${total} frames to ${mp4}`);
}finally{server.kill('SIGTERM');}
