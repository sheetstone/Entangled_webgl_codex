import * as THREE from 'three';
import filamentVertex from './shaders/filament.vert.glsl?raw';
import filamentFragment from './shaders/filament.frag.glsl?raw';
import signalVertex from './shaders/signal.vert.glsl?raw';
import signalFragment from './shaders/signal.frag.glsl?raw';
import visual from '../config/visual.json';

declare global { interface Window { renderAtTime: (t:number)=>void; } }
const canvas=document.querySelector<HTMLCanvasElement>('#stage')!;
const renderer=new THREE.WebGLRenderer({canvas,antialias:true,alpha:false,powerPreference:'high-performance'});
renderer.setPixelRatio(Math.min(devicePixelRatio,2)); renderer.setSize(innerWidth,innerHeight);
renderer.outputColorSpace=THREE.SRGBColorSpace; renderer.toneMapping=THREE.ACESFilmicToneMapping; renderer.toneMappingExposure=1.0;
const scene=new THREE.Scene(); scene.background=new THREE.Color(visual.background); scene.fog=new THREE.FogExp2(visual.background,0.012);
const camera=new THREE.PerspectiveCamera(47,innerWidth/innerHeight,0.1,180);
const rand=(()=>{let s=visual.seed>>>0;return()=>{s=(s*1664525+1013904223)>>>0;return s/4294967296;};})();
const mat=new THREE.ShaderMaterial({vertexShader:filamentVertex,fragmentShader:filamentFragment,transparent:true,blending:THREE.AdditiveBlending,depthWrite:false,uniforms:{uTime:{value:0},uEnergy:{value:0},uColor:{value:new THREE.Color(visual.filament)}}});
const network=new THREE.Group(); scene.add(network);
const pathObjs:THREE.Mesh[]=[]; const pointsList:THREE.Vector3[][]=[];
function addPath(pts:THREE.Vector3[],radius:number){
 const curve=new THREE.CatmullRomCurve3(pts,false,'centripetal',0.45);
 const geometry=new THREE.TubeGeometry(curve,Math.max(36,pts.length*8),radius,8,false);
 const mesh=new THREE.Mesh(geometry,mat); network.add(mesh); pathObjs.push(mesh); pointsList.push(pts);
}
// Spatial lanes drift through a broad, irregular volume. Each branch has a parent and several cross-links.
const lanes=9, samples=46;
for(let lane=0;lane<lanes;lane++){
 const side=(lane%3)-1, band=Math.floor(lane/3)-1;
 const seedX=side*4.6+(rand()-.5)*2.8, seedY=band*2.3+(rand()-.5)*2.0;
 let previous:THREE.Vector3[]=[];
 for(let branch=0;branch<3;branch++){
  const pts:THREE.Vector3[]=[];
  const bend=(rand()-.5)*6.2, lift=(rand()-.5)*3.8, drift=(rand()-.5)*3.6;
  for(let i=0;i<samples;i++){
   const z=-43+i*1.95, u=i/(samples-1);
   pts.push(new THREE.Vector3(seedX+bend*Math.sin(u*2.8+branch*.8)+drift*u+Math.sin(u*9+lane)*.82,seedY+lift*Math.sin(u*2.1+branch)+Math.cos(u*7+lane*.8)*.72,z));
  }
  addPath(pts,0.018+rand()*0.016); previous=pts;
 }
 // Inter-lane links make a sparse graph with occasional cycles, rather than isolated tree silhouettes.
 if(lane<lanes-1 && lane%2===0){
  const otherX=seedX+(rand()-.5)*5.5+2.2, otherY=seedY+(rand()-.5)*3.4;
  const link:THREE.Vector3[]=[];
  for(let j=0;j<28;j++){const u=j/27,z=-34+u*64;link.push(new THREE.Vector3(THREE.MathUtils.lerp(seedX,otherX,u)+Math.sin(u*Math.PI)*1.8,THREE.MathUtils.lerp(seedY,otherY,u)+Math.sin(u*Math.PI*2)*.55,z));}
  addPath(link,0.013+rand()*0.009);
 }
}
// A deliberate local fork: one incoming path separates into two arcs and reunites.
// Shared endpoints make the junction geometric, and two signal heads split/rejoin on it below.
const forkX=1.0, forkY=-0.15;
function junctionPath(startZ:number,endZ:number,side:number){
 const pts:THREE.Vector3[]=[];
 for(let i=0;i<25;i++){
  const u=i/24, z=THREE.MathUtils.lerp(startZ,endZ,u);
  const split=Math.sin(u*Math.PI);
  pts.push(new THREE.Vector3(forkX+side*2.0*split+Math.sin(u*Math.PI*2)*.22,forkY+side*.42*split+Math.sin(u*Math.PI*2)*.12,z));
 }
 addPath(pts,.026);return pts;
}
const forkIn=junctionPath(41,31,0), forkLeft=junctionPath(31,20,-1), forkRight=junctionPath(31,20,1), forkOut=junctionPath(20,10,0);
const forkPathIndices=[pointsList.length-4,pointsList.length-3,pointsList.length-2,pointsList.length-1];
// Motes are sparse and depth layered, with generous empty chambers.
const dustCount=260,dustPos=new Float32Array(dustCount*3),dustPhase=new Float32Array(dustCount);
for(let i=0;i<dustCount;i++){dustPos[i*3]=(rand()-.5)*29;dustPos[i*3+1]=(rand()-.5)*17;dustPos[i*3+2]=(rand()-.5)*100;dustPhase[i]=rand();}
const dustGeo=new THREE.BufferGeometry();dustGeo.setAttribute('position',new THREE.BufferAttribute(dustPos,3));dustGeo.setAttribute('phase',new THREE.BufferAttribute(dustPhase,1));
const dustMat=new THREE.ShaderMaterial({vertexShader:signalVertex,fragmentShader:signalFragment,transparent:true,depthWrite:false,uniforms:{uTime:{value:0},uSize:{value:0.72}}});
const dust=new THREE.Points(dustGeo,dustMat);scene.add(dust);
const signalGeo=new THREE.BufferGeometry();const signalCount=8,signalPos=new Float32Array(signalCount*3),signalPhase=new Float32Array(signalCount);
for(let i=0;i<signalCount;i++)signalPhase[i]=i/signalCount;
signalGeo.setAttribute('position',new THREE.BufferAttribute(signalPos,3));signalGeo.setAttribute('phase',new THREE.BufferAttribute(signalPhase,1));
const signalMat=new THREE.ShaderMaterial({vertexShader:signalVertex,fragmentShader:signalFragment,transparent:true,depthWrite:false,uniforms:{uTime:{value:0},uSize:{value:2.1}}});
const signals=new THREE.Points(signalGeo,signalMat);scene.add(signals);
const clamp=(v:number,a:number,b:number)=>Math.max(a,Math.min(b,v));
function renderAtTime(t:number){
 const time=Math.max(0,t); mat.uniforms.uTime.value=time; dustMat.uniforms.uTime.value=time; signalMat.uniforms.uTime.value=time;
 const z=45-time*0.72; const x=Math.sin(time*.035)*1.1+Math.sin(time*.011)*1.8; const y=Math.sin(time*.027)*.7;
 camera.position.set(x,y,z); camera.lookAt(x+4.1+Math.sin(time*.021)*.7,y+1.1+Math.cos(time*.018)*.35,z-15);
 camera.rotation.z=Math.sin(time*.013)*.012;
 const envelope=0.5+0.5*Math.sin(time*.37+0.8);mat.uniforms.uEnergy.value=.16+envelope*.22;
 // Pulses move along actual sampled curve geometry and remain physically on their strand.
 const pAttr=signalGeo.getAttribute('position') as THREE.BufferAttribute;
 for(let i=0;i<signalCount;i++){
  if(i<2){
   const travel=(time*.024)%1, point=(pathIndex:number,u:number)=>{
    const points=pointsList[pathIndex], f=clamp(u,0,1)*(points.length-1),lo=Math.floor(f),hi=Math.min(points.length-1,lo+1);
    return points[lo].clone().lerp(points[hi],f-lo);
   };
   const branchU=(travel-.27)/.43;let forkPoint:THREE.Vector3;
   if(travel<.27)forkPoint=point(forkPathIndices[0],travel/.27);
   else if(travel<.70)forkPoint=point(forkPathIndices[i===0?1:2],branchU);
   else forkPoint=point(forkPathIndices[3],(travel-.70)/.30);
   pAttr.setXYZ(i,forkPoint.x,forkPoint.y,forkPoint.z);continue;
  }
  const idx=(i*5+Math.floor(i/3)*2)%pointsList.length, points=pointsList[idx], phase=(time*(.035+(i%3)*.004)+i*.137)%1;
  const f=phase*(points.length-1), lo=Math.floor(f), hi=Math.min(points.length-1,lo+1);
  const v=points[lo].clone().lerp(points[hi],f-lo);v.x+=0.055*Math.sin(time*.8+i);pAttr.setXYZ(i,v.x,v.y,v.z);
 }
 pAttr.needsUpdate=true;renderer.render(scene,camera);
}
window.renderAtTime=renderAtTime;
let playing=true,start=performance.now(),offset=0;
function frame(now:number){if(playing){offset=(now-start)/1000;renderAtTime(offset%60);document.querySelector<HTMLElement>('#scrub')!.setAttribute('style',`--progress:${(offset%60)/60*100}%`);document.querySelector<HTMLElement>('#clock')!.textContent=`${String(Math.floor(offset/60)).padStart(2,'0')}:${String(Math.floor(offset%60)).padStart(2,'0')}`;}requestAnimationFrame(frame);}
requestAnimationFrame(frame);
document.querySelector<HTMLButtonElement>('#play')!.onclick=e=>{playing=!playing;const b=e.currentTarget as HTMLButtonElement;b.textContent=playing?'PAUSE':'PLAY';if(playing)start=performance.now()-offset*1000;};
const scrub=document.querySelector<HTMLInputElement>('#scrub')!;scrub.oninput=()=>{offset=Number(scrub.value);start=performance.now()-offset*1000;renderAtTime(offset);document.querySelector<HTMLElement>('#clock')!.textContent=`00:${String(Math.floor(offset)).padStart(2,'0')}`;};
addEventListener('resize',()=>{renderer.setSize(innerWidth,innerHeight);camera.aspect=innerWidth/innerHeight;camera.updateProjectionMatrix();});
