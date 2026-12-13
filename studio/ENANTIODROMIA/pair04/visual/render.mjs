import {chromium} from 'playwright';
import {readFile,writeFile,mkdir} from 'node:fs/promises';
import {spawn,execFileSync} from 'node:child_process';
import {once} from 'node:events';
import {fileURLToPath} from 'node:url';
import path from 'node:path';
const root=fileURLToPath(new URL('../',import.meta.url)),input=path.join(root,'exports/full01'),out=path.join(root,'exports/still01');
await mkdir(out,{recursive:true});
const read=name=>readFile(path.join(root,'visual',name),'utf8');
const src={};for(let f of ['screen.vert','light.frag','matter.vert','matter.frag','strata.glsl','fold.glsl'])src[f]=await read(f.endsWith('.glsl')?f:'../../visual/'+f);
const browser=await chromium.launch({args:['--use-gl=angle','--use-angle=metal','--ignore-gpu-blocklist']});
try{
 const page=await browser.newPage();
 await page.setContent('<canvas></canvas>');
 for(const f of ['return.js','../../visual/world.js'])await page.addScriptTag({content:await read(f)});
 const data={};for(let name of ['Mountain','Lake'])data[name]=JSON.parse(await readFile(path.join(input,name+'_timeline.json')));
 const first=path.join(root,'../exports/turning01');
 data.Sky=JSON.parse(await readFile(path.join(first,'Sky_timeline.json')));
 const cuts=await page.evaluate(async({src,data})=>{window.c=document.querySelector('canvas');c.width=1920;c.height=1080;
 window.paint=await film(c,src,data);
 const ref=document.createElement('canvas');ref.width=1920;ref.height=1080;
 const sky=await makeWorld(ref,src);
 for(let a of [0,2]){
   sky(data.Sky,a,0,1,1850000);paint(56+a);
   if(ref.toDataURL()!==c.toDataURL())throw Error('Sky mismatch at '+a);
 }
 console.log('Sky matched');return shots},{src,data});
 const capture=async(t,w)=>Buffer.from(await page.evaluate(({t,w})=>{
  if(c.width!==w){c.width=w;c.height=w*9/16;}
  paint(t);return c.toDataURL('image/jpeg',.968).split(',')[1];
 },{t,w}),'base64');
 if(process.argv[2]!=='film'){
  for(let t of [2,7,12,15,19,22,24,27,30,34,39,43,47,50,53,56])await writeFile(path.join(out,t+'.jpg'),await capture(t,960));
 }else{
  const silent=path.join(out,'silent.mp4');
  const ff=spawn('ffmpeg',['-loglevel','error','-y','-f','image2pipe','-framerate','24','-vcodec','mjpeg','-i','-','-pix_fmt','yuv420p','-c:v','libx264','-preset','fast','-crf','17',silent],{stdio:['pipe','ignore','inherit']});
  const done=once(ff,'exit');
  for(let i=0;i<62*24;i++){
   if(!ff.stdin.write(await capture(i/24,1920)))await once(ff.stdin,'drain');
   if(i%120===0)console.log(i/24);
  }
  ff.stdin.end();if((await done)[0])throw Error('encode failed');
  let args=['-y','-loglevel','error','-i',silent],filters=[],streams='';
  cuts.forEach(([name,at,len],i)=>{
   args.push('-ss',String(at),'-t',String(len),'-i',name==='Sky'?path.join(first,'Sky_Turning.wav'):path.join(input,(name==='Mountain'?'07_One_Stone_Higher':'08_How_Far_a_Stone_Can_Dance')+'_Transformed.wav'));
   filters.push('['+(i+1)+':a]asetpts=PTS-STARTPTS'+(i===0?',afade=in:d=0.25,afade=out:st=23.92:d=0.08':i===1?',afade=in:d=0.08':'')+(i===2?',afade=out:st=5:d=1':'')+'[a'+i+']');
   streams+='[a'+i+']';
  });
  execFileSync('ffmpeg',[...args,'-filter_complex',filters.join(';')+';'+streams+'concat=n='+cuts.length+':v=0:a=1[a]','-map','0:v','-map','[a]','-c:v','copy','-c:a','aac','-b:a','256k','-movflags','+faststart',path.join(out,'One-Blue-Stone.mp4')]);
 }
}finally{await browser.close()}
