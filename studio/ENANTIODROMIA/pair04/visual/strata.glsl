uniform vec4 clock4,beats4,drops[5];
float sq(float x){return x*x;}
float bell(float x){return exp(-x*x);}
uniform vec4 orbit;
vec3 sheet(float X,float Y,float W,float wave){
  float swell=sin(2.5*X+W*.91+.8*sin(3.*Y-W))+.55*sin(4.*Y+X-W*.73);
  float fold=.25*swell+.13*sin(3.1*X-2.8*Y+W)+wave;
  float crest=sin(3.2*X+W-.8*Y+.9*swell);
  vec3 lake=vec3(X+.31*cos(2.*Y+.68*W+X),fold+.028*beats4.y*crest,Y+.31*crest);
  lake.yz=R(-.38-.17*sin(.62*W))*lake.yz;
  lake.xy=R(.105*sin(W*.74))*lake.xy;
 return lake;
}
