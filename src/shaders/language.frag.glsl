#version 300 es
precision highp float;
out vec4 color;
uniform vec2 uResolution;
uniform float uTime, uSeed, uAudioEnergy;

// Nested shears describe a folded sheet in material coordinates.
// Integrate successive translucent pigment washes from back to front.
vec3 wash(vec3 paper, vec2 p, float phrase, float seed, vec3 pigment){
  for(int i=0;i<9;i++){
    float layer=float(i)/8.;
    vec2 q=p;
    for(int j=0;j<4;j++){
      float k=float(j);
      q.y+=0.46*sin(q.x*(1.7+0.77*k)+k+seed+layer*.48);
      q.x+=0.28*sin(q.y*(2.2+0.67*k)-seed+phrase*.52+k);
    }
    float edge=q.y+layer*.16-.13*phrase;
    float fill=1.-smoothstep(-.006,.006,edge);
    float fringe=exp(-abs(edge)*85.);
    paper=mix(paper,pigment*(.58+.42*layer),fill*.18);
    paper+=pigment*fringe*(.08+.06*layer);
  }
  return paper;
}
float voice(float t){return .64*sin(t*.67)+.36*sin(t*1.09+.8);}
void main(){
  vec2 p=(gl_FragCoord.xy-.5*uResolution)/uResolution.y;
  float s=fract(uSeed*.01673)*6.28;
  vec3 ink=vec3(.022,.034,.052);
  vec2 a=vec2(p.y*.88,p.x+.31+.13*p.y);
  vec2 b=vec2(-p.y*.81,-p.x+.30-.21*p.y);
  ink=wash(ink,a,voice(uTime),s,vec3(.32,.53,.61));
  ink=wash(ink,b,voice(uTime-2.1),s+.86,vec3(.68,.66,.62));
  color=vec4(ink*(.98+.09*uAudioEnergy),1.);
}
