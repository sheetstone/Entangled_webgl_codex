#version 300 es
precision highp float;
precision highp int;
uniform float t,seed,style,dir,field,hit,vocal,turn,order,count;
uniform vec2 size;
out vec3 flux;
const float tau=6.2831853;
mat2 R(float a){float c=cos(a),s=sin(a);return mat2(c,s,-s,c);}
uint mixbits(uint x){x^=x>>16;x*=0x7feb352du;x^=x>>15;x*=0x846ca68bu;return x^(x>>16);}
float rnd(uint x){return float(mixbits(x))*(1./4294967296.);}
void main(){
 uint id=uint(gl_VertexID)+uint(seed)*171971u;
 float a=rnd(id),b=rnd(id+19289117u),c=rnd(id+179189u),d=rnd(id+819182u);
 float j=mod(float(gl_VertexID),9.)-4.;
 float S=seed*1.731,T=t*.235+S;
 float f=field,H=.5+.5*sin(T*.67);
 float rows=style<.5?48.:(style<1.5?26.:72.);
 float rawB=b; float thread=(floor(b*rows)+.5)/rows;
 b=mix(b,thread,(.97-.25*pow(c,5.))*smoothstep(.0,.33,field));
 float z=(b-.5)*2.,u=tau*a+.18*T+.07*z;
 float k=j*.25;
 float ph=k*(.08+.83*f)+.12*sin(j*2.+T)*f;
 float q=u+ph;
 float v=z+.15*k;
 // A continuous membrane; neighboring filaments share a drift, with fine independent ridges.
 float ridge=floor(68.*rawB)/68.;
 v+=.026*sin(27.*ridge+T+2.*u)+.012*cos(74.*ridge-3.*u+T);
 float twist=sin(2.*q+T*.59)+.43*cos(3.*q-T*.35+v);
 float lobe=cos(q*3.+.8*T+ph);

 vec3 p;
 if(style<.5){
   float radius=.83+.29*twist+.32*v+.23*cos(v*3.7+q*2.+T*.38);
   float zed=.53*sin(2.*q+.83*T+v*1.8)+.29*cos(3.*q-v+T)+.21*k;
   p=vec3(radius*cos(q),radius*sin(q),zed);
   p.xz=R(.7*v+.3*twist)*p.xz;
 }else if(style<1.5){
   float x=(a-.5)*4.9;
   float m=1.6*x+ph+T*.77;
   float throat=.6+.46*sin(2.*x+T*.6);
   p=vec3(x+.26*sin(m*1.5+v),.48*sin(m+.7*v)+v*throat,.75*cos(m+v)+.33*k);
   p.yz=R(.77*x+.6*sin(T*.5)+v)*p.yz;
 }else{
   float angle=u+.62*sin(3.*u+v*2.+T*.47)+v*1.83;
   float radius=1.+.39*cos(3.*u+T*.41)+.27*v+.09*k;
   p=vec3(radius*cos(angle),radius*sin(angle),.61*sin(3.*u+T*.41)+.32*v);
   p.yz=R(v*.83+.37*sin(2.*u+T))*p.yz;
 }
 vec3 shell=vec3(cos(u)*sqrt(1.-z*z),sin(u)*sqrt(1.-z*z),z);
 shell*=.385+.019*sin(5.*u+T)*sin(6.*z)+.014*k;
 // A minority of seeds takes the reciprocal path: the more tightly the surface
 // closes, the farther the outer filaments travel.
 float inverse=step(.887,d)*(1.-step(.963,d));
 float bloom=pow(f,.74);
 vec3 opposite=p;
 p=mix(shell,p*(.66+.26*f),bloom);
 p=mix(p,opposite*(1.55-1.36*f),inverse);
 p*=1.-.06*order*turn;
 p.xz=R(.41*sin(.42*T)+.42*sin(.12*T))*p.xz;
 p.yz=R(.38+.36*cos(.53*T)+.3*dir)*p.yz;
 p.xy=R(.22*sin(T*.51)+.11*dir+.07*seed)*p.xy;
 p+=.064*bloom*sin(3.8*p.yzx+T*.59+sin(p.zxy*2.7-T*.47));
 p+=.013*bloom*sin(12.*p.zxy-T+sin(6.*p.yzx+.7*T));
 p+=.045*shell*sin(13.*z+q*2.-T*1.6)*(.3+vocal);
 p*=1.+.021*hit;
 float dust=step(.963,d);
 vec3 jitter=vec3(c-.5,rnd(id+997u)-.5,rnd(id+89123u)-.5);
 p+=jitter*(.003+.95*dust*pow(c,3.)+.006*f*f);
 float bg=step(.993,d);
 p=mix(p,jitter*vec3(6.1,3.8,4.)+.085*sin(T+5.*jitter.zxy),bg);
 float lens=3.7/(4.-p.z);
 float focus=abs(p.z-.26*sin(T*.6));
 float blur=.6*focus*focus+bg*2.;
 float px=clamp((1.94+blur+2.1*pow(c,18.))*size.y/900.,1.25,14.);
 gl_PointSize=px;
 gl_Position=vec4(p.xy*lens*vec2(size.y/size.x,1.),0.,1.);
 vec3 cold=vec3(.105,.59,.74),warm=vec3(1.,.245,.059);
 float tint=smoothstep(-.85,.85,sin(q+T*.35+v*1.45)+.48*k+.35*dir);
 if(style>1.5){cold=vec3(.25,.24,.86);warm=vec3(1.,.31,.08);}
 vec3 color=mix(cold,warm,tint);
 float fine=.5+.5*sin(48.*v+3.*q+T);
 float edge=pow(abs(z),14.);
 float light=pow(.5+.5*sin(q*2.-T+v*3.+k*.47),5.);
 color=mix(color,vec3(1.,.87,.63),.62*light+.28*edge);
 float power=(.085+1.35*light+edge*1.35)*(.36+.64*fine)*(.47+1.6*pow(c,7.));
 power*=mix(.105+1.06*f,.65*(1.-f)+.035,inverse);
 float spark=pow(max(0.,cos(q-.72*T+2.*v)),20.);
 power*=1.+spark*turn*(.5+2.2*order);
 power=mix(power,.38+2.9*pow(a,5.),dust);
 power*=1.+.22*vocal+.12*hit;
 flux=color*power*(size.y*size.y/count)*1.2*lens/(px*px);
}
