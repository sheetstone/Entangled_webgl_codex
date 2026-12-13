#version 300 es
precision highp float;
uniform sampler2D image;
uniform vec2 size;
uniform float field,turn;
out vec4 o;
void main(){
 vec2 uv=gl_FragCoord.xy/size;
 vec3 light=textureLod(image,uv,0.).rgb;
 for(int i=1;i<=7;i++)light+=textureLod(image,uv,float(i)).rgb*(.115+.028*float(i));
 vec2 p=uv-.5;
 vec3 ink=vec3(.003,.006,.011)*max(0.,1.-2.*dot(p,p));
 vec3 col=1.-exp(-light*1.7);
 col=pow(col+ink,vec3(.70));
 o=vec4(col,1.);
}
