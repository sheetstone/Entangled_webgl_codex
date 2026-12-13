import {chromium} from 'playwright';
import {readFile,writeFile,mkdir} from 'node:fs/promises';
import {spawn,execFileSync} from 'node:child_process';
import {once} from 'node:events';
import {fileURLToPath} from 'node:url';
import path from 'node:path';
const root=fileURLToPath(new URL('../',import.meta.url)),input=path.join(root,'exports/full02'),out=path.join(root,'exports/glass01');
await mkdir(out,{recursive:true});
const read=name=>readFile(path.join(root,'visual',name),'utf8');
const src={};for(let f of ['screen.vert','glass.frag'])src[f]=await read(f);
const browser=await chromium.launch({args:['--use-gl=angle','--use-angle=metal','--ignore-gpu-blocklist']});
try{
 const page=await browser.newPage();
 await page.setContent('<canvas></canvas>');
 for(const f of ['plates.js','film.js'])await page.addScriptTag({content:await read(f)});
 const data={};for(let name of ['Water','Fire'])data[name]=JSON.parse(await readFile(path.join(input,name+'_timeline.json')));
 const cuts=await page.evaluate(({src,data})=>{window.c=document.querySelector('canvas');window.paint=makeFilm(c,src,data);return shots},{src,data});
 const capture=async(t,w)=>Buffer.from(await page.evaluate(({t,w})=>{
  if(c.width!==w){c.width=w;c.height=w*9/16;}
  paint(t);return c.toDataURL('image/jpeg',.968).split(',')[1];
 },{t,w}),'base64');
 if(process.argv[2]!=='film'){
  for(let t of [3,10,14,21,26,31,36,41,48,53,57,61,65,70,40,28])await writeFile(path.join(out,t+'.jpg'),await capture(t,960));
 }else{
  const silent=path.join(out,'silent.mp4');
  const ff=spawn('ffmpeg',['-loglevel','error','-y','-f','image2pipe','-framerate','24','-vcodec','mjpeg','-i','-','-pix_fmt','yuv420p','-c:v','libx264','-preset','fast','-crf','17',silent],{stdio:['pipe','ignore','inherit']});
  const done=once(ff,'exit');
  for(let i=0;i<74*24;i++){
   if(!ff.stdin.write(await capture(i/24,1920)))await once(ff.stdin,'drain');
   if(i%120===0)console.log(i/24);
  }
  ff.stdin.end();if((await done)[0])throw Error('encode failed');
  let args=['-y','-loglevel','error','-i',silent],filters=[],streams='';
  cuts.forEach(([name,at,len],i)=>{
   args.push('-ss',String(at),'-t',String(len),'-i',path.join(input,(name==='Water'?'05_A_Finger_of_Water':'06_The_Breath_I_Left')+'_Transformed.wav'));
   filters.push('['+(i+1)+':a]asetpts=PTS-STARTPTS,afade=in:d=0.12,afade=out:st='+(len-.18)+':d=0.18[a'+i+']');
   streams+='[a'+i+']';
  });
  execFileSync('ffmpeg',[...args,'-filter_complex',filters.join(';')+';'+streams+'concat=n='+cuts.length+':v=0:a=1[a]','-map','0:v','-map','[a]','-c:v','copy','-c:a','aac','-b:a','256k','-movflags','+faststart',path.join(out,'The-Glass-Between-Us.mp4')]);
 }
}finally{await browser.close()}
