import sys,time,importlib; sys.path.insert(0,'src'); from lib import *
n,f=sys.argv[1],int(sys.argv[2]); s=reset(); m=importlib.import_module('s'+n); setup_render(s,pct=25,spp=16); m.build(s); s.frame_set(f); c=s.cycles; s.render.use_persistent_data=False
def r(tag):
    t=time.time(); bpy.ops.render.render(); print('PROF',tag,'%.1f'%(time.time()-t),flush=True)
for tag in sys.argv[3:]:
    if tag=='b2': c.max_bounces=2;c.diffuse_bounces=1;c.glossy_bounces=1
    if tag=='nosss':
        for mt in bpy.data.materials:
            if mt.node_tree:
                for nd in mt.node_tree.nodes:
                    if nd.type=='BSDF_PRINCIPLED': nd.inputs['Subsurface Weight'].default_value=0
    if tag=='notree': c.use_light_tree=False
    if tag=='clay':
        cm=bpy.data.materials.new('clay'); s.view_layers[0].material_override=cm
    if tag=='nofuzz':
        for o in bpy.data.objects:
            if 'fuzz' in o.name: o.hide_render=True
    if tag=='nohaze': bpy.data.objects['Haze'].hide_render=True
    r(tag)
