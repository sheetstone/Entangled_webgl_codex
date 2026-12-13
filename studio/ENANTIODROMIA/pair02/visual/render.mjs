import {chromium} from 'playwright';
import {readFile,writeFile,mkdir} from 'node:fs/promises';
import {spawn,execFileSync} from 'node:child_process';
import {once} from 'node:events';
import {fileURLToPath} from 'node:url';
import path from 'node:path';
const root=fileURLToPath(new URL('../',import.meta.url)),input=path.join(root,'exports/full02'),out=path.join(root,'exports/echo01');
await mkdir(out,{recursive:true});
const read=name=>readFile(path.join(root,'visual',name),'utf8');
const src={};for(let f of ['strata.vert','surface.frag','screen.vert','light.frag','eddies.vert','eddies.frag'])src[f]=await read(f);
const browser=await chromium.launch({args:['--use-gl=angle','--use-angle=metal','--ignore-gpu-blocklist']});
try{
 const page=await browser.newPage();
 await page.setContent('<canvas></canvas>');
 await page.addScriptTag({content:await read('world.js')});
 const data={};for(let name of ['Thunder','Wind'])data[name]=JSON.parse(await readFile(path.join(input,name+'_timeline.json')));
 await page.evaluate(async({src,data})=>{window.c=document.querySelector('canvas');window.paint=await makeWorld(c,src);window.scores=data;},{src,data});
 const capture=async(name,t,k,w)=>Buffer.from(await page.evaluate(({name,t,k,w})=>{
  if(c.width!==w){c.width=w;c.height=w*9/16;}
  paint(scores[name],t,name==='Wind'?1:0,k);return c.toDataURL('image/jpeg',.975).split(',')[1];
 },{name,t,k,w}),'base64');
 const zero=await capture('Thunder',0,2,640),last=await capture('Wind',data.Wind.frames/data.Wind.sample_rate,3,640);
 if(!zero.equals(last))throw Error('Boundary mismatch');
 await writeFile(path.join(out,'hinge.jpg'),zero);
 if(!process.argv[2]){
 for(let i=0;i<12;i++){
 const name=i<6?'Thunder':'Wind',k=i%6+1;
 await writeFile(path.join(out,'study'+i+'.jpg'),await capture(name,i<6?[60,62.94,183,184.38,165.9,166.8][i]:[76.8,74,84,249.9,253.8,31.4][i-6],k,640));
 }
 }else{
 for(let spec of process.argv.slice(2)){
 const [name,start,k,len,width='1920']=spec.split(',');
 const prefix=name+'-'+start;
 const file=path.join(out,prefix+'.mp4');
 const total=24*Number(len);
 const ff=spawn('ffmpeg',['-n','-v','error','-f','image2pipe','-c:v','mjpeg','-framerate','24','-i','pipe:0','-ss',start,'-t',len,'-i',path.join(input,name==='Thunder'?'03_The_First_Knock_Transformed.wav':'04_The_Long_Reply_Transformed.wav'),'-map','0:v','-map','1:a','-c:v','libx264','-crf','16','-preset','fast','-pix_fmt','yuv420p','-c:a','aac','-b:a','256k','-movflags','+faststart',file],{stdio:['pipe','inherit','inherit']});
 const done=once(ff,'exit');
 for(let i=0;i<total;i++){
 const frame=await capture(name,Number(start)+i/24,Number(k),Number(width));
 if(!ff.stdin.write(frame))await once(ff.stdin,'drain');
 if(i%96===0)console.log(prefix,i,total);
 }
 ff.stdin.end();if((await done)[0])throw Error('encode');
 console.log(execFileSync('ffprobe',['-v','error','-show_entries','stream=duration,nb_frames,width,height',file]).toString());
 }
 }
}finally{await browser.close();}
