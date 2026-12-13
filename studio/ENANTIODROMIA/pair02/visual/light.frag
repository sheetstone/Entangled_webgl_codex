#version 300 es
precision highp float;
uniform sampler2D image;
uniform vec2 size;
uniform float hinge,seed,t,wind,age,exchange,voice;
out vec4 o;
float hash(vec2 x){vec3 p=fract(x.xyx*.1031);p+=dot(p,p.yzx+33.33);return fract((p.x+p.y)*p.z);}
void main(){
 vec2 uv=gl_FragCoord.xy/size;
 vec2 p=(2.*uv-1.)*vec2(size.x/size.y,1.);
 vec4 raw=textureLod(image,uv,0.);
 vec3 c=raw.rgb+(1.-raw.a)*vec3(.82,.723,.566)*wind;
 vec3 bloom=vec3(0.);
 for(int i=2;i<=7;i++)bloom+=textureLod(image,uv,float(i)).rgb;
 float T=.44*t,S=seed*1.61;
 float contact=exp(-abs(age)*2.1)*smoothstep(-1.25,-.55,age);
 vec2 anchor=vec2(.09*sin(T*.65+S),.28+.05*sin(T+S));
 if(wind>.5)anchor=vec2(.51*sin(.48*T+S),.29+.21*cos(.73*T+S));
 anchor.y-=.42*contact;
 float close=1.-smoothstep(.0,wind>.5?4.45:2.09,abs(hinge));
 anchor=mix(anchor,vec2(0.,.055*sin(hinge)),close);
 float radius=(wind<.5?.13:.098)*(1.+.095*voice);
 radius=mix(radius,.151,close);
 vec2 s=(p-anchor)/radius;
 float d=length(s);
 vec3 gold=vec3(1.,.43,.076);
 c+=bloom*(wind>.5?.013:.045);
 c*=1.-.31*dot(uv-.5,uv-.5);
 if(wind<.5){
  c+=gold*exp(-max(0.,d-1.)*1.03)*(.31+contact);
  c=1.-exp(-c*1.28);
 }else{
  c=mix(c,vec3(.98,.884,.735),.26*smoothstep(-.45,.81,p.y));
  c=1.-exp(-c*2.55);
 }
 vec3 n=vec3(s,sqrt(max(0.,1.-d*d)));
 float lit=max(0.,dot(n,normalize(vec3(-.41,.81,-.33))));
 vec3 core=vec3(.004,.006,.009)+gold*(pow(lit,3.)*.97+.55*pow(min(d,1.2),19.));
 if(wind>.5)core=vec3(.95,.087,.014)*(.42+1.1*max(0.,dot(n,normalize(vec3(-.65,.65,.3)))))+gold*pow(min(d,1.2),12.)*.4;
 if(close>0.){
  float theta=atan(s.y,s.x+.0001);
  float ring=d+.023*cos(8.*theta+hinge)+.038*sin(3.*theta-2.*hinge);
  float lines=pow(.5+.5*cos(29.*ring+2.*sin(6.*theta+hinge)),12.);
  vec3 echo=gold*(.52*exp(-abs(d-1.)*1.42)+.14*lines*exp(-abs(d-1.)*.66));
  float reach=smoothstep(.0,.88,close*1.7-.36*exp(-.48*d));
  c=mix(c,echo+vec3(.002,.004,.007),reach);
  core=mix(core,vec3(.006,.004,.006)+gold*(.91*pow(min(d,1.2),21.)+.23*pow(lit,2.)),close);
 }
 c=mix(c,core,1.-smoothstep(.982,1.008,d));
 float grain=hash(gl_FragCoord.xy)-.5;
 o=vec4(pow(max(c,vec3(0.)),vec3(.55))+.024*grain,1.);
}
