// Render paths use track-local audio seconds. Each part has a continuous camera,
// separate from the changing geometry, lighting, and section score.
function installFilm(canvas,files,tracks,album){
 const gl=canvas.getContext('webgl2',{alpha:false,antialias:false,preserveDrawingBuffer:true});
 const w=canvas.width,h=canvas.height;
 const prev=gl.createTexture();
 gl.activeTexture(gl.TEXTURE1);gl.bindTexture(gl.TEXTURE_2D,prev);
 gl.texImage2D(gl.TEXTURE_2D,0,gl.RGB8,w,h,0,gl.RGB,gl.UNSIGNED_BYTE,null);
 gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR);
 gl.activeTexture(gl.TEXTURE0);
 let ctl;
 window.filmUniform=(p)=>{
   const loc=name=>gl.getUniformLocation(p,name);
   gl.uniform1i(loc('prior'),1);gl.uniform4fv(loc('arc'),ctl);
 };
 const smooth=x=>{x=Math.min(1,Math.max(0,x));return x*x*(3-2*x)};
 const inter=(ks,s)=>{
   let i=ks.findIndex(k=>k[0]>s);
   if(i<=0)return ks[i===0?0:ks.length-1].slice(1);
   let a=ks[i-1],b=ks[i],f=smooth((s-a[0])/(b[0]-a[0]));
   return a.slice(1).map((v,k)=>v*(1-f)+b[k+1]*f)
 };
 const curve=(s,...vs)=>inter(vs,s)[0];
 const start=x=>x.start/48000;
 // Each seed change is rendered twice in the overlap, never toggled on a cut.
 const changes=[
 [[0,0],[82,1],[132,2],[180,0],[222,3]],
 [[0,2],[46,1],[96,0],[167,3],[212,0]],
 [[0,3],[44,0],[96,1],[138,2],[175,0],[224,3]],
 [[0,3],[42,2],[92,0],[157,1],[215,0]],
 [[0,3],[42,1],[99,0],[141,1],[162,0],[202,2],[232,1]],
 [[0,0],[48,2],[90,1],[133,3],[168,0],[210,1]],
 [[0,3],[41,0],[87,2],[129,3],[161,1],[187,0],[230,3]],
 [[0,3],[38,1],[91,2],[137,0],[210,1],[231,0]]
 ];
 build(canvas,files);
 const layers=tracks.map((x,j)=>{
   const id=j+1;
   const trackControl=x.control;selectScene(x);const original=x.control;
   const tag=id===5?'05c':'0'+id;
   const sec=x.sections.find(s=>s.tag===tag);
   const beatTime=b=>x.beat_samples[Math.floor(b)]/48000+((b%1)*(x.beat_samples[Math.ceil(b)]-x.beat_samples[Math.floor(b)]))/48000;
   const seq=id===2?x.events.filter(e=>e.part==='Upper'&&Number.isFinite(e.split)).map(e=>[e.time_s,e.split]):
    (id===4||id===8)?trackControl.map(([b,...a])=>[beatTime(b),...a]):[];
   const wrap=(x,n)=>((x%n)+n)%n;
   x.control=age=>{
     const s=age+x.start;
     if(id===2)return [inter(seq,s)[0],0,0,0];
     if(id===4){
       const k=inter(seq,s)[0],d=1.65*(1-k);
       const phase=1.63*age+2.13;
       const base=[phase-d,phase+.3*d,phase+d,k];
       // Blend phase on the circle, including the opening of the recorded trio.
       let f=smooth((age+4)/4)*smooth((35-age)/5);
       const p=original(age);
       return base.map((v,i)=>i===3?v*(1-f)+p[i]*f:v+f*(p[i]-v))
     }
     if(id===7){
       // Traverse the captured trajectory in both directions without resetting position.
       const u=wrap(age,58.52);return original(u>29.26?58.52-u:u)
     }
     if(id===8){
       const f=smooth((age+5)/5)*smooth((35-age)/5);
       const a=original(age),b=inter(seq,s);
       return [...b,0].map((v,k)=>v*(1-f)+a[k]*f)
     }
     return original(age);
   };
   const draw=(s,seed,blend,fade)=>{
     const sections=x.sections;
     let bloom=0;
     for(let a of sections){
       const env=smooth((s-start(a)+6)/8)*smooth((a.end/48000+6-s)/8);
       bloom+=env*({seed:.24,home:.11,air:.22,answer:.52,canon:.77,chamber:.8,summit:1,reprise:.95}[a.mode]??.44);
     }
     // Geometry of a growing crown, independent of the rotational animation.
     if(id===6)bloom=curve(s,[0,1.97],[34,5.3],[68,7.7],[101,4.8],[132,7.35],[157,5.3],[174,2.3],[201,7.85],[220,6.5],[251,8.3]);
     ctl=[s,bloom,blend,fade];
     window.filmContext(x);setSeed(seed);renderAtTime(s)
   };
   return {draw,sw:changes[j]}
 });
 function remember(){
   gl.activeTexture(gl.TEXTURE1);gl.bindTexture(gl.TEXTURE_2D,prev);
   gl.copyTexSubImage2D(gl.TEXTURE_2D,0,0,0,0,0,w,h);gl.activeTexture(gl.TEXTURE0)
 }
 window.paint=frame=>{
   const sec=frame/30;
   let j=album.parts.findLastIndex(x=>start(x)<=sec);
   const part=album.parts[j],s=sec-start(part),len=part.overlap/48000;
   const fade=smooth(sec/1.3)*smooth((album.frames/48000-sec)/2.7);
   const {draw,sw}=layers[j];
   if(j&&s<len){
     layers[j-1].draw(sec-start(album.parts[j-1]),layers[j-1].sw.at(-1)[1],-1,1);
     remember();draw(s,sw[0][1],s/len,1);return
   }
   const n=sw.findLastIndex(k=>k[0]<=s);
   if(n&&s-sw[n][0]<8){
     draw(s,sw[n-1][1],-1,fade);remember();draw(s,sw[n][1],(s-sw[n][0])/8,fade)
   }else draw(s,sw[n][1],-1,fade);
 }
 window.gpuError=()=>gl.getError();
}
