// node src/render.mjs ep1 still 3 8.5 …   |   node src/render.mjs ep1 part <from> <to> <out> <sub:0|1>
import {createCanvas,W,H,FPS,finish} from './engine.mjs'; import fs from 'fs'; import {spawn} from 'child_process';
const [,,ep,mode,...a]=process.argv, M=await import(`./${ep}.mjs`), k=createCanvas(W,H),c=k.getContext('2d');
const draw=(f,sub)=>{const T=f/FPS;M.frame(c,T);finish(c,f);if(sub)M.subtitle(c,T)};
if(mode==='still'){const n=a.length,cols=Math.min(6,n),z=.30,o=createCanvas(cols*W*z,Math.ceil(n/cols)*H*z),g=o.getContext('2d');a.forEach((t,i)=>{draw(Math.round(t*FPS),1);g.drawImage(k,(i%cols)*W*z,Math.floor(i/cols)*H*z,W*z,H*z)});fs.writeFileSync('build/still.jpg',o.toBuffer('image/jpeg',88))}
else{const [f0,f1,out]=[+a[0],+a[1],a[2]],dual=a[3];const enc=o=>{const p=spawn('ffmpeg',['-v','error','-y','-f','rawvideo','-pix_fmt','rgba','-s',`${W}x${H}`,'-r',''+FPS,'-i','-','-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p','-threads','1',o],{stdio:['pipe','inherit','inherit']});return p};
 const p=enc(out+'_clean.mp4'),q=enc(out+'_sub.mp4'),w=(p,b)=>p.stdin.write(b)?0:new Promise(r=>p.stdin.once('drain',r));
 for(let f=f0;f<f1;f++){draw(f,0);await w(p,Buffer.from(c.getImageData(0,0,W,H).data));M.subtitle(c,f/FPS);await w(q,Buffer.from(c.getImageData(0,0,W,H).data))}
 p.stdin.end();q.stdin.end();await Promise.all([p,q].map(x=>new Promise(r=>x.on('close',r))))}
