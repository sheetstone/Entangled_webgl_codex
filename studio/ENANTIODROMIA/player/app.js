const $=s=>document.querySelector(s);
const art=$('#art'),stage=$('#stage'),mode=$('#mode'),track=$('#track'),quality=$('#quality'),seek=$('#seek'),status=$('output');
let media=$('audio');
const icons={
 prev:'<path d="M5 4v16M20 5 9 12l11 7Z" fill="currentColor"/>',
 next:'<path d="M19 4v16M4 5l11 7-11 7Z" fill="currentColor"/>',
 play:'<path fill="currentColor" d="M6 3 21 12 6 21Z"/>',
 pause:'<path stroke-width="4" d="M8 4v16M16 4v16"/>',
 loop:'<path d="m14 2 4 4-4 4M18 6H7a5 5 0 0 0-5 5v2m8 9-4-4 4-4m-4 4h11a5 5 0 0 0 5-5v-2"/>',
 sound:'<path d="M3 9h4l5-5v16l-5-5H3ZM16 8q4 4 0 8M19 5q7 7 0 14"/>',
 mute:'<path d="M3 9h4l5-5v16l-5-5H3ZM16 9l6 6m0-6-6 6"/>',
 full:'<path d="M3 9V3h6m6 0h6v6m0 6v6h-6m-6 0H3v-6"/>'
};
function icon(id,name=id){$('#'+id).innerHTML='<svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round" stroke-linecap="round">'+icons[name]+'</svg>'}
for(const id of ['prev','play','next','loop','sound','full'])icon(id);
const cn='乾坤震巽坎離艮兌',trigrams='☰☷☳☴☵☲☶☱',pairs=['返','叩与应','一息之隙','蓝石归天'];
const format=t=>[Math.floor(t/60),Math.floor(t%60)].map(x=>String(x).padStart(2,'0')).join(':');
async function json(path){const r=await fetch(path);if(!r.ok)throw Error(path);return r.json()}
async function start(){
 const plan=await json('/plan.json');
 const duration=plan.reduce((s,v)=>s+v.length,0)/48000;
 const index=()=>plan.findLastIndex(v=>v.start<=media.currentTime*48000+.5);
 const views=[],bars=[];
 for(const [i,v] of plan.entries()){
  track.add(new Option('0'+(i+1)+'  '+cn[i]+' · '+v.title,i));
  mode.add(new Option(trigrams[i]+'  '+cn[i]+' · '+v.key,i));
  const bar=document.createElement('i');bar.style.flex=v.length+' 1 0px';bars.push(bar);$('#bars').append(bar);
 }
 seek.max=duration;$('#total').textContent='/ '+format(Math.round(duration));
 let last='',fallback=false;
 function update(){
  const time=media.currentTime;
  const i=Math.max(0,index()),song=plan[i],j=mode.value==='auto'?i:Number(mode.value),group=j>>1;
  const seconds=Math.min(song.length/48000,Math.max(0,time-song.start/48000));
  const at=seconds*plan[j].length/song.length;
  const key=[i,j,quality.value,Math.floor(time*30)].join('/');
  if(last===key)return;
  last=key;
  if(track.value!==String(i))track.value=String(i);
  $('#chapter').textContent='0'+(i+1)+'  /  08　'+trigrams[i]+' '+cn[i];
  $('h1').textContent=song.title;
  $('#scene').textContent=fallback?'成片回放':pairs[group]+'　·　'+cn[j];
  $('#elapsed').textContent=format(media.ended?Math.round(duration):time);
  seek.value=time;
  seek.setAttribute('aria-valuetext',format(time)+' '+song.title);
  bars.forEach((b,k)=>{
   b.style.setProperty('--pct',(k<i?100:k>i?0:100*seconds/(song.length/48000))+'%');
   b.classList.toggle('current',k===i);
  });
  if(fallback||!views[group])return;
  const {c,draw}=views[group];
  views.forEach((v,k)=>v.c.hidden=k!==group);
  const h=Number(quality.value);
  if(c.height!==h){c.height=h;c.width=h*16/9}
  const count=h===1080?1850000:850000;
  if(group===0)draw(scores[plan[j].key],at,j,j+1,count);
  else if(group===1)draw(scores[plan[j].key],at,j-2,j===2?4:3);
  else draw(at+(j%2?plan[j-1].length/48000:0),count);
  stage.dataset.scene=plan[j].key;
 }
 let timer;
 function wake(){
  stage.classList.remove('quiet');clearTimeout(timer);
  if(!media.paused)timer=setTimeout(()=>{if(!$('select:focus,input:active'))stage.classList.add('quiet')},3500);
 }
 function bind(){
  media.onplay=()=>{icon('play','pause');$('#play').setAttribute('aria-label','暂停');wake()};
  media.onpause=()=>{icon('play');$('#play').setAttribute('aria-label','播放');wake()};
  media.onerror=()=>status.textContent='无法加载本地音轨，请检查 exports/youtube01。';
 }
 function backup(e){
  console.error(e);if(fallback)return;
  fallback=true;
  const position=media.currentTime,running=!media.paused,old=media;
  old.pause();media=document.createElement('video');media.playsInline=true;
  media.volume=old.volume;media.muted=old.muted;media.loop=old.loop;
  media.src='/album.mp4';art.replaceChildren(media);bind();
  media.currentTime=position;
  mode.value='auto';mode.disabled=true;quality.disabled=true;quality.value='1080';
  status.textContent='实时 WebGL2 不可用，已切换到原版视频。';
  setTimeout(()=>{if(!media.error)status.textContent=''},4500);
  if(running)media.play().catch(showError);
  last='';
 }
 function showError(e){status.textContent=e.message}
 function toggle(){if(media.paused)media.play().catch(showError);else media.pause()}
 function jump(n){media.currentTime=plan[(n+8)%8].start/48000;wake()}
 function fullscreen(){(document.fullscreenElement?document.exitFullscreen():stage.requestFullscreen()).catch(showError)}
 bind();
 $('#play').onclick=toggle;
 $('#prev').onclick=()=>jump(index()-1);$('#next').onclick=()=>jump(index()+1);
 $('#full').onclick=fullscreen;art.ondblclick=fullscreen;
 art.onclick=()=>{if(media.paused)toggle()};
 $('#loop').onclick=()=>{$('#loop').setAttribute('aria-pressed',String(media.loop=!media.loop))};
 $('#sound').onclick=()=>{media.muted=!media.muted;icon('sound',media.muted?'mute':'sound')};
 $('#volume').oninput=e=>{media.volume=Number(e.target.value);media.muted=media.volume===0;icon('sound',media.muted?'mute':'sound')};
 track.onchange=()=>{jump(Number(track.value));track.blur()};
 mode.onchange=()=>{mode.blur();wake()};quality.onchange=()=>{quality.blur();wake()};
 seek.oninput=()=>{media.currentTime=Number(seek.value);wake()};
 document.onpointermove=wake;document.onpointerdown=wake;document.addEventListener('touchstart',wake,{passive:true});
 document.onkeydown=e=>{
  wake();
  if(e.target.matches('select,input')||e.metaKey||e.ctrlKey||e.altKey)return;
  if(e.code==='Space'){e.preventDefault();toggle()}
  if(e.key.toLowerCase()==='f')fullscreen();
  if(e.key==='ArrowLeft'||e.key==='ArrowRight')media.currentTime=Math.min(duration,Math.max(0,media.currentTime+(e.key==='ArrowLeft'?-5:5)));
 };
 const scores={};
 function loop(){try{update()}catch(e){backup(e)}requestAnimationFrame(loop)}
 loop();
 try{
  await Promise.all(plan.map(async v=>scores[v.key]=await json('/'+v.key+'.json')));
  for(let g=0;g<4;g++){
   const c=document.createElement('canvas');c.hidden=true;art.append(c);
   const {init}=await import('/engine'+g+'.js');
   const draw=await init(c,scores);
   c.addEventListener('webglcontextlost',()=>backup(Error('WebGL context lost')));
   views.push({c,draw});last='';
  }
  if(!fallback)status.textContent='';
 }catch(e){backup(e)}
}
start().catch(e=>{$('output').textContent='无法加载专辑计划。'+e.message;console.error(e)});
