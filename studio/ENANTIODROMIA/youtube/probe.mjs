import {chromium} from 'playwright';
let b=await chromium.launch({args:['--use-gl=angle','--use-angle=metal','--ignore-gpu-blocklist']});
let p=await b.newPage();await p.route('http://localhost/**',r=>r.fulfill({contentType:'text/html',body:'<canvas></canvas>'}));await p.goto('http://localhost/');
console.log(await p.evaluate(async()=>{let a=[];for(let codec of ['avc1.640028','avc1.4D4028','vp09.00.41.08'])for(let hardwareAcceleration of ['prefer-hardware','no-preference'])a.push([codec,hardwareAcceleration,(await VideoEncoder.isConfigSupported({codec,hardwareAcceleration,width:1920,height:1080,bitrate:16000000,framerate:30,avc:{format:'annexb'}})).supported]);return a}));await b.close();
