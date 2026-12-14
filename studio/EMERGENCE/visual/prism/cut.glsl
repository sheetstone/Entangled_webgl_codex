#version 300 es
precision highp float;
uniform vec2 res;
uniform float t,seed;
uniform int scene;
uniform vec3 music;
uniform vec4 notes[12];
uniform sampler2D forest;
out vec4 outputColor;
const float pi=3.14159265,tau=6.2831853;
mat2 rot(float a){float s=sin(a),c=cos(a);return mat2(c,-s,s,c);}
float sat(float a){return clamp(a,0.,1.);}
float sq(float a){return a*a;}
float glow(float x){return 1./(1.+x*x);}
float edge(float d,float w){return 1.-smoothstep(.0,w,abs(d));}
float fold(float a,float n){return abs(mod(a+pi/n,tau/n)-pi/n);}
vec2 polar(float r,float a){return r*vec2(cos(a),sin(a));}
float hash(vec2 p){vec3 a=fract(p.xyx*vec3(.1031,.103,.0973));a+=dot(a,a.yzx+33.33);return fract((a.x+a.y)*a.z);}
const vec3 ivory=vec3(1.,.84,.63),ice=vec3(.53,.89,1.),iris=vec3(.68,.43,1.);
vec3 prism(float x){return .64+.36*cos(x+vec3(.25,2.2,4.35));}
// A polished plane sees a moving environment of long narrow slit lights.
vec3 light(vec2 v,float z){
 float x=v.x+.24*sin(2.3*v.y+z)+.23*sin(.34*t+z);
 float y=v.y+.18*cos(v.x*3.-.23*t);
 float h=sin(x*3.7+y*1.4+z),k=cos(y*4.8-x*2.1-z);
 vec3 c=mix(vec3(.016,.024,.095),vec3(.245,.32,.64),.5+.5*h);
 c+=iris*.34*pow(max(0.,k),4.)+ice*.46*glow(5.*(h+.71));
 c+=prism(5.*v.x-3.*y+z)*(.13+.44*glow(9.*k));
 c+=vec3(1.4,1.23,1.35)*(glow(24.*(k-.52))+.66*glow(13.*(h-.91)));
 c+=vec3(.27,.55,.73)*glow(38.*sin(y*3.+x*5.));
 return c*(.35+.65*smoothstep(-.82,.65,h+.36*k));
}
// Triangular pavilion cuts. The second layer travels inside the first.
vec3 mineral(vec2 p,float phase){
 vec2 q=vec2(p.x+.5*p.y,p.y*.866025);
 vec2 id=floor(q),f=fract(q);
 float side=step(1.,f.x+f.y);
 vec2 g=mix(f,1.-f,side);
 vec3 b=vec3(g,1.-g.x-g.y);
 float d=min(b.x,min(b.y,b.z));
 float rnd=hash(id+side*13.);
 vec2 slope=polar(.48+.45*rnd,6.28*rnd+phase);
 vec3 x=light(slope+.54*(g-.4),phase+rnd*3.);
 float facet=step(b.x,b.y)+2.*step(b.z,min(b.x,b.y));
 vec2 v=rot(1.57*facet+phase)*g;
 x=mix(x,light(v-slope,rnd*5.),.26+.38*fract(facet*.35));
 return x*(.6+.46*max(b.z,max(b.x,b.y)))+.38*ice*glow(90.*d);
}
vec3 jewel(vec2 u,float phase,float aa){
 vec2 p=abs(u);
 float s=p.x+p.y;
 float a=atan(p.y,p.x+.00001);
 float face=floor(a*3.81972);
 vec2 n=rot(.523599*floor(a*1.90986))*p;
 vec2 mirror=vec2(p.x-p.y,p.x+p.y);
 float f=step(.56,s)*.75+step(.83,s)*.37;
 vec3 c=light(vec2(n.x+f,n.y)+.23*face,phase);
 vec3 deep=mineral(mirror*2.1+vec2(f,.0),phase);
 c=mix(c,deep,.28);
 float crown=step(.57,s)+step(.83,s);
 vec2 wall=vec2(sign(u.x),sign(u.y))*(.36+.35*crown);
 float slant=step(p.y,p.x);
 vec3 facet=light(wall+slant*.38+u*.14,phase+slant*.38);
 c=mix(c,facet,.39);
 c*=.54+.69*step(.6,fract(dot(wall,vec2(2.5,1.41))+slant*.44))+.25*face/6.;
 c+=.19*prism(8.*a+phase)*glow((s-.75)*13.);
 float e=min(abs(s-.56),abs(s-.83));
 c+=mix(ice,ivory,.55)*(.55*glow(e/(.008+aa))+.4*glow((p.x-p.y)/(.005+aa)));
 return c;
}
float pulse(float coord,float speed,float channel){
 float v=0.;
 for(int i=0;i<12;i++){
  vec4 e=notes[i];float dt=e.x;
  float d=coord-dt*speed;
  v+=e.y*exp(-d*d*32.)*(1.-smoothstep(.0,.5,abs(e.z-channel)));
 }return v;
}
vec3 vine(vec2 p,float r,float a){
 // Logarithmic growth by phi per quarter turn. Intersections count 5, 8 or 13 starts.
 float l=log(r),z=l-t*(seed==3.?.081:.057);
 float angle=a-t*.086+.15*sin(t*.14+z);
 float n=seed==1.?5.:seed==2.?13.:seed==3.?3.:8.;
 float m=seed==1.?8.:seed==2.?21.:seed==3.?5.:13.;
 float u=(angle-3.26425*z)*n/tau;
 float v=(angle+1.247*z)*m/tau;
 vec2 grid=vec2(u,v);
 vec2 cell=fract(grid)-.5;
 float aa=min(.09,3./(r*res.y));
 float down=pulse(l+3.3,1.2,0.),up=pulse(l+3.3,2.3,2.);
 float phase=1.5*sin(z*2.+t*.25)+.27*cell.x+.037*music.x;
 vec2 uv=vec2(fold(angle-1.8*z,5.)*4.,z)*2.4;
 vec3 under=mineral(uv,phase*.65);
 vec2 g=cell*2.;
 vec2 k=vec2(g.x,g.y*.66);
 float shape=abs(k.x)+abs(k.y);
 vec3 c=mix(under,jewel(k,phase,aa),.76-.36*smoothstep(.85,1.,shape));
 float shade=smoothstep(-.5,.47,cell.x);
 c*=.32+1.24*shade+.18*cos(t*1.2-l*5.);
 c*=mix(vec3(.55,.78,1.12),vec3(1.06,.65,1.06),.5+.5*sin(2.*angle-3.*z));
 float rail=.5-abs(cell.x),rib=.5-abs(cell.y);
 vec3 gold=mix(iris,ivory,.78);
 c+=gold*(.25+down*.65)*glow(rail*14.)+gold*(1.0+down)*glow((rail-.017)/(.006+aa));
 c+=ice*(.41+.83*up)*glow(rib/(.005+aa));
 c+=prism(9.*l+angle*3.)*(.31+.76*up)*glow((shape-.53)/(.02+aa));
 c+=vec3(1.4,1.22,1.38)*(.35+up+music.z)*glow(rail*27.)*glow(rib*10.);
 c+=ice*.19*glow(rail*4.8);
 c*=1.+.1*music.x;
 c=mix(c,vec3(.96,.84,1.33),1.-smoothstep(.02,.19,r));
 c+=vec3(1.,.91,.8)*1.4*glow(r*14.);
 return c;
}
vec3 rose(vec2 p,float r,float a){
 float n=seed==2.?12.:seed==3.?6.:8.;
 float th=a-pi*.5;
 float k=fold(th,n);
 float s=log(r)-.036*t+.09*cos(8.*th+.33*sin(.17*t));
 float sp=seed==1.?1.06:1.36;
 float j=floor(s/sp+.46);
 float depth=exp(s-sp*j);
 vec2 q=polar(depth,k);
 vec2 m=vec2(q.y,q.x);
 float bend=.16*sin(.29*t+seed);
 float arc=length((m-vec2(-.525,.59))*vec2(1.,.78))-1.01-bend;
 float arch=length((m-vec2(-.54,.57))*vec2(1.,.78))-.90-bend;
 float age=(s+.46*sp-sp*j)/sp;
 float phase=1.04*cos(2.6*depth+.21*t)+.04*music.x;
 float aa=min(.03,1.65/(r*res.y));
 float d=fold(th+sin(s*.93+t*.12)*.32,n);
 vec2 b=polar(depth,d);
 vec3 c=mineral(b*vec2(4.,6.),phase)*.62;
 vec2 pet=vec2(q.y*3.3,(q.x-1.04)*1.68);
 float gem=abs(pet.x)+abs(pet.y);
 vec3 gemcol=jewel(pet,phase+1.7,aa);
 c=mix(c,gemcol,.88*(1.-smoothstep(.99,1.01,gem)));
 c*=vec3(.7,.89,1.05)*(.5+.4*cos(k*8.));
 float a2=fold(th+.21*sin(.4*t),n);
 vec2 lens=polar(depth,a2);
 float loop=length(lens-vec2(1.34,.0))-.405;
 float rib=abs(length(m-vec2(-.10,1.05))-.48);
 float u=0.,v=0.;
 for(int i=0;i<12;i++){
  vec4 e=notes[i];float h=pow(max(0.,cos(th-tau*e.w/8.)),16.);
  u+=e.y*h*(1.-step(.5,e.z));v+=e.y*h*step(1.5,e.z);
 }
 float ring=abs(depth-.955);
 vec3 rail=vec3(1.2,.88,.62)*(.57+u);
 c+=rail*(glow(arc/(aa+.004))+.6*glow(arch/(aa+.003))+.19*glow(arc*27.));
 c+=ice*(.63+v)*(glow(rib/(aa+.003))+.78*glow(loop/(aa+.004))+.4*glow((gem-1.)/(.01+aa)));
 c+=ivory*(.5+u)*glow(ring/(aa+.002));
 c+=vec3(.28,.52,.83)*(.12+.5*v)*glow(q.y*7.)+iris*.22*glow(loop*10.);
 c+=vec3(1.1,.79,.68)*(.2+u+v)*glow(26.*q.y)*glow(10.*(depth-1.5));
 float f=fract(age+.5)-.5;
 vec2 link=vec2(f*4.,(k-.5*pi/n)*n*.59);
 vec3 bridge=jewel(link,1.4+.09*sin(t*.18),aa)*.77;
 float outer=abs(link.x)+abs(link.y);
 bridge+=ivory*.7*glow((outer-1.)/(aa+.015));
 bridge+=ice*.54*glow(f/(aa+.003));
 c=mix(bridge,c,smoothstep(.025,.16,abs(f)));
 return c+mineral(polar(s,fold(th,8.))*3.,phase)*.08;
}
vec3 canopy(vec2 p,float r,float a){
 vec2 asp=vec2(res.y/res.x,1.);
 vec2 uv=gl_FragCoord.xy/res;
 vec3 trunk=texture(forest,uv).rgb;
 float k=fold(a-pi*.5,seed==1.?8.:6.);
 vec2 ray=polar(r,k);
 vec2 b=vec2(ray.y,ray.x-.85)*1.26;
 vec2 v=rot(.18*sin(t*.22))*b;
 vec3 back=texture(forest,.5+.5*asp*v).rgb;
 vec3 side=texture(forest,.5+vec2((abs(p.x)-1.66)*.33,(p.y+.25)*.54)).rgb;
 float lens=length(ray-vec2(.88,0.))-.75;
 float u=length(ray-vec2(1.28,-.46))-1.01;
 vec3 gem=mineral(ray*vec2(2.,3.8),.74*sin(t*.21)+2.);
 vec3 c=mix(vec3(.012,.024,.072),gem*.51,smoothstep(.19,1.6,r));
 c+=ice*.23*glow((r-.72)*4.);
 c+=vec3(.63,.85,.95)*back*.49;
 c+=side*vec3(.7,.73,1.1)*smoothstep(.47,1.48,abs(p.x));
 c+=vec3(.55,.69,.83)*(.31*glow(155.*u)+.16*glow(28.*u));
 c+=ivory*.41*glow(205.*lens);
 vec3 halo=vec3(.0);
 for(int i=0;i<12;i++){
   vec2 ofs=polar(1.7+float(i)*.92,float(i)*2.4)/res;
   halo+=texture(forest,uv+ofs).rgb;
 }
 c+=halo*.012;
 float cover=smoothstep(.056,.103,max(trunk.b,trunk.r));
 c=mix(c,trunk*1.05+.19*c,cover);
 c+=.36*pow(trunk,vec3(3.));
 return c;
}
// The opposing intervals of Between Twelve Notes become a procession of pointed arches.
vec3 nave(vec2 p){
 p.y-=.04;
 float r=length(p),a=atan(p.y,p.x);
 float rad=max(.01,r);
 vec2 d=polar(log(rad)*1.32-t*.105,fold(a+.055*t,12.)*3.);
 vec3 c=mineral(d*2.,.21*t)*.34;
 float sun=fold(a,12.);
 c+=jewel(vec2(sun*6.,(r-.185)*5.),.2*t,.012)*.52*glow((r-.19)*5.);
 vec2 satellite=vec2(abs(p.x)-1.27,p.y-.14);
 float radius=max(.01,length(satellite));
 vec2 volute=vec2(atan(satellite.y,satellite.x)+log(radius)*2.25-t*.14,log(radius)-t*.11);
 vec2 lattice=fract(vec2(volute.x*8./tau,volute.y*2.5))-.5;
 vec3 scroll=jewel(lattice*1.83,1.+sin(volute.y),.013);
 scroll+=ivory*.62*glow((.5-abs(lattice.x))*45.);
 scroll+=ice*.76*glow(13.*radius);
 c=mix(c,scroll*.97,smoothstep(.58,1.26,abs(p.x)));
 float path=t*.27;
 float side=sign(p.x);
 float floorD=.64;
 float lift=p.y<0.?floorD/(-p.y):44.;
 float ref=smoothstep(.0,.15,-p.y);
 float idx=seed==1.?1.25:seed==2.?.82:seed==3.?1.52:1.;
 vec2 walk=vec2(p.x*lift,lift-path*-1.);
 vec2 tile=fract(rot(.785398)*walk*1.72)-.5;
 vec3 floorCol=jewel(tile*1.56,.5,.01);
 for(int i=12;i>=0;--i){
   float z=(float(i)+1.-fract(path))*idx;
   vec2 q=p*z;
   bool mirror=q.y< -floorD;
   if(mirror)q.y=-q.y-2.*floorD;
   float h=q.y;
   q.x=abs(q.x);
   float fade=smoothstep(.22,.92,z)*(1.-smoothstep(8.,13.,z));
   float rib=length(vec2(q.x+.53,max(0.,h-.18)))-1.53;
   if(rib<-.59||rib>.72)continue;
   fade*=smoothstep(-.59,-.3,rib)*(1.-smoothstep(.30,.72,rib));
   float aa=1.68*z/res.y;
   float code=mod(float(i)+floor(path),12.);
   float hit=0.;
   for(int j=0;j<12;j++){
     vec4 e=notes[j];
     hit+=e.y*(1.-smoothstep(.0,1.8,abs(mod(e.w-code+6.,12.)-6.)))*(e.z==2.?smoothstep(-.45,.65,h):1.-smoothstep(-.55,.95,h));
   }
   float phase=.27*code+.23*t;
   float angle=atan(h-.18,q.x+.53);
   float ring=abs(rib+.03);
   vec2 cut=vec2(rib,angle*1.55)*4.1;
   vec3 color=mineral(cut,phase);
   vec2 shard=vec2((q.x-.97)*7.3,(h+.32)*.93);
   float pillar=abs(shard.x)+max(0.,shard.y-.34)*2.8;
   float rim=abs(pillar-1.)*.14;
   float needle=1.-smoothstep(.965,1.04,pillar);
   float arch=(1.-smoothstep(.152,.159,ring))*smoothstep(-.14,.22,h);
   vec2 stone=vec2((rib+.03)*6.3,fract(angle*11.)*1.55-.775);
   vec3 crown=jewel(stone,phase,aa*.7);
   color=mix(color,crown,.76*arch);
   color=mix(color,jewel(shard*vec2(.91,1.45),phase,aa*.48),needle);
   float archway=length(vec2(q.x+.31,max(0.,h-.05)))-1.54;
   float fillet=min(abs(archway),min(abs(ring-.15),abs(ring-.127)));
   float rail=min(fillet,rim);
   float offset=abs(abs(q.x-1.32)-.053);
   float trim=min(rail,offset+.62*max(0.,h-.3));
   float mask=max(max(needle,arch),.86*smoothstep(.03,.19,rib));
   vec3 line=mix(vec3(1.3,.91,.67),ice,step(.05,rib));
   float key=glow(18.*(q.x-.96))*glow(9.*(h-.275));
   color*=.75+.18*cos(code*1.8)+.23*hit;
   color+=ice*.18*glow(8.*rib);
   color+=.32*prism(phase+angle*14.)*glow(28.*trim);
   float spec=glow(trim/(aa+.0038))+.18*glow(trim*42.);
   float fog=exp(-.045*z);
   color=mix(vec3(.38,.42,.74),color,fog);
   if(mirror)color*=vec3(.66,.82,.93);
   c=mix(c,color,fade*mask);
   c+=fade*line*(.56+hit*.77)*(spec+1.4*key)*exp(-.093*z);
 }
 c=mix(c,c*vec3(.58,.69,.88)+floorCol*.32,ref*smoothstep(.1,.57,-p.y));
 c+=vec3(.94,.84,1.1)*glow(rad*12.)*.63;
 c+=ice*.12*glow(rad*2.35);
 return c;
}

#include response
void main(){
 vec2 p=(2.*gl_FragCoord.xy-res)/res.y;
 float r=max(.0001,length(p)),a=atan(p.y,p.x);
 vec3 c;
 if(scene==1)c=nave(p);
 else if(scene==5)c=vine(p,r,a);
 else if(scene==3)c=rose(p,r,a);
 else if(scene==6)c=canopy(p,r,a);
 else if(scene==2)c=duet(p);
 else if(scene==4)c=breath(p);
 else if(scene==7)c=storm(p);
 else c=bloom(p,r,a);
 c*=1.15-.32*dot(p,p)*.45;
 c=mix(vec3(dot(c,vec3(.24,.65,.11))),c,1.43);
 c=max(c,vec3(.0));
 c=1.-exp(-c*(scene==1?1.34:1.6));
 c=c*c*(2.62-1.62*c);
 outputColor=vec4(pow(max(c,0.),vec3(.83)),1.);
}
