#version 300 es
precision highp float;
precision highp int;
out vec4 color;

uniform vec2 uResolution;
uniform float uTime;
uniform float uSeed;
uniform float uWarp;
uniform float uDensity;
uniform float uWidth;
uniform float uBrightness;
uniform float uHaze;
uniform float uSpeed;
uniform float uFieldScale;
uniform float uSecondary;
uniform float uFlow;
uniform float uTrack;
uniform float uAudioEnergy;

const float TAU=6.28318530718;

uint hashU(uvec3 v){
  v=v*1664525u+1013904223u;
  v^=v.yzx>>16u;
  v*=2246822519u;
  v^=v.zxy>>13u;
  return v.x^v.y^v.z;
}
float hash31(vec3 p){
  uvec3 c=uvec3(ivec3(floor(p)));
  uint h=hashU(c+uvec3(uint(uSeed),374761393u,668265263u));
  return float(h&0x00ffffffu)/16777215.0;
}
vec3 hash33(vec3 p){
  uvec3 c=uvec3(ivec3(floor(p)));
  uint s=uint(uSeed);
  return vec3(
    float(hashU(c+uvec3(s,17u,59u))&0x00ffffffu),
    float(hashU(c+uvec3(71u,s,131u))&0x00ffffffu),
    float(hashU(c+uvec3(197u,251u,s))&0x00ffffffu)
  )/16777215.0;
}

// Seeded, nested swirls bend the whole implicit network. The slowly changing
// envelope makes broad cloud-like folds roll over tens of seconds; finer
// scales add quicker local twists without frame-random values.
vec3 warpDomain(vec3 p,float time){
  float slow=time*0.055;
  float mid=time*0.12;
  float seedPhase=uSeed*0.013;
  vec3 low=vec3(
    sin(p.y*0.31+sin(p.z*0.13+slow+seedPhase)*0.92+uSeed*0.011),
    sin(p.z*0.29+sin(p.x*0.12-slow*0.83+seedPhase*1.7)*0.88+uSeed*0.017),
    sin(p.x*0.27+sin(p.y*0.14+slow*0.71-seedPhase)*0.96-uSeed*0.013)
  );
  vec3 fine=vec3(
    sin(p.y*1.21+p.z*0.73+mid+seedPhase*2.1),
    sin(p.z*1.13-p.x*0.67-mid*0.82-seedPhase*1.3),
    sin(p.x*1.07+p.y*0.81+mid*0.74+seedPhase*0.8)
  );
  vec3 flow=vec3(
    sin(p.y*0.43-p.z*0.29+slow*1.4+seedPhase),
    sin(p.z*0.37+p.x*0.31-slow*1.1-seedPhase*1.4),
    sin(p.x*0.33-p.y*0.41+slow*1.25+seedPhase*0.7)
  );
  // Track 03: let separate, incommensurate wave bands bend local fibers like
  // a nonverbal exchange rather than one uniform traveling pulse.
  if(uTrack>1.5&&uTrack<2.5){
    low.x+=0.34*sin(p.y*0.83+p.z*0.37+time*0.19+seedPhase*2.0);
    low.y+=0.28*sin(p.x*0.71-p.z*0.29-time*0.13-seedPhase);
    flow.z+=0.22*sin(p.x*0.52+p.y*0.41+time*0.31+seedPhase*1.3);
  }
  // Track 04: one shared slow breath gently changes the scale of the entire
  // connected field, so the layers expand and settle together.
  if(uTrack>2.5&&uTrack<3.5){
    float breath=1.0+0.052*sin(time*0.28+seedPhase);
    p*=breath;
  }
  float cloud=0.78+0.22*sin(dot(p,vec3(0.13,0.17,0.11))+slow+seedPhase);
  return p+uWarp*cloud*(low*3.8+fine*0.62+flow*(0.36+0.20*uFlow));
}

// A jittered Voronoi edge skeleton: points where the three nearest site
// distances agree form connected curves meeting at shared Voronoi vertices.
// Jitter plus domain warping removes the visible cubic lattice regularity.
vec2 voronoiEdge(vec3 p,float siteJitter){
  vec3 cell=floor(p);
  float d1=1e4,d2=1e4,d3=1e4;
  vec3 id1=vec3(0),id2=vec3(0),id3=vec3(0);
  for(int z=-1;z<=1;z++)for(int y=-1;y<=1;y++)for(int x=-1;x<=1;x++){
    vec3 c=cell+vec3(float(x),float(y),float(z));
    vec3 random=hash33(c+vec3(0.31,7.7,19.1));
    vec3 site=c+vec3(0.5)+(random-0.5)*siteJitter;
    float d=length(p-site);
    if(d<d1){d3=d2;id3=id2;d2=d1;id2=id1;d1=d;id1=c;}
    else if(d<d2){d3=d2;id3=id2;d2=d;id2=c;}
    else if(d<d3){d3=d;id3=c;}
  }
  float edgeDistance=length(vec2(d2-d1,d3-d1));
  float phase=hash31(id1*1.7+id2*2.3+id3*3.1);
  return vec2(edgeDistance,phase);
}

vec3 field(vec3 world){
  float t=uTime*0.025;
  vec3 p=warpDomain(world,uTime);
  // Track 06 opens the volume along the travel axis, making larger chambers
  // and longer connections between them.
  if(uTrack>4.5&&uTrack<5.5){p.xy*=1.18;p.z*=0.68;}
  // Track 07 slowly expands its field scale and softens back toward darkness.
  if(uTrack>5.5&&uTrack<6.5){p*=0.96+0.055*(0.5+0.5*sin(uTime*0.075+uSeed*0.021));}
  // Slowly rotating anisotropy gives the field a preferred drift direction
  // without a single vanishing point or a repeated tunnel axis.
  float turn=0.24*sin(uTime*0.055+uSeed*0.013)*uFlow;
  float cs=cos(turn),sn=sin(turn);
  p.xz=mat2(cs,-sn,sn,cs)*p.xz;
  p.xy=mat2(cos(turn*0.63),-sin(turn*0.63),sin(turn*0.63),cos(turn*0.63))*p.xy;

  vec2 broad=voronoiEdge(p*uFieldScale,0.82);
  broad.x/=uFieldScale;
  vec2 chosen=broad;
  // Track 02: offset two connected edge skeletons toward each other. Their
  // overlapping margins create crossings and a visual bridge between fields.
  if(uTrack>0.5&&uTrack<1.5){
    float drift=0.18*sin(uTime*0.11+uSeed*0.01);
    vec2 left=voronoiEdge((p+vec3(-1.48+drift,0.14,0.38))*uFieldScale,0.90);
    vec2 right=voronoiEdge((p+vec3(1.48-drift,-0.12,-0.28))*uFieldScale,0.90);
    left.x/=uFieldScale;right.x/=uFieldScale;
    if(left.x<chosen.x)chosen=left;
    if(right.x<chosen.x)chosen=right;
  }
  // Finer scales are only evaluated in the broad skeleton's neighborhood;
  // they add attached companion filaments without filling every chamber.
  if(uSecondary>0.015&&broad.x<0.48){
    vec3 fp=p*uFieldScale*1.82+vec3(9.7,3.1,15.4);
    vec2 fine=voronoiEdge(fp,0.93);
    fine.x/=uFieldScale*1.82;
    fine.x+=0.018/max(0.1,uSecondary);
    if(fine.x<chosen.x)chosen=fine;
    if(uSecondary>0.30&&broad.x<0.23){
      vec3 tp=p*uFieldScale*3.25+vec3(22.1,5.8,13.7);
      vec2 tertiary=voronoiEdge(tp,0.96);
      tertiary.x/=uFieldScale*3.25;
      tertiary.x+=0.045/max(0.1,uSecondary);
      if(tertiary.x<chosen.x)chosen=tertiary;
    }
  }
  // Track 05: a faint fine skeleton lies beneath the primary field, then its
  // visibility rises slowly in a spatially varying reveal wave.
  if(uTrack>3.5&&uTrack<4.5&&broad.x<0.62){
    vec2 hidden=voronoiEdge(p*uFieldScale*2.35+vec3(17.3,4.9,11.6),0.94);
    hidden.x/=uFieldScale*2.35;
    float reveal=0.5+0.5*sin(uTime*0.095+p.x*0.08+p.y*0.06+uSeed*0.014);
    hidden.x+=mix(0.16,0.015,reveal);
    if(hidden.x<chosen.x)chosen=hidden;
  }
  float cluster=0.5+0.5*sin(p.x*0.19+sin(p.y*0.16+p.z*0.09+uSeed*0.01)*1.45+sin(p.z*0.13-uSeed*0.023)*0.8);
  float localDensity=smoothstep(0.42-uDensity*0.18,0.77-uDensity*0.13,cluster);
  if(uTrack<0.5)localDensity*=0.72+0.28*(0.5+0.5*sin(uTime*0.10+p.z*0.12+uSeed*0.02));
  if(uTrack>5.5&&uTrack<6.5)localDensity=min(1.0,localDensity*1.10);
  if(uTrack>6.5)localDensity*=0.80+0.20*(0.5+0.5*sin(uTime*0.08+p.z*0.10+uSeed*0.02));
  return vec3(chosen,localDensity);
}

void main(){
  vec2 uv=(2.0*gl_FragCoord.xy-uResolution)/uResolution.y;
  float t=uTime;
  float cameraPhase=uSeed*0.02;
  float cameraGain=5.0;
  if(uTrack<0.5)cameraGain=0.75;
  else if(uTrack<1.5)cameraGain=3.1;
  else if(uTrack<2.5)cameraGain=4.2;
  else if(uTrack<3.5)cameraGain=3.7;
  else if(uTrack<4.5)cameraGain=3.8;
  else if(uTrack<5.5)cameraGain=2.3;
  else if(uTrack<6.5)cameraGain=4.3;
  else cameraGain=1.15;
  // Carry the camera through many more field cells over a clip. The small
  // sinusoidal term gently accelerates and eases the cruise without reversing.
  float travel=uSpeed*cameraGain*(t+0.8*(sin(t*0.045+cameraPhase)-sin(cameraPhase)));
  float sway=1.0;
  if(uTrack<0.5||uTrack>6.5)sway=0.58;
  else if(uTrack>4.5&&uTrack<5.5)sway=1.32;
  float cameraX=sway*(2.0*sin(t*0.021+cameraPhase)+0.28*sin(t*0.057+cameraPhase*1.7));
  float cameraY=sway*(0.95*cos(t*0.017+cameraPhase*0.8)+0.18*sin(t*0.043-cameraPhase));
  vec3 ro=vec3(cameraX,cameraY,travel);
  vec3 forward=normalize(vec3(0.10*sin(t*0.023+cameraPhase)+0.025*sin(t*0.061),0.07*cos(t*0.019+cameraPhase*0.6),1.0));
  vec3 baseRight=normalize(cross(vec3(0,1,0),forward));
  vec3 baseUp=cross(forward,baseRight);
  float bank=sway*(0.075*sin(t*0.027+cameraPhase)+0.028*sin(t*0.063-cameraPhase));
  vec3 right=baseRight*cos(bank)+baseUp*sin(bank);
  vec3 up=baseUp*cos(bank)-baseRight*sin(bank);
  vec3 rd=normalize(forward+uv.x*right*0.78+uv.y*up*0.78);

  vec3 accum=vec3(0.0);
  float trans=1.0;
  float depth=0.18;
  for(int i=0;i<40;i++){
    vec3 p=ro+rd*depth;
    vec3 f=field(p);
    float d=max(f.x,0.0);
    float nearFade=smoothstep(0.22,1.25,depth);
    float depthFade=exp(-depth*uHaze);
    float widthDrift=0.5+0.5*sin(t*0.17+f.y*TAU*2.31+dot(p,vec3(0.15,0.11,0.09))+uSeed*0.021);
    float radius=uWidth*mix(0.56,1.58,widthDrift);
    float coreWidth=max(0.0035,radius*0.38);
    float midWidth=max(0.008,radius*1.05);
    float rimWidth=max(0.016,radius*3.25);
    float core=exp(-d/coreWidth);
    float middle=exp(-d/midWidth);
    float halo=exp(-d/rimWidth);
    float randomPhase=f.y*TAU+uSeed*0.037+dot(p,vec3(0.19,0.13,0.17));
    float localSignal=0.5+0.5*sin(t*0.31+randomPhase+depth*0.18);
    if(uTrack>1.5&&uTrack<2.5){
      float call=0.5+0.5*sin(t*0.23+randomPhase*0.71+depth*0.11);
      float reply=0.5+0.5*sin(t*0.097+randomPhase*1.63-depth*0.07+uSeed*0.03);
      localSignal=0.56*call+0.44*reply;
    }
    localSignal=clamp(localSignal+0.12*uAudioEnergy,0.0,1.0);
    float fineGrain=0.5+0.5*sin(randomPhase*3.7+t*0.23+depth*1.9);
    float localBrightness=mix(0.42,1.55,0.5+0.5*sin(t*0.24+randomPhase*1.6+depth*0.12));
    localBrightness*=1.0+0.14*uAudioEnergy;
    vec3 ember=vec3(0.54,0.20,0.055);
    vec3 gold=vec3(0.96,0.60,0.29);
    vec3 bone=vec3(1.0,0.88,0.69);
    vec3 strand=mix(ember,gold,0.35+0.48*localSignal);
    strand=mix(strand,bone,core*0.94);
    float emission=core*(0.44+0.34*localSignal)+middle*(0.075+0.035*fineGrain)+halo*(0.006+0.006*fineGrain);
    emission*=localBrightness;
    emission*=mix(0.008,1.0,f.z);
    float attenuation=nearFade*depthFade*exp(-depth*0.026);
    float stepSize=clamp(d*0.52,0.045,0.52);
    accum+=trans*strand*emission*attenuation*stepSize*uBrightness*5.1;
    trans*=exp(-core*stepSize*(0.34+0.25*uBrightness));
    depth+=stepSize;
    if(depth>22.0||trans<0.025)break;
  }

  vec2 q=uv/vec2(1.48,0.88);
  float vignette=exp(-0.22*dot(q,q));
  vec3 rgb=vec3(0.0045,0.0043,0.0041)+accum*vignette;
  rgb=1.0-exp(-rgb*1.05);
  rgb=pow(max(rgb,vec3(0.0)),vec3(1.0/2.2));
  color=vec4(rgb,1.0);
}
