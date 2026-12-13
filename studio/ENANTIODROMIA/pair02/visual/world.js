// Evaluate the room score at an absolute sample. A seek and a sequential render agree.
function state(data,t){
 const {sample_rate:rate,bpm,bar_zero,score,events}=data;
 const bar=(t-bar_zero)*bpm/240, pts=score.arcs;
 let i=1;while(i<pts.length-1&&bar>pts[i][0])i++;
 const [l,a]=pts[i-1],[r,b]=pts[i],x=Math.min(1,Math.max(0,(bar-l)/(r-l)));
 let air=a+(b-a)*x*x*(3-2*x),age=20,voice=0,exchange=0,breath=0;
 const nodes=[0,0,0,0], waves=[0,0,0,0];
 for(const e of events){
  const u=t-e.sample/rate;
  if(e.instrument==='Knock'&&u>=-1.25&&u<age)age=u;
  if(u<0||u>7)continue;
  if(e.instrument==='FluidVoice'&&u<e.duration)voice+=Math.sin(Math.PI*u/e.duration);
  if(e.instrument==='Exchange'&&u<e.duration)exchange+=Math.sin(Math.PI*u/e.duration);
  const noise=e.noise||e,at=t-(e.air_sample??e.sample)/rate;
  if((e.noise||e.instrument==='Air')&&at>=0&&at<noise.duration)
    breath+=Math.sin(Math.PI*at/noise.duration)**1.6;
  if(e.transfers)for(const [key,delay,amp] of e.transfers){
    const v=u-delay/rate;
    if(v<0)continue;
    const q=amp*Math.exp(-1.7*v)*(1-Math.exp(-18*v));
    nodes[key]+=q;
    waves[key]+=q*Math.sin(v*6.283185*e.frequencies[key]/196);
  }
 }
 return {air,age,voice,exchange,breath,nodes,waves};
}
async function makeWorld(canvas,src){
 const g=canvas.getContext('webgl2',{alpha:false,antialias:true,preserveDrawingBuffer:true});
 if(!g||!g.getExtension('EXT_color_buffer_float'))throw Error('WebGL2 HDR required');
 function program(v,f){
  const p=g.createProgram();
  for(const [type,file] of [[g.VERTEX_SHADER,v],[g.FRAGMENT_SHADER,f]]){
   const s=g.createShader(type);g.shaderSource(s,src[file]);g.compileShader(s);
   if(!g.getShaderParameter(s,g.COMPILE_STATUS))throw Error(file+g.getShaderInfoLog(s));
   g.attachShader(p,s);
  }
  g.linkProgram(p);if(!g.getProgramParameter(p,g.LINK_STATUS))throw Error(g.getProgramInfoLog(p));return p;
 }
 const drift=program('eddies.vert','eddies.frag');
 const mesh=program('strata.vert','surface.frag'),post=program('screen.vert','light.frag');
 const tex=g.createTexture(),fb=g.createFramebuffer(),depth=g.createRenderbuffer();
 let w,h;
 const nx=768,ny=512,ix=new Uint32Array((2*(nx+1)+1)*ny);
 let k=0;
 for(let j=0;j<ny;j++){
   for(let i=0;i<=nx;i++){ix[k++]=j*(nx+1)+i;ix[k++]=(j+1)*(nx+1)+i}
   ix[k++]=0xffffffff;
 }
 g.bindBuffer(g.ELEMENT_ARRAY_BUFFER,g.createBuffer());g.bufferData(g.ELEMENT_ARRAY_BUFFER,ix,g.STATIC_DRAW);
 return (score,t,wind,seed)=>{
  if(w!==canvas.width||h!==canvas.height){
   w=canvas.width;h=canvas.height;g.viewport(0,0,w,h);g.bindTexture(g.TEXTURE_2D,tex);
   g.texImage2D(g.TEXTURE_2D,0,g.RGBA16F,w,h,0,g.RGBA,g.HALF_FLOAT,null);
   for(const s of [g.TEXTURE_WRAP_S,g.TEXTURE_WRAP_T])g.texParameteri(g.TEXTURE_2D,s,g.CLAMP_TO_EDGE);
   g.texParameteri(g.TEXTURE_2D,g.TEXTURE_MIN_FILTER,g.LINEAR_MIPMAP_LINEAR);
   g.bindFramebuffer(g.FRAMEBUFFER,fb);g.framebufferTexture2D(g.FRAMEBUFFER,g.COLOR_ATTACHMENT0,g.TEXTURE_2D,tex,0);
   g.bindRenderbuffer(g.RENDERBUFFER,depth);g.renderbufferStorage(g.RENDERBUFFER,g.DEPTH_COMPONENT24,w,h);
   g.framebufferRenderbuffer(g.FRAMEBUFFER,g.DEPTH_ATTACHMENT,g.RENDERBUFFER,depth);
   if(g.checkFramebufferStatus(g.FRAMEBUFFER)!==g.FRAMEBUFFER_COMPLETE)throw Error('incomplete HDR');
  }
  const {nodes,waves,...values}=state(score,t);
  const hinge=wind?t-score.frames/score.sample_rate:t;
  function use(p){
   g.useProgram(p);
   const loc=s=>g.getUniformLocation(p,s);
   for(const [key,value] of Object.entries({...values,t,seed,wind,hinge}))g.uniform1f(loc(key),value);
   g.uniform2f(loc('size'),w,h);g.uniform2f(loc('grid'),nx,ny);
   g.uniform4fv(loc('nodes'),nodes);g.uniform4fv(loc('waves'),waves);
  }
  g.bindFramebuffer(g.FRAMEBUFFER,fb);g.enable(g.DEPTH_TEST);
  g.clearColor(0,0,0,0);g.clear(g.COLOR_BUFFER_BIT|g.DEPTH_BUFFER_BIT);use(mesh);
  g.drawElements(g.TRIANGLE_STRIP,ix.length,g.UNSIGNED_INT,0);
  g.bindFramebuffer(g.FRAMEBUFFER,null);g.disable(g.DEPTH_TEST);
  g.bindTexture(g.TEXTURE_2D,tex);g.generateMipmap(g.TEXTURE_2D);
  use(post);g.drawArrays(g.TRIANGLES,0,3);
  use(drift);
  g.enable(g.BLEND);g.blendFunc(g.SRC_ALPHA,g.ONE_MINUS_SRC_ALPHA);
  const threads=g.getUniformLocation(drift,'threads');
  g.uniform1f(threads,0);g.drawArrays(g.POINTS,0,wind?2400:9400);
  if(wind){
   g.uniform1f(threads,1);
   for(let j=0;j<36;j++)g.drawArrays(g.LINE_STRIP,j*1536,1536);
  }
  g.disable(g.BLEND);
  return values;
 };
}
