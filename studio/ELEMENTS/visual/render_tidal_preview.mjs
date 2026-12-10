import { chromium } from 'playwright';
import { spawn, execFileSync } from 'node:child_process';
import { once } from 'node:events';
import { mkdir, readFile, writeFile } from 'node:fs/promises';
import { createHash } from 'node:crypto';
import { fileURLToPath } from 'node:url';
import path from 'node:path';

const root = fileURLToPath(new URL('../', import.meta.url));
const mix = path.join(root,'exports/tidal-force-full-01');
const breaker = process.argv.includes('--breaker');
const out = path.join(root,breaker?'exports/tidal-visual-02':'exports/tidal-visual-01');
const start = 158, duration = 20, fps = 24, width = 960, height = 540;
await mkdir(out,{recursive:true});
const shader = await readFile(path.join(root,breaker?'visual/breaker.frag.glsl':'visual/tidal.frag.glsl'),'utf8');
const html = await readFile(path.join(root,'visual/index.html'),'utf8');
const report = JSON.parse(await readFile(path.join(mix,'report.json'),'utf8'));
const surf = execFileSync('ffmpeg',['-v','error','-i',path.join(mix,'Surf layer.wav'),'-ac','1','-ar','2400','-f','f32le','-'],{maxBuffer:8*1024*1024});
const energy = [];
let peak = 0;
for(let i=0;i+9600<=surf.length;i+=9600){
  let sum=0;
  for(let j=i;j<i+9600;j+=4) sum+=surf.readFloatLE(j)**2;
  const rms=Math.sqrt(sum/2400);
  energy.push(rms);
  peak=Math.max(peak,rms);
}

const browser = await chromium.launch({args:['--use-gl=angle','--use-angle=metal','--ignore-gpu-blocklist']});
try{
  const page = await browser.newPage({viewport:{width,height}});
  await page.evaluate(source=>window.tidalSource=source,shader);
  await page.setContent(html);
  await page.waitForFunction(()=>window.renderAtTime || !document.querySelector('pre').hidden);
  const error = await page.locator('pre').textContent();
  if(error)throw Error(error);
  const soundtrack=path.join(mix,'Tidal Force - Immersive.wav');
  const video=path.join(out,breaker?'Tidal Force - Breaking Tide.mp4':'Tidal Force - Wave and Sun.mp4');
  const args=['-y','-loglevel','error','-f','image2pipe','-framerate',String(fps),'-i','pipe:0',
    '-ss',String(start),'-i',soundtrack,'-t',String(duration),'-c:v','libx264','-pix_fmt','yuv420p',
    '-crf','18','-preset','fast','-c:a','aac','-b:a','256k','-movflags','+faststart',video];
  const encoder=spawn('ffmpeg',args,{stdio:['pipe','inherit','inherit']});
  const finished=once(encoder,'exit');
  encoder.stdin.on('error',error=>console.error(error.message));
  try{
    for(let n=0;n<duration*fps;n++){
      const time=start+n/fps;
      const delta=time-.5;
      const i=Math.floor(delta);
      const swell=(energy[i]+(energy[i+1]-energy[i])*(delta-i))/peak;
      const ages=report.drops.map(event=>time-event.time).filter(age=>age>=0&&age<2).slice(0,4);
      while(ages.length<4)ages.push(-1);
      const frame=await page.evaluate(({time,swell,ages})=>{
        window.renderAtTime(time,swell,ages);
        return document.querySelector('canvas').toDataURL('image/jpeg',.96).split(',')[1];
      },{time,swell,ages});
      if(!encoder.stdin.write(Buffer.from(frame,'base64')))await once(encoder.stdin,'drain');
    }
  }finally{encoder.stdin.end();}
  const [code]=await finished;
  if(code!==0)throw Error(`FFmpeg exited with ${code}`);
  await writeFile(path.join(out,'manifest.json'),JSON.stringify({start,duration,fps,width,height,
    frames:duration*fps,seed:null,preset:breaker?'Tidal Force Breaking Tide':'Tidal Force Wave and Sun', audioSha256:report.output_sha256,
    shaderSha256:createHash('sha256').update(shader).digest('hex')},null,2));
}finally{await browser.close();}
