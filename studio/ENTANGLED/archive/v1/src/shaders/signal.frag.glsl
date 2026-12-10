varying float vFade;
void main(){
  vec2 p=gl_PointCoord-0.5;
  float r=length(p);
  float halo=exp(-r*r*22.0);
  float core=exp(-r*r*95.0);
  vec3 color=mix(vec3(1.0,0.39,0.12),vec3(1.0,0.91,0.72),core);
  gl_FragColor=vec4(color,(halo*0.30+core*0.78)*vFade);
}
