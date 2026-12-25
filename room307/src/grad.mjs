// Graduation set: the four things that vanish, and the five personal gifts. Every prop stands on its base point (0,0), about 300 px tall.
import * as Q from './kit2.mjs';
const {cl,sin,cos,TAU,hash,INK,S,CAST,fill,line,rr,ell,poly,blob,text,clip,createCanvas}=Q;
const C={},Z=2.4; // each prop is drawn once, large, then reused
const once=(k,f)=>(c,x,y,s)=>{if(!C[k]){const v=createCanvas(Math.round(460*Z),Math.round(420*Z)),g=v.getContext('2d');g.scale(Z,Z);g.translate(230,380);f(g);C[k]=v}c.save();c.translate(x,y);c.scale(s,s);c.drawImage(C[k],-230,-380,460,420);c.restore()};
const grad=(c,x0,y0,x1,y1,...q)=>{const g=c.createLinearGradient(x0,y0,x1,y1);q.forEach((k,i)=>g.addColorStop(i/(q.length-1),k));return g};
const face=(c,n,x,y,r,bg='#dcebfb')=>{c.save();c.translate(x,y);c.scale(r/92,r/92);c.save();c.beginPath();c.ellipse(0,0,92,92,0,0,TAU);c.fillStyle=bg;c.fill();c.clip();c.translate(0,430);Q.actor(c,n,0,0,.58,{...Q.alive(2,3),legs:false,smile:1,time:1});c.restore();c.restore()};
const cap=(c,x,y,s,r=0)=>{c.save();c.translate(x,y);c.rotate(r);c.scale(s,s);fill(c,blob([[-46,0],[46,0],[42,40],[-42,40]]),'#16305c',8);fill(c,poly([[0,-34],[92,0],[0,34],[-92,0]]),'#1f4688',9);line(c,[[0,0],[62,16],[64,56]],6,'#FDB745');fill(c,rr(56,54,17,28,5),'#FDB745',5);fill(c,ell(0,0,8,5),'#FDB745',4);c.restore()};
const laurel=(c,x,y,r,col)=>{for(const k of[-1,1])for(let i=0;i<6;i++){const a=.35+i*.42;c.save();c.translate(x+k*sin(a)*r,y+cos(a)*r);c.rotate(k*(-a-.5));fill(c,ell(0,0,r*.10,r*.21),col,3);c.restore()}};
/** satin stole on a wooden stand */
const stole=(c,who,name)=>{fill(c,rr(-76,-22,152,24,10),'#a8693c',9);fill(c,rr(-10,-250,20,232,6),'#c78a4a',8);fill(c,blob([[-96,-268],[-60,-304],[0,-316],[60,-304],[96,-268],[60,-270],[0,-280],[-60,-270]]),'#c78a4a',9);
 const g=grad(c,-110,0,110,0,'#1b4c94','#2f78cc','#1f58a6');
 for(const k of[-1,1]){const P=poly([[k*20,-326],[k*66,-310],[k*110,-250],[k*112,-64],[k*70,-36],[k*28,-64],[k*26,-236],[0,-278]]);fill(c,P,g,11);clip(c,P,()=>{c.fillStyle='rgba(255,255,255,.16)';c.fill(poly([[k*88,-300],[k*102,-270],[k*98,-40],[k*86,-40]]))});line(c,[[k*38,-228],[k*38,-72],[k*70,-52],[k*101,-72],[k*100,-244]],5,'#FDB745');for(let i=0;i<7;i++){const x=k*(34+i*12),y=-60+(i<4?i*7:(6-i)*8);line(c,[[x,y],[x,y+22]],5,'#FDB745')}}
 line(c,[[-24,-322],[0,-276],[24,-322]],8);
 if(who){face(c,who,-69,-180,29,'#fff');line(c,ell(-69,-180,29),5,'#FDB745');text(c,name,-69,-112,34,'#fff',{font:'Title',max:58})}else{cap(c,-69,-186,.30);laurel(c,-69,-118,20,'#FDB745')}
 c.save();c.translate(69,-156);c.rotate(-Math.PI/2);text(c,'دەرچوون',0,2,46,'#fff',{font:'Title',max:138});c.restore()};
/** thick memory album with a photo window */
const album=(c,who,name)=>{c.save();c.rotate(-.03);fill(c,rr(-96,-296,216,290,10),'#fff',9);for(let i=0;i<4;i++)line(c,[[110-i*5,-286],[110-i*5,-14]],2.5,'#b9c4d8');fill(c,rr(-116,-300,216,296,14),grad(c,-116,-300,100,0,'#d8343f','#b3202f'),12);fill(c,rr(-116,-300,38,296,10),'#8f1826',9);for(const y of[-262,-60])fill(c,rr(-120,y,46,16,5),'#FDB745',5);line(c,rr(-66,-286,152,268,8),4,'#FDB745');for(const[x,y]of[[-66,-286],[86,-286],[-66,-18],[86,-18]])fill(c,ell(x,y,8),'#FDB745',4);
 text(c,who?name:'یادگاری',10,-248,who?52:46,'#ffe9bd',{font:'Title',max:134});
 fill(c,rr(-50,-212,120,128,8),'#fff',7);clip(c,rr(-42,-204,104,102,4),()=>{c.fillStyle='#bfe0f7';c.fillRect(-50,-210,130,120);if(who)face(c,who,10,-152,54,'#bfe0f7');else['diyar','nazdar','ako'].forEach((n,i)=>face(c,n,-18+i*28,-146+(i%2)*12,24,'#bfe0f7'))});text(c,who?'یادگاری':'ساڵانی زانکۆ',10,-50,who?34:28,'#ffe9bd',{font:'Bold',max:130});
 c.beginPath();fill(c,poly([[74,-4],[74,30],[84,20],[94,30],[94,-4]]),'#FDB745',5);c.restore()};
/** framed print on an easel */
const picture=(c,who,name)=>{line(c,[[-70,-200],[-104,0]],24);line(c,[[70,-200],[104,0]],24);line(c,[[-70,-200],[-104,0]],12,'#a8693c');line(c,[[70,-200],[104,0]],12,'#a8693c');fill(c,rr(-140,-54,280,22,6),'#c78a4a',8);
 fill(c,rr(-138,-312,276,258,8),grad(c,-138,-312,138,-54,'#ffd98a','#e39a25','#ffd277','#c97f16'),12);line(c,rr(-126,-300,252,234,4),4,'#a8630f');fill(c,rr(-112,-286,224,206,3),'#fff',7);
 clip(c,rr(-104,-278,208,190,2),()=>{c.fillStyle=grad(c,0,-278,0,-88,'#8cc8f2','#ffe6b0');c.fillRect(-110,-280,220,200);c.fillStyle='#5b86bd';c.fill(poly([[-110,-130],[-60,-200],[-20,-150],[30,-220],[110,-120],[110,-80],[-110,-80]]));c.fillStyle='#fff';c.fill(poly([[30,-220],[12,-196],[28,-190],[40,-200],[54,-192]]));c.fill(poly([[-60,-200],[-72,-182],[-58,-178],[-46,-184]]));
  if(who){face(c,who,0,-186,62,'#ffe6b0');line(c,ell(0,-186,62),5,'#fff');fill(c,rr(-104,-122,208,40,0),'#16305c',0);text(c,name,0,-103,38,'#ffd277',{font:'Title',max:190})}
  else{['hemin','diyar','rezan','ako','nazdar'].forEach((n,i)=>face(c,n,-80+i*40,-126+(i%2)*-14,25,'#7fa9d6'));cap(c,-46,-246,.30,-.3);cap(c,54,-250,.30,.35)}});
 c.fillStyle='rgba(255,255,255,.28)';c.fill(poly([[-100,-276],[-52,-276],[-92,-190],[-100,-190]]))};
/** wooden award shield */
const award=(c,who,name)=>{fill(c,rr(-92,-40,184,42,8),'#5a3421',10);fill(c,rr(-74,-58,148,22,6),'#7a4a2c',8);fill(c,rr(-46,-34,92,24,4),'#FDB745',5);
 const P=blob([[0,-322],[56,-300],[118,-298],[122,-190],[84,-104],[0,-50],[-84,-104],[-122,-190],[-118,-298],[-56,-300]]);fill(c,P,grad(c,-120,-320,120,-60,'#a35f33','#6f3d20'),12);
 const G=blob([[0,-296],[46,-278],[94,-276],[97,-192],[66,-122],[0,-78],[-66,-122],[-97,-192],[-94,-276],[-46,-278]]);fill(c,G,grad(c,-90,-290,90,-90,'#fff0b8','#f2b635','#ffe08c','#d98f1a'),8);
 if(who){face(c,who,0,-222,50,'#fff');line(c,ell(0,-222,50),6)}else{laurel(c,0,-226,52,'#b86f10');cap(c,0,-236,.60)}for(const k of[-1,1])fill(c,poly([[k*84,-172],[k*136,-160],[k*120,-138],[k*138,-114],[k*84,-124]]),'#a81f2c',7);fill(c,rr(-104,-178,208,58,8),'#ED403B',9);text(c,who?name:'پیرۆزە',0,-148,48,'#fff',{font:'Title',max:180});
 c.fillStyle='rgba(255,255,255,.4)';c.fill(poly([[-84,-262],[-58,-268],[-78,-176],[-90,-196]]))};
/** medal on a ribbon, on its own little stand */
const medal=(c,who,name)=>{fill(c,rr(-80,-22,160,24,10),'#a8693c',9);line(c,[[-60,-20],[-60,-300]],20);line(c,[[60,-20],[60,-300]],20);line(c,[[-74,-300],[74,-300]],24);line(c,[[-60,-20],[-60,-300]],9,'#c78a4a');line(c,[[60,-20],[60,-300]],9,'#c78a4a');line(c,[[-74,-300],[74,-300]],12,'#c78a4a');for(const k of[-1,1]){fill(c,poly([[k*34,-314],[k*8,-314],[k*-6,-206],[k*18,-206]]),'#2C6AB4',8);line(c,[[k*21,-306],[k*6,-212]],7,'#fff')}
 const st=Array.from({length:32},(_,i)=>{const a=i/32*TAU,q=i%2?88:78;return[cos(a)*q,-138+sin(a)*q]});fill(c,poly(st),grad(c,-80,-220,80,-50,'#fff0b8','#f2b635','#d98f1a'),10);fill(c,ell(0,-138,64),'#fff',7);face(c,who,0,-140,60,'#dcebfb');fill(c,rr(-66,-92,132,44,16),'#ED403B',7);text(c,name,0,-68,38,'#fff',{font:'Title',max:112})};
export const sash=once('sash',c=>stole(c)),book=once('book',c=>album(c)),frame=once('frame',c=>picture(c)),shield=once('shield',c=>award(c));
export const NAMES=['شاڵی دەرچوون','ئەلبووم','تابلۆ','قەڵغان'];
export const gift={diyar:once('gd',c=>stole(c,'diyar','دیار')),ako:once('ga',c=>picture(c,'ako','ئاکۆ')),rezan:once('gr',c=>album(c,'rezan','ڕێزان')),hemin:once('gh',c=>award(c,'hemin','هێمن')),nazdar:once('gn',c=>medal(c,'nazdar','نازدار'))};
export {cap};
