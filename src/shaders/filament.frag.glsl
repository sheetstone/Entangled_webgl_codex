uniform float uTime;
uniform float uEnergy;
uniform vec3 uColor;
varying vec2 vUv;
varying vec3 vView;

#define S smoothstep

// Adapted from the supplied 2D Line() idea: each layer is a narrow sinuous
// trace across the tube surface. UV.x follows the curve; UV.y wraps its tube.
float Line(float x, float y, float layer, float time) {
  float fade=1.0-S(0.30,1.0,abs(x));
  float center=(layer-0.5)*1.50;
  center+=sin(time*(0.42+layer*0.54)+x*(3.2+layer*4.4)+layer*6.2831853)*0.13*fade;
  float distanceToLine=abs(y-center);
  float core=1.0-S(0.018,0.072,distanceToLine);
  float halo=1.0-S(0.075,0.24,distanceToLine);
  return (core+halo*0.20)*fade;
}

void main(){
  float x=vUv.x*2.0-1.0;
  float y=vUv.y*2.0-1.0;
  float slowWave=0.5+0.5*sin(x*5.2-uTime*0.20+y*1.8);
  float depth=exp(-max(0.0,-vView.z)*0.013);
  float breath=0.88+0.12*sin(uTime*0.23+x*2.1);
  float energy=clamp(uEnergy,0.0,1.0);

  vec3 amber=vec3(1.00,0.27,0.055);
  vec3 gold=vec3(1.00,0.59,0.23);
  vec3 ivory=vec3(1.00,0.89,0.70);
  vec3 fineStrands=vec3(0.0);
  float strandCoverage=0.0;

  // Six neighboring traces use different frequencies, speeds and colors,
  // producing the layered/woven detail of the reference shader.
  for(int i=0;i<6;i++){
    float layer=float(i)/5.0;
    float trace=Line(x,y,layer,uTime);
    vec3 tint=mix(amber,gold,smoothstep(0.0,0.72,layer));
    tint=mix(tint,ivory,smoothstep(0.58,1.0,layer)*0.58);
    fineStrands+=tint*trace*(1.15+0.65*slowWave);
    strandCoverage+=trace;
  }

  vec3 bodyTint=mix(amber,gold,slowWave*0.72);
  bodyTint*=mix(uColor,vec3(1.0),0.38);
  vec3 body=bodyTint*(0.58+0.34*slowWave);
  vec3 light=(body+fineStrands)*(0.92+energy*0.35)*breath*depth;
  float alpha=depth*clamp(0.62+strandCoverage*0.055,0.62,0.90)*breath;
  gl_FragColor=vec4(light,alpha);
}
