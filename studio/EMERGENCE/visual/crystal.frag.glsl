#version 300 es
precision highp float;
out vec4 color;
uniform vec2 resolution;
uniform float time, seed;
uniform float pulses[16];
const float TAU=6.28318530718;
float hash(float v){return fract(sin(v*13.167+seed*.317)*4375.13);}
mat2 rotate2(float a){return mat2(cos(a),sin(a),-sin(a),cos(a));}
float segment(vec2 p,vec2 a,vec2 b){
  vec2 delta=b-a;
  return length(p-a-delta*clamp(dot(p-a,delta)/dot(delta,delta),0.,1.));
}
float cross2(vec2 a,vec2 b){return a.x*b.y-a.y*b.x;}
float triangle(vec2 p,vec2 a,vec2 b,vec2 c){
  float x=cross2(b-a,p-a),y=cross2(c-b,p-b),z=cross2(a-c,p-c);
  return step(0.,min(x,min(y,z)))+step(max(x,max(y,z)),0.);
}
void main(){
  vec2 uv=(2.*gl_FragCoord.xy-resolution)/resolution.y;
  vec2 p=rotate2(.65*(hash(40.)-.5)+.10*sin(time*.18))*uv;
  vec2 focus=vec2((hash(13.)-.5)*.65,(hash(18.)-.5)*.28);
  vec3 rgb=vec3(.009,.015,.026)+vec3(.035,.065,.087)*exp(-length(uv-focus)*2.8);
  float composition=hash(4.);
  for(int i=0;i<16;i++){
    float q=float(i), voice=floor(q/8.);
    float theta=mod(q,8.)*TAU/8.;
    float a=theta+.36*sin(time*.13+voice*1.8)+voice*.22;
    vec2 dir=vec2(cos(a),sin(a));
    vec2 side=vec2(-dir.y,dir.x);
    float pulse=pulses[i];
    float radius=.39+.61*hash(q+23.)+voice*.21;
    vec2 base=focus+dir*(.06+.22*hash(q+17.))+side*(hash(q+34.)-.5)*.22;
    vec2 tip=focus+dir*radius*vec2(1.15+composition*.6,.72)+side*(hash(q+19.)-.5)*.26;
    tip+=dir*pulse*.038;
    float w=(.07+.19*hash(q+9.))*(.68+composition*.55);
    vec2 left=mix(base,tip,.38)+side*w;
    vec2 right=mix(base,tip,.59)-side*w*.63;
    vec3 ice=mix(vec3(.26,.42,.55),vec3(.66,.84,.91),hash(q+69.));
    float f1=triangle(p,base,left,tip), f2=triangle(p,base,tip,right);
    rgb+=ice*(f1*.052+f2*.026)*(.43+.71*pulse);
    float ridge=segment(p,base,tip);
    float outline=min(min(segment(p,base,left),segment(p,left,tip)),
                      min(segment(p,tip,right),segment(p,right,base)));
    float aa=1.6/resolution.y;
    rgb+=ice*(.12+pulse*.27)*(1.-smoothstep(aa,aa*2.5,ridge));
    rgb+=ice*(.055+pulse*.063)*exp(-outline*270.);
    rgb+=ice*.17*pulse*exp(-ridge*31.)*exp(-length(p-tip)*1.9);
    for(int j=1;j<4;j++){
      float layer=float(j)/4.;
      vec2 facet=mix(left,tip,layer);
      vec2 join=mix(base,tip,.24+.6*layer);
      rgb+=ice*(.024+.075*pulse)*exp(-segment(p,facet,join)*380.);
    }
  }
  rgb*=1.-.27*smoothstep(.5,1.8,length(uv));
  color=vec4(pow(1.-exp(-rgb*1.5),vec3(.87)),1.);
}
