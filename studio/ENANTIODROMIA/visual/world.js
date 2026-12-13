async function makeWorld(canvas,src){
 const gl=canvas.getContext('webgl2',{alpha:false,antialias:false,preserveDrawingBuffer:true});
 if(!gl||!gl.getExtension('EXT_color_buffer_float')||!gl.getExtension('EXT_float_blend')) throw Error('WebGL2 float blending unavailable');
 function program(v,f){
  let p=gl.createProgram();
  for(let [type,file] of [[gl.VERTEX_SHADER,v],[gl.FRAGMENT_SHADER,f]]){
   let s=gl.createShader(type);gl.shaderSource(s,src[file]);gl.compileShader(s);
   if(!gl.getShaderParameter(s,gl.COMPILE_STATUS))throw Error(file+gl.getShaderInfoLog(s));
   gl.attachShader(p,s);
  }
  gl.linkProgram(p);if(!gl.getProgramParameter(p,gl.LINK_STATUS))throw Error(gl.getProgramInfoLog(p));return p;
 }
 const grains=program('matter.vert','matter.frag'),finish=program('screen.vert','light.frag');
 const tex=gl.createTexture(),fb=gl.createFramebuffer();
 let w,h;
 function paint(data,t,style=0,seed=1,count=1100000){
  if(w!==canvas.width||h!==canvas.height){
   w=canvas.width;h=canvas.height;
   gl.viewport(0,0,w,h);gl.bindTexture(gl.TEXTURE_2D,tex);
   gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA16F,w,h,0,gl.RGBA,gl.HALF_FLOAT,null);
   for(let k of [gl.TEXTURE_WRAP_S,gl.TEXTURE_WRAP_T])gl.texParameteri(gl.TEXTURE_2D,k,gl.CLAMP_TO_EDGE);
   gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR_MIPMAP_LINEAR);
   gl.bindFramebuffer(gl.FRAMEBUFFER,fb);
   gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.COLOR_ATTACHMENT0,gl.TEXTURE_2D,tex,0);
   if(gl.checkFramebufferStatus(gl.FRAMEBUFFER)!==gl.FRAMEBUFFER_COMPLETE)throw Error('Incomplete HDR buffer');
  }
  const {bar_zero,bpm,controls,events,sample_rate}=data;
  const bar=(t-bar_zero)*bpm/240, pts=controls.arcs;
  let i=1;while(i<pts.length-1&&bar>pts[i][0])i++;
  const [l,a]=pts[i-1],[r,b]=pts[i],x=Math.min(1,Math.max(0,(bar-l)/(r-l)));
  let field=a+(b-a)*x*x*(3-2*x),vocal=0,hit=0,turn=0,order=0;
  for(let e of events){
   let age=t-e.sample/sample_rate,d=e.frames/sample_rate;
   if(age<0||age>d)continue;
   if(e.instrument==='Phase return'){
    const u=.5-.5*Math.cos(Math.PI*age/d);
    field=controls.direction===1?1-u:u;
    turn=Math.sin(Math.PI*age/d);
    // Same relative phases as turning.py. The common 261.626 Hz carrier cancels.
    let re=0,im=0;
    for(let j=-4;j<=4;j++){
     const phase=2*Math.PI*field*(j*.117+.44*j*(age-(controls.direction===1?d:0))+.18*Math.sin(3*age+j));
     re+=Math.cos(phase);im+=Math.sin(phase);
    }
    order=Math.hypot(re,im)/9;
   }
   if(e.instrument==='Chant'||e.instrument==='FluidVoice')vocal+=Math.sin(Math.PI*age/d);
   if(e.instrument==='Organism')hit+=Math.min(1,age/.06)*Math.exp(-age/.31);
  }
  function use(p){
   gl.useProgram(p);
   for(let [k,z] of Object.entries({t,style,seed,field,vocal,hit,turn,order,count,dir:controls.direction}))
    gl.uniform1f(gl.getUniformLocation(p,k),z);
   gl.uniform2f(gl.getUniformLocation(p,'size'),w,h);
  }
  gl.bindFramebuffer(gl.FRAMEBUFFER,fb);gl.clearColor(0,0,0,0);gl.clear(gl.COLOR_BUFFER_BIT);
  gl.enable(gl.BLEND);gl.blendFunc(gl.ONE,gl.ONE);use(grains);gl.drawArrays(gl.POINTS,0,count);
  gl.disable(gl.BLEND);gl.bindFramebuffer(gl.FRAMEBUFFER,null);gl.bindTexture(gl.TEXTURE_2D,tex);
  gl.generateMipmap(gl.TEXTURE_2D);use(finish);gl.drawArrays(gl.TRIANGLES,0,3);
  return field;
 }
 return paint;
}
