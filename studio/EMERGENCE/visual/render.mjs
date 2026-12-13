import { chromium } from 'playwright';
import { spawn, execFileSync } from 'node:child_process';
import { once } from 'node:events';
import { mkdir, readFile, writeFile } from 'node:fs/promises';
import { createHash } from 'node:crypto';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const root=fileURLToPath(new URL('../',import.meta.url));
const out=path.resolve(process.argv[2]??path.join(root,'exports/pilot'));
const shader=await readFile(path.join(root,'visual/crystal.frag.glsl'),'utf8');
const html=await readFile(path.join(root,'visual/index.html'),'utf8');
const serialized=await readFile(path.join(out,'geometry-events.json'),'utf8');
const score=JSON.parse(serialized);
const config=JSON.parse(await readFile(path.join(root,'config/pilot.json'),'utf8'));
const motion=[{seed:731,width:1280,height:720},{seed:757,width:1280,height:720},{seed:797,width:1920,height:1080}];
const fps=24,total=Math.round(score.duration_seconds*fps), stillTime=8.10;
const sha=value=>createHash('sha256').update(value).digest('hex');
const browser=await chromium.launch({args:['--use-gl=angle','--use-angle=metal','--ignore-gpu-blocklist']});
try{
  const page=await browser.newPage({viewport:{width:640,height:360}});
  await page.evaluate(({shader,score})=>Object.assign(window,{emergenceShader:shader,emergenceScore:score}),{shader,score});
  await page.setContent(html);
  await page.waitForFunction(()=>window.renderAtTime || document.querySelector('pre').textContent);
  const error=await page.locator('pre').textContent();
  if(error)throw Error(error);
  const renderer=await page.evaluate(()=>window.getRenderer());
  const capture=(seed,time,format)=>page.evaluate(({seed,time,format})=>{
    window.setSeed(seed);
    window.renderAtTime(time);
    return document.querySelector('canvas').toDataURL(format,.97).split(',')[1];
  },{seed,time,format}).then(encoded=>Buffer.from(encoded,'base64'));

  const first=await capture(config.visual_seeds[0],stillTime,'image/png');
  const repeated=await capture(config.visual_seeds[0],stillTime,'image/png');
  if(!first.equals(repeated))throw Error('Fixed-seed still repeatability failed');
  const stills=path.join(out,'stills');
  await mkdir(stills,{recursive:true});
  for(const seed of config.visual_seeds)
    await writeFile(path.join(stills,`${seed}.png`),await capture(seed,stillTime,'image/png'));

  for(const item of motion){
    const {seed,width,height}=item;
    await page.setViewportSize({width,height});
    const file=`Geometry - Crystal ${seed}.mp4`;
    const encoder=spawn('ffmpeg',['-n','-v','error','-f','image2pipe','-c:v','mjpeg','-framerate',String(fps),
      '-i','pipe:0','-i',path.join(out,'Integrated.wav'),'-map','0:v','-map','1:a','-c:v','libx264',
      '-preset','fast','-crf','18','-pix_fmt','yuv420p','-c:a','aac','-b:a','256k',
      '-movflags','+faststart',path.join(out,file)],{stdio:['pipe','inherit','inherit']});
    const completed=once(encoder,'exit');
    const start=performance.now();
    try{
      for(let frame=0;frame<total;frame++){
        const bytes=await capture(seed,frame/fps,'image/jpeg');
        if(!encoder.stdin.write(bytes))await once(encoder.stdin,'drain');
      }
    }finally{encoder.stdin.end();}
    const [code]=await completed;
    if(code!==0)throw Error(`FFmpeg failed on seed ${seed}`);
    const actual=JSON.parse(execFileSync('ffprobe',['-v','error','-show_entries',
      'stream=codec_type,width,height,nb_frames,duration,r_frame_rate','-of','json',path.join(out,file)]));
    const [video,audio]=actual.streams;
    if(Number(video.nb_frames)!==total || Math.abs(Number(audio.duration)-Number(video.duration))>1/fps)
      throw Error(`A/V duration or count mismatch on seed ${seed}`);
    Object.assign(item,{file,frames:total,fps,elapsed_seconds:(performance.now()-start)/1000,streams:actual.streams});
    console.log(`Rendered ${file}`,item.elapsed_seconds.toFixed(1),'seconds');
  }
  await writeFile(path.join(out,'visual-qa.json'),JSON.stringify({renderer,browser:browser.version(),
    score_sha256:sha(serialized),shader_sha256:sha(shader),fixed_seed_png_sha256:sha(first),
    still_time:stillTime,still_seeds:config.visual_seeds,repeatability:'byte-identical, same browser',
    intermediate:'JPEG quality 0.97 to H.264',motion},null,2)+'\n');
}finally{await browser.close();}
