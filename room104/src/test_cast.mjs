import {createCanvas,actor,alive,kel,loadKel,gait,viseme,finish} from './engine.mjs'; import fs from 'fs';
await loadKel(); const k=createCanvas(1920,1080),c=k.getContext('2d');c.fillStyle='#f2dfb8';c.fillRect(0,0,1920,1080);
const L=[['ako',{hr:'point',R:[150,-60],brr:1,mouth:viseme('A'),br:.6,turn:.5}],['rezan',{L:[-60,60],hl:'hold',R:[120,-20],hr:'open',turn:-.4,ba:.5}],['diyar',{smile:.2,lid:.7,hl:'fist'}],['nazdar',{joy:1,mouth:viseme('A'),smile:1,L:[-170,-130],R:[170,-140],hl:'open',hr:'open',bl:-1,brr:1}],['hemin',{lid:1.2,br:1,smile:-.5,sweat:1,L:[-40,90],R:[40,100],hl:'fist',hr:'fist'}],['aram',{turn:.3,smile:.7,R:[130,-70],hr:'thumb',brr:1}]];
L.forEach(([n,o],i)=>actor(c,n,150+i*225,520,.52,{...alive(1.2,i),...o,time:.4}));
kel(c,1590,520,.29,{}); kel(c,1800,520,.29,{arm:[120,-240],bend:-1,joy:1,ear:.6,tilt:.06});
['hemin','ako','rezan','diyar','nazdar'].forEach((n,i)=>actor(c,n,170+i*260,1050,.52,{...alive(1,i),...gait(i*.2,1,1,i<3?1:0),turn:.7,time:.2},{flip:false}));
actor(c,'registrar',1500,1050,.52,{...alive(1,3),time:0}); kel(c,1760,1050,.29,{gait:.18,wide:1,open:1,ear:1.2,sq:.08,arm:[150,-60],bend:-1});
finish(c,1); fs.writeFileSync('build/cast.jpg',k.toBuffer('image/jpeg',90));
