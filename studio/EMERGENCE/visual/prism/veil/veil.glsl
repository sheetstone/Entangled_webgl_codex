// The architecture is folded. The atmosphere never enters the fold.
uniform float lighten;
float mistNoise(vec2 p){
 vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);
 return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),mix(hash(i+vec2(0,1)),hash(i+1.),f.x),f.y);
}
float mist(vec2 p){
 float h=0.,a=.515;
 for(int i=0;i<6;i++){
   h+=a*mistNoise(p);p=mat2(1.64,1.21,-1.21,1.64)*p+7.31;a*=.49;
 }
 return h;
}
// Four pigments per movement. Preserve continuous tonal values on glass.
vec3 pigment(float l,float warmth){
 vec3 a,b,c,d;
 if(scene==1){a=vec3(5,9,20);b=vec3(42,70,99);c=vec3(208,176,128);d=vec3(255,249,228);}
 else if(scene==2){a=vec3(12,8,20);b=vec3(76,55,82);c=vec3(214,153,149);d=vec3(255,241,218);}
 else if(scene==3){a=vec3(4,9,22);b=vec3(32,57,116);c=vec3(119,186,210);d=vec3(240,250,255);}
 else if(scene==4){a=vec3(5,15,16);b=vec3(26,75,74);c=vec3(139,188,155);d=vec3(251,241,209);}
 else if(scene==5){a=vec3(18,9,13);b=vec3(100,48,39);c=vec3(222,155,81);d=vec3(255,242,205);}
 else if(scene==6){a=vec3(5,12,24);b=vec3(34,72,86);c=vec3(138,198,192);d=vec3(242,250,243);}
 else if(scene==7){a=vec3(16,6,17);b=vec3(88,32,56);c=vec3(201,115,139);d=vec3(255,224,205);}
 else{a=vec3(8,9,22);b=vec3(56,60,96);c=vec3(170,166,196);d=vec3(255,242,210);}
 float m=.42+.09*warmth,n=.76+.095*warmth;
 return mix(mix(mix(a,b,sat(l/m)),c,sat((l-m)/(n-m))),d,sat((l-n)/(1.-n)))/255.;
}
// Orthographic slab intersection. The icosahedral dual supplies twelve planes.
vec3 planeN(int i){
 vec3 n=vec3(0.,(i&1)==0?1.:-1.,(i&2)==0?1.618034:-1.618034);
 return normalize(i<4?n:i<8?n.yzx:n.zxy);
}
float gem(vec2 x,float s,float l,float cloud){
 if(length(x)>.39)return l;
 vec3 o=vec3(x,0),v=vec3(0,0,1);
 mat2 a=rot(.151*s),b=rot(.097*s+.5),c=rot(.048*s);
 o.xy=c*o.xy;o.yz=b*o.yz;o.xz=a*o.xz;v.yz=b*v.yz;v.xz=a*v.xz;
 float lo=-1.,hi=1.,h=.265+.013*sin(.079*s);
 int front=0,back=0;
 for(int j=0;j<12;j++){
   vec3 n=planeN(j);float z=dot(v,n);
   float u=(h-dot(o,n))/((z<0.?-1.:1.)*max(abs(z),.000001));
   if(z<0.&&u>lo){lo=u;front=j;}
   if(z>=0.&&u<hi){hi=u;back=j;}
 }
 if(hi<=lo)return l;
 vec3 f=o+lo*v,g=o+hi*v,N=planeN(front);
 float df=1.,db=1.,note=0.;
 for(int j=0;j<12;j++){
   vec3 n=planeN(j);
   if(j!=front)df=min(df,h-dot(n,f));
   if(j!=back)db=min(db,h-dot(n,g));
   if(int(notes[j].w)==front)note+=notes[j].y;
 }
 vec3 sun=normalize(-v+.45*vec3(cos(.21*s),.7,sin(.21*s)));
 float flash=pow(max(0.,dot(N,sun)),72.);
 float silk=glow(19.*(dot(reflect(v,N),normalize(vec3(.7,.2,.5)))+.64*f.y+.16*sin(.23*s)));
 float rim=glow(df*1030.)+.31*glow(db*930.);
 float lit=.5+.5*sin(6.*N.y+3.*N.z+.28*s);
 float fire=flash*(.38+.5*cloud)+.3*silk+.24*note;
 float glass=l*(.35+.42*lit)+.055*lit+fire*(.43+.7*glow(df*54.));
 glass+=rim*(.58+.35*cloud+fire)+.125*glow(df*115.);
 return mix(l,glass,smoothstep(0.,.006,hi-lo));
}
vec3 illuminate(vec3 rgb,vec2 x){
 float s=arc.x,phase=float(scene)*3.17;
 vec2 q=rot(.029*s+phase)*x*2.45+vec2(.041*s,phase-.024*s);
 vec2 warp=vec2(mist(q*.83),mist(q.yx+vec2(3.,.064*s)))-.5;
 float fog=mist(q+1.64*warp+vec2(.0,.047*s));
 float cloud=smoothstep(.29,.71,fog);
 float warm=sin(5.*warp.x+2.5*x.y+.137*s+phase);
 float l=dot(rgb,vec3(.27,.56,.17));
 float sky=.13+.71*cloud+.04*music.y;
 float over=l<.5?2.*l*sky:1.-2.*(1.-l)*(1.-sky);
 float lift=max(l,sky*smoothstep(.01,.47,l));
 l=mix(l,mix(over,lift,lighten),.74);
 l*=.62+.36*cloud+.055*warm;
 l+=.12*pow(cloud,3.)*smoothstep(.16,.88,l)*(.66+music.z);
 if(scene==1)l=gem(x,s,l,cloud);
 return pigment(sat(l),warm);
}
