#version 300 es
precision highp float;
in vec3 flux;
out vec4 o;
void main(){
 vec2 p=gl_PointCoord*2.-1.;
 float g=max(0.,1.-dot(p,p));
 o=vec4(flux*g*g,1.);
}
