// node source/render.js  -> exports/PNG, exports/JPG, preview/
const {chromium}=require('playwright'),fs=require('fs'),path=require('path'),{execFileSync}=require('child_process');
const root=path.join(__dirname,'..'),cfg=JSON.parse(fs.readFileSync(path.join(__dirname,'config.json')));
(async()=>{
 execFileSync('python3',[path.join(__dirname,'grade.py')],{stdio:'inherit'});
 const b=await chromium.launch({args:['--force-color-profile=srgb','--allow-file-access-from-files']});
 const p=await b.newPage({viewport:{width:1080,height:1350},deviceScaleFactor:1});
 await p.goto('file://'+path.join(__dirname,'slide.html'));
 const graded={};for(const s of cfg.slides){if(fs.existsSync(path.join(__dirname,'.graded',`slide-${s.n}.png`)))graded[s.n]=`.graded/slide-${s.n}.png`}
 let missing=0;
 for(let i=0;i<cfg.slides.length;i++){await p.evaluate(g=>window.graded=g,graded);
  if(!await p.evaluate(([c,i])=>render(c,i),[cfg,i]))missing++;
  await p.screenshot({path:path.join(root,'exports/PNG',`slide-${cfg.slides[i].n}.png`)});}
 await b.close();
 execFileSync('python3',[path.join(__dirname,'package.py'),String(missing)],{stdio:'inherit'});
})();
