"""python src/shot.py N [--pct 100] [--spp 32] [--frames a b step] [--out dir] [--save]"""
import sys,os,argparse,time,importlib; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from lib import *
a=argparse.ArgumentParser(); a.add_argument('n'); a.add_argument('--pct',type=int,default=100); a.add_argument('--spp',type=int,default=0); a.add_argument('--frames',type=int,nargs=3); a.add_argument('--out',default=None); a.add_argument('--save',action='store_true'); a.add_argument('--norender',action='store_true'); a.add_argument('--threads',type=int,default=0); a.add_argument('--crop',type=float,nargs=4,help='x0 x1 y0 y1 (0-1, from bottom left)'); a=a.parse_args()
s=reset(); m=importlib.import_module('s'+a.n); cfg=dict(spp=24); cfg.update(getattr(m,'RENDER',{})); 
if a.spp: cfg['spp']=a.spp
setup_render(s,pct=a.pct,**cfg); t=time.time(); m.build(s)
if hasattr(m,'post_setup'): m.post_setup(s)
if a.threads: s.render.threads_mode='FIXED'; s.render.threads=a.threads
if a.crop: r=s.render; r.use_border=r.use_crop_to_border=True; r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=a.crop
print('BUILD %.1fs'%(time.time()-t),flush=True)
if a.save: bpy.context.preferences.filepaths.save_version=0; bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT,'blend',f'shot{a.n}.blend'),compress=True)
if not a.norender:
    out=a.out or os.path.join(ROOT,'renders',f's{a.n}'); os.makedirs(out,exist_ok=True); f0,f1,st=a.frames or (s.frame_start,s.frame_end,1)
    for f in range(f0,f1+1,st):
        p=os.path.join(out,f'{f:04d}.png')
        if os.path.exists(p) and os.path.getsize(p)>1000 and not a.frames: continue
        t=time.time(); s.frame_set(f); s.render.filepath=p+'.tmp.png'; bpy.ops.render.render(write_still=True); os.replace(p+'.tmp.png',p); print('FRAME',f,'%.1fs'%(time.time()-t),flush=True)
