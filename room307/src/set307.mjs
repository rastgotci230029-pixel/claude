// Room 307: the students' studio on the third floor. Same drawing style, new place.
import {W,H,INK,cl,mix,sin,cos,TAU,hash,shade,blob,poly,rr,ell,fill,clip,line,text,actor,alive,CAST,Path2D,createCanvas,kel} from './engine.mjs';
import * as S from './sets.mjs'; const M=160;
const grad=(c,a,b,...q)=>{const g=c.createLinearGradient(0,a,0,b);q.forEach((k,i)=>g.addColorStop(i/(q.length-1),k));return g};
export function room307(c,m='day'){const n=m==='night';
 c.fillStyle=grad(c,-M,1180,...(n?['#22336e','#34477f','#51568c']:['#cfe6df','#dff0e2','#f4ecc9']));c.fillRect(-M,-M,W+2*M,H+2*M);
 for(let i=0;i<12;i++){c.fillStyle=n?'rgba(255,255,255,.025)':'rgba(40,120,110,.05)';c.fillRect(-M+i*124,-M,62,1500)}
 // big window with the campus
 fill(c,rr(330,120,560,560,18),n?'#4a3524':'#8a5a3b',13);clip(c,rr(360,150,500,500,8),()=>{c.save();c.translate(330,60);c.scale(.52,.52);S.campusView(c,m,true,640);c.restore()});line(c,rr(360,150,500,500,8),7);line(c,[[610,150],[610,650]],16,n?'#4a3524':'#8a5a3b');line(c,[[360,400],[860,400]],16,n?'#4a3524':'#8a5a3b');fill(c,rr(316,676,588,34,8),n?'#5a4230':'#a8693c',9);
 for(const[x,q]of[[400,'#c9563f'],[480,'#2C6AB4']]){fill(c,poly([[x-30,616],[x+30,616],[x+22,676],[x-22,676]]),q,7);fill(c,ell(x,590,38,34),n?'#2c5e50':'#5fae62',7)}
 // door with the room number
 fill(c,rr(-110,330,380,900,12),n?'#3a2a20':'#6b4630',13);fill(c,rr(-78,362,316,868,6),n?'#24609a':'#2C6AB4',10);fill(c,rr(-40,430,240,250,10),n?'#1c4d80':'#4a86cc',8);fill(c,rr(-40,900,240,260,10),n?'#1c4d80':'#4a86cc',8);fill(c,rr(-24,470,208,118,14),'#FDB745',9);text(c,'٣٠٧',80,532,104,INK,{font:'Title'});fill(c,ell(196,800,20),'#FDB745',8);
 // tall cupboard: the mystery corner
 fill(c,rr(912,300,330,930,14),n?'#5a3a28':'#b5733f',13);line(c,[[1070,310],[1070,1220]],9);for(const x of[1040,1100])fill(c,rr(x-9,720,18,90,8),'#FDB745',7);for(const y of[380,1000])fill(c,rr(944,y,96,210,8),n?'#4a2f20':'#a2632f',7);
 // floor
 c.fillStyle=n?'#4b4468':'#d9a969';c.fillRect(-M,1230,W+2*M,H);line(c,[[-M,1230],[W+M,1230]],12);for(let i=0;i<10;i++)line(c,[[-M+i*150,1236],[-M-200+i*210,H+M]],5,n?'#3a3556':'#b98a50');fill(c,rr(-M,1196,W+2*M,38,0),n?'#33487e':'#f7f2df',8);
 fill(c,ell(560,1560,470,150),n?'#6a3048':'#d8453b',11);c.lineWidth=9;c.strokeStyle='#FDB745';c.stroke(ell(560,1560,400,118));for(let i=0;i<14;i++){const a=i/14*TAU;fill(c,poly([[560+cos(a)*330-24,1560+sin(a)*88],[560+cos(a)*330,1560+sin(a)*88-15],[560+cos(a)*330+24,1560+sin(a)*88],[560+cos(a)*330,1560+sin(a)*88+15]]),i%2?'#fff':'#2C6AB4',5)}
 // string lights + clock
 line(c,blob([[-M,60],[200,110],[560,64],[900,112],[1240,60]],false),6);for(let i=0;i<10;i++){const x=-60+i*132,y=78+sin(i*1.6)*20;fill(c,ell(x,y+18,14,18),n?'#ffe08a':['#ED403B','#FDB745','#2C6AB4','#59a36b'][i%4],5);if(n)S.glow(c,x,y+18,90,'rgba(255,214,120,0.6)')}
 if(n){c.fillStyle='rgba(150,180,255,.10)';c.fill(poly([[380,660],[850,660],[1040,1920],[200,1920]]))}}
export function worktable(c,y,n){fill(c,rr(-M,y,W+2*M,58,14),n?'#8a5a3b':'#d99a55',11);line(c,[[-M,y+18],[W+M,y+18]],7,n?'#a8744c':'#f0be82');fill(c,rr(-M,y+54,W+2*M,900,0),n?'#33487e':'#3f9a8c',9);for(let i=0;i<6;i++)fill(c,rr(-120+i*230,y+100,196,260,14),n?'#2b3d6e':'#4fb0a0',8)}
/** a missing thing: dashed outline + orange print dot with its number */
export function gone(c,x,y,w,h,n,t=1){c.save();c.setLineDash([18,15]);line(c,rr(x-w/2,y-h/2,w,h,18),8,'#fff');c.setLineDash([]);c.restore();fill(c,ell(x,y,48),'#F29236',9);text(c,n,x,y+4,62,'#fff',{font:'Title'})}
const face=(c,n,s,o={})=>{actor(c,n,0,0,s,{...alive(2,3),legs:false,smile:1,...o,time:1})};
/** printed gifts */
export function mug(c,x,y,s,n,q='#fff',name=''){c.save();c.translate(x,y);c.scale(s,s);line(c,(()=>{const g=new Path2D();g.ellipse(104,-90,44,54,0,-1.5,1.5);return g})(),44);line(c,(()=>{const g=new Path2D();g.ellipse(104,-90,44,54,0,-1.5,1.5);return g})(),24,q);fill(c,rr(-104,-190,208,194,24),q,11);clip(c,rr(-104,-190,208,194,24),()=>{c.fillStyle='#ffe3a0';c.fill(ell(0,-88,82));c.save();c.beginPath();c.ellipse(0,-88,80,80,0,0,TAU);c.clip();c.translate(0,300);face(c,n,.52);c.restore();c.fillStyle='rgba(13,24,56,.10)';c.fillRect(56,-200,60,220)});line(c,ell(0,-88,82),7,'#2C6AB4');fill(c,ell(0,-188,102,20),'#5a3a28',9);c.restore()}
export function tee(c,x,y,s,n,q,name){c.save();c.translate(x,y);c.scale(s,s);fill(c,blob([[-70,-210],[-200,-150],[-250,-30],[-170,10],[-140,-50],[-136,210],[136,210],[140,-50],[170,10],[250,-30],[200,-150],[70,-210],[0,-176]]),q,12);line(c,blob([[-70,-208],[0,-160],[70,-208]],false),10,shade(q,-.3));c.save();c.beginPath();c.ellipse(0,-20,92,92,0,0,TAU);c.fillStyle='#fff';c.fill();c.clip();c.translate(0,410);face(c,n,.58);c.restore();line(c,ell(0,-20,92),8,'#FDB745');text(c,name,0,134,64,'#fff',{font:'Title',max:240});c.restore()}
export function tote(c,x,y,s,n,name){c.save();c.translate(x,y);c.scale(s,s);for(const k of[0,1])line(c,blob([[-62,-150],[-46,-270],[46,-270],[62,-150]],false),k?13:30,k?'#d8b27c':INK);fill(c,blob([[-140,-156],[140,-156],[156,150],[-156,150]]),'#f0ddb4',12);c.drawImage(S.LOGO,-78,-140,156,100);text(c,name,0,20,78,'#2C6AB4',{font:'Title',max:240});line(c,[[-90,82],[90,82]],8,'#F29236');c.restore()}
export function notebook(c,x,y,s,name,q='#ED403B'){c.save();c.translate(x,y);c.scale(s,s);fill(c,rr(-118,-160,250,320,12),'#fff',9);fill(c,rr(-130,-170,250,330,14),q,12);fill(c,rr(-84,-110,170,110,10),'#fff',7);text(c,name,0,-54,60,INK,{font:'Title',max:150});for(let i=0;i<7;i++)fill(c,ell(-130,-134+i*44,11),'#c9d2e2',6);fill(c,ell(4,84,34),'#FDB745',7);c.restore()}
let KS;/** the exact mascot outline as a shadow, so the clue is fair */
export function hornShade(c,x,y,s,a=.7,pose={}){const k=createCanvas(1500,1900),g=k.getContext('2d');kel(g,700,1800,.95,{...pose},{noshadow:true});g.globalCompositeOperation='source-in';g.fillStyle='#070b20';g.fillRect(0,0,1500,1900);c.save();c.globalAlpha=a;c.translate(x,y);c.scale(s,s);c.drawImage(k,-700,-1800);c.restore()}
