// Follow the original refraction. Even at equal luminance the two opposing
// spectral bands retain different inks. Neutral highlights return to pearl.
vec3 facets(vec3 rgb,vec2 x){
 vec3 base,cool,warm;
 if(scene==1){base=vec3(81,99,185);cool=vec3(77,207,220);warm=vec3(245,181,135);}
 else if(scene==2){base=vec3(112,78,153);cool=vec3(92,193,193);warm=vec3(243,142,147);}
 else if(scene==3){base=vec3(58,88,178);cool=vec3(105,198,236);warm=vec3(226,166,119);}
 else if(scene==4){base=vec3(50,114,128);cool=vec3(110,213,176);warm=vec3(204,163,237);}
 else if(scene==5){base=vec3(88,75,172);cool=vec3(97,185,239);warm=vec3(240,143,186);}
 else if(scene==6){base=vec3(43,85,138);cool=vec3(94,204,178);warm=vec3(198,151,242);}
 else if(scene==7){base=vec3(99,60,150);cool=vec3(98,153,229);warm=vec3(235,109,152);}
 else{base=vec3(96,88,158);cool=vec3(81,193,223);warm=vec3(242,180,129);}
 vec3 Y=vec3(.25,.6,.15);
 float l=dot(rgb,Y);
 float air=sin(3.4*x.x+1.9*x.y+.17*arc.x+float(scene)+1.3*sin(3.7*x.y-.12*arc.x));
 float d=(rgb.r-rgb.g+.18*(l-rgb.b))/(.24+l)+.055*air;
 if(scene==4||scene==6)d+=.17;
 if(scene==1)d+=.067;
 vec3 ink=mix(base,cool,smoothstep(.025,.275,-d));
 ink=mix(ink,warm,smoothstep(-.012,.21,d));
 ink/=dot(ink,Y);
 float v=l*(.93+.055*air+.035*music.y);
 vec3 glass=v*ink;
 float peak=max(glass.r,max(glass.g,glass.b));
 float chroma=min(1.,(1.-v)/max(.001,peak-v));
 return mix(vec3(v),glass,chroma*(.89-.4*smoothstep(.58,.99,l)));
}
