#version 300 es
precision highp float;
uniform sampler2D garden,child,shop,father,words;
uniform vec2 size;
uniform vec3 caption;
uniform float t,ring,ray,bubble,song,heat;
out vec4 o;
#define S smoothstep
const vec3 honey=vec3(1.,.52,.125);
const vec3 white=vec3(1.,.98,.81);
const vec3 ice=vec3(.36,.97,1.);
const vec3 flame=vec3(1.,.19,.025);
float hash(vec2 p){vec3 a=fract(p.xyx*.1031);a+=dot(a,a.yzx+33.33);return fract((a.x+a.y)*a.z);}
float noise(vec2 p){
 vec2 q=floor(p),f=fract(p); f=f*f*(3.-2.*f);
 return mix(mix(hash(q),hash(q+vec2(1,0)),f.x),mix(hash(q+vec2(0,1)),hash(q+1.),f.x),f.y);
}
mat2 rot(float a){return mat2(cos(a),sin(a),-sin(a),cos(a));}
float gauss(float x){return exp(-x*x);}
float bell(vec2 p){return exp(-dot(p,p));}
vec2 uv(vec2 p){return p*vec2(.28125,.5)+.5;}
float dust(vec2 p,float n,float speed,float drift,float radius){
 vec2 a=p*n+vec2(t*drift,t*speed);
 vec2 j=floor(a),f=fract(a)-.5;
 float z=hash(j);
 f+=.28*sin(56.*z+vec2(t*.68,t*.36));
 return bell(f/radius)*S(.44,1.,z)*(.62+.38*sin(87.*z+t));
}
vec3 yard(vec2 p,float lod){
 vec2 q=p*(.935-.03*sin(t*.22));
 q.x+=.027*sin(t*.22);
 q.x+=S(.35,.94,q.y)*.003*sin(q.x*9.+t)*sin(11.*q.y+.5*t);
 vec2 st=uv(q);
 st.x+=.003*sin(st.y*490.+t*2.)*(1.-S(.22,.32,st.y));
 vec3 c=textureLod(garden,st,lod).rgb;
 c+=honey*.11*bell((p-vec2(.16,.31))*2.3);
 return c;
}
vec3 snowroom(vec2 p){
 float z=t-34.;
 vec2 q=p*(1.-.011*z);
 vec2 st=uv(q);
 float forge=S(.61,.76,st.x)*(1.-S(.4,.79,st.y));
 vec3 c=textureLod(shop,st+forge*.017*vec2(noise(q*10.-t)-.5,noise(q*8.+t)-.5),1.).rgb;
 float light=noise(vec2(q.x*8.,q.y*2.-3.*t))*.42+noise(vec2(q.x*13.,q.y*4.-5.*t))*.28;
 c+=forge*light*honey*(.77+.16*ray);
 c+=(1.-S(.44,.5,st.x))*S(.34,.47,st.y)*white*(dust(q,12.,.85,.21,.041)+dust(q,4.,.47,-.18,.022));
 vec4 fg=textureLod(father,st,0.);
 c=mix(c,fg.rgb,fg.a);
 return c;
}
float profile(float y){
 float foot=.46*sqrt(max(0.,1.-pow(abs((y+.88)/.061),2.)));
 float stem=.049+.103*gauss((y+.36)/.21)+.085*gauss((y+.82)/.094)+.063*gauss((y-.015)/.079);
 float bowl=.65*sqrt(max(0.,1.-pow(abs((min(.71,y)-.696)/.735),2.)))-.14*S(.62,1.,y);
 return max(foot,max(stem*S(-.929,-.84,y),bowl));
}
vec3 seed(vec3 c,vec2 v,float hot,float radius){
 float r=length(v);
 float aa=max(.001,2./(size.y*radius));
 vec3 n=vec3(v,sqrt(max(0.,1.-r*r)));
 float edge=pow(min(1.,r),5.);
 float fres=pow(min(r,1.),17.);
 vec3 refl=reflect(vec3(0,0,-1),n);
 vec3 b=yard(refl.xy*vec2(-1.45,-.91),1.4);
 b=mix(b,vec3(.65,.105,.025)+honey*.62*bell((v-vec2(.25,-.5))*1.7),hot);
 vec3 base=mix(c*.66,b,.69)+honey*.33*edge;
 base*=1.-.78*fres;
 base+=white*(bell((v-vec2(-.39,.48))*6.)+.92*bell((v-vec2(-.58,.25))*17.));
 base+=mix(ice,honey,hot)*gauss((r-.84)/.073)*max(0.,v.x-v.y)*.8;
 base+=white*gauss((r-.98)/.019)*.69;
 c=mix(c,base,1.-S(1.-aa,1.+aa,r));
 return c+honey*(.16+.12*bubble)*gauss((r-1.)/.25);
}
vec3 vessel(vec2 p,float zoom,float hot,float water){
 float r=profile(p.y);
 float edge=abs(p.x)-r;
 float d=max(edge,max(-.94-p.y,p.y-.93));
 float aa=2./size.y/zoom;
 float x=clamp(p.x/max(.001,r),-1.,1.);
 float slope=(profile(p.y+.002)-profile(p.y-.002))/.004;
 float z=sqrt(max(0.,1.-x*x));
 vec3 n=normalize(vec3(x,-slope,z));
 vec3 reflectDir=reflect(vec3(0,0,-1),n);
 float f=pow(1.-abs(n.z),2.);
 vec2 drift=vec2(.012*sin(p.y*13.+t),.01*cos(p.x*15.+t*.6));
 float ripple=(.006+.019*ring)*sin(p.x*19.+4.*t)*cos(p.x*6.-3.*t);
 float surface=p.y-water-ripple;
 float wet=(1.-S(-.004,.004,surface))*S(.0,.08,water)*S(-.06,.01,p.y);
 vec2 view=vec2(p.x,p.y-.43);
 vec3 bg=yard(view*(1.4+.14*n.z)+.2*n.xy+drift,2.);
 vec3 inv=yard(-view*vec2(2.1,2.47)*(.83+.35*dot(view,view))+drift+.035*n.xy,1.);
 vec3 c=mix(bg,inv,wet);
 c=mix(c,vec3(.005,.20,.26),wet*.33+.08);
 vec3 reflection=yard(reflectDir.xy*1.54,1.6);
 c=mix(c,reflection,.17+.55*f);
 float w=sin(14.*p.y+7.*x+2.*sin(4.*p.y-t)+3.*sin(x*4.+t));
 float ember=.26+.7*noise(vec2(p.x*6.,p.y*4.-t))+.24*w;
 c=mix(c,vec3(.31,.029,.013)+flame*ember+honey*(.32+.47*f),hot);
 float gleam=gauss((abs(x)-.945)/.026)+.42*gauss((x+.81)/.068)+.32*gauss((x-.66)/.021);
 c+=white*(.69*gleam*(.62+.38*sin(p.y*8.+t*.4))+.69*pow(f,2.));
 c+=ice*gauss((x+.91)/.018)*.5;
 c+=mix(ice,honey,hot)*.46*gauss(edge/.012);
 float line=abs(surface)-.046*z;
 c+=S(.01,.1,water)*(.36*ice*gauss(line/.005)+.24*white*gauss(line/.034));
 c+=white*.48*gauss((p.y+.86)/.012);
 vec3 outer=yard(p*zoom,min(9.,5.+2.*zoom));
 outer=mix(outer,vec3(.103,.016,.02)+flame*.71*exp(-4.*max(d,0.)),hot);
 c=mix(outer,c,1.-S(-aa,aa,d));
 float lip=length(vec2(p.x/.523,(p.y-.917)/.051));
 c+=white*(.88*gauss((lip-1.)/.039)+.14*gauss((lip-1.)/.14));
 c+=white*gauss(d/.004)*.53;
 c+=honey*bell((p-vec2(-.526,.908))*18.)*(.45+ring);
 return c;
}
vec3 forge(vec2 p){
 float close=1.-S(35.,40.,t)+S(42.,50.,t);
 float breath=S(43.,52.,t);
 vec2 end=vec2(.624,-.109)/(1.-.011*(t-34.));
 vec2 ctr=end+rot(-.34)*vec2(.176+.085*breath,0);
 vec2 q=mix(p,ctr+p/(5.-1.8*breath),close);
 vec3 c=snowroom(q);
 vec2 v=rot(.34)*(q-ctr)/vec2(.20+.096*breath,.142+.13*breath+.006*song);
 float r=length(v);
 float a=atan(v.y,v.x);
 float h=noise(v*3.+.31*t)+.33*noise(v*8.-t*.53);
 float thread=sin(63.*r+5.*sin(a*3.+t*.9)+13.*h);
 vec3 glass=flame*(.27+h*.76)+honey*(.53+.22*thread)*S(.42,.98,r);
 glass+=white*(.8*gauss((r-.978)/.028)+.66*bell((v-vec2(-.35,.63))*5.));
 c+=flame*.54*gauss((r-1.)/.42);
 c=mix(c,glass,1.-S(.986,1.01,r));
 float air=.06+.59*breath+.026*song;
 return seed(c,v/air,1.,air*.17*(1.+close*3.));
}
vec3 cup(vec2 p){
 float zoom=.755+.695*S(8.,16.,t)-.45*S(16.,22.,t)+9.*S(22.,33.,t);
 float focus=.41*S(8.,16.,t)-.77*S(16.,25.,t);
 if(t>45.){
  zoom=10.-9.245*S(54.,62.,t);
  focus=-.36+.36*S(56.,62.,t);
 }
 vec2 q=p/zoom+vec2(0,focus);
 float hot=S(31.,35.,t)-S(58.,65.,t);
 float water=.77-.85*S(16.,22.,t)+.85*S(61.,66.,t);
 vec3 c=vessel(q,zoom,hot,water);
 return seed(c,(q-vec2(0,-.36))/.072,hot,.072*zoom);
}
void main(){
 vec2 st=gl_FragCoord.xy/size;
 vec2 p=(2.*gl_FragCoord.xy-size)/size.y;
 vec3 c=vec3(0);
 if(t<9.||t>65.){
  float s=t<9.?t:74.-t;
  c=yard(p*(1.-.006*s),.5);
  vec2 q=p*(1.-.016*s);
  vec4 kid=textureLod(child,uv(q),0.);
  c=mix(c,kid.rgb,kid.a);
  c+=white*bell((q-vec2(.062,-.264))*44.)*(.64+ring);
 }
 if((t>6.&&t<35.5)||(t>52.&&t<68.))c=mix(c,cup(p),S(6.,9.,t)-S(65.,68.,t));
 if(t>32.5&&t<55.)c=mix(c,forge(p),S(32.5,35.5,t)-S(52.,55.,t));
 c+=honey*(.4+.28*heat)*(dust(p,6.,-.17,.12,.013)+.32*dust(p,12.,-.26,-.16,.029));
 c*=1.-.155*dot(p*vec2(.64,.94),p*vec2(.64,.94));
 c+=.037*(hash(gl_FragCoord.xy+floor(t*12.))-.5);
 float y=(st.y-.080)*11.25+.5;
 c*=.24+.76*S(.09,.245,st.y);
 if(y>0.&&y<1.&&caption.y>0.){
  vec4 txt=textureLod(words,vec2(st.x,1.-(caption.x+1.-y)/caption.z),0.);
  c=mix(c,txt.rgb,caption.y*txt.a);
 }
 o=vec4(c*S(0.,1.2,t)*(1.-S(72.7,74.,t)),1.);
}
