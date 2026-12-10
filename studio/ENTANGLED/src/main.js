import presetData from '../config/presets.json';
import trackData from '../config/tracks.json';
import vertexSource from './shaders/fullscreen.vert.glsl?raw';
import fragmentSource from './shaders/field.frag.glsl?raw';

import languageSource from './shaders/language.frag.glsl?raw';
const programs=new Map();
const canvas=document.querySelector('#field');
const gl=canvas.getContext('webgl2',{antialias:false,alpha:false,preserveDrawingBuffer:true,powerPreference:'high-performance'});
const errorBox=document.querySelector('#error');
const ui={preset:document.querySelector('#preset'),seed:document.querySelector('#seed'),warp:document.querySelector('#warp'),density:document.querySelector('#density'),width:document.querySelector('#width'),brightness:document.querySelector('#brightness'),haze:document.querySelector('#haze'),speed:document.querySelector('#speed'),resolution:document.querySelector('#resolution')};
let program=null,locations={},playing=true,currentTime=0,lastFrame=performance.now(),presetName='B — Interwoven Field',resolutionScale=0.72,trackIndex=-1,audioEnergy=0;

function fail(message){errorBox.hidden=false;errorBox.textContent=message;console.error(message);}
function compile(type,source,label){
  const shader=gl.createShader(type);gl.shaderSource(shader,source);gl.compileShader(shader);
  if(!gl.getShaderParameter(shader,gl.COMPILE_STATUS))throw new Error(`${label} compile failed:\n${gl.getShaderInfoLog(shader)}`);
  return shader;
}
const shaderSelect=document.querySelector('#shader');
let activeShader='field';

function selectShader(name){
  const previous=activeShader;
  try{
    init(name==='language');
    activeShader=name;
    shaderSelect.value=name;
    errorBox.hidden=true;
    errorBox.textContent='';
    return true;
  }catch(error){
    if(programs.has(previous==='language'))init(previous==='language');
    shaderSelect.value=previous;
    fail(String(error));
    return false;
  }
}

function init(language=false){
  if(programs.has(language)){({program,locations}=programs.get(language));return;}
  locations={};
  if(!gl)throw new Error('This experiment requires a browser with WebGL2.');
  const vs=compile(gl.VERTEX_SHADER,vertexSource,'Fullscreen vertex shader');
  const fs=compile(gl.FRAGMENT_SHADER,language?languageSource:fragmentSource,'Living field fragment shader');
  program=gl.createProgram();gl.attachShader(program,vs);gl.attachShader(program,fs);gl.linkProgram(program);
  if(!gl.getProgramParameter(program,gl.LINK_STATUS))throw new Error(`Program link failed:\n${gl.getProgramInfoLog(program)}`);
  gl.bindVertexArray(gl.createVertexArray());gl.useProgram(program);
  for(const name of ['uResolution','uTime','uSeed','uWarp','uDensity','uWidth','uBrightness','uHaze','uSpeed','uFieldScale','uSecondary','uFlow','uTrack','uAudioEnergy'])locations[name]=gl.getUniformLocation(program,name);
  programs.set(language,{program,locations});
}

for(const name of Object.keys(presetData.presets)){const option=document.createElement('option');option.value=name;option.textContent=name;ui.preset.append(option);}
function applyPreset(name){
  if(!selectShader('field'))return;
  trackIndex=-1;presetName=name;ui.preset.value=name;
  const p=presetData.presets[name];
  for(const key of ['seed','warp','density','width','brightness','haze','speed'])ui[key].value=p[key];
  render(currentTime);
}
function setUniform(name,value){const loc=locations[name];if(loc!==null&&loc!==undefined){if(name==='uResolution')gl.uniform2f(loc,value[0],value[1]);else gl.uniform1f(loc,value);}}
function resize(){
  const scale=Math.min(devicePixelRatio||1,1.5)*resolutionScale;
  const w=Math.max(1,Math.round(innerWidth*scale)),h=Math.max(1,Math.round(innerHeight*scale));
  if(canvas.width!==w||canvas.height!==h){canvas.width=w;canvas.height=h;}
  gl.viewport(0,0,w,h);
}
function render(t=currentTime){
  if(!program)return;
  currentTime=Math.max(0,Number(t)||0);resize();gl.useProgram(program);
  setUniform('uResolution',[canvas.width,canvas.height]);setUniform('uTime',currentTime);setUniform('uSeed',Number(ui.seed.value)||0);
  setUniform('uWarp',Number(ui.warp.value));setUniform('uDensity',Number(ui.density.value));setUniform('uWidth',Number(ui.width.value));
  setUniform('uBrightness',Number(ui.brightness.value));setUniform('uHaze',Number(ui.haze.value));setUniform('uSpeed',Number(ui.speed.value));
  const p=presetData.presets[presetName];setUniform('uFieldScale',p.fieldScale);setUniform('uSecondary',p.secondary);setUniform('uFlow',p.flow);
  setUniform('uTrack',trackIndex);
  setUniform('uAudioEnergy',audioEnergy);
  gl.drawArrays(gl.TRIANGLES,0,3);
  document.querySelector('#readout').textContent=`WebGL2 · seed ${ui.seed.value} · t ${currentTime.toFixed(2)}s · ${canvas.width}×${canvas.height}`;
}
window.renderAtTime=t=>{playing=false;render(t);};
window.setSeed=seed=>{ui.seed.value=String(Math.max(0,Math.floor(seed)));render(currentTime);};
window.setPreset=name=>{if(presetData.presets[name])applyPreset(name);};
window.setTrack=index=>{
  const track=trackData.tracks[Number(index)];if(!track)return false;
  if(!selectShader(track.index===2?'language':'field'))return false;
  trackIndex=track.index;
  for(const [key,value] of Object.entries(track.parameters))if(ui[key])ui[key].value=String(value);
  render(currentTime);return true;
};
window.setAudioEnergy=value=>{audioEnergy=Math.max(0,Math.min(1,Number(value)||0));};
window.setResolutionScale=value=>{resolutionScale=Math.max(.25,Math.min(1.5,Number(value)||1));ui.resolution.value=String(resolutionScale);render(currentTime);};
window.getWebGLInfo=()=>{const ext=gl.getExtension('WEBGL_debug_renderer_info');return{version:gl.getParameter(gl.VERSION),renderer:ext?gl.getParameter(ext.UNMASKED_RENDERER_WEBGL):gl.getParameter(gl.RENDERER),vendor:ext?gl.getParameter(ext.UNMASKED_VENDOR_WEBGL):gl.getParameter(gl.VENDOR)};};
function animate(now){if(playing)currentTime+=(now-lastFrame)/1000;lastFrame=now;render(currentTime);requestAnimationFrame(animate);}

shaderSelect.onchange=()=>{
  if(selectShader(shaderSelect.value))render(currentTime);
};
ui.preset.onchange=()=>applyPreset(ui.preset.value);
for(const key of ['seed','warp','density','width','brightness','haze','speed'])ui[key].addEventListener('input',()=>render(currentTime));
ui.resolution.addEventListener('input',()=>window.setResolutionScale(ui.resolution.value));
document.querySelector('#next').onclick=()=>window.setSeed((Number(ui.seed.value)+113)%100000);
document.querySelector('#play').onclick=event=>{playing=!playing;event.currentTarget.textContent=playing?'Pause':'Play';lastFrame=performance.now();};
document.querySelector('#hide').onclick=()=>document.body.classList.toggle('clean');
addEventListener('keydown',event=>{if(event.key.toLowerCase()==='h')document.body.classList.toggle('clean');});
addEventListener('resize',()=>render(currentTime));
const params=new URLSearchParams(location.search);if(params.has('preset')&&presetData.presets[params.get('preset')])presetName=params.get('preset');
applyPreset(presetName);if(params.has('seed'))window.setSeed(params.get('seed'));if(params.has('track'))window.setTrack(params.get('track'));
requestAnimationFrame(animate);
