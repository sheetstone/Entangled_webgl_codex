#version 300 es
precision highp float;
out vec4 color;
uniform vec2 resolution;
uniform float time, swell;
uniform vec4 drops;

float surface(vec2 p){
  float bend = sin(p.y*.56-time*.24);
  return (.23+.24*swell)*sin(p.y*2.1+p.x*.78-time*1.08+bend)
    +.13*sin(p.y*3.9-p.x*1.7-time*1.36)
    +.067*sin(p.x*5.4+p.y*6.5-time*1.85)
    +.022*sin(p.x*13.-p.y*11.+time*2.2);
}
void main(){
  vec2 uv=(2.*gl_FragCoord.xy-resolution)/resolution.y;
  vec3 eye=vec3(.42*sin(time*.15),1.55,time*.23);
  vec3 ray=normalize(vec3(uv.x,uv.y-.24,1.75));
  vec3 sun=normalize(vec3(-.42,.13,1.));
  float angle=acos(clamp(dot(ray,sun),-1.,1.));
  vec3 sky=vec3(.012,.035,.059)+vec3(.13,.13,.103)*exp(-abs(ray.y)*6.);
  sky+=vec3(.37,.24,.11)*exp(-angle*7.);
  sky+=vec3(1.,.76,.46)*(1.-smoothstep(.075,.081,angle));
  vec3 result=sky;
  if(ray.y<-.018){
    float distanceToWater=-eye.y/ray.y;
    for(int i=0;i<5;i++){
      vec2 at=eye.xz+ray.xz*distanceToWater;
      distanceToWater=mix(distanceToWater,(surface(at)-eye.y)/ray.y,.34);
    }
    vec2 p=eye.xz+ray.xz*distanceToWater;
    float h=surface(p);
    vec3 normal=normalize(vec3(h-surface(p+vec2(.026,0)),.026,h-surface(p+vec2(0,.026))));
    float glint=pow(max(0.,dot(reflect(ray,normal),sun)),29.);
    float ribbon=exp(-abs(p.x-.9*sin(p.y*.69-time*.43))*10.);
    float folds=pow(.5+.5*sin(h*21.+p.y*.67),8.);
    vec3 water=vec3(.009,.065,.078)+vec3(.06,.20,.19)*folds*(.42+.45*swell);
    water+=vec3(.28,.54,.55)*ribbon*(.32+.65*folds);
    water+=vec3(.9,.64,.34)*glint*(.42+.5*swell);
    for(int i=0;i<4;i++){
      float age=drops[i];
      if(age>=0. && age<2.){
        float eventTime=time-age;
        vec2 center=vec2(sin(eventTime*3.1)*1.5,eventTime*.23+4.8);
        float ring=exp(-abs(length(p-center)-age*1.34)*34.);
        water+=vec3(.21,.51,.53)*ring*(1.-age*.5);
      }
    }
    float clear=exp(-distanceToWater*.068);
    result=mix(sky,water,clear*smoothstep(.018,.064,-ray.y));
  }
  result*=1.-.22*smoothstep(.45,1.9,length(uv));
  color=vec4(pow(max(result,vec3(0.)),vec3(.79)),1.);
}
