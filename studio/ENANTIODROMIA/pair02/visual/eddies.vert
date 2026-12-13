#version 300 es
precision highp float;
uniform float hinge,t,seed,voice,wind,age,exchange,breath,air,threads;
uniform vec2 size;
out vec4 pigment;
float h(float i){return fract(sin(i*.319+seed)*437.83);}
void main(){
 float id=float(gl_VertexID);
 float T=t*.44,S=seed*1.61;
 vec2 p;
 if(threads>.5){
  float j=floor(id/1536.);
  float x=mod(id,1536.)/1535.;
  float k=h(j+923.)-.5;
  float u=x*2.25;
  float contact=exp(-abs(age)*2.1)*smoothstep(-1.25,-.55,age);
  vec2 anchor=vec2(.51*sin(.48*T+S),.29+.21*cos(.73*T+S)-.42*contact);
  float signX=j<18.?-1.:1.;
  float s=signX*u;
  float q=2.95*s+S-T;
  float a=.18*sin(q)+.17*cos(1.54*q+T*.38)+.14*sin(2.3*s+.46*T+6.*k);
  p=anchor+vec2(s,a*sin(x*2.87)+(.7+.32*voice)*k*(1.-cos(4.*x))*.62);
  p.y+=.11*sin(s*5.+T+k*2.)*sin(3.*x);
  pigment=vec4(mix(vec3(.61,.108,.019),vec3(.95,.79,.39),h(j+3.)),(.24+.14*voice+.13*exchange)*pow(1.-x,.68));
 }else{
  float b=h(id+5.),c=h(id+87.);
  float life=fract(h(id+109.)+T*(.039+.057*c));
  p=vec2(h(id+57.)*4.8-2.4,b*2.76-1.38);
  if(wind>.5){
   p.x=mod(p.x+.18*T+2.4,4.8)-2.4;
   p.y+=.25*sin(T*.83+3.2*p.x+2.*b)+.07*cos(5.*p.x+S);
   pigment=vec4(mix(vec3(.009,.11,.1),vec3(.91,.24,.04),step(.74,c)),.35);
  }else{
   float dt=max(0.,age);
   float impulse=smoothstep(0.,.3,dt)*exp(-1.23*dt);
   p.y+=.22*sin(T+b+5.*c)+life*.28+impulse*(.2+1.1*c);
   p.x+=.17*sin(.8*T+15.*c);
   pigment=vec4(1.,.45+.39*b,.11,.31+impulse);
  }
  pigment.a*=pow(sin(3.14159*life),2.)*(.26+.74*c);
 }
 pigment.a*=smoothstep(.0,wind>.5?4.45:2.09,abs(hinge));
 gl_Position=vec4(p.x*.5625,p.y,0.,1.);
 gl_PointSize=max(1.25,(1.+3.*pow(h(id+111.),12.))*size.y/900.);
}
