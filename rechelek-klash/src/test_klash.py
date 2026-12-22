"""python src/test_klash.py STAGE VIEW(34|top|macro|side) [lod]"""
import sys; sys.path.insert(0,'src'); from lib import *; import klash
st,view=sys.argv[1],sys.argv[2]; lod=sys.argv[3] if len(sys.argv)>3 else 'hi'; s=reset(); setup_render(s,1000,1000,100 if view=='macro' else 80,16)
a=klash.build('K',st,fuzz=26000 if lod=='hi' else 0,lod=lod); b=bpy.data.objects.new('R',a.data); s.collection.objects.link(b); b.scale=(-1,1,1); b.location=(-.12,-.03,0); b.rotation_euler=(0,0,.15)
m,n=mat('fl'); n.set(n.b,'Base Color',(.12,.09,.07,1)); mesh('fl',[(-2,-2,0),(2,-2,0),(2,2,0),(-2,2,0)],np.array([[0,1,2,3]]),[m]); world_hdri(s,'workshop.exr',.7); area(s,(.6,.3,.7),(0,.1,0),.3,9,(1,.88,.72)); c=camera(s,70,8); L0,T0=(.42,.50,.33),(-.05,.12,.03)
if view=='top': a.rotation_euler=(0,0,math.pi); a.location=(.075,.14,0); b.scale=(-1,1,-1); b.rotation_euler=(0,0,math.pi); b.location=(-.075,.14,.105); L0,T0=(0,.0,.74),(0,.001,.03); c.data.lens=66; c.data.dof.use_dof=False
if view=='macro': b.hide_render=True; L0,T0=(.115,.315,.200),(-.006,.165,.050); c.data.lens=80
if view=='side': b.hide_render=True; L0,T0=(.55,.13,.10),(0,.13,.045); c.data.lens=70
c.matrix_world=look(L0,T0); c.data.dof.focus_distance=(Vector(L0)-Vector(T0)).length; s.render.filepath=f'/tmp/claude-0/s/672414195334/scratchpad/k_{st}_{view}.png'; bpy.ops.render.render(write_still=True)
