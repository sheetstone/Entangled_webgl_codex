// Original cut-paper plates for the glass shader. One unit is 1/900 of frame height.
function plates(){
 let c,rand=23;
 function random(){rand=(Math.imul(1664525,rand)+1013904223)>>>0;return rand/4294967296}
 const R=(a,b)=>a+random()*(b-a);
 function plate(fn){
  const q=document.createElement('canvas');q.width=2560;q.height=1440;
  c=q.getContext('2d');c.scale(1.6,1.6);fn();return q;
 }
 function paint(style){c.fillStyle=style;c.fill()}
 function oval(x,y,a,b,col,ang=0){c.beginPath();c.ellipse(x,y,a,b,ang,0,7);paint(col)}
 function box(x,y,w,h,col){c.fillStyle=col;c.fillRect(x,y,w,h)}
 function path(d,col){c.fillStyle=col;c.fill(new Path2D(d))}
 function line(d,col,w){c.strokeStyle=col;c.lineWidth=w;c.lineCap='round';c.stroke(new Path2D(d))}
 function stops(g,a){a.forEach((v,i)=>g.addColorStop(i/(a.length-1),v));return g}
 const wash=(y,Y,...a)=>stops(c.createLinearGradient(0,y,0,Y),a);
 function halo(x,y,r,a){oval(x,y,r,r,stops(c.createRadialGradient(x,y,0,x,y,r),a))}
 const ink='#081c23';
 function tree(x,y,l,ang,w,depth,colors){
  let X=x+l*Math.cos(ang),Y=y+l*Math.sin(ang);
  let mid=(x+X)*.5+R(-.18,.18)*l;
  let d='M'+x+' '+y+'Q'+mid+' '+((y+Y)/2)+' '+X+' '+Y;
  line(d,colors[0],w);
  if(depth>0){
   tree(X,Y,l*R(.67,.87),ang-R(.18,.69),w*.64,depth-1,colors);
   tree(X,Y,l*R(.58,.84),ang+R(.24,.82),w*.66,depth-1,colors);
   if(depth>2&&random()<.45)tree(X,Y,l*.57,ang+.03,w*.54,depth-1,colors)
  }
  if(depth<3&&colors.length>1){
   const rad=(depth+2)*l*.44;
   for(let i=0;i<69;i++){
    let u=R(-1,1),v=R(-1,1);
    if(u*u+v*v>1)continue;
    oval(X+u*rad,Y+v*rad*.59,R(1,6),R(1,3),colors[1+Math.floor((colors.length-1)*random())],R(-1,1))
   }
  }
 }
 function ridge(h,amp,phase,col){
  c.beginPath();c.moveTo(0,920);
  for(let i=0;i<=1600;i+=2){
   let z=h+amp*(.6*Math.cos(.007*i+phase)+.26*Math.sin(.014*i+phase)+.1*Math.sin(.031*i)+.04*Math.sin(i*.072+phase))+R(-2,2);
   c.lineTo(i,z)
  }
  c.lineTo(1600,920);paint(col);
 }
 function garden(){
  box(0,0,1600,900,wash(0,650,'#185e6b','#84c9be','#ffe4aa','#ed934f'));
  halo(880,288,530,['#fff9cfee','#ffde89aa','#ffd68000']);
  for(let i=0;i<410;i++)oval(R(0,1600),R(80,510),R(15,220),R(.5,4),'#fff6c30d',-.04);
  oval(880,301,92,92,'#fffbd9');
  ridge(444,75,3.7,'#b3bb98');ridge(502,88,2,'#659994');ridge(548,65,1.2,'#31727a');
  for(let i=0;i<1200;i++){
   let x=R(0,1600),y=586+47*Math.sin(.007*x);
   oval(x,y,R(3,17),R(8,36),'#1e5d63')
  }
  box(0,607,1600,294,wash(607,900,'#6aada0','#29666b','#063f48'));
  for(let i=0;i<3400;i++){
   let x=R(0,1600),y=R(607,900);
   box(x,y,R(1,49),R(.5,2),Math.abs(x-862)<R(3,115)?'#ffe4a6b9':random()<.5?'#afe9cc36':'#173e5131')
  }
  for(let i=0;i<12;i++){
   let x=R(998,1220),y=R(198,335),w=R(5,17);
   line('M'+(x-w)+' '+(y-4)+'q'+w+' 0 '+w+' 5 q4 -8 '+w+' -9','#435656',1.8)
  }
  path('M0 573 Q215 521 482 635 T900 690 Q680 746 426 728 L0 826Z','#153e42');
  const red=['#1b3135','#cf4830','#f06435','#f89746','#feac4a','#ab342b'];
  tree(590,665,136,-1.72,29,7,red);
  tree(592,655,108,-1.32,18,6,red);
  for(let i=0;i<3300;i++){
   let x=R(125,850),y=640+.15*(x-390)+R(-11,22);
   oval(x,y,R(1,6),R(.6,2.1),red[Math.floor(R(0,6))],R(-1,1));
  }
  tree(1455,723,154,-1.45,25,7,['#10353c','#16454a','#2f6860','#3d7161','#7e924c']);
  ridge(794,113,2.97,'#0e3132');ridge(840,67,4,ink);
  for(let i=0;i<850;i++){
   let x=R(0,1600),y=825+55*Math.cos(.004*x+3);
   let h=R(8,95);
   line('M'+x+' '+(y+18)+'l'+h*.29+' '+(-h),ink,R(.6,2));
   if(random()<.38)oval(x+h*.29,y+18-h,R(1,4),R(2,6),random()<.7?'#d05632':'#fab866',.4)
  }
 }
 function foreground(){
  tree(-59,933,322,-1.29,107,7,[ink,'#0c3034','#103b39','#25493b','#416048']);
  tree(1670,544,235,-2.02,56,6,[ink,'#0a2e32','#0f3635','#174034']);
  path('M0 757 Q307 711 528 797 T1060 826 Q1357 733 1600 767 V900 H0Z',ink);
  // Child seen from behind, one arm held above the horizon.
  c.save();c.translate(921,710);c.scale(.89,.89);
  path('M-45 160 L-36 85 -57 22 -49 -23 -22 -40 -17 -63 18 -64 24 -39 45 -33 69 -3 67 9 42 5 35 52 42 152 17 154 -2 79 -13 158Z','#08151c');
  path('M-47 -32 Q-29 -48 17 -39 L43 -33 58 0 39 14 35 33 44 68 Q-18 79 -48 61 L-45 12 -60 0Z','#a32d1d');
  path('M-49 -32 L-76 -66 -89 -60 -63 1 -49 8 -34 -13Z','#de4924');
  path('M-82 -54 L-103 -89 -118 -95 -112 -100 -118 -117 -104 -108 -98 -117 -94 -99 -67 -69Z',ink);
  path('M54 -9 Q68 18 64 53 L59 68 51 49 47 1Z',ink);
  path('M-34 -50 Q-55 -65 -46 -95 Q-51 -115 -31 -129 L-43 -130 Q-29 -143 -12 -140 L-22 -150 Q-8 -151 3 -143 Q32 -149 44 -115 L51 -118 45 -98 Q52 -85 40 -73 L23 -55Z','#091921');
  for(let i=0;i<95;i++){
   let a=R(3.3,6.1),x=44*Math.cos(a),y=-97+45*Math.sin(a);
   oval(x,y,6,R(4,13),'#091921',a)
  }
  line('M-44 -33L-78 -69M-44 4L-48 60','#ffac4e',3);
  path('M-38 -97 Q-36 -80 -12 -66 L-23 -48 Q-40 -60 -38 -97','#142933');
  line('M-105 -112L-105 -140M-116 -111H-94M-122 -168Q-122 -138 -105 -138Q-88 -138 -88 -168Z','#fff0b9',2);
  oval(-105,-160,16,4,'#fff5c955');
  c.restore();
 }
 function shop(){
  box(0,0,1600,900,wash(0,900,'#190f22','#5a2126','#da5023','#381317'));
  box(0,0,793,600,wash(0,530,'#122437','#43848b','#fcc276'));
  halo(496,292,342,['#ffe3a344','#3c8ac000']);
  oval(477,247,63,63,'#ffebc8');
  ridge(555,41,1,'#182834');
  for(let i=0;i<16;i++)tree(R(0,795),610,R(60,160),R(-1.72,-1.32),6,4,['#132635']);
  for(let x=16;x<805;x+=187)box(x,0,17,593,'#101a24');
  for(let y=80;y<600;y+=224)box(0,y,793,14,'#141c23');
  box(0,587,818,50,'#141320');
  for(let i=0;i<650;i++)oval(R(0,790),R(0,583),1.6,1.8,'#fff4d5a5');
  box(790,0,810,900,wash(0,860,'#140f1b','#542022','#b34822','#23121b'));
  for(let j=0;j<19;j++)for(let i=0;i<11;i++)box(791+i*92+(j%2)*46,j*49,89,45,'#260d1755');
  for(let r=410;r>255;r-=37){
   line('M'+(1328-r)+' 890 V510 a'+r+' '+r+' 0 0 1 '+(r*2)+' 0 V890',r%2?'#4f1d1b':'#2a151d',35)
  }
  path('M1070 760V505 A258 258 0 0 1 1586 505 V760Z',wash(230,755,'#7c2113','#ff4e0e','#ffb315','#fff1a1'));
  for(let i=0;i<1200;i++){
   let x=R(1080,1580),y=R(554,757);
   oval(x,y,R(2,28),R(2,18),random()<.45?'#ff9e194d':'#fff57443')
  }
  halo(1220,550,596,['#ff9d2ccc','#ff530937','#ff520000']);
  box(0,758,1600,160,wash(758,899,'#281222','#0c0c17'));
  for(let x of [838,883,965]){
   line('M'+x+' 0v175q-32 113 0 113q32 0 0 -113','#24131c',7);
  }
 }
 function father(){
  // Side silhouette. The upper lip and both hands meet the blowpipe.
  path('M0 900V686 Q44 476 176 423 L249 381 268 308 238 189 Q215 102 305 72 Q385 34 467 83 L494 76 488 91 Q531 91 537 138 L526 156 Q548 198 542 214 L533 228 564 276 545 282 545 295 554 307 540 317 546 329 536 336 Q544 373 511 383 L472 382 409 363 390 437 Q457 464 467 579 L411 900Z',wash(60,836,'#101928','#10101c','#221321'));
  path('M313 186Q346 226 413 234 L424 282 465 320 514 355 516 382 Q455 399 379 347Z','#18111b');
  path('M400 440 L266 391 206 442 349 549 406 655Z','#29303a');
  path('M490 185L530 199 541 214 526 229 512 215 463 214Z','#79311f');
  line('M523 148Q541 189 542 211L533 227L563 275L545 281M544 295L552 307M542 335Q540 372 511 382L473 382','#ed7631',3.8);
  path('M348 459 Q421 442 449 491 L514 602 Q584 582 653 455 L690 397 754 402 748 468 Q703 620 612 712 L504 771 Q358 739 314 678Z','#28141b');
  line('M513 602 Q587 580 652 456 L691 398','#ff9645',6);
  path('M147 465Q302 363 368 498L466 636 315 753 164 700Z','#10121c');
  path('M259 671L432 557 479 610 311 739Z','#323039');
  line('M552 307L1081 499','#2a1320',21);
  line('M552 298L1080 490','#f09145',3);
  path('M653 447L664 363Q669 340 691 349L749 372 776 391 741 447Z','#2c141a');
  for(let i=0;i<4;i++)line('M'+(674+20*i)+' '+(351+i*7)+'l-6 28','#b34a24',4);
  path('M0 826L1600 752V900H0Z','#100e17');
  line('M0 826L1600 752','#ae4625',5);
 }
 return [plate(garden),plate(foreground),plate(shop),plate(father)];
}
