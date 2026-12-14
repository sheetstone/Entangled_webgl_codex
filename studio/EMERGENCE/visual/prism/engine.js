function build(canvas,files){
 const gl=canvas.getContext('webgl2',{preserveDrawingBuffer:true,antialias:false,alpha:false});
 if(!gl)throw Error('Native WebGL2 required');
 const ext=gl.getExtension('WEBGL_debug_renderer_info');
 window.renderer=ext?gl.getParameter(ext.UNMASKED_RENDERER_WEBGL):'WebGL2';
 gl.bindVertexArray(gl.createVertexArray());
 const screen=`#version 300 es
 void main(){vec2 p=vec2((gl_VertexID<<1)&2,gl_VertexID&2);gl_Position=vec4(p*2.-1.,0,1);}`;
 function program(v,f){
  let p=gl.createProgram();
  for(let [k,src] of [[gl.VERTEX_SHADER,v],[gl.FRAGMENT_SHADER,f]]){
   const s=gl.createShader(k);gl.shaderSource(s,src);gl.compileShader(s);
   if(!gl.getShaderParameter(s,gl.COMPILE_STATUS))throw Error(gl.getShaderInfoLog(s));gl.attachShader(p,s)
  }
  gl.linkProgram(p);if(!gl.getProgramParameter(p,gl.LINK_STATUS))throw Error(gl.getProgramInfoLog(p));
  const u={};for(let n of ['res','t','form','scene','seed','music','notes[0]'])u[n]=gl.getUniformLocation(p,n);
  return {p,u}
 }
 const cut=program(screen,files['cut.glsl'].replace('#include response',files['response.glsl']));
 const tree=files['branch.vert']&&program(files['branch.vert'],files['branch.frag']);
 let ctx,seed=0;
 window.setSeed=x=>seed=x;
 window.selectScene=x=>{
   ctx=x;
   const id=x.id, tag=id===5?'05c':'0'+id;
   const model=x.chamber_controls[tag]||{}, ev=x.events.filter(e=>e.excerpt===tag);
   const sec=x.sections.find(s=>s.tag===tag);
   const knots=[[0,0],...ev.map(e=>[e.sample/48000-x.start,e.local_beat]),[(sec.end/48000-x.start),64]];
   const rows=id===2?ev.filter(e=>e.part==='Upper').map(e=>[e.local_beat,e.split,0,0,0]):
     id===4?model.phase:id===7?model.lorenz.map((v,i)=>[i*1.6,...v,0]):
     id===8?model.neighbor_offsets.map((v,i)=>[i*4,...v,0]):[];
   function between(arr,t){
    const j=arr.findIndex(v=>v[0]>t);
    if(j<=0)return arr[j===0?0:arr.length-1].slice(1);
    const a=arr[j-1],b=arr[j],w=(t-a[0])/(b[0]-a[0]);
    if(id===7&&arr===rows){
     const pre=arr[Math.max(0,j-2)],post=arr[Math.min(j+1,arr.length-1)];
     return a.slice(1).map((v,k)=>((1-w)**3*pre[k+1]+(3*w**3-6*w*w+4)*v+(-3*w**3+3*w*w+3*w+1)*b[k+1]+w**3*post[k+1])/6)
    }
    return a.slice(1).map((v,k)=>v+(b[k+1]-v)*w)
   }
   ctx.control=t=>rows.length?between(rows,between(knots,t)[0]):[0,0,0,0];
 };
 const tex=gl.createTexture(),fb=gl.createFramebuffer(),depth=gl.createRenderbuffer();
 let w=0,h=0
 window.renderAtTime=seconds=>{
   const {id,events}=ctx;let notes=new Float32Array(48),music=new Float32Array(3),count=0;
   for(let j=events.length-1;j>=0;j--){
     let e=events[j],dt=seconds-e.sample/48000;
     if(dt<0)continue;if(dt>3.6||count===12)break;
     let ch=['Lower','Middle','Upper'].indexOf(e.part);
     let vol=e.velocity/90*(1-Math.exp(-dt*13))*Math.exp(-dt*(ch===0?1.38:2.15));
     music[ch]+=vol;
     notes.set([dt,vol,ch,(id===1||id===8)?e.note%12:Math.round(2*(e.local_beat??e.beat))%8],4*count++);
   }
   for(let i=0;i<3;i++)music[i]=Math.tanh(music[i]);
   function use({p,u}){gl.useProgram(p);gl.uniform2f(u.res,w,h);gl.uniform1f(u.t,seconds-ctx.start);gl.uniform1f(u.seed,seed);
    gl.uniform4fv(u.form,ctx.control(seconds-ctx.start));gl.uniform1i(u.scene,id);gl.uniform3fv(u.music,music);gl.uniform4fv(u['notes[0]'],notes)}
   gl.bindTexture(gl.TEXTURE_2D,tex);
   if(w!==canvas.width||h!==canvas.height){
    w=canvas.width;h=canvas.height;gl.viewport(0,0,w,h);
    gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA8,w,h,0,gl.RGBA,gl.UNSIGNED_BYTE,null);
    gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR);
    for(let k of [gl.TEXTURE_WRAP_S,gl.TEXTURE_WRAP_T])gl.texParameteri(gl.TEXTURE_2D,k,gl.CLAMP_TO_EDGE);
    gl.bindFramebuffer(gl.FRAMEBUFFER,fb);gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.COLOR_ATTACHMENT0,gl.TEXTURE_2D,tex,0);
    gl.bindRenderbuffer(gl.RENDERBUFFER,depth);gl.renderbufferStorage(gl.RENDERBUFFER,gl.DEPTH_COMPONENT24,w,h);
    gl.framebufferRenderbuffer(gl.FRAMEBUFFER,gl.DEPTH_ATTACHMENT,gl.RENDERBUFFER,depth)
   }
   if(id===6&&tree){
    gl.bindFramebuffer(gl.FRAMEBUFFER,fb);gl.enable(gl.DEPTH_TEST);gl.clearColor(.009,.013,.055,1);gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);
    use(tree);gl.drawArraysInstanced(gl.TRIANGLES,0,54,3280);gl.disable(gl.DEPTH_TEST)
   }
   gl.bindFramebuffer(gl.FRAMEBUFFER,null);use(cut);gl.drawArrays(gl.TRIANGLES,0,3)
 }
}
