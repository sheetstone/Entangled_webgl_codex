#version 300 es
precision highp float;
in vec3 normal,world,facet;
in float shade,order,tip;
uniform float t;
out vec4 target;
void main(){
 vec3 n=normalize(normal);
 vec3 r=reflect(normalize(vec3(.23*world.xy,-1.)),n);
 float slit=sin(7.*r.x+4.*r.y+world.y*6.+t*.37);
 float sky=sin(6.*r.z-3.*r.x+world.x*4.-t*.22);
 float a=pow(.5+.5*slit,5.);
 float b=pow(.5+.5*sky,3.);
 vec3 c=mix(vec3(.018,.061,.14),vec3(.23,.44,.73),.5+.5*r.y);
 c+=a*vec3(.27,.58,.59)+b*vec3(.59,.32,.51);
 vec3 dist=facet/max(fwidth(facet),vec3(.0001));
 float rim=1.-smoothstep(.0,1.1,min(dist.x,min(dist.z,dist.y)));
 c+=vec3(.67,.81,.92)*rim*.4;
 float streak=sin((world.x*r.x+world.y*r.y)*31.+t*.42);
 c+=vec3(.63,.72,1.)*.19/(1.+98.*streak*streak);
 c*=mix(vec3(.71,1.,1.),vec3(1.08,.61,1.),.5+.5*r.z);
 c*=.61-.024*order+.32*shade;
 c+=vec3(1.,.84,.75)*pow(tip,2.)*(.21+1.25*shade);
 c*=.78+.37*smoothstep(-.39,.31,world.z);
 target=vec4(c,1.);
}
