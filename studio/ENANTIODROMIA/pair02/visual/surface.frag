#version 300 es
precision highp float;
uniform float t,seed,wind,air,age,voice,exchange,breath;
in vec3 P;
in vec3 N;
in vec4 M;
in vec2 U;
out vec4 o;
float hash(vec2 p){vec3 v=fract(vec3(p.xyx)*vec3(.1031,.103,.0973));v+=dot(v,v.yzx+33.33);return fract((v.x+v.y)*v.z);}
float noise(vec2 p){
 vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);
 return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),mix(hash(i+vec2(0,1)),hash(i+1.),f.x),f.y);
}
float ridge(float v,float w){
 float d=fwidth(v);
 return (1.-smoothstep(w,w+d*.72,abs(fract(v+.5)-.5)))*(1.-smoothstep(.25,.85,d));
}
void main(){
 vec3 n=normalize(N);
 float T=.44*t,S=seed*1.61;
 float g=noise(U*5.)*.54+noise(U*13.)*.24+noise(U*32.)*.13+noise(U*81.)*.09;
 float fleck=noise(U*370.);
 float tilt=wind<.5?.66+.09*sin(.47*T+S):.42+.12*cos(T*.36+S);
 vec3 view=vec3(0,-cos(tilt),sin(tilt));
 float rim=pow(1.-abs(dot(n,view)),3.);
 float side=dot(n,normalize(vec3(-.75,.56,.43)));
 float glint=pow(max(0.,dot(n,normalize(vec3(-.4,.87,.54)+view))),12.);
 vec3 col;
 if(wind<.5){
  float island=M.w+.15*(g-.5)+.006*(fleck-.5);
  float s=island*11.+M.x*2.9+.24*sin(3.*U.y+S+T);
  float grain=ridge(s*5.,.06);
  float seam=ridge(s,.015);
  float gold=smoothstep(.51,.78,g+.12*M.z+.13*sin(M.x*7.+T))+.58*M.y;
  float crack=ridge(M.x*1.84+.52*g-.17*T,.009);
  col=vec3(.012,.021,.029)*(.14+.91*max(side,0.)+.5*grain);
  col+=vec3(.13,.18,.21)*(rim*.12+glint*.4)*(.6+fleck);
  float edge=seam*(.08+gold)*(.47+fleck)+grain*.065*gold+crack*.5;
  float lava=pow(gold,3.)*(.11+fleck)*(.1+.46*max(0.,side));
  col+=vec3(1.,.39,.086)*(edge*(.48+gold)+lava+glint*gold*.36);
  col+=vec3(1.,.69,.3)*pow(fleck,9.)*gold*3.5;
  col*=.24+.65*exp(-.75*length(U));
  col=mix(col,col.bgr*vec3(.55,1.33,.94),exchange*.6);
 }else{
  float s=U.y*13.+1.3*g+.5*sin(4.*U.x+T+U.y)+.5*M.w;
  float line=ridge(s*6.,.037), hem=ridge(s,.014);
  float jade=smoothstep(-.58,.79,M.z+.39*sin(U.y+S)+.45*(g-.5));
  float glow=.54+.46*dot(n,normalize(vec3(-.6,.72,.21)));
  col=mix(vec3(.003,.036,.04),vec3(.62,.99,.85),pow(glow,2.8));
  col=mix(col,vec3(.94,.76,.48),.55*jade*glow);
  col*=.54+.35*g+.26*line+.21*fleck;
  col+=vec3(.43,.84,.75)*(rim*.35+hem*.25+glint*.23);
  col*=.16+.84*smoothstep(-1.5,.55,P.z);
  col+=vec3(.97,.47,.12)*(M.y*.7+exchange*hem*.41+smoothstep(.73,.86,g)*hem*2.);
  col=mix(vec3(.82,.723,.566),col,1.-smoothstep(1.19,1.38,abs(U.y)));
 }
 o=vec4(col,1.);
}
