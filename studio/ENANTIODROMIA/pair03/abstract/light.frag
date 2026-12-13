#version 300 es
precision highp float;
uniform sampler2D image;
uniform float t;
out vec4 o;
void main(){
 vec2 uv=gl_FragCoord.xy/vec2(textureSize(image,0));
 vec3 c=textureLod(image,uv,0.).rgb;
 for(int i=1;i<9;i++)c+=.11*textureLod(image,uv,float(i)).rgb;
 c*=1.-1.35*dot(uv-.5,uv-.5);
 float grain=fract(52.982*fract(dot(gl_FragCoord.xy,vec2(.06711,.00583))));
 c=pow(1.-exp(-c),vec3(.52))+.018*(grain-.5)+vec3(.012,.018,.024);
 o=vec4(c*smoothstep(0.,1.,min(t,48.-t)),1.);
}
