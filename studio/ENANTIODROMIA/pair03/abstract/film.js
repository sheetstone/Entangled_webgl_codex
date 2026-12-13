const shots=[['Water',235.0386666667,24],['Fire',0,24]];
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
 if(!g?.getExtension('EXT_color_buffer_float'))throw Error('Need half float targets');
 function program(v,f){
  const p=g.createProgram();
  for(const [type,key] of [[g.VERTEX_SHADER,v],[g.FRAGMENT_SHADER,f]]){
   let s=g.createShader(type);g.shaderSource(s,src[key]);g.compileShader(s);
   if(!g.getShaderParameter(s,g.COMPILE_STATUS))throw Error(g.getShaderInfoLog(s));
   g.attachShader(p,s);
  }
  g.linkProgram(p);if(!g.getProgramParameter(p,g.LINK_STATUS))throw Error(g.getProgramInfoLog(p));
  return p;
 }
 const veil=program('veil.vert','veil.frag'),light=program('screen.vert','light.frag');
 const tex=g.createTexture(),fb=g.createFramebuffer();
 g.bindTexture(g.TEXTURE_2D,tex);
 for(const k of [g.TEXTURE_WRAP_S,g.TEXTURE_WRAP_T])g.texParameteri(g.TEXTURE_2D,k,g.CLAMP_TO_EDGE);
 g.texParameteri(g.TEXTURE_2D,g.TEXTURE_MIN_FILTER,g.LINEAR_MIPMAP_LINEAR);
 let width=0;
 return function paint(t){
  let {width:w,height:h}=canvas;
  g.viewport(0,0,w,h);g.bindFramebuffer(g.FRAMEBUFFER,fb);
  if(w!==width){
   g.texImage2D(g.TEXTURE_2D,0,g.RGBA16F,w,h,0,g.RGBA,g.HALF_FLOAT,null);
   g.framebufferTexture2D(g.FRAMEBUFFER,g.COLOR_ATTACHMENT0,g.TEXTURE_2D,tex,0);
   if(g.checkFramebufferStatus(g.FRAMEBUFFER)!==g.FRAMEBUFFER_COMPLETE)throw Error('incomplete');
   width=w;
  }
  g.clear(g.COLOR_BUFFER_BIT);g.enable(g.BLEND);g.blendFunc(g.ONE,g.ONE);
  g.useProgram(veil);
  for(const [k,v] of Object.entries({t,h,...frameData(scores,t)}))g.uniform1f(g.getUniformLocation(veil,k),v);
  g.drawArrays(g.POINTS,0,512*2048);
  g.bindFramebuffer(g.FRAMEBUFFER,null);g.generateMipmap(g.TEXTURE_2D);
  g.disable(g.BLEND);g.useProgram(light);g.uniform1f(g.getUniformLocation(light,'t'),t);
  g.drawArrays(g.TRIANGLES,0,3);
 };
}
