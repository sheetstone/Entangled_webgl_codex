#version 300 es
precision highp float;
out vec4 color;
uniform vec2 resolution;
uniform float time, swell;
uniform vec4 drops;

float hash(vec2 p){
  vec3 q=fract(p.xyx*.1031);
  q+=dot(q,q.yzx+33.33);
  return fract((q.x+q.y)*q.z);
}
float noise(vec2 p){
  vec2 i=floor(p), f=fract(p);
  f=f*f*(3.-2.*f);
  return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),
             mix(hash(i+vec2(0,1)),hash(i+1.),f.x),f.y);
}
float pigment(vec2 p){
  return .55*noise(p)+.28*noise(p*2.17+8.)+.12*noise(p*4.4+13.)+.05*noise(p*9.2);
}
void main(){
  vec2 p=(gl_FragCoord.xy-.5*resolution)/resolution.y;
  float breath=.05*sin(time*.55)+.09*swell;
  vec2 q=(p-vec2(.19,.02+breath))*vec2(1.,1.22);
  float radius=length(q);
  float angle=atan(q.y,q.x);
  float turn=mod(angle+1.05,6.283185);
  float brush=pigment(vec2(turn*6.-time*.24,radius*23.));
  float turbulence=pigment(p*vec2(9.,15.)+vec2(-time*.10,time*.04));
  // A spiral lip opens into a broad sloping shoulder on the left.
  float lip=.155+.086*turn+breath*.44;
  float skew=.035*sin(turn*3.+time*.42)+.12*(brush-.5);
  float edge=radius-lip-skew;
  float body=smoothstep(-.034,.05,edge);
  float seam=smoothstep(0.,.52,min(turn,6.283185-turn));
  float crest=exp(-abs(edge)*28.)*seam;
  float shoulder=exp(-abs(p.y+.20+.29*sin(p.x*2.4)+.06*turbulence)*13.);
  vec3 ink=vec3(.025,.058,.094);
  vec3 teal=vec3(.047,.30,.36);
  vec3 pearl=vec3(.85,.91,.85);
  vec3 gold=vec3(.79,.60,.34);
  float streak=pigment(vec2(turn*12.-time*.48,edge*61.+9.*turbulence));
  vec3 painted=mix(ink,teal,clamp(.14+.75*brush+.24*shoulder,0.,1.));
  painted=mix(teal*.59,painted*(.64+.62*streak),seam);
  vec3 background=mix(ink,vec3(.19,.32,.36),turbulence*.78);
  background+=gold*.24*exp(-length((p-vec2(-.58,.39))*vec2(1.,2.))*2.);
  float mask=mix(smoothstep(-.12,.42,-p.y),body,seam);
  vec3 image=mix(background,painted,mask);
  float foam=crest*smoothstep(.25,.75,streak+.35*turbulence);
  float light=.25+.75*smoothstep(-.4,.3,q.y);
  image+=mix(pearl,gold,.38*light)*foam*(.54+.31*light);
  image+=pearl*shoulder*smoothstep(.53,.84,streak)*mask*seam*.26;
  for(int i=0;i<4;i++){
    float age=drops[i];
    if(age>=0.&&age<2.){
      float flecks=smoothstep(.76,.88,noise(p*165.+vec2(float(i)*13.,0.)));
      image+=pearl*flecks*exp(-abs(edge+.04+age*.078)*30.)*seam*(1.-age*.5)*.45;
    }
  }
  image+=(hash(gl_FragCoord.xy)-.5)*.023;
  image*=1.-.31*smoothstep(.38,1.14,length(p));
  color=vec4(pow(max(image,vec3(0.)),vec3(.86)),1.);
}
