#version 300 es
precision highp float;
in vec4 pigment;
uniform float threads;
out vec4 o;
void main(){
 o=pigment;
 if(threads<.5)o.a*=1.-smoothstep(.11,.5,length(gl_PointCoord-.5));
}
