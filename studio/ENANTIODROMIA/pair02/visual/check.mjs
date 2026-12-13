import {chromium} from 'playwright';
import {server} from './serve.mjs';
const b=await chromium.launch({args:['--use-gl=angle','--use-angle=metal','--ignore-gpu-blocklist']});
try{
 const p=await b.newPage();
 p.on('pageerror',console.error);
 await p.goto('http://127.0.0.1:'+server.address().port+'/visual/index.html');
 for(const [name,index] of [['Thunder',0],['Wind',1]]){
  await p.selectOption('#track',name);
  await p.waitForFunction(n=>document.querySelector('audio').currentTime>(n==='Wind'?72:161)&&document.querySelector('audio').currentTime<(n==='Wind'?74:163)&&document.querySelector('output').textContent.includes('AIR'),name,{timeout:9000});
  await p.selectOption('#seed',{index:2});await p.click('#two');
  await p.waitForFunction(()=>document.querySelector('audio').currentTime>200);
  console.log(name,await p.evaluate(()=>[document.querySelector('audio').currentTime,document.querySelector('canvas').getContext('webgl2').getError()]));
 }
}finally{await b.close();server.close()}
