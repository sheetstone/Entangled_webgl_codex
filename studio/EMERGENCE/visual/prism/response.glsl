uniform vec4 form;
const vec3 amber=vec3(1.15,.7,.37),mint=vec3(.45,1.08,.93);
float beam(float x,float w){return glow(x/max(w,.64*fwidth(x)));}
vec3 orb(vec2 p,float side,float split){
 float r=length(p),a=atan(p.y,p.x);
 float angle=a+side*(.32*split+.08*sin(t*.45));
 float n=seed==1.?9.:seed==2.?5.:seed==3.?14.:7.;
 float rho=sqrt(abs(1.-r*r)+.004);
 float twist=.39*rho+.07*t;
 vec2 q=polar(r,fold(angle+twist,n));
 vec2 m=polar(r,fold(angle-twist,2.*n));
 float arch=length(q-vec2(.52,0.))-.406;
 float cut=length(m-vec2(.54,-.14))-.29;
 float phase=1.3*rho+.38*sin(.27*t)+.2*side*split;
 vec3 stone=jewel(vec2(q.y*3.1,(q.x-.56)*2.2),phase,.004);
 vec3 bg=mineral(m*vec2(6.,12.)+rho,phase);
 vec3 c=mix(bg,stone,.56-.35*tanh(arch*21.))*(.45+.41*rho);
 c+=ivory*(.42*beam(arch,.0035)+.19*glow(arch*26.));
 c+=ice*(.37+.46*music.z)*beam(cut,.004);
 float w=sin(34.*rho+.34*t+3.*cos(n*angle+4.*rho));
 c+=prism(6.*rho+angle*3.)*(.16+.26*music.x)*glow(w*6.);
 c+=ivory*.48*glow(r*13.);
 c*=mix(vec3(.57,.94,1.),vec3(1.14,.72,.83),.5+.5*side);
 c*=1.-smoothstep(.974,1.01,r);
 c+=vec3(.99,.91,1.)*(beam(r-1.,.005)+.27*glow((r-1.)*22.)+.3*beam(r-.953,.002));
 return c;
}
vec3 duet(vec2 p){
 float s=clamp(form.x/1.18,0.,1.);
 p=rot(.14*sin(t*.24)+seed*.27)*p;
 vec2 gap=vec2(.65*s,.11*s*sin(.39*t));
 vec2 l=p+gap,r=p-gap;
 float x=length(l),y=length(r);
 float a=atan(p.y,p.x);
 float R=.8+.04*sin(.26*t);
 vec2 polarGrid=polar(length(p),fold(a+.04*t,6.));
 vec3 c=mineral(3.*polarGrid,.3)*.32;
 float d=abs(x-y),h=x+y;
 float fr=cos(31.*x-1.24*t)+cos(31.*y-1.24*t+1.4*s);
 c+=mix(ice,amber,smoothstep(-.2,.2,p.x))*(.12+.23*sq(fr))*(.18+.82*glow(3.*sin(h*10.-.55*t)));
 c+=.44*prism(2.*h)*beam(sin(h*6.3-.4*t),.055);
 float inside=1.-smoothstep(R-.04,R+.04,min(x,y));
 c*=1.-.81*inside;
 c+=(orb(l/R,-1.,s)+orb(r/R,1.,s))*(1.-.52*(1.-smoothstep(R-.07,R+.025,max(x,y))));
 c+=ivory*(.5+.3*music.z)*glow((x-R)*33.)*glow((y-R)*33.);
 c+=.16*prism(15.*d)*sq(fr)*inside;
 return c;
}
// Three families of geodesic crystal cells. Each follows one recorded phase.
vec3 breath(vec2 p){
 float lock=form.w;
 vec2 uv=rot(t*.019+.24*seed)*p;
 float rad=length(uv);
 float span=atan(uv.y,uv.x);
 float warp=.48*sin(.16*t+rad*2.)+.19*(1.-lock);
 float order0=seed==1.?4.:seed==2.?7.:seed==3.?3.:5.;
 uv=polar(rad,fold(span+warp,order0));
 uv=uv*(.49+(.55+.067*sin(t*.21))*rad*rad);
 uv.y+=.11*sin(uv.x*3.4-t*.19)*smoothstep(.0,.37,uv.x);
 uv.x+=.08*cos(3.*uv.y+.17*t);
 uv*=.855;
 uv*=1.37+.13*seed+.08*sin(.19*t);
 vec2 factor=vec2(1.,1.7320508);
 vec2 a=mod(uv+.5*factor,factor)-.5*factor,b=mod(uv,factor)-.5*factor;
 vec2 q=dot(a,a)<dot(b,b)?a:b;
 vec2 id=uv-q;
 float group=mod(round(id.x*2.+id.y*2.31),3.);
 float ph=group<.5?form.x:group<1.5?form.y:form.z;
 float f=.5+.5*cos(ph);
 float h=hash(round(id*4.));
 float n=6.;
 float spin=.22*sin(ph)+.09*t+(1.-lock)*h*2.;
 float r=length(q),ang=atan(q.y,q.x);
 float rim=max(abs(q.x),dot(abs(q),vec2(.5,.866025)));
 float size=.298+.156*f;
 float d=r/size;
 vec2 lob=polar(d,fold(ang+spin,n));
 float leaf=length((lob-vec2(.55,.0))*vec2(1.,1.95))-.48;
 vec2 v=vec2(lob.y*3.9,(lob.x-.57)*2.17);
 float cut=abs(v.x)+abs(v.y);
 vec3 c=mineral(q*3.,h+spin)*.26;
 vec2 shell=polar(r,fold(ang-.23*sin(ph),3.));
 float cell=length(shell-vec2(.18,0.))-.30;
 c+=mint*(.28+.28*music.x)*beam(cell,.0035);
 c+=vec3(.22,.67,.61)*glow(14.*cell)*.43;
 vec3 green=mix(vec3(.31,1.04,.86),vec3(.75,.58,1.13),.46+.45*sin(ph+1.6));
 vec3 petals=jewel(v,spin+h*.43,.01)*green*1.28;
 float pulse0=group<1.?music.x:music.z;
 c+=petals*(1.-smoothstep(-.14,.13,leaf))*(.65+.39*f);
 c+=mint*beam(leaf,.014)*(.34+.42*pulse0);
 c+=ivory*beam(cut-.86,.023)*.33*(1.-smoothstep(.94,1.15,d));
 c+=amber*(.4+.5*music.x)*glow(12.*d);
 c+=green*(.3+.38*f)*glow(40.*(r-size));
 c+=ice*.24*beam(rim-.499,.006);
 c+=vec3(.32,.76,.64)*.17*glow(18.*(rim-.5));
 c*=.86+.14*cos(3.*rad-1.6*t);
 return c;
}
// A folded orbit with two opposing cavities. A bounded transform keeps the camera steady.
vec3 storm(vec2 p){
 vec3 l=tanh((form.xyz-vec3(0.,0.,25.))/vec3(17.,24.,24.));
 float s=.068*t+.05*l.x;
 p=rot(.17*sin(s*2.)+.08*l.y)*p;
 vec2 q=p;
 float th=atan(q.y,q.x);
 float n=seed==1.?4.:seed==2.?5.:seed==3.?2.:3.;
 vec3 c=vec3(.012,.009,.055);
 float weight=1.;
 for(int i=0;i<5;i++){
   float j=float(i),r=max(.005,length(q));
   float angle=atan(q.y,q.x)+.39*sin(.19*t+.43*j)+.51*log(r+.15)+l.x*.07;
   vec2 u=polar(r,fold(angle,n));
   vec2 z=u-vec2(.78+.14*sin(.11*t+j)+.04*l.z,.13+.055*l.y);
   float dist=max(.005,length(z));
   float a=atan(z.y,z.x);
   float w=a+log(dist+.03)*(2.3+.19*sin(j+.24*t))-.41*t;
   float strip=sin(3.*w);
   vec2 facet=polar(dist,fold(w,6.));
   vec3 glass=mineral(facet*vec2(4.5,8.),j*.87+s);
   vec3 tone=mix(vec3(.42,.75,1.),vec3(1.23,.49,.87),.5+.5*cos(2.*a+j+t*.22));
   float band=glow((dist-.49)*5.5);
   c+=weight*band*glass*tone*(.54+.41*strip);
   c+=weight*band*(tone*(.46+.35*music.z)*beam(strip,.032)+ivory*.36*beam(sin(3.*w+.34),.024));
   c+=weight*(.48+.4*music.x)*tone*beam(dist-.46,.003);
   c+=weight*iris*.21*glow((dist-.46)*25.);
   q=rot(.37+.21*sin(s+j))*(z/(dot(z,z)+.31)-vec2(.11,.18));
   weight*=.54;
 }
 return c*.85;
}
// A choir of concentric marquise cuts opened by the nearest-neighbor timing model.
vec3 bloom(vec2 p,float r,float a){
 float mean=(form.x+form.y+form.z)/3.;
 float scatter=length(form.xyz-mean);
 float opening=smoothstep(0.,26.,t);
 float turn=t*.053;
 vec3 c=mineral(polar(r,fold(a+turn,12.))*4.,.6)*.38;
 vec2 u=polar(r,fold(a-turn*.4,8.));
 float arch=length(u-vec2(1.25,-.39))-.82;
 c+=ice*.41*beam(arch,.004)+iris*.23*glow(arch*13.);
 for(int i=0;i<7;i++){
   float j=float(i),group=mod(j,3.);
   float delta=group<.5?form.x:group<1.5?form.y:form.z;
   float hit=group<.5?music.x:group<1.5?music.y:music.z;
   float R=(2.25-.294*j)*(.6+.41*opening)+.044*sin(.38*t+j);
   R+=.18*scatter*cos(.79*j)+.32*smoothstep(20.,30.,t);
   float n=(seed==1.?5.:seed==2.?8.:seed==3.?4.:6.)*(i<4?2.:1.);
   float twist=turn+.035*j+.23*(delta-mean)+.085*cos(.22*t+.72*j);
   float angle=fold(a+twist+pi*j/n,n);
   vec2 q=polar(r/R,angle);
   vec2 v=vec2(q.y*n*.54,(q.x-.55)*2.25);
   float petal=abs(v.x)+pow(abs(v.y),1.47);
   float cut=abs(v.x)+abs(v.y);
   float mask=1.-smoothstep(.989,1.011,petal);
   vec3 stone=jewel(v,.55*j+.18*t,.006);
   vec3 tint=mix(vec3(.49,.87,1.14),vec3(1.,.64,.81),.5+.5*sin(.9*j+.17*t));
   vec3 leaf=stone*tint*(.75+.19*hit);
   leaf+=mix(ice,ivory,.6)*(.28+.26*hit)*beam(cut-.89,.015);
   leaf+=ivory*.27*glow(29.*v.x);
   c=mix(c,leaf,.89*mask);
   c+=mix(ivory,tint,.45)*(.53+.53*hit)*beam(petal-1.,.011);
   c+=tint*.145*glow((petal-1.)*6.);
 }
 c+=ivory*(.33+opening)*glow(r*9.);
 float bridge=smoothstep(20.,29.85,t);
 if(bridge>.0001){
    float aperture=.055+bridge*.72;
    float edgeR=r*(1.+.064*cos(12.*a-.25*t));
    vec3 vista=nave(p/(aperture*1.22));
    c=mix(c,vista,bridge*(1.-smoothstep(.67*aperture,aperture,edgeR)));
    c+=bridge*ivory*(.49*beam(edgeR-aperture,.007)+.22*glow((edgeR-aperture)*16.));
 }
 return c;
}
