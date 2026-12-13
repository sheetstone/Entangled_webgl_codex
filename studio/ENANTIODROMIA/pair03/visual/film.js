const shots=[['Water',56,18],['Water',243.0386666667,16],['Fire',0,11],['Fire',121,15],['Fire',245.0386666667,14]];
const captions=[
 [1,6,'父亲留给我一只玻璃杯。'],
 [9,15,'我把它举向太阳，花园就倒了过来。'],
 [19,24,'水喝完了。'],
 [25,29,'杯脚里，还留着一颗气泡。'],
 [29.5,33.7,'那是谁的呼吸？'],
 [35,38,'我的。'],
 [39,44.5,'那晚下着雪，我在炉前吹玻璃。'],
 [47,53,'我吹出一个空心，刚好盛下一杯水。'],
 [54,59,'有一小口气，没能逃出去。'],
 [62,67,'我想，有一天你会把它举向太阳。'],
 [68,73,'那时，我也能再看一眼花园。']
];
function frameData(scores,time){
 let local=time,idx=0;
 while(idx<shots.length-1&&local>=shots[idx][2])local-=shots[idx++][2];
 const [key,start]=shots[idx],score=scores[key],at=start+local;
 let ring=0,ray=0,bubble=0,song=0;
 for(let e of score.events){
   const v=at-e.sample/score.sample_rate;
   if(v<0||v>e.frames/score.sample_rate)continue;
   const env=Math.sin(Math.PI*v*score.sample_rate/e.frames);
   if(e.instrument==='Rim')ring+=Math.exp(-4*v)*(1-Math.exp(-24*v));
   if(e.instrument==='Vowels')song+=env;
   if(e.instrument==='Bubble')bubble+=env;
   for(const z of e.rays||[]){
    const d=v-z.offset/score.sample_rate;
    if(d>0)ray+=z.amplitude*Math.exp(-d*4)*Math.min(1,d*12);
   }
 }
 const bar=(at-score.bar_zero)*score.bpm/240;
 const pts=score.score.arcs;
 let i=1;while(i<pts.length-1&&bar>pts[i][0])i++;
 let [l,a]=pts[i-1],[r,b]=pts[i],u=Math.max(0,Math.min(1,(bar-l)/(r-l)));
 return {ring,ray,bubble,song,heat:a+(b-a)*u*u*(3-2*u)};
}
function makeFilm(canvas,src,scores){
 const g=canvas.getContext('webgl2',{alpha:false,antialias:false,preserveDrawingBuffer:true});
 const p=g.createProgram();
 for(let [type,key] of [[g.VERTEX_SHADER,'screen.vert'],[g.FRAGMENT_SHADER,'glass.frag']]){
  let s=g.createShader(type);g.shaderSource(s,src[key]);g.compileShader(s);
  if(!g.getShaderParameter(s,g.COMPILE_STATUS))throw Error(g.getShaderInfoLog(s));
  g.attachShader(p,s);
 }
 g.linkProgram(p);if(!g.getProgramParameter(p,g.LINK_STATUS))throw Error(g.getProgramInfoLog(p));g.useProgram(p);
 const loc=k=>g.getUniformLocation(p,k);
 g.pixelStorei(g.UNPACK_FLIP_Y_WEBGL,true);
 function texture(q,i,name){
  g.activeTexture(g.TEXTURE0+i);g.bindTexture(g.TEXTURE_2D,g.createTexture());
  for(let k of [g.TEXTURE_WRAP_S,g.TEXTURE_WRAP_T])g.texParameteri(g.TEXTURE_2D,k,g.CLAMP_TO_EDGE);
  g.texParameteri(g.TEXTURE_2D,g.TEXTURE_MIN_FILTER,g.LINEAR_MIPMAP_LINEAR);
  g.texImage2D(g.TEXTURE_2D,0,g.RGBA,g.RGBA,g.UNSIGNED_BYTE,q);g.generateMipmap(g.TEXTURE_2D);g.uniform1i(loc(name),i);
 }
 plates().forEach((q,i)=>texture(q,i,['garden','child','shop','father'][i]));
 const page=document.createElement('canvas');page.width=1920;page.height=96*captions.length;
 const c=page.getContext('2d');c.textAlign='center';c.textBaseline='middle';c.fillStyle='#fff2d9';c.font='38px "Songti SC","STSong","PingFang SC",serif';
 captions.forEach((s,i)=>c.fillText([...s[2]].join('\u2009'),960,48+i*96));
 texture(page,4,'words');
 return function paint(t,sub=true){
  g.viewport(0,0,canvas.width,canvas.height);g.uniform2f(loc('size'),canvas.width,canvas.height);
  for(const [k,v] of Object.entries({t,...frameData(scores,t)}))g.uniform1f(loc(k),v);
  const i=captions.findIndex(([a,b])=>t>=a&&t<b);
  const opacity=i<0||!sub?0:Math.min(1,3*(t-captions[i][0]),3*(captions[i][1]-t));
  g.uniform3f(loc('caption'),i,opacity,captions.length);
  g.drawArrays(g.TRIANGLES,0,3);
 };
}
