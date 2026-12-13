#version 300 es
precision highp float;
in vec3 ink;
out vec4 c;
void main(){vec2 p=gl_PointCoord-.5;c=vec4(ink*exp(-11.*dot(p,p)),1.);}
