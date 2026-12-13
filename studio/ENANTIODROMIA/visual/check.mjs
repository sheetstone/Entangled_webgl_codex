import {chromium} from 'playwright';
import {server} from './serve.mjs';
const b=await chromium.launch({args:['--use-gl=angle','--use-angle=metal','--ignore-gpu-blocklist']});
try{
 const p=await b.newPage();
 p.on('pageerror',console.error);
 await p.goto('http://127.0.0.1:'+server.address().port+'/visual/index.html');
 for(const [name,index] of [['Sky',0],['Ground',1]]){
  await p.selectOption('#track',name);
  await p.waitForFunction(n=>document.querySelector('audio').currentTime>(n==='Ground'?70:130)&&document.querySelector('audio').currentTime<(n==='Ground'?80:140)&&document.querySelector('output').textContent.includes('FIELD'),name,{timeout:9000});
  await p.selectOption('#form',{index:2});await p.click('#two');
  await p.waitForFunction(()=>document.querySelector('audio').currentTime>200);
  console.log(name,await p.evaluate(()=>[document.querySelector('audio').currentTime,document.querySelector('canvas').getContext('webgl2').getError()]));
 }
}finally{await b.close();server.close()}
