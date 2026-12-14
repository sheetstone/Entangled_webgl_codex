uniform sampler2D prior;
vec2 camera(vec2 p){
 float s=arc.x;
 float e=scene==6?.48:arc.y;
 float rad=length(p);
 float orbit=.048*sin(.072*s)+.061*sin(.033*s+.5);
 float zoom=1.024+.085*cos(.054*s)+.097*(e-.47);
 if(scene==1){
   p.y+=.055*sin(s*.065);
   return p*(zoom+.08*sin(.041*s));
 }
 if(scene==6)return p;
 if(scene==8){
    float window=smoothstep(233.,267.,s);
    orbit*=1.-window;zoom=mix(zoom,.77,window);
 }
 float spiral=(scene==5?.043:.018)*sin(s*.094+rad*2.)*e;
 return rot(orbit+spiral)*p*zoom;
}
vec3 resolveFilm(vec3 current){
 vec2 uv=gl_FragCoord.xy/res;
 vec2 x=(uv-.5)*vec2(1.7777778,1.);
 float r=length(x);
 float v=atan(x.y,x.x);
 float tint=.5+.5*sin(.049*arc.x+float(scene)+r*.85);
 current*=mix(vec3(.965,.985,1.015),vec3(1.025,1.,.96),tint);
 if(arc.z>=0.){
    float sweep=.31+.36*r+.049*cos(6.*v+.63*arc.x-4.*r)*smoothstep(.0,.25,r);
    float mixValue=smoothstep(sweep-.245,sweep+.245,arc.z);
    vec3 old=texture(prior,uv).rgb;
    current=sqrt(mix(old*old,current*current,mixValue));
 }
 return current*arc.w;
}
