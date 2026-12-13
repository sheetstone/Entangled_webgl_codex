import {server} from './serve.mjs';
import {chromium} from 'playwright';
const browser=await chromium.launch({args:['--use-gl=angle','--use-angle=metal','--ignore-gpu-blocklist']});
try{
 const page=await browser.newPage();
 page.on('pageerror',e=>console.log(e));page.on('response',r=>{if(r.status()>=400)console.log(r.url(),r.status())});
 await page.goto('http://127.0.0.1:'+server.address().port+'/pair04/visual/index.html');
 await page.waitForFunction(()=>document.querySelector('#state').textContent.length>0||document.querySelector('output').textContent.length>0,null,{timeout:8000});
 console.log(await page.evaluate(()=>[document.querySelector('output').textContent,document.querySelector('audio').duration,document.querySelector('audio').error?.message]));
 for(let i of [0,2,4]){
  await page.locator('button').nth(i).click();
  await page.waitForTimeout(500);
  console.log(await page.evaluate(()=>[document.querySelector('#state').textContent,document.querySelector('audio').currentTime,document.querySelector('canvas').toDataURL().length]));
 }
}finally{await browser.close();server.close()}
