#version 300 es
precision highp float;
uniform vec2 res;
uniform float t,seed;
uniform vec3 music;
out vec3 normal;
out vec3 world;
out vec3 facet;
out float order;
out float shade;
out float tip;
const float tau=6.2831853;
mat2 rot(float a){return mat2(cos(a),-sin(a),sin(a),cos(a));}
vec3 ring(vec3 axis,float k,float w){
 vec3 u=normalize(cross(axis,vec3(.23,.1,1.))),v=cross(axis,u);
 return w*(cos(k*tau/6.)*u+sin(k*tau/6.)*v);
}
void main(){
 int id=gl_InstanceID;
 int a[8];int depth=0;
 for(int j=0;j<7;++j){
   if(id==0)break;
   a[j]=(id-1)%3;id=(id-1)/3;depth++;
 }
 float bend=.665+.095*seed+.048*sin(t*.31);
 vec3 origin=vec3(0.,-.98,0.),axis=vec3(.015,1.,0.);
 float span=.53,width=.094,key=0.,growth=1.;
 for(int j=0;j<8;j++){
   float lev=float(j);
   float open=2.26+.214*t+.07*music.x;
   growth=smoothstep(lev-.93,lev+.41,open+.6*sin(key*3.));
   if(j==depth)break;
   origin+=axis*span*.84;
   int child=a[depth-1-j];float sign0=float(child-1);
   key=mod(key*3.+float(child)+.27,89.);
   float variance=sin(key*25.4+seed);
   axis.xy=rot(bend*sign0+.19*variance+.055*sin(t*.41+key))*axis.xy;
   axis.zy=rot((child==1?.45:-.23)*cos(key*8.+lev*2.)+.18*sin(key*1.3))*axis.zy;
   if(j>1)axis=normalize(axis+vec3(.0,.102,.0));
   span*=.723+.041*variance+(child==1?.029:.0);
   width*=.61+.058*variance;
 }
 order=float(depth);
 float orbit=.32*sin(t*.18)+.2*sin(.3*t+seed);
 origin.xz=rot(orbit)*origin.xz;axis.xz=rot(orbit)*axis.xz;
 float channel=depth<3?music.x:depth<5?music.y:music.z;
 width*=1.+.11*channel;span*=growth;
 width*=growth;
 int face=gl_VertexID/9;int vi=gl_VertexID%9;
 float k=float(face)+key;
 vec3 A=origin+ring(axis,k,width*.59);
 vec3 B=origin+ring(axis,k+1.,width*.59);
 vec3 C=origin+ring(axis,k,width)+axis*span*.71;
 vec3 D=origin+ring(axis,k+1.,width)+axis*span*.71;
 vec3 E=origin+axis*span*1.08;
 vec3 x=vi<3?A:vi<6?C:C,y=vi<3?B:vi<6?B:D,z=vi<3?C:vi<6?D:E;
 int m=vi%3;
 world=m==0?x:m==1?y:z;
 facet=m==0?vec3(1,0,0):m==1?vec3(0,1,0):vec3(0,0,1);
 normal=normalize(cross(y-x,z-x));
 shade=channel;
 tip=vi==8?1.:0.;
 float zoom=.96+.058*sin(t*.18+seed);
 vec2 pos=world.xy*zoom/(1.-world.z*.31);
 gl_Position=vec4(pos*vec2(res.y/res.x,1.),-world.z*.5+.00003*order,1.);
 if(growth<.015)gl_Position=vec4(2.,2.,0.,1.);
}
