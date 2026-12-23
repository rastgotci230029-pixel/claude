// trailer for the spooky-comedy cut
import * as Q from './kit3.mjs'; import * as h1 from './h1.mjs'; import * as h2 from './h2.mjs'; import * as h4 from './h4.mjs'; import * as O from './ep6.mjs';
const EP={1:h1,2:h2,4:h4},ln=(e,id)=>EP[e].LINES.find(l=>l.id===id),end=l=>l.at+l.b-l.a,s=(e,i)=>EP[e].SEG[i].at;
const a=ln(1,'kelD0'),n=ln(1,'nazdarD0'),k=ln(1,'kelD1'),p=ln(4,'diyarD1');
export const SEG=[[1,a.at-.3,end(a)-a.at+.7],[1,n.at-.5,end(k)-n.at+.8],[2,s(2,4)+1.3,3.1],[2,s(2,5),1.3],[2,s(2,6)+.2,2.4],[4,p.at-1.35,end(p)-p.at+1.7],[4,s(4,5)+.9,3.4]];
export const END=SEG.reduce((x,q)=>x+q[2],0); export const DUR=Math.round((END+5.2)*24)/24; const X=Q.make([Q.tagline(END+.35)],[[0,()=>{}]],[],DUR);
const at=T=>{let x=0;for(const q of SEG){if(T<x+q[2]-1e-6)return[q,T-x];x+=q[2]}return null};
export const frame=(c,T)=>{const q=at(T);if(!q){c.setTransform(1,0,0,1,0,0);O.card(c,T-END,T);return}EP[q[0][0]].frame(c,q[0][1]+q[1]);const f=1-q[1]/.09;if(f>0){c.setTransform(1,0,0,1,0,0);c.globalAlpha=f*.6;c.fillStyle='#fff6e0';c.fillRect(0,0,Q.W,Q.H);c.globalAlpha=1}};
export const subtitle=(c,T)=>{const q=at(T);if(q)EP[q[0][0]].subtitle(c,q[0][1]+q[1])};
