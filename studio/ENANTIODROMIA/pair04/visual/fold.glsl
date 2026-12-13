 float seconds=clock4.x,back=smoothstep(0.,1.,clock4.z);
 vec3 radiance=vec3(0);
 if(back<1.){
  float W=seconds*.32;
  float water=smoothstep(0.,1.,clock4.y);
  float compact=smoothstep(11.,22.,seconds);
  float t0=tau*a+.28*W;
  float strata=floor(rawB*82.);
  float layer=mix(rawB,(strata+.5)/82.,.987-.28*pow(c,7.));
  float h=2.*layer-1.;
  float band=sin(6.*h+.52*W+1.8*sin(t0*2.-W*.46));
  float phi=t0+.45*sin(2.7*h+W*.4)+.15*band;
  float grain=sin(strata*41.37);
  float side=.86-.29*h+.09*sin(4.*phi+h*3.+W*.25)+.09*cos(3.*phi-W*.36)+.032*grain;
  float fault=sin(2.*phi+.53*W+h*1.7)+.32*sin(5.*phi+W+.9*h);
  float crack=.26*(1.-compact)*tanh(h*13.);
  vec3 mount=vec3(side*cos(phi)+.17*sin(3.*h+.47*W),h*(.57-.18*compact)+crack,side*sin(phi));
  mount.y+=.13*fault+.056*band+.035*beats4.x*band+.012*grain;
  mount*=.87;
  mount.xz*=1.+.046*beats4.z;
  mount.yz=R(.24+.28*sin(.41*W))*mount.yz;
  mount.xy=R(.22*cos(W*.39)-.18)*mount.xy;
  // The closed strata open into a rippled sheet. Each impact keeps its own pitch and stereo position.
  float X=(a-.5)*4.7,Y=h*1.74;
  vec2 q2=vec2(X,Y);
  float wave=0.,line=0.;
  for(int i=0;i<5;i++){
    vec4 hit4=drops[i];
    float dist=length(q2-vec2(hit4.y,.13*sin(float(i)*2.)));
    float travel=dist-hit4.x*.89;
    float amp=hit4.z*exp(-.72*hit4.x)*smoothstep(0.,.12,hit4.x);
    wave+=amp*.23*cos(21.*travel)*bell(travel/.31);
    line+=amp*bell(travel/.045);
  }
  float swell=sin(2.5*X+W*.91+.8*sin(3.*Y-W))+.55*sin(4.*Y+X-W*.73);
  float fold=.25*swell+.13*sin(3.1*X-2.8*Y+W)+wave;
  vec3 lake=sheet(X,Y,W,wave);
  vec3 body=mix(mount,lake,water);
  float fireline=pow(.5+.5*cos(7.*h+2.*phi+.75*W+band),7.);
  float rim=pow(.5+.5*cos(4.*phi-3.*h+W*.61),6.);
  vec3 stone=mix(vec3(.23,.118,.054),vec3(1.,.52,.128),rim);
  stone=mix(stone,vec3(.98,.79,.51),fireline);
  float lustre=.5+.5*cos(5.*Y-2.*X+1.3*swell+.9*W);
  vec3 silver=mix(vec3(.037,.28,.38),vec3(.55,.97,1.),lustre);
  silver=mix(silver,vec3(1.,.58,.24),pow(.5+.5*sin(2.*Y+1.2*X+W),8.));
  float light4=mix(.073+.56*fireline+.22*rim,.125+.54*pow(lustre,5.)+3.7*line,water);
  float thread4=.24+1.29*pow(.5+.5*grain,3.);
  radiance=mix(stone,silver,water)*light4*thread4*(.34+1.7*pow(c,6.));
  radiance*=1.68+.22*beats4.y+.18*beats4.z;
  body+=jitter*(.006+.78*dust*pow(c,3.));
  if(d<.019){
    float pulse=.088+.017*beats4.x+.024*beats4.w;
    vec3 blue=vec3(cos(t0)*sqrt(1.-z*z),sin(t0)*sqrt(1.-z*z),z);
    body=blue*pulse+vec3(.21*cos(W),.14+.41*compact+.065*sin(2.*W),.62);
    body.x+=water*.81*sin(1.23*W);
    body.y-=water*(.19+.17*cos(W*2.46));
    body=mix(body,sheet(orbit.x,orbit.y,W,0.)+vec3(0.,orbit.z+.08,.03)+blue*pulse,orbit.w);
    radiance=mix(vec3(.018,.21,1.),vec3(.35,1.,1.),pow(abs(blue.y),4.))*(.19+.58*pow(1.-abs(z),4.)+.54*bell((blue.y-.48)*5.)*bell((blue.x+.32)*4.));
  }
  if(bg>.5){body=jitter*vec3(6.,3.9,3.)+.1*sin(W+3.*jitter);radiance=vec3(.1,.12,.15)*c;}
  // Curl the individual points into their original Sky coordinates.
  body.xy=R(1.6*back+.57*back*body.z)*body.xy;
  body.xz=R(1.9*back)*body.xz;
  p=mix(body,p,back);
 }
