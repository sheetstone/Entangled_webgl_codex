import {chromium} from 'playwright';
import assert from 'node:assert/strict';
const browser=await chromium.launch({args:['--use-gl=angle','--use-angle=metal','--ignore-gpu-blocklist']});
try{
 const page=await browser.newPage({viewport:{width:1280,height:800}});
 const errors=[];
 page.on('pageerror',e=>errors.push(String(e)));page.on('console',m=>{if(m.type()==='error'){console.log(m.text());errors.push(m.text())}});
 page.setDefaultTimeout(8000);
 await page.goto(process.env.URL||'http://127.0.0.1:5188/');
 await page.waitForFunction(()=>document.querySelector('canvas:not([hidden])')&&document.querySelector('output').textContent===''&&document.querySelector('audio').duration>2073);
 const keys=['Sky','Ground','Thunder','Wind','Water','Fire','Mountain','Lake'];
 const scene=async key=>{
  await page.waitForFunction(k=>document.querySelector('main').dataset.scene===k,key);
  const size=await page.evaluate(()=>document.querySelector('canvas:not([hidden])').toDataURL().length);
  assert(size>50000,key+' empty');console.log(key,size)
 };
 await page.screenshot({path:'exports/youtube01/player.png'});
 await page.evaluate(()=>document.querySelector('audio').muted=true);
 for(let i=0;i<8;i++){
  await page.selectOption('#track',String(i));await scene(keys[i]);
 }
 await page.selectOption('#track','0');
 await page.click('#play');
 for(let i of [4,1,3,7,0]){await page.selectOption('#mode',String(i));await scene(keys[i]);}
 assert(await page.evaluate(()=>document.querySelector('audio').currentTime>0&&!document.querySelector('audio').paused));
 await page.selectOption('#mode','auto');
 await page.selectOption('#quality','1080');
 const cuts=await page.evaluate(async()=>await (await fetch('/plan.json')).json());
 for(let i=1;i<8;i++){
  await page.evaluate(t=>document.querySelector('audio').currentTime=t-.42,cuts[i].start/48000);
  await scene(keys[i-1]);await scene(keys[i]);
 }
 await page.mouse.move(620,480);await page.click('#loop');
 await page.evaluate(()=>document.querySelector('audio').currentTime=2073.4);
 await scene('Lake');await scene('Sky');await page.click('#play');
 assert.equal(await page.locator('canvas:not([hidden])').getAttribute('width'),'1920');
 await page.setViewportSize({width:390,height:844});
 await page.screenshot({path:'exports/youtube01/player-mobile.png'});
 assert.deepEqual(errors,[]);
}finally{await browser.close()}
