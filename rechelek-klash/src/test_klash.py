import sys; sys.path.insert(0,'src'); from lib import *; import klash, time
s=reset(); setup_render(s,1080,1350,50,20); st=sys.argv[1]
t=time.time(); a=klash.build('K',st,fuzz=9000); print('build',time.time()-t,len(a.data.polygons)); b=bpy.data.objects.new('R',a.data); s.collection.objects.link(b); b.scale=(-1,1,1); b.location=(-.12,-.03,0); b.rotation_euler=(0,0,.15)
m,n=mat('fl'); n.set(n.b,'Base Color',(.12,.09,.07)); mesh('fl',[(-2,-2,0),(2,-2,0),(2,2,0),(-2,2,0)],np.array([[0,1,2,3]]),[m])
world_hdri(s,'workshop.exr',.7); area(s,(.6,.3,.7),(0,.1,0),.4,12,(1,.85,.65)); c=camera(s,70,5.6); top=len(sys.argv)>2; L0= (.42,.50,.33); c.matrix_world=look(L0,(-.05,.12,.03)); c.data.dof.focus_distance=(Vector((.42,.50,.33))-Vector((0,.16,.05))).length
t=time.time(); 
if len(sys.argv)>2:   # match the reference photo: one sole up, one top up
    a.rotation_euler=(0,0,math.pi); a.location=(.075,.14,0); b.scale=(-1,1,-1); b.rotation_euler=(0,0,0); b.location=(-.075,.14,.105); b.rotation_euler=(0,0,math.pi); c.matrix_world=look((0,-.10,.85),(0,0,.03)); c.data.lens=62; c.data.dof.use_dof=False
s.render.filepath='/tmp/claude-0/s/672414195334/scratchpad/k_%s.png'%(st+('t' if top else '')); bpy.ops.render.render(write_still=True); print('render',time.time()-t)
