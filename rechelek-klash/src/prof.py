import sys,time,importlib; sys.path.insert(0,'src'); from lib import *
n,f,spp,dn,hz,pct=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),int(sys.argv[5]),int(sys.argv[6]); s=reset(); m=importlib.import_module('s'+n); setup_render(s,pct=pct,spp=spp); m.build(s); s.cycles.use_denoising=bool(dn); s.frame_set(f)
s.cycles.use_adaptive_sampling=len(sys.argv)<8
if not hz: 
    for o in bpy.data.objects:
        if o.name.startswith('Haze'): o.hide_render=True
s.render.filepath='/tmp/claude-0/s/672414195334/scratchpad/prof.png'
t=time.time(); bpy.ops.render.render(write_still=True); a=time.time(); s.frame_set(f+1); bpy.ops.render.render(); print('PROF',sys.argv[1:],'first %.1f second %.1f'%(a-t,time.time()-a),flush=True)
