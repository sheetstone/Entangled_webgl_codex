#version 300 es
precision highp float;
uniform float t,h,heat,ring,bubble,song,ray;
out vec3 ink;
float hash(uint x){x^=x>>16;x*=0x7feb352du;x^=x>>15;x*=0x846ca68bu;x^=x>>16;return float(x)/4294967296.;}
mat2 turn(float a){return mat2(cos(a),sin(a),-sin(a),cos(a));}
void main(){
 uint i=uint(gl_VertexID),j=i/2048u;
 float tau=6.2831853;
 float v=hash(j+133u),k=hash(j+833u),n=hash(i+101u);
 float u=tau*(float(i%2048u)+hash(j))/2048.;
 float T=t*.34;
 float fire=smoothstep(20.,28.,t);
 float free=smoothstep(.4,7.9,abs(t-24.));
 float flow=free*(.8+.24*sin(T*1.4)+.12*heat+.06*song);
 float a=u+T*.53+.27*v;
 float b=tau*v+.64*sin(3.*a-T)+.4*cos(5.*a+T);
 float wave=sin(2.*a+.9*T+1.4*sin(a-.6*T))+cos(3.*a-1.2*T+1.5*v);
 float r=.167+.047*cos(T*1.35)+.009*bubble+.018*sin(3.*a+T);
 float w=.5+.5*cos(b+flow*(1.8*wave+.55*sin(6.*a-2.*T)));
 float plume=.5+.5*sin(a+.53*sin(3.*a+T));
 float width=mix(1.08+.42*wave,.48+1.18*plume+.24*wave,fire);
 float silk=.06+flow*max(.12,width);
 float depth=sin(b+.8*wave*flow);
 r+=silk*(.03+w)+.012*flow*sin(19.*a+T*3.+v*6.)+.018*ring*sin(8.*a+4.*T);
 vec2 p=vec2(cos(a),sin(a))*r;
 float aspect=mix(1.85,.85,fire);
 p*=mix(vec2(1),vec2(aspect,.74+.46*fire),free);
 p.y+=flow*(1.-fire)*(.21*sin(3.*p.x+1.4*T+.55*depth)+.11*p.x);
 p.x+=flow*fire*.28*sin(3.*p.y-T+depth*.93);
 p+=.1*flow*depth*vec2(sin(T),cos(.7*T));
 p*=turn(.16*sin(T*.7)+.17*fire);
 p+=free*vec2(.32*cos(T*.7),-.24*fire+.13*sin(T));
 float mist=pow(k,8.);
 p+=vec2(n-.5,hash(i+99u)-.5)*(.002+.18*mist)*(.3+free);
 float px=max(1.25,h/620.)*(1.+mist);
 bool mote=hash(i+373u)>.991;
 if(mote){p+=vec2(sin(T+27.*n),cos(T*.7+41.*n))*(.04+.37*mist)*(.26+free);px*=1.6;}
 gl_PointSize=px;
 gl_Position=vec4(p*vec2(.5625,1),0.,1.);
 vec3 cold=vec3(.20,.64,.71),warm=vec3(1.,.33,.082);
 float vein=.5+.5*sin(b+.55*wave+2.*T);
 float gold=mix(fire,1.-fire,smoothstep(.73,.99,vein));
 vec3 col=mix(cold,warm,gold);
 col=mix(col,vec3(1.,.81,.58),.27+.22*cos(b+T));
 float fleck=.10+1.6*pow(hash(j+344u),8.);
 float bright=(.09+pow(.5+.5*sin(4.*a+3.*v+T+wave),3.))*(.7+.3*depth);
 ink=3.45*col*fleck*bright*(.011+.35*free)*(.9+.47*ray+.25*ring)*pow(h/540./px,2.)*(.27+1.4*n);
 if(mote)ink*=13.;
}
