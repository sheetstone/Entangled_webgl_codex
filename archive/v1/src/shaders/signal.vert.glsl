uniform float uTime;
uniform float uSize;
attribute float phase;
varying float vFade;
void main(){
  vec4 mv=modelViewMatrix*vec4(position,1.0);
  float tw=0.72+0.28*sin(uTime*0.42+phase*6.283);
  vFade=tw;
  gl_PointSize=uSize*tw*(100.0/max(1.0,-mv.z));
  gl_Position=projectionMatrix*mv;
}
