#version 300 es
precision highp float;
uniform float t,seed,wind,air,age,voice,exchange,breath;
uniform vec2 grid;
uniform vec4 nodes,waves;
out vec3 P;
out vec3 N;
out vec4 M;
out vec2 U;
const float PI=3.14159265;
float T,S;
mat2 rot(float a){return mat2(cos(a),sin(a),-sin(a),cos(a));}
vec3 shape(vec2 uv,out vec4 info){
 float x=uv.x,y=uv.y;
 float p=T*.71+S;
 float ripple=0.;
 for(int i=0;i<4;i++){
  float a=1.570796*float(i)+S;
  float d=length(uv-.68*vec2(cos(a),sin(a)));
  ripple+=exp(-d*1.6)*(.085*nodes[i]*sin(14.*d)+.06*waves[i]*cos(14.*d));
 }
 if(wind<.5){
  float r=length(uv);
  float a=atan(y,x+.00001);
  float rr=r+.075*sin(4.*a+2.8*r+p)*smoothstep(.05,.8,r)+.04*sin(6.*y+3.*x+T)*sin(4.*x-2.*y);
  float front=rr-max(age,0.)*.78;
  float pulse=smoothstep(0.,.23,age)*exp(-max(age,0.)*.28)*exp(-front*front*4.);
  float fold=sin(11.*rr-1.65*T+1.2*sin(4.*a+p)*smoothstep(.1,.6,r));
  float hill=.18*sin(4.*x+2.*y+p)+.12*sin(6.*y-1.7*x+S)+.06*cos(7.*x+8.*y+T);
  float h=(hill+.085*fold+.026*sin(28.*rr+2.*a-T)) * smoothstep(.08,.86,r);
  h+=pulse*(.43*cos(16.*front)+.085*sin(31.*front))+.1*voice*fold+ripple;
  h+=.24*exp(-rr*rr*5.)*sin(9.*rr-T)-.19*exp(-r*r*20.);
  h+=.038*sin(8.*x+11.*y+2.*T)*cos(12.*x-2.*y);
  info=vec4(rr,pulse,fold,h);
  return vec3(x,y,h);
 }
 float angle=1.72*x-.8*T+S+.73*y+.59*sin(2.4*x+y+p);
 float s=sin(3.2*y+1.6*x+.73*cos(3.*x-T)+p);
 float fold=.63*sin(angle)+.29*cos(1.7*angle-1.8*y+T*.5);
 float hem=sin(5.*y+1.65*sin(2.*x+p)+T);
 float h=fold*(.66+.24*air)+.34*s+.13*hem+.07*sin(9.*y+2.*angle+T);
 float wave=length(uv)-max(0.,age)*1.;
 float pulse=exp(-wave*wave*3.)*exp(-max(age,0.)*.5)*smoothstep(0.,.32,age);
 h+=.17*pulse*cos(12.*wave)+ripple+.11*voice*sin(2.*angle+3.*y);
 info=vec4(y,pulse,s,h);
 return vec3(x+.22*sin(y*3.+p+x),y+.32*fold+.21*cos(3.*y+x-T),h);
}
void main(){
 T=t*.44;S=seed*1.61;
 vec2 uv=vec2(gl_VertexID%(int(grid.x)+1),gl_VertexID/(int(grid.x)+1))/grid*2.-1.;
 uv*=wind<.5?vec2(2.7,3.4):vec2(2.65,1.38);
 U=uv;
 vec4 tmp;
 P=shape(uv,M);
 N=normalize(cross(shape(uv+vec2(.002,0),tmp)-P,shape(uv+vec2(0,.002),tmp)-P));
 float tilt=wind<.5?.66+.09*sin(.47*T+S):.42+.12*cos(T*.36+S);
 P.yz=rot(1.570796-tilt)*vec2(P.y,-P.z);
 P.z=-P.z;
 float zoom=.92+.068*sin(T*.43+S);
 vec2 screen=P.xy*zoom+vec2(0.,wind<.5?-.12:0.);
 screen=rot(.08*sin(S+T*.28))*screen;
 gl_Position=vec4(screen*vec2(.5625,1.),-P.z*.19,1.);
}
