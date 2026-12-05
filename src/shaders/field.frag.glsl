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

// Three low-frequency trigonometric bands form a continuous vector warp. A
// second incommensurate scale adds curl-like shear without per-sample noise
// texture fetches or frame-random values.
vec3 warpDomain(vec3 p,float t){
  vec3 low=vec3(
    sin(p.y*0.31+sin(p.z*0.13+t*0.15)*0.82+uSeed*0.011),
    sin(p.z*0.29+sin(p.x*0.12-t*0.13)*0.76+uSeed*0.017),
    sin(p.x*0.27+sin(p.y*0.14+t*0.11)*0.88-uSeed*0.013)
  );
  vec3 fine=vec3(
    sin(p.y*1.21+p.z*0.73+t*0.18),
    sin(p.z*1.13-p.x*0.67-t*0.14),
    sin(p.x*1.07+p.y*0.81+t*0.16)
  );
  vec3 flow=vec3(
    sin(p.y*0.43-p.z*0.29+t*0.11),
    sin(p.z*0.37+p.x*0.31-t*0.09),
    sin(p.x*0.33-p.y*0.41+t*0.10)
  );
  return p+uWarp*(low*3.8+fine*0.34+flow*(0.24+0.16*uFlow));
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
  vec3 p=warpDomain(world,t);
  // Slowly rotating anisotropy gives the field a preferred drift direction
  // without a single vanishing point or a repeated tunnel axis.
  float turn=0.17*sin(t*0.7+uSeed*0.013)*uFlow;
  float cs=cos(turn),sn=sin(turn);
  p.xz=mat2(cs,-sn,sn,cs)*p.xz;
  p.xy=mat2(cos(turn*0.63),-sin(turn*0.63),sin(turn*0.63),cos(turn*0.63))*p.xy;

  vec2 broad=voronoiEdge(p*uFieldScale,0.82);
  broad.x/=uFieldScale;
  vec2 chosen=broad;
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
  float cluster=0.5+0.5*sin(p.x*0.19+sin(p.y*0.16+p.z*0.09+uSeed*0.01)*1.45+sin(p.z*0.13-uSeed*0.023)*0.8);
  float localDensity=smoothstep(0.42-uDensity*0.18,0.77-uDensity*0.13,cluster);
  chosen.x-=uWidth*(chosen.x==broad.x?0.72+0.5*uDensity:0.40+0.38*uDensity)*mix(0.68,1.0,cluster);
  return vec3(chosen,localDensity);
}

void main(){
  vec2 uv=(2.0*gl_FragCoord.xy-uResolution)/uResolution.y;
  float t=uTime;
  vec3 ro=vec3(1.4*sin(t*0.021+uSeed*0.02),0.9*cos(t*0.017+uSeed*0.01),t*uSpeed);
  vec3 forward=normalize(vec3(0.075*sin(t*0.023),0.045*cos(t*0.019),1.0));
  vec3 right=normalize(cross(vec3(0,1,0),forward));
  vec3 up=cross(forward,right);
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
    float core=exp(-d/max(0.004,uWidth*0.78));
    float halo=exp(-d/max(0.010,uWidth*1.55));
    float localSignal=0.5+0.5*sin(t*0.31+f.y*TAU+depth*0.18);
    float fineGrain=0.5+0.5*sin(f.y*TAU*7.0+depth*2.4-t*0.12);
    vec3 ember=vec3(0.54,0.20,0.055);
    vec3 gold=vec3(0.96,0.60,0.29);
    vec3 bone=vec3(1.0,0.88,0.69);
    vec3 strand=mix(ember,gold,0.35+0.48*localSignal);
    strand=mix(strand,bone,core*0.82);
    float emission=(core*(0.22+0.14*localSignal)+halo*(0.0035+0.0025*fineGrain));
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
