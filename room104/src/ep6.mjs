// 20 s trailer: re-renders the best moments straight from the episodes, then title + tagline
import * as Q from './kit.mjs'; import * as e1 from './ep1.mjs'; import * as e2 from './ep2.mjs'; import * as e3 from './ep3.mjs'; import * as e4 from './ep4.mjs'; import * as e5 from './ep5.mjs';
export const SEG=[[1,7.4,2.4],[1,31.9,3.6],[4,13.9,2.5],[4,17.5,.9],[2,44.4,2.0],[3,43.3,1.4],[5,51.0,2.6]]; const EP=[0,e1,e2,e3,e4,e5]; export const END=SEG.reduce((a,s)=>a+s[2],0);
const X=Q.make([Q.tagline(END+.35)],[[0,Q.endCard({},'ژووری ١٠٤')]],[],20.2); export const DUR=20.2;
const at=T=>{let a=0;for(const s of SEG){if(T<a+s[2]-1e-6)return[s,T-a];a+=s[2]}return null};
export const frame=(c,T)=>{const q=at(T);if(!q){c.setTransform(1,0,0,1,0,0);card(c,T-END,T);return}EP[q[0][0]].frame(c,q[0][1]+q[1]);const f=1-q[1]/.09;if(f>0){c.setTransform(1,0,0,1,0,0);c.globalAlpha=f*.6;c.fillStyle='#fff6e0';c.fillRect(0,0,Q.W,Q.H);c.globalAlpha=1}};
export const subtitle=(c,T)=>{const q=at(T);if(q)EP[q[0][0]].subtitle(c,q[0][1]+q[1]);};

const {K,S,W,H,text,fill,rr,line,sin,cos,TAU,hash,poly}=Q;
export function card(c,t,T){c.fillStyle='#fff3d6';c.fillRect(0,0,W,H);c.save();c.translate(540,760);c.rotate(t*.05);for(let i=0;i<12;i++){c.rotate(TAU/12);c.fillStyle='rgba(253,183,69,.28)';c.fill(poly([[0,0],[-190,-1600],[190,-1600]]))}c.restore();
 const z=K(t,[[0,.3],[.4,1,'back']]);c.save();c.translate(540,520);c.scale(z,z);c.rotate(-.03);fill(c,rr(-440,-190,880,380,26),'#2C6AB4',14);line(c,rr(-414,-164,828,328,16),6,'#FDB745');text(c,'ژووری ١٠٤',0,8,190,'#fff',{font:'Title',max:760});c.restore();
 const a=Q.cl((t-.4)*4);c.globalAlpha=a;text(c,'هەموو چیرۆکێکی خوێندکاری،',540,850,66,Q.INK,{font:'Bold',max:900});text(c,'لاپەڕەیەکی لە قەرەداغییە.',540,945,66,Q.INK,{font:'Bold',max:900});c.globalAlpha=1;
 const l=K(t,[[1.2,0],[1.6,1,'back']]);c.save();c.translate(370,1330);c.scale(l,l);fill(c,rr(-270,-180,540,360,20),'#fff',11);const h=500*S.LOGO.height/S.LOGO.width;c.drawImage(S.LOGO,-250,-h/2,500,h);c.restore();c.globalAlpha=l>0?Math.min(1,l):0;text(c,'چاپخانەی قەرەداغی',370,1590,64,'#2C6AB4',{font:'Title',max:560});c.globalAlpha=1;
 X.Kl(c,840,1760,.42,T,{joy:t>2.5,ear:.5,arm:[90,-290],hand:'thumb',bend:-1});Q.confetti(c,t,60)}
