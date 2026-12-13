import {chromium} from 'playwright';
import {readFile,writeFile,mkdir} from 'node:fs/promises';
import {spawn,execFileSync} from 'node:child_process';
import {once} from 'node:events';
import {fileURLToPath} from 'node:url';
import path from 'node:path';
const root=fileURLToPath(new URL('../',import.meta.url)),input=path.join(root,'exports/turning01'),out=path.join(root,'exports/world01');
await mkdir(out,{recursive:true});
const read=name=>readFile(path.join(root,'visual',name),'utf8');
const src={};for(let f of ['matter.vert','matter.frag','screen.vert','light.frag'])src[f]=await read(f);
const browser=await chromium.launch({args:['--use-gl=angle','--use-angle=metal','--ignore-gpu-blocklist']});
try{
 const page=await browser.newPage();
 await page.setContent('<canvas></canvas>');
 await page.addScriptTag({content:await read('world.js')});
 const data={};for(let name of ['Sky','Ground'])data[name]=JSON.parse(await readFile(path.join(input,name+'_timeline.json')));
 await page.evaluate(async({src,data})=>{window.c=document.querySelector('canvas');window.paint=await makeWorld(c,src);window.scores=data;},{src,data});
 const capture=async(name,t,s,k,w,n,png=false)=>Buffer.from(await page.evaluate(({name,t,s,k,w,n,png})=>{
  if(c.width!==w){c.width=w;c.height=w*9/16;}
  paint(scores[name],t,s,k,n);return c.toDataURL(png?'image/png':'image/jpeg',.975).split(',')[1];
 },{name,t,s,k,w,n,png}),'base64');
 if(!process.argv[2]){
 for(let i=0;i<12;i++){
 const name=i%2?'Ground':'Sky',s=Math.floor(i/4),k=i%4+1;
 await writeFile(path.join(out,'study'+i+'.jpg'),await capture(name,[140,83,145,77.65][i%4],s,k,640,700000));
 }
 }else{
 for(let spec of process.argv.slice(2)){
 const [name,start,s,k,len,width='1280',count='1000000']=spec.split(',');
 const prefix=name+'-'+s+'-'+k;
 const file=path.join(out,prefix+'.mp4');
 const total=24*Number(len);
 const ff=spawn('ffmpeg',['-n','-v','error','-f','image2pipe','-c:v','mjpeg','-framerate','24','-i','pipe:0','-ss',start,'-t',len,'-i',path.join(input,name+'_Turning.wav'),'-map','0:v','-map','1:a','-c:v','libx264','-crf','16','-preset','fast','-pix_fmt','yuv420p','-c:a','aac','-b:a','256k','-movflags','+faststart',file],{stdio:['pipe','inherit','inherit']});
 const done=once(ff,'exit');
 for(let i=0;i<total;i++){
 const frame=await capture(name,Number(start)+i/24,Number(s),Number(k),Number(width),Number(count));
 if(!ff.stdin.write(frame))await once(ff.stdin,'drain');
 if(i%96===0)console.log(prefix,i,total);
 }
 ff.stdin.end();if((await done)[0])throw Error('encode');
 console.log(execFileSync('ffprobe',['-v','error','-show_entries','stream=duration,nb_frames,width,height',file]).toString());
 }
 }
}finally{await browser.close();}
