import sys; sys.path.insert(0,'src'); from rig import *
mo=sys.argv[1]; s=reset(); setup_render(s,700,900,50,8); h=OLD() if mo=='walk' else DAD(); R=Rig(h); fn={'walk':walk,'govend':govend}[mo]
m,n=mat('c'); n.set(n.b,'Base Color',(.6,.45,.35)); k=klash.build('K','path',seg=3,ns=4)
for i,f in enumerate([0,6,12,18,24,30] if mo=='walk' else [5,15,40,52,66,82]):
    p,G,b=fn(R,f); V=h.skin(G); off=np.array([i*.95,-(p and G['root'][1,3]) if 0 else 0,0]); y=G['root']@np.r_[h.head['root'],1]; off[1]=-y[1]; 
    if mo!='walk': off[0]-=0
    o=h.object('b%d'%i,V+off,[m],None,0)
    for S in 'RL': q=bpy.data.objects.new('k',k.data.copy()); s.collection.objects.link(q); q.matrix_world=Matrix.Translation(off)@Matrix(R.shoe(G,S)); q.data.shape_keys.key_blocks['bend'].value=b[S]
k.hide_render=True
g=mesh('g',[(-3,-3,0),(9,-3,0),(9,3,0),(-3,3,0)],np.array([[0,1,2,3]]),[m]); world_hdri(s,'studio.exr',1.); c=camera(s,60,16); c.data.dof.use_dof=False; c.data.sensor_fit='HORIZONTAL'; s.render.resolution_x=1800; s.render.resolution_y=700
c.matrix_world=look((2.4+6.5*(.75 if mo=='walk' else -.35),(-7 if mo=='walk' else -8),1.2),(2.4,0,.9)); s.render.filepath='/tmp/claude-0/s/672414195334/scratchpad/rig_%s.png'%mo; bpy.ops.render.render(write_still=True)
