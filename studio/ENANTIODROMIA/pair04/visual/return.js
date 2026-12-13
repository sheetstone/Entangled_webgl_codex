async function makeReturn(canvas,src){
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
 function paint(data,t,style=0,seed=1,count=1100000,scene=null){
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
   if(scene&&p===grains){
    gl.uniform4fv(gl.getUniformLocation(p,"orbit"),scene.orbit);
    gl.uniform4fv(gl.getUniformLocation(p,"clock4"),scene.clock);
    gl.uniform4fv(gl.getUniformLocation(p,"beats4"),scene.beats);
    gl.uniform4fv(gl.getUniformLocation(p,"drops[0]"),scene.drops);
   }
  }
  gl.bindFramebuffer(gl.FRAMEBUFFER,fb);gl.clearColor(0,0,0,0);gl.clear(gl.COLOR_BUFFER_BIT);
  gl.enable(gl.BLEND);gl.blendFunc(gl.ONE,gl.ONE);use(grains);gl.drawArrays(gl.POINTS,0,count);
  gl.disable(gl.BLEND);gl.bindFramebuffer(gl.FRAMEBUFFER,null);gl.bindTexture(gl.TEXTURE_2D,tex);
  gl.generateMipmap(gl.TEXTURE_2D);use(finish);gl.drawArrays(gl.TRIANGLES,0,3);
  return field;
 }
 return paint;
}

const shots=[['Mountain',235.0386666667,24],['Lake',226.9586666667,32],['Sky',0,6]];
function drive(scores,s,full=false){
 const lake=s>=24, data=lake?scores.Lake:scores.Mountain;
 const at=lake?s-24+(full?0:shots[1][1]):s+shots[0][1];
 let strike=0,hum=0,air=0,contacts=[],orbit=[0,0,0,0];
 for(const e of data.events){
  const u=at-e.sample/data.sample_rate;
  if(lake&&e.hits){
   const a=e.hits, end=a.at(-1).offset/data.sample_rate;
   if(u>=-1.4&&u<end+1.6){
    const blend=Math.max(0,Math.min(1,1+u/1.4,1+(end-u)/1.6));
    let i=0;while(i<3&&u>a[i+1].offset/data.sample_rate)i++;
    const f=Math.max(0,Math.min(1,(u*data.sample_rate-a[i].offset)/(a[i+1].offset-a[i].offset)));
    const height=u<0?-.43*u:u>end?.28*(u-end):4*f*(1-f)*(.43-.095*i);
    orbit=[1.39*(a[i].pan*(1-f)+a[i+1].pan*f),.13*(Math.sin(i*2)*(1-f)+Math.sin(i*2+2)*f),height,blend*blend*(3-2*blend)];
   }
  }
  if(u<0)continue;
  const env=Math.sin(Math.PI*Math.min(1,u*data.sample_rate/e.frames));
  if(e.instrument==='Vowels')hum+=env;
  if(e.instrument==='Horizon')air+=env;
  if(e.instrument==='Stone')strike+=Math.min(1,u*20)*Math.exp(-3*u);
  for(const hit of e.hits||[]){
   const age=u-hit.offset/data.sample_rate;
   if(age>=0&&age<4)contacts.push([age,hit.pan*1.39,hit.amplitude,hit.hz/440]);
  }
 }
 const last=contacts.at(-1)||[9,0,0,0];
 while(contacts.length<5)contacts.push([0,0,0,0]);
 if(!lake&&s>22.5){const next=drive(scores,24,full).orbit;orbit=[...next.slice(0,3),next[3]*(s-22.5)/1.5];}
 return {orbit,clock:[s,Math.min(1,Math.max(0,(s-19)/10)),Math.min(1,Math.max(0,(s-45-(full?shots[1][1]:0))/11)),at],
 beats:[strike,hum,air,last[2]*Math.exp(-last[0]*4)],drops:contacts.slice(-5).flat()};
}
async function film(canvas,src,scores,full=false){
 const custom={...src,'matter.vert':src['matter.vert']
   .replace('void main(){',src['strata.glsl']+'\nvoid main(){')
   .replace(' float lens=',src['fold.glsl']+'\n float lens=')
   .replace(' flux=color*',' if(clock4.z<1.){color=mix(radiance,color*power,back);power=1.;}\n flux=color*')};
 const draw=await makeReturn(canvas,custom);
 const original=await makeWorld(canvas,src);
 const end=56+(full?shots[1][1]:0);
 return (time,n=1850000)=>{
  const s=time-(full?shots[0][1]:0);
  if(s>=end-1e-8)return original(scores.Sky,Math.max(0,s-end),0,1,n);
  const scene=drive(scores,s,full);
  if(full){
   // Keep a continuous, uncut clock across the diptych.
   scene.clock[0]=s;
  }
  return draw(scores.Sky,0,0,1,n,scene);
 };
}
