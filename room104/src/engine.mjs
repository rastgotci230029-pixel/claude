// Room 104 — 2D cartoon engine: bold outlines, bendable limbs, squash & stretch, live lip-sync.
import {createCanvas,GlobalFonts,loadImage,Path2D} from '@napi-rs/canvas';
import path from 'path'; import {fileURLToPath} from 'url';
export const ROOT=path.join(path.dirname(fileURLToPath(import.meta.url)),'..');
for(const [f,n] of [['021','Sub'],['038','Title'],['013','Bold']]) GlobalFonts.registerFromPath(`${ROOT}/assets/fonts/Rabar_${f}.ttf`,n);
export const W=1080,H=1920,FPS=24,INK='#0d1838',TAU=Math.PI*2;
export {createCanvas,loadImage,Path2D};
export const cl=(x,a=0,b=1)=>Math.max(a,Math.min(b,x)), mix=(a,b,t)=>a+(b-a)*t, sin=Math.sin, cos=Math.cos;
export const E={lin:t=>t,io:t=>t*t*(3-2*t),out:t=>1-(1-t)**3,in:t=>t**3,back:t=>1+2.70158*(t-1)**3+1.70158*(t-1)**2,antb:t=>t<.24?-.11*sin(t/.24*Math.PI/2):mix(-.11,1,E.back((t-.24)/.76)),ant:t=>t*t*(2.70158*t-1.70158),el:t=>t<=0?0:t>=1?1:2**(-9*t)*sin((t*9-.75)*TAU/3)+1,bounce:t=>{const n=7.5625,d=2.75;return t<1/d?n*t*t:t<2/d?n*(t-=1.5/d)*t+.75:t<2.5/d?n*(t-=2.25/d)*t+.9375:n*(t-=2.625/d)*t+.984}};
// keyframes: K(t,[[time,value,ease],...]); value may be number or array
export function K(t,ks){ if(t<=ks[0][0])return ks[0][1]; for(let i=1;i<ks.length;i++) if(t<ks[i][0]){const [a,va]=ks[i-1],[b,vb,e]=ks[i],u=(E[Array.isArray(va)&&e==='back'?'antb':e||'io'])((t-a)/(b-a)); if(!Array.isArray(va))return mix(va,vb,u);const o=va.map((v,j)=>mix(v,vb[j],u));if(o.length===2){const w=Math.sin(cl((t-a)/(b-a))*Math.PI)*.16,dx=vb[0]-va[0],dy=vb[1]-va[1];o[0]+=dy*w;o[1]-=Math.abs(dx)*w}return o} return ks[ks.length-1][1]}
export const hash=n=>{const s=sin(n*127.1+311.7)*43758.5453;return s-Math.floor(s)};
export const wob=(t,f,s=0)=>sin(t*f*TAU+s*1.7)*.6+sin(t*f*1.7*TAU+s*3.1)*.4;
export const hit=(t,t0,f=5,d=6)=>t<t0?0:Math.exp(-(t-t0)*d)*sin((t-t0)*f*TAU);          // ringing after an impact
export function shade(h,k){const n=parseInt(h.slice(1),16);const f=c=>Math.round(cl(k<0?c*(1+k):c+(255-c)*k,0,255));return `rgb(${f(n>>16)},${f(n>>8&255)},${f(n&255)})`}
export function blob(P,c=true){const p=new Path2D(),n=P.length,g=i=>c?P[(i+n)%n]:P[cl(i,0,n-1)];p.moveTo(...P[0]);for(let i=0;i<(c?n:n-1);i++){const a=g(i-1),b=g(i),d=g(i+1),e=g(i+2);p.bezierCurveTo(b[0]+(d[0]-a[0])/6,b[1]+(d[1]-a[1])/6,d[0]-(e[0]-b[0])/6,d[1]-(e[1]-b[1])/6,d[0],d[1])}if(c)p.closePath();return p}
export function poly(P,c=true){const p=new Path2D();p.moveTo(...P[0]);P.slice(1).forEach(q=>p.lineTo(...q));if(c)p.closePath();return p}
export function rr(x,y,w,h,r){const p=new Path2D();p.roundRect(x,y,w,h,r);return p}
export function ell(x,y,a,b=a,r=0){const p=new Path2D();p.ellipse(x,y,a,b,r,0,TAU);return p}
export function fill(c,p,col,lw=8,ink=INK){c.fillStyle=col;c.fill(p);if(lw){c.lineJoin=c.lineCap='round';c.strokeStyle=ink;c.lineWidth=lw;c.stroke(p)}}
export function clip(c,p,f){c.save();c.clip(p);f();c.restore()}
export function line(c,P,w,col=INK){c.strokeStyle=col;c.lineWidth=w;c.lineCap=c.lineJoin='round';c.stroke(P instanceof Path2D?P:blob(P,false))}
export function text(c,s,x,y,size,col,{font='Bold',max=1e9,al='center'}={}){c.save();c.direction='rtl';c.textAlign=al;c.textBaseline='middle';c.font=`${size}px ${font}`;const w=c.measureText(s).width;if(w>max){size*=max/w;c.font=`${size}px ${font}`}c.fillStyle=col;c.fillText(s,x,y);c.restore()}
// ---- drawn limb: a real elbow / knee, tapered like flesh inside cloth, creases where it folds ----
export function limb(c,a,b,len,bend,w,col,{lw=8,hi=true,taper=.72,crease=true}={}){
  const dx=b[0]-a[0],dy=b[1]-a[1],d=Math.hypot(dx,dy)||1,st=Math.max(1,d/len),l=len/2*st,h=bend===0?0:Math.sqrt(Math.max(0,l*l-d*d/4))*Math.sign(bend||1),e=[(a[0]+b[0])/2-dy/d*h,(a[1]+b[1])/2+dx/d*h],fold=cl(h/l);
  const N=30,P=[],k=.30,p1=[mix(e[0],a[0],k),mix(e[1],a[1],k)],p2=[mix(e[0],b[0],k),mix(e[1],b[1],k)];
  for(let i=0;i<=N;i++){const u=i/N;let q;if(u<.36){const v=u/.36;q=[mix(a[0],p1[0],v),mix(a[1],p1[1],v)]}else if(u<.64){const v=(u-.36)/.28,m=1-v;q=[m*m*p1[0]+2*m*v*e[0]+v*v*p2[0],m*m*p1[1]+2*m*v*e[1]+v*v*p2[1]]}else{const v=(u-.64)/.36;q=[mix(p2[0],b[0],v),mix(p2[1],b[1],v)]}
    const bulge=1+.07*Math.sin(cl(u/.5)*Math.PI)+.05*Math.sin(cl((u-.5)/.5)*Math.PI)+fold*.10*Math.exp(-(((u-.5)/.10)**2));P.push([q[0],q[1],w*mix(1.04,taper,u)*bulge/Math.sqrt(st)])}
  const run=(ex,q,i0=0,i1=N,ox=0,oy=0,f=1)=>{c.strokeStyle=q;c.lineCap='round';for(let i=i0;i<i1;i++){c.lineWidth=(P[i][2]+P[i+1][2])/2*f+ex;c.beginPath();c.moveTo(P[i][0]+ox,P[i][1]+oy);c.lineTo(P[i+1][0]+ox,P[i+1][1]+oy);c.stroke()}};
  run(lw*2,INK);run(0,col);
  if(hi){run(0,shade(col,.17),2,11,-w*.17,-w*.12,.17);run(0,shade(col,.17),19,27,-w*.13,-w*.10,.15)}
  if(crease&&fold>.22){const nx=(a[0]+b[0])/2-e[0],ny=(a[1]+b[1])/2-e[1],n=Math.hypot(nx,ny)||1,X=nx/n,Y=ny/n,r=w*.40;c.strokeStyle=shade(col,-.42);c.lineWidth=4.5;for(const g of[-.36,.36]){const tx=-Y*g*w,ty=X*g*w;c.beginPath();c.moveTo(e[0]+X*r*1.25+tx*.5,e[1]+Y*r*1.25+ty*.5);c.quadraticCurveTo(e[0]+X*r*.6+tx*.9,e[1]+Y*r*.6+ty*.9,e[0]+X*r*-.05+tx*1.15,e[1]+Y*r*-.05+ty*1.15);c.stroke()}}
  return Math.atan2(b[1]-e[1],b[0]-e[0])}
export function hand(c,x,y,ang,pose,skin,s=1,flip=1){
  c.save();c.translate(x,y);c.rotate(ang);c.scale(s,s*flip);const F={open:[[34,-22,66,-34],[40,-7,78,-12],[40,9,76,12],[34,23,62,32]],relax:[[30,-16,58,-14],[34,-3,66,-1],[33,10,62,12],[28,20,50,22]],fist:[[28,-16,34,-16],[31,-4,38,-4],[30,8,37,8],[26,19,32,19]],point:[[32,-14,88,-18],[31,-2,38,-2],[30,9,37,9],[26,20,32,20]],thumb:[[28,-10,35,-10],[31,2,38,2],[30,13,36,13],[26,23,31,23]],hold:[[30,-14,44,-6],[33,-2,48,4],[32,10,46,14],[27,20,40,23]]}[pose]||[], T={open:[8,-26,24,-58],relax:[10,-24,34,-38],fist:[10,-20,32,-28],point:[4,-20,2,-62],thumb:[6,-22,10,-66],hold:[10,-24,38,-28]}[pose];
  const seg=(q,w,col)=>{c.strokeStyle=col;c.lineWidth=w;c.lineCap='round';c.beginPath();c.moveTo(q[0],q[1]);c.lineTo(q[2],q[3]);c.stroke()}; const palm=ell(14,3,31,31);
  const all=[...F,T]; all.forEach(q=>seg(q,33,INK));fill(c,palm,INK,14);all.forEach(q=>seg(q,19,skin));c.fillStyle=skin;c.fill(palm);
  F.slice(1).forEach(q=>{c.strokeStyle=shade(skin,-.35);c.lineWidth=3;c.beginPath();c.moveTo(q[0]-4,q[1]-7);c.lineTo(mix(q[0],q[2],.7),mix(q[1],q[3],.7)-7);c.stroke()});c.restore()}
// ---- cast ----
export const CAST={
 hemin:{skin:'#e0a77e',hair:'#1f1a1c',top:'#7d2436',pants:'#4a5268',shoe:'#6b4630',jaw:1,bar:'#c2475a'},
 ako:{skin:'#eab78d',hair:'#17151c',top:'#8c94a3',pants:'#33476b',shoe:'#e9e4da',jaw:.88,tall:1.07,bar:'#7fa0c8'},
 rezan:{skin:'#f0c39e',hair:'#4a2a1c',top:'#e0a32e',pants:'#2f3b5c',shoe:'#7a3f2a',jaw:.9,girl:1,bar:'#e0a32e'},
 diyar:{skin:'#cf9870',hair:'#2a1b14',top:'#6d7a3c',pants:'#3d4048',shoe:'#8a5a34',jaw:1.12,wide:1.14,bar:'#8d9c4c'},
 nazdar:{skin:'#f3c29c',hair:'#9a4524',top:'#3f6ea6',pants:'#7cc0d6',shoe:'#ffffff',jaw:.95,girl:1,tall:.92,bar:'#7cc0d6'},
 aram:{skin:'#dba27c',hair:'#d9d5cd',top:'#efe7d8',pants:'#5a4636',shoe:'#3a2a22',jaw:1.08,wide:1.12,bar:'#F29236'},
 registrar:{skin:'#eebb94',hair:'#8b3f63',top:'#4a5a86',pants:'#333a55',shoe:'#333',jaw:1,girl:1,bar:'#b06a90'}};
export const IDLE={lean:0,bob:0,sq:0,tilt:0,turn:0,look:[0,0],lid:1,br:0,ba:0,mouth:null,smile:.3,L:[-122,212],R:[122,212],hl:'relax',hr:'relax',bl:1,brr:-1,sweat:0,wet:0,legs:true};
export function alive(t,seed=0,o={}){o=Object.fromEntries(Object.entries(o).filter(e=>e[1]!==undefined));const b=(t*.31+hash(seed))%1.13; const blink=b<.045?1-sin(b/.045*Math.PI):1; return {...IDLE,bob:sin(t*2.3+seed)*3,sq:sin(t*2.3+seed)*.008,tilt:wob(t,.13,seed)*.035,lean:wob(t,.10,seed+4)*6,...o,lid:(o.lid??1)*blink}}
const VIS={A:[1,.55,0],E:[.42,1,0],O:[.72,.15,1],U:[.35,0,1],M:[0,.4,0],F:[.14,.6,0],N:[.28,.6,0]};
export const viseme=k=>VIS[k];
function mouth(c,x,y,m,P,C){ let [op,wd,ro]=m||[0,.5,0]; const sm=P.smile,w=mix(30,46,wd)*(1-ro*.42)+sm*10,h=op*46,lift=sm*(sm<0?23:18);
  if(op>.06){const p=new Path2D();p.moveTo(x-w,y-lift*.8);p.quadraticCurveTo(x,y-h*.35+ (sm>0?2:-6),x+w,y-lift*.8);p.bezierCurveTo(x+w*.95,y+h*1.05,x-w*.95,y+h*1.05,x-w,y-lift*.8);p.closePath();fill(c,p,'#5b1524',0);clip(c,p,()=>{if(ro<.5){c.fillStyle='#fff';c.fillRect(x-w,y-60,w*2,60-lift*.35+h*.10+4)}c.fillStyle='#e0656b';c.fill(ell(x+4,y+h*.86,w*.62,h*.42))});line(c,p,6)}
  else{const p=new Path2D();p.moveTo(x-w*.8,y-lift);p.quadraticCurveTo(x,y+lift*1.1,x+w*.8,y-lift);line(c,p,6.5);if(sm>.35){line(c,[[x+w*.8-3,y-lift-8],[x+w*.8+5,y-lift+3]],5)}}}
function head(c,n,P){ const C=CAST[n];n=C.style||n;const t=P.turn,X=(x,d=60)=>x*(1-Math.abs(t)*.10)+d*t,J=C.jaw,sk=C.skin,sh=shade(sk,-.17),hc=C.hair,hh=shade(hc,n==='aram'?.5:.17);
  const el=P.ha||0; // hair lag
  // behind
  if(n==='nazdar'){fill(c,blob([[-118,-70],[-150+el*8,40],[-160+el*22,150],[-120+el*30,215],[-60,196],[0,205],[60,196],[120+el*30,215],[160+el*22,150],[150+el*8,40],[118,-70],[0,-150]]),shade(hc,-.22))}
  if(n==='rezan')fill(c,blob([[-116,-60],[-132,40],[-104,112],[0,125],[104,112],[132,40],[116,-60],[0,-140]]),shade(hc,-.22));
  if(n!=='registrar')for(const s of[-1,1]){const ex=X(s*118,-18);fill(c,ell(ex,14,24,32),sk);line(c,[[ex-s*4,4],[ex+s*8,10],[ex,26]],4,sh)}
  const f=blob([[0+t*12,-128],[X(84,8),-104],[X(116,4),-30],[X(112*J**.3,6),42],[X(82*J,20),104],[X(34,34),134],[X(-34,34),134],[X(-82*J,20),104],[X(-112*J**.3,6),42],[X(-116,4),-30],[X(-84,8),-104]]); fill(c,f,sk,0);
  clip(c,f,()=>{c.fillStyle=sh;c.globalAlpha=.55;c.fill(blob([[X(62),-140],[150+t*20,-140],[170,150],[0,170],[X(20,30),146],[X(74*J,20),96],[X(88,8),30],[X(84,8),-50]]));c.globalAlpha=.42;c.fillStyle='#e8756a';for(const s of[-1,1])c.fill(ell(X(s*66,40),50,24,15));
    if(n==='diyar'){c.globalAlpha=.20;c.fillStyle='#2a1b14';c.fill(blob([[X(-120),40],[X(-60,40),58],[X(0,50),46],[X(60,40),58],[X(120),40],[130,170],[-130,170]]))}c.globalAlpha=1}); line(c,f,8);
  // eyes
  const ey=-6; for(const s of[-1,1]){const x=X(s*46,46),k=1-.14*Math.max(0,s*t),L=cl(P.lid,0,1.35),rx=(C.girl?25:23)*k,ry=(C.girl?31:28)*Math.min(L,1.25);
    if(L<.14||P.joy){const g=new Path2D();const u=P.joy?-1:.6;g.moveTo(x-25*k,ey+(P.joy?8:0));g.quadraticCurveTo(x,ey+22*u,x+25*k,ey+(P.joy?8:0));line(c,g,7);if(C.girl)line(c,[[x+s*24*k,ey+4],[x+s*35*k,ey-4]],5)}
    else{const e=ell(x,ey,rx,ry);fill(c,e,'#fff',0);clip(c,e,()=>{const px=x+P.look[0]*11+t*4,py=ey+P.look[1]*11,r=P.pin?mix(14.5,8,P.pin):L>1.12?11:14.5;c.fillStyle='#3a2015';c.fill(ell(px,py,r,r*1.12));c.fillStyle='#0d0706';c.fill(ell(px,py,r*.62));c.fillStyle='#fff';c.fill(ell(px-5,py-6,4.8));c.fill(ell(px+4,py+5,2.2));if(L<.95){c.fillStyle=sh;c.fillRect(x-40,ey-40,80,40-ry*.35)}});line(c,e,5);line(c,(()=>{const g=new Path2D();g.ellipse(x,ey,rx+1,ry+1,0,Math.PI*1.08,Math.PI*1.92);return g})(),C.girl?10:8);if(C.girl)for(const q of[0,1])line(c,[[x+s*(rx-2),ey-ry*.45-q*7],[x+s*(rx+12-q*3),ey-ry*.72-q*9]],4.5)}
    const by=-58-P.br*24-(L>1.1?6:0)-s*(P.bq||0)*15,bt=P.ba*21,bw=30; const b=blob([[x-s*bw*.85,by+bt+2],[x,by-9-Math.abs(P.ba)*0],[x+s*bw*1.05,by+4-bt*.5]],false);line(c,b,n==='aram'?15:C.girl?8:12,n==='aram'?(C.st||'#c9c4ba'):shade(hc,-.1))}
  const nx=X(0,66); {const g=new Path2D();g.moveTo(nx-2,10);g.quadraticCurveTo(nx+(t>=0?20:-20)*(n==='aram'?1.35:1),38,nx-(t>=0?6:-6),43);line(c,g,6)}
  const mx=X(0,54),my=86; mouth(c,mx,my,P.mouth,P,C);
  if(n==='aram'){const u=(P.mouth?.[0]||0)*7,g=blob([[mx,55-u*.4],[mx+34,56-u],[mx+66,72-u],[mx+84,64-u*1.4],[mx+66,92-u*.4],[mx+26,86-u],[mx,76-u],[mx-26,86-u],[mx-66,92-u*.4],[mx-84,64-u*1.4],[mx-66,72-u],[mx-34,56-u]]);fill(c,g,C.st||'#e4e0d8',7);line(c,[[mx-14,66-u],[mx-50,80-u]],4,'#b9b4aa');line(c,[[mx+14,66-u],[mx+50,80-u]],4,'#b9b4aa');for(const yy of[-88,-100])line(c,[[X(-30,20),yy],[X(0,22),yy-4],[X(30,20),yy]],3.5,sh)}
  // hair fronts
  const T=(x,y,d=14)=>[X(x,d)+el*(y<-90?0:5),y];
  if(n==='hemin'){const g=blob([[-124,-8],[-132,-78],[-96,-146],[0,-168],[96,-146],[132,-78],[124,-8],T(108,-50),T(84,-88),T(30,-78,30),T(-20,-92,30),T(-70,-76,24),T(-106,-46)]);fill(c,g,hc);line(c,[T(-60,-132),T(-10,-146),T(40,-138)],7,hh)}
  if(n==='ako'){const z=[];for(let i=0;i<=14;i++){const a=Math.PI*(1.06+i/14*.88),r=i%2?150:174+hash(i)*16;z.push([cos(a)*r*1.0+el*(i%2?2:14),sin(a)*r*.98-6])}const g=blob([...z,T(112,-22),T(92,-70),T(66,-34,26),T(44,-84,30),T(12,-36,34),T(-14,-88,34),T(-46,-42,28),T(-74,-88,24),T(-110,-20)]);fill(c,g,hc);line(c,[T(-54,-136),T(-20,-158)],7,hh);line(c,[T(8,-150),T(46,-142)],7,hh)}
  if(n==='diyar'){for(let i=0;i<19;i++){const a=Math.PI*(1.0+i/18),r=122;fill(c,ell(cos(a)*r*1.02+el*4,sin(a)*r*1.02-24,34),hc,8)}c.fillStyle=hc;c.fill(blob([[-120,-40],[-90,-130],[0,-160],[90,-130],[120,-40],[60,-92],[-60,-92]]));for(let i=0;i<8;i++){const x=-92+i*26;fill(c,ell(X(x,20),-94-6*cos(i),22),hc,7)}c.fillStyle=hc;c.fill(blob([[-96,-104],[0,-150],[96,-104],[0,-104]]));for(let i=0;i<9;i++){const x=-80+i*20,y=-120-hash(i)*26,g=new Path2D();g.arc(x,y,9,.4,4.4);line(c,g,4.5,hh)}}
  if(n==='rezan'){const g=blob([[-126,30],[-134,-60],[-98,-142],[0,-166],[98,-142],[134,-60],[126,30],T(110,-24),T(84,-74),T(-6,-122,26),T(-86,-66),T(-110,-18)]);fill(c,g,hc);line(c,[T(-6,-122,20),[4,-164]],5,shade(hc,-.4));for(const s of[-1,1])line(c,[T(s*20,-138),T(s*70,-112),T(s*104,-60)],5,hh);
    const bx=112,B=[];for(let i=0;i<5;i++){const y=64+i*36,x=bx+el*(i*9)+sin(i)*3;fill(c,ell(x-9,y,21-i*1.5,20,.5),hc,7);fill(c,ell(x+9,y+16,21-i*1.5,20,-.5),shade(hc,.06),7)}fill(c,rr(bx-12+el*44,240,24,14,6),'#d8453b',6);fill(c,blob([[bx-12+el*46,254],[bx+12+el*46,254],[bx+16+el*54,290],[bx-14+el*54,286]]),hc,7);
    c.save();c.translate(X(118,-10),-20);c.rotate(-.5);fill(c,rr(-8,-44,16,72,6),'#2C6AB4',6);fill(c,poly([[-8,28],[8,28],[0,44]]),'#f3e6c8',5);c.restore()}
  if(n==='nazdar'){const g=blob([[-128,70],[-142,-50],[-100,-146],[0,-172],[100,-146],[142,-50],[128,70],T(114,10),T(96,-50),T(40,-104,24),T(-40,-128,20),T(-30,-96,24),T(-84,-56),T(-112,8)]);fill(c,g,hc);line(c,[T(-86,-108),T(-116,-40),T(-120,20)],6,hh);line(c,[T(10,-146),T(76,-116),T(112,-50)],6,hh);c.save();c.translate(X(84,10),-98);c.rotate(.7);fill(c,rr(-24,-8,48,16,8),'#ffc845',6);c.restore()}
  if(n==='aram'){const g=blob([[-122,2],[-134,-50],[-112,-112],[-60,-152],[0,-166],[60,-152],[112,-112],[134,-50],[122,2],[108,-36],T(92,-92,8),T(48,-126,10),T(0,-132,10),T(-48,-126,10),T(-92,-92,8),[-108,-36]]);fill(c,g,hc);line(c,[[-84,-122],[-30,-148],[26,-150]],5,'#fff');line(c,[[-122,-50],[-116,-20]],5,'#b9b4aa');line(c,[[122,-50],[116,-20]],5,'#b9b4aa')}
  if(n==='registrar'){const o=new Path2D();o.addPath(blob([[0,-176],[100,-150],[146,-50],[138,60],[110,150],[0,190],[-110,150],[-138,60],[-146,-50],[-100,-150]]));o.addPath(blob([[X(0,16),-104],[X(74,10),-82],[X(98,8),-10],[X(84,12),70],[X(0,24),126],[X(-84,12),70],[X(-98,8),-10],[X(-74,10),-82]]));c.fillStyle=hc;c.fill(o,'evenodd');line(c,o,8);line(c,[[-90,130],[-10,160],[90,120]],5,shade(hc,-.3));line(c,[[-120,-60],[-80,-120],[0,-146]],5,hh)}
  if(n==='ako'){for(const s of[-1,1]){const x=X(s*46,50);c.fillStyle='rgba(200,230,255,.20)';c.fill(ell(x,ey+2,39,38));line(c,ell(x,ey+2,39,38),10,'#0d1838');line(c,ell(x,ey+2,39,38),4.5,'#d9b25a');line(c,[[x-20,ey-14],[x-8,ey-26]],5,'rgba(255,255,255,.8)')}line(c,[[X(-8,54),ey-2],[X(8,54),ey-2]],7,'#d9b25a')}
  if(n==='aram'){const gy=26+(P.gl||0);for(const s of[-1,1]){const x=X(s*40,60);c.fillStyle='rgba(255,255,255,.25)';c.fill(rr(x-31,gy-16,62,34,16));line(c,rr(x-31,gy-16,62,34,16),7,'#6b3f22')}line(c,[[X(-9,60),gy-4],[X(9,60),gy-4]],7,'#6b3f22')}
  if(P.pale){clip(c,f,()=>{const g=c.createLinearGradient(0,-130,0,70);g.addColorStop(0,'rgba(60,80,170,.75)');g.addColorStop(1,'rgba(60,80,170,0)');c.globalAlpha=cl(P.pale);c.fillStyle=g;c.fillRect(-180,-150,360,240);for(let i=0;i<5;i++)line(c,[[X(-52+i*26,20),-92],[X(-52+i*26,20),-66+hash(i)*16]],4,'rgba(40,50,120,.55)');c.globalAlpha=1})}
  if(P.flush){clip(c,f,()=>{c.globalAlpha=cl(P.flush)*.42;c.fillStyle='#e8402f';c.fill(ell(X(-62,40),46,46,30));c.fill(ell(X(62,40),46,46,30));c.fill(ell(X(0,60),20,30,20));c.globalAlpha=1})}
  if(P.vein>.3){c.save();c.translate(X(78,10),-118);c.scale(P.vein*(1+sin((P.time||0)*14)*.08),P.vein);for(let i=0;i<4;i++){c.rotate(Math.PI/2);line(c,[[8,18],[9,9],[18,8]],8,'#d8322a')}c.restore()}
  if(P.tear)for(const s of[-1,1]){const x=X(s*46,46),k=cl(P.tear);c.globalAlpha=k;fill(c,blob([[x-17,20],[x,14],[x+17,20],[x+8,29],[x-8,29]]),'#bfe8ff',3);line(c,[[x+s*6,26],[x+s*13,56],[x+s*11,96]],13,'rgba(150,215,255,.75)');for(let i=0;i<2;i++){const u=((P.time||0)*.8+i*.5+(s>0?.25:0))%1;c.globalAlpha=k*(1-u*.6);fill(c,ell(x+s*(6+u*8),30+u*110,7,11),'#a8defc',4)}c.globalAlpha=1}
  if(P.capf){c.save();c.translate(el*3,-128);P.capf(c);c.restore()}
  if(P.sweat)for(let i=0;i<3;i++){const u=(P.time*1.1+i*.37)%1,a=(1-u)*P.sweat;c.globalAlpha=a;c.save();c.translate((i-1)*128+(i-1)*u*30,-110+u*90+Math.abs(i-1)*30);fill(c,blob([[0,-20],[11,4],[0,15],[-11,4]]),'#8fd3ff',4);c.restore();c.globalAlpha=1}
  if(P.wet)for(let i=0;i<6;i++){const u=(P.time*(.8+hash(i)*.6)+hash(i+9))%1;c.globalAlpha=P.wet*(1-u);fill(c,ell(-100+i*40,-60+u*240,5,9),'#9fd8ff',3);c.globalAlpha=1}
}
function torso(c,n,sh,hp,P){const C=CAST[n];n=C.tstyle||C.style||n;const w=96*(C.wide||1)*(C.girl?.88:1),hw=(C.girl?74:70)*(C.wide||1),x0=sh[0],y0=sh[1],x1=hp[0],y1=hp[1],mx=(x0+x1)/2+(P.lean||0)*.25,my=(y0+y1)/2;
  const B=blob([[x0-40,y0-26],[x0-w,y0+4],[mx-w*.92,my],[x1-hw-8,y1+14],[x1,y1+24],[x1+hw+8,y1+14],[mx+w*.92,my],[x0+w,y0+4],[x0+40,y0-26]]),g=C.top,d=shade(g,-.2); fill(c,B,g,0);
  const V=(u,v)=>[mix(mix(x0,mx,Math.min(1,v*2)),x1,Math.max(0,v*2-1))+u*mix(w,hw,v),mix(y0-20,y1+20,v)];
  clip(c,B,()=>{c.fillStyle=d;c.fill(poly([V(.5,-.1),V(1.6,-.1),V(1.6,1.2),V(.34,1.2)]));
   if(n==='hemin'){c.fillStyle='#efe6d4';c.fill(poly([V(-.34,-.1),V(.34,-.1),V(0,.36)]));line(c,[V(-.36,-.06),V(0,.38)],9,shade(g,.25));line(c,[V(.36,-.06),V(0,.38)],9,shade(g,.25));for(let i=0;i<7;i++){for(const u of[-.75,-.45,.45,.75])line(c,[V(u,.2+i*.12),V(u+.07,.25+i*.12),V(u+.14,.2+i*.12)],4,shade(g,.22))}line(c,[V(-1.1,.93),V(1.1,.93)],14,shade(g,-.35))}
   if(n==='ako'){line(c,[V(0,0),V(0,1.1)],5,INK);line(c,[V(-.2,.02),V(-.24,.34)],7,'#fff');line(c,[V(.2,.02),V(.24,.30)],7,'#fff');fill(c,poly([V(-.6,.62),V(.6,.62),V(.75,.92),V(-.75,.92)]),shade(g,-.1),5);fill(c,rr(V(-.55,.3)[0]-16,V(-.55,.3)[1]-12,34,24,5),'#2C6AB4',4)}
   if(n==='rezan'){c.fillStyle='#fff8ec';c.fill(poly([V(-.3,-.1),V(.3,-.1),V(.24,1.2),V(-.24,1.2)]));line(c,[V(-.3,-.1),V(-.24,1.2)],6);line(c,[V(.3,-.1),V(.24,1.2)],6);for(let i=0;i<4;i++)fill(c,ell(...V(.36,.25+i*.2),6),'#7a3f2a',3)}
   if(n==='diyar'){line(c,[V(0,0),V(0,1.1)],6);fill(c,poly([V(.28,.28),V(.8,.28),V(.76,.55),V(.28,.55)]),shade(g,-.1),5);for(let i=0;i<3;i++)line(c,[V(.4+i*.14,.14),V(.4+i*.14,.32)],9,['#d8453b','#ffc845','#2C6AB4'][i]);fill(c,poly([V(-.8,.6),V(-.28,.6),V(-.28,.9),V(-.76,.9)]),shade(g,-.1),5)}
   if(n==='nazdar'){c.fillStyle='#8fd6e6';c.fill(poly([V(-.36,-.1),V(.36,-.1),V(.3,1.2),V(-.3,1.2)]));line(c,[V(-.36,-.1),V(-.3,1.2)],6);line(c,[V(.36,-.1),V(.3,1.2)],6);line(c,[V(-.2,0),V(-.14,.4),V(.1,.44),V(.2,0)],8,'#33415f');fill(c,ell(...V(.0,.5),12),'#cfd6e0',5)}
   if(n==='aram'){c.fillStyle='#74543c';c.fill(poly([V(-1.2,-.1),V(-.3,-.1),V(0,.3),V(.3,-.1),V(1.2,-.1),V(1.2,1.2),V(-1.2,1.2)]));fill(c,poly([V(-.5,.28),V(.5,.28),V(.9,.6),V(.95,1.3),V(-.95,1.3),V(-.9,.6)]),'#1f4a8a',6);line(c,[V(-.5,.28),V(.5,.28)],9,'#F29236');fill(c,ell(...V(0,.5),17),'#FDB745',4);fill(c,poly([V(-.3,.68),V(-.1,.54),V(.02,.62),V(.14,.54),V(.32,.68)]),'#fff',4);line(c,[V(-.45,.28),V(-.6,-.1)],10,'#F29236');line(c,[V(.45,.28),V(.6,-.1)],10,'#F29236')}
   if(n==='gown'){c.fillStyle='#fff';c.fill(poly([V(-.26,-.1),V(.26,-.1),V(0,.3)]));for(const q of[-1,1]){fill(c,poly([V(q*.30,-.1),V(q*.62,-.1),V(q*.42,.95),V(q*.10,.95),V(q*.06,.34)]),'#FDB745',7);fill(c,ell(...V(q*.27,.78),13),'#2C6AB4',4)}}
   if(C.chain){fill(c,rr(V(.18,.5)[0]-26,V(.18,.5)[1]-4,64,60,8),shade(g,-.12),4)}
   if(n==='registrar'){fill(c,poly([V(-.24,-.1),V(.24,-.1),V(0,.4)]),'#fff',5)}});
  line(c,B,8);
  if(C.chain){const a=V(.02,.42),b=V(.52,.50);line(c,[a,[(a[0]+b[0])/2,Math.max(a[1],b[1])+30],b],13);line(c,[a,[(a[0]+b[0])/2,Math.max(a[1],b[1])+30],b],6,'#ffc845');fill(c,ell(...b,15),'#ffc845',5);fill(c,ell(...a,6),'#ffc845',4)}
  if(C.cloak)for(const q of[-1,1])fill(c,blob([V(q*.2,-.12),V(q*.75,-.14),V(q*1.02,.1),V(q*.62,.16)]),'#1b2348',8);
  if(n==='hemin'&&!P.nobag){line(c,[V(-.62,-.02),V(.3,.55),V(.95,.98)],26);line(c,[V(-.62,-.02),V(.3,.55),V(.95,.98)],13,'#c9a06a');const q=V(1.18,1.02+(P.ha||0)*.06);fill(c,blob([[q[0]-58,q[1]-30],[q[0]+50,q[1]-34],[q[0]+58,q[1]+62],[q[0]-60,q[1]+60]]),'#d8b27c');line(c,[[q[0]-54,q[1]],[q[0]+52,q[1]-2]],6,'#8b3a3a');line(c,[[q[0]-54,q[1]+16],[q[0]+52,q[1]+14]],6,'#2C6AB4')}
}
/** draw one actor. Origin = between the feet. P: pose (see IDLE). Returns world-ish anchor points in local space */
export function actor(c,n,x,y,s,P,o={}){const C=CAST[n],k=C.tall||1,A={}; if(P.trem)x+=sin((P.time||0)*47+x)*3.2*P.trem*s;c.save();c.translate(x,y);if(!o.noshadow&&P.legs){c.fillStyle='rgba(10,16,40,.22)';c.fill(ell(0,6-(P.y||0)*0,(150-Math.min(80,-(P.y||0)*.25))*s,20*s))}c.scale(s*(o.flip?-1:1)*(1-P.sq*.6),s*(1+P.sq));c.translate(0,P.y||0);if(P.rot){c.translate(0,-450);c.rotate(P.rot);c.translate(0,450)}
  const hp=[P.hx||0,-338*k+P.bob*.5+(P.sit||0)],sh=[(P.hx||0)+P.lean,hp[1]-232+P.bob*.6],hd=[sh[0]+P.lean*.55+P.turn*8,sh[1]-176+P.bob*.5+(P.hy||0)];
  const FL=P.fl||[-46,0],FR=P.fr||[46,0],foot=(p,a,dir)=>{c.save();c.translate(p[0],p[1]);c.rotate(a||0);fill(c,blob([[-30,-34],[10,-38],[34,-22],[62*1,-16],[66,2],[-32,2]]),C.shoe,8);line(c,[[-30,-3],[64,-3]],7,shade(C.shoe==='#ffffff'?'#d8453b':C.shoe,-.35));c.restore()};
  const arm=(S,T,b,pose,back)=>{const a=[sh[0]+S*(86*(C.wide||1)*(C.girl?.86:1)),sh[1]+16],h=[sh[0]+T[0],sh[1]+T[1]],ws=(C.girl?44:50)*(C.wide||1),tc=C.sleeve||(n==='aram'?'#efe7d8':n==='hemin'?'#d9643f':C.top);const g=limb(c,a,h,236,b,ws,back?shade(tc,-.12):tc);if(n==='hemin'){/*checked cuff*/}
    A[S<0?'L':'R']=[h[0]+cos(g)*26,h[1]+sin(g)*26];const pr=S<0?P.pl:P.pr;c.save();c.translate(...A[S<0?'L':'R']);if(pr)pr(c,g);c.restore();
    c.save();c.translate(...h);c.rotate(g);fill(c,rr(-14,-ws*.46,24,ws*.92,9),n==='aram'||n==='aramG'?(C.hand||C.skin):shade(tc,-.25),7);c.restore();hand(c,h[0]+cos(g)*8,h[1]+sin(g)*8,g+(S<0?P.wl||0:P.wr||0),pose,C.hand||C.skin,.92,S<0?-1:1)};
  if(P.legs){const L=(f,sd,cc)=>{limb(c,[hp[0]+sd*34,hp[1]+14],[f[0],f[1]-26],(P.fl?336:300)*k,P.kb??-1,C.girl?58:66,cc,{taper:.66});foot(f,f[2])};L(FL,-1,shade(C.pants,-.12));L(FR,1,C.pants)}
  if(P.backL)arm(-1,P.L,P.bl,P.hl,true); if(P.backR)arm(1,P.R,P.brr,P.hr,true);
  if(n==='ako')fill(c,blob([[sh[0]-104,sh[1]+20],[sh[0]-128,sh[1]+110],[sh[0]-116,hp[1]+10],[sh[0]+112,hp[1]+10],[sh[0]+124,sh[1]+110],[sh[0]+100,sh[1]+20]]),'#d2553c');
  limb(c,[sh[0],sh[1]+6],[hd[0],hd[1]+96],90,0,54,shade(C.skin,-.1),{hi:false,taper:1,crease:false}); torso(c,n,sh,hp,P);
  if(n==='ako')for(const q of[-1,1])line(c,[[sh[0]+q*60,sh[1]-16],[sh[0]+q*72,sh[1]+70]],20,'#0d1838'),line(c,[[sh[0]+q*60,sh[1]-16],[sh[0]+q*72,sh[1]+70]],9,'#d2553c');
  c.save();c.translate(hd[0],hd[1]+100);c.rotate(P.tilt);c.scale(1-(P.hs||0)*.5,1+(P.hs||0));c.translate(0,-100);head(c,n,P);c.restore();
  if(!P.backL)arm(-1,P.L,P.bl,P.hl); if(!P.backR)arm(1,P.R,P.brr,P.hr);
  c.restore();return A}
/** running / walking cycle */
export function gait(t,sp,amp=1,run=1){const p=((t*sp)%1+1)%1,f=q=>{q=(q+1)%1;const S=run?.38:.58;if(q<S){const u=q/S;return[mix(128,-128,u)*amp,0,u<.18?-.30*(1-u/.18):u>.7?(u-.7)*1.6:0]}const u=(q-S)/(1-S),l=sin(u*Math.PI);return[mix(-128,128,E.io(u))*amp,-l*(run?120:58)*amp-(run?18*sin(u*Math.PI*2)*(u<.5?1:.2):0),mix(.75,-.35,u)]};
  const c1=cos(p*TAU),up=run?-Math.abs(sin(p*TAU*1+.5))*38*amp:-Math.abs(cos(p*TAU))*12;return{fl:f(p),fr:f(p+.5),bob:up+(run?14:4),L:[-34-c1*92*amp,(run?92:176)-Math.max(0,-c1)*(run?66:20)],R:[34+c1*92*amp,(run?92:176)-Math.max(0,c1)*(run?66:20)],bl:1,brr:1,lean:(run?44:12)*amp,tilt:sin(p*TAU*2)*.045,ha:cos(p*TAU*2)*(run?.8:.3),hl:run?'fist':'relax',hr:run?'fist':'relax',kb:-1,sq:sin(p*TAU*2+.6)*(run?.045:.015)}}
// ---- Kel: the brand drawing itself, cut into rig parts; free arm redrawn as a bendable limb ----
let KEL; const Q=2; // reference px = 2 x coordinates below
export async function loadKel(){const im=await loadImage(`${ROOT}/assets/kel/reference/Kel_reference.png`),w=im.width,h=im.height,cut=(P,neg)=>{const k=createCanvas(w,h),c=k.getContext('2d');c.drawImage(im,0,0);c.globalCompositeOperation=neg?'destination-out':'destination-in';const L=neg?P:[P];if(neg){for(const p of L){c.fill(poly(p.map(q=>[q[0]*Q,q[1]*Q])))}}else c.fill(poly(P.map(q=>[q[0]*Q,q[1]*Q])));return k};
  { // clear the white gap between the horns
    const k=createCanvas(w,h),c=k.getContext('2d');c.drawImage(im,0,0);const d=c.getImageData(600,150,260,260),a=d.data;for(let i=0;i<a.length;i+=4)if(a[i]>225&&a[i+1]>225&&a[i+2]>225)a[i+3]=0;c.putImageData(d,600,150);im._f=k}
  const src=im._f; const cut2=(P,neg)=>{const k=createCanvas(w,h),c=k.getContext('2d');c.drawImage(src,0,0);c.globalCompositeOperation=neg?'destination-out':'destination-in';for(const p of(neg?P:[P]))c.fill(poly(p.map(q=>[q[0]*Q,q[1]*Q])));return k};
  const earR=[[446,352],[430,300],[470,268],[560,225],[625,225],[620,300],[560,345],[480,362]],earL=[[92,222],[185,262],[196,300],[196,352],[150,345],[100,290]];
  const headP=[[0,0],[811,0],[811,415],[640,415],[610,380],[494,360],[494,440],[480,460],[476,520],[474,545],[420,545],[352,556],[330,600],[290,616],[250,616],[226,590],[214,556],[196,520],[150,480],[90,340],[0,300]];
  const armP=[[560,850],[600,830],[760,830],[775,960],[760,1000],[735,1200],[570,1200],[574,1040],[600,1010],[612,985],[575,905]];
  const hk=cut2(headP);{const c=hk.getContext('2d');c.globalCompositeOperation='destination-out';for(const e of[earR.slice(2,7),earL.slice(0,2).concat(earL.slice(4))])c.fill(poly(e.map(q=>[q[0]*Q,q[1]*Q])))}
  const bd=cut2([headP],true);{const c=bd.getContext('2d');c.globalCompositeOperation='destination-over';c.scale(Q,Q);fill(c,blob([[205,470],[470,440],[476,560],[400,660],[292,690],[214,600]]),'#dca566',6)}
  const LP=[[150,1050],[352,1050],[352,1210],[346,1660],[-5,1660],[-5,1370],[160,1300]],RP=[[348,1050],[578,1050],[578,1205],[612,1210],[612,1300],[725,1420],[725,1660],[470,1660],[470,1400],[352,1200]];
  const legL=cut2(LP),legR=cut2(RP);for(const cv of[bd]){const c=cv.getContext('2d');c.globalCompositeOperation='destination-out';c.fill(poly([[-5,1112],[576,1112],[576,1204],[760,1204],[760,1660],[-5,1660]].map(q=>[q[0]*Q,q[1]*Q])))}
  const b2=createCanvas(w,h);{const c=b2.getContext('2d');c.drawImage(bd,0,0);c.globalCompositeOperation='destination-out';c.fill(poly(armP.map(q=>[q[0]*Q,q[1]*Q])));c.globalCompositeOperation='destination-over';c.scale(Q,Q);fill(c,poly([[524,840],[740,820],[738,960],[700,1030],[540,1040]]),'#17314f',6)}
  KEL={head:hk,body:bd,body2:b2,earR:cut2(earR),earL:cut2(earL),legL,legR,w,h}}
/** P:{tilt,hy,ear,earA,joy,lid,open,sq,rot,arm:[x,y]|null,hand,bend} units of reference/2 ; origin = feet centre */
export function kel(c,x,y,s,P={},o={}){const {tilt=0,hy=0,ear=0,lid=1,open=0,sq=0,rot=0,arm=null,hand:hp='open',bend=1,joy=0,wide=0,worry=0}=P;c.save();c.translate(x,y);if(!o.noshadow){c.fillStyle='rgba(10,16,40,.22)';c.fill(ell(0,4,330*s,34*s))}c.scale(s*(o.flip?-1:1)*(1-sq*.6),s*(1+sq));c.translate(0,P.y||0);if(rot)c.rotate(rot);c.translate(-370,-1640);
  const D=k=>c.drawImage(k,0,0,KEL.w/Q,KEL.h/Q); const gl=P.gait===undefined?null:P.gait*TAU,la=gl===null?(P.la||0):sin(gl)*.42,ra=gl===null?(P.ra||0):-sin(gl)*.42,lift=q=>gl===null?0:Math.max(0,q)*46;
  for(const[k,px,a,q]of[[KEL.legL,262,la,cos(gl||0)],[KEL.legR,432,ra,-cos(gl||0)]]){c.save();c.translate(px,1090);c.rotate(-a);c.translate(-px,-1090-lift(q));D(k);c.restore()}
  c.save();c.translate(370,1090);c.rotate((P.lean||0)+(gl===null?0:sin(gl*2)*.018));c.scale(1,1+(P.br||0));c.translate(-370,-1090-(gl===null?0:Math.abs(cos(gl))*14));D(arm?KEL.body2:KEL.body);
  c.save();c.translate(350,570);c.rotate(tilt);c.translate(-350,-570+hy);
  for(const[k,px,py,g]of[[KEL.earR,452,322,1],[KEL.earL,190,318,-1]]){c.save();c.translate(px,py);c.rotate(-ear*.5*g+(P.earA||0)*g);c.translate(-px,-py);D(k);c.restore()} D(KEL.head);
  const fur='#dca566',cre='#efd3a2';
  if(lid<.35||joy){for(const[ex,ey,ew]of[[214,372,26],[366,374,46]]){c.fillStyle=ex>300?cre:fur;c.fill(ell(ex,ey,ew+6,27));const g=new Path2D();g.moveTo(ex-ew*.85,ey+(joy?7:0));g.quadraticCurveTo(ex,ey+(joy?-16:14),ex+ew*.85,ey+(joy?7:0));line(c,g,8,'#071230')}}
  else if(wide){for(const[ex,ey,ew]of[[214,368,25],[366,370,40]]){fill(c,ell(ex,ey,ew,36),'#fff',7,'#071230');c.fillStyle='#071230';c.fill(ell(ex+(P.lx||0)*8,ey+2,11,13));c.fillStyle='#fff';c.fill(ell(ex-4+(P.lx||0)*8,ey-4,4))}}
  if(open>.05){const wd=P.mw??.5,o1=open,g=blob([[262-46*(.7+wd*.5),486],[262,484],[262+46*(.7+wd*.5),476],[262+38*(.7+wd*.5),488+o1*34],[262,498+o1*52],[262-36*(.7+wd*.5),492+o1*30]]);fill(c,g,'#5b1524',7,'#071230');clip(c,g,()=>{c.fillStyle='#e0656b';c.fill(ell(264,504+open*44,30,open*22+4))})}
  c.restore();
  if(arm){const a=[648,790],b=[642+arm[0],836+arm[1]],g=limb(c,a,b,350,bend,128,'#1a5cb0',{lw:7,taper:.74});c.save();c.translate(...b);c.rotate(g);fill(c,rr(-24,-56,48,112,16),'#17314f',7);c.restore();if(P.prop){c.save();c.translate(b[0]+cos(g)*50,b[1]+sin(g)*50);P.prop(c,g);c.restore()}hand(c,b[0]+cos(g)*28,b[1]+sin(g)*28,g+(P.wr||0),hp,fur,2.0,hp==='thumb'?1:-1)}
  c.restore();c.restore()}
// ---- finishing: paper grain, vignette ----
let GR,VG; export function finish(c,f){if(!GR){GR=createCanvas(700,700);const g=GR.getContext('2d'),d=g.createImageData(700,700);for(let i=0;i<d.data.length;i+=4){const v=128+(hash(i*.37)-.5)*46+(hash(Math.floor(i/4/700/3)*91+Math.floor((i/4%700)/3))-.5)*26;d.data[i]=d.data[i+1]=d.data[i+2]=v;d.data[i+3]=255}g.putImageData(d,0,0);VG=createCanvas(W,H);const v=VG.getContext('2d'),r=v.createRadialGradient(W/2,H*.47,H*.34,W/2,H*.5,H*.66);r.addColorStop(0,'rgba(10,14,40,0)');r.addColorStop(1,'rgba(10,14,40,.42)');v.fillStyle=r;v.fillRect(0,0,W,H)}
  c.save();c.globalCompositeOperation='overlay';c.globalAlpha=.34;const j=Math.floor(f/3),ox=hash(j)*200|0,oy=hash(j+5)*200|0;for(let y=-oy;y<H;y+=700)for(let x=-ox;x<W;x+=700)c.drawImage(GR,x,y);c.restore();c.drawImage(VG,0,0)}
