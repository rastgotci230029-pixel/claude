"""End card: Rechelek logo + tagline, warm light on black, drifting dust."""
from mats import *
from PIL import Image,ImageDraw,ImageFont
import json
FR=105
RENDER=dict(spp=16)
def text_png(lines,size,path,color=(246,236,216),lead=1.55):
    F=ImageFont.truetype(os.path.join(ROOT,'assets/fonts/Rabar_038.ttf'),size,layout_engine=ImageFont.Layout.RAQM); d0=ImageDraw.Draw(Image.new('L',(8,8))); w=max(d0.textbbox((0,0),l,font=F,direction='rtl',language='ku')[2] for l in lines)+size; h=int(size*lead*len(lines)+size); im=Image.new('RGBA',(w,h),(*color,0)); a=Image.new('L',(w,h),0); d=ImageDraw.Draw(a)
    for i,l in enumerate(lines): d.text((w/2,size*(.8+lead*i)),l,font=F,fill=255,anchor='mm',direction='rtl',language='ku')
    im.putalpha(a); im.save(path); return w,h
def card(name,png,width,z,y=0.,strength=1.):
    im=bpy.data.images.load(png); w,h=im.size; H_=width*h/w; o=mesh(name,[(-width/2,y,z-H_/2),(width/2,y,z-H_/2),(width/2,y,z+H_/2),(-width/2,y,z+H_/2)],np.array([[0,1,2,3]]),uv=[(0,0),(1,0),(1,1),(0,1)])
    m=bpy.data.materials.new(name); m.use_nodes=True; n=NT(m.node_tree); n.n.clear(); out=n.new('ShaderNodeOutputMaterial'); t=n.new('ShaderNodeTexImage',i={'Vector':n.coord('UV')}); t.image=im; oi=n.new('ShaderNodeObjectInfo'); e=n.new('ShaderNodeEmission',i={0:t.outputs[0],1:strength}); tr=n.new('ShaderNodeBsdfTransparent'); x=n.new('ShaderNodeMixShader',i={0:n.math('MULTIPLY',t.outputs[1],oi.outputs['Alpha'])}); n.l.new(tr.outputs[0],x.inputs[1]); n.l.new(e.outputs[0],x.inputs[2]); n.l.new(x.outputs[0],out.inputs[0]); o.data.materials.append(m); return o
def build(s):
    s.frame_start=0; s.frame_end=FR-1; L=json.load(open(os.path.join(ROOT,'docs/lines.json')))
    lg=Image.open(os.path.join(ROOT,'assets/logo/rechelek_logo_white_orange.png')); lg.crop(lg.getbbox()).save(os.path.join(ROOT,'work/logo_crop.png')); text_png([L['s5'][0]+' '+L['s5'][1]] if False else ['«'+L['s5'][0],L['s5'][1]+'»'],150,os.path.join(ROOT,'work/tagline.png'))
    s.view_settings.view_transform='Standard'; s.view_settings.look='None'
    a=card('Logo',os.path.join(ROOT,'work/logo_crop.png'),.98,.16); b=card('Tagline',os.path.join(ROOT,'work/tagline.png'),1.02,-.30,0,.92)
    for o,t0,t1 in((a,4,26),(b,30,54)):
        for f,v in((0,0),(t0,0),((t0+t1)//2,.55),(t1,1)): o.color=(1,1,1,v); o.keyframe_insert('color',frame=f)
    w=bpy.data.worlds.new('B'); s.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[1].default_value=0
    # warm lamp breath behind the logo
    g=mesh('Glow',[(-1.6,.6,-2.2),(1.6,.6,-2.2),(1.6,.6,2.2),(-1.6,.6,2.2)],np.array([[0,1,2,3]]),uv=[(0,0),(1,0),(1,1),(0,1)]); m=bpy.data.materials.new('Glow'); m.use_nodes=True; n=NT(m.node_tree); n.n.clear(); o=n.new('ShaderNodeOutputMaterial'); c=n.map(n.coord('UV'),loc=(-.5,-.535,0)); r=n.new('ShaderNodeVectorMath',operation='LENGTH',i={0:c}).outputs['Value']; q=n.ramp(r,[(0,1),(.42,0)],'EASE'); oi=n.new('ShaderNodeObjectInfo'); e=n.new('ShaderNodeEmission',i={0:(1,.42,.13,1),1:n.math('MULTIPLY',n.math('MULTIPLY',n.math('MULTIPLY',q,q),.030),oi.outputs['Alpha'])}); n.l.new(e.outputs[0],o.inputs[0]); g.data.materials.append(m)
    for f,v in((0,0),(30,1),(104,1)): g.color=(1,1,1,v); g.keyframe_insert('color',frame=f)
    dust(s,(0,-.5,0),(1.6,1.2,2.4),110,.0011,FR,2,strength=.35,drift=(.02,.0,.02),color=(1,.62,.30))
    c=camera(s,50,1.8); 
    for f in range(0,FR,4): u=f/FR; key_mat(c,look((0,-3.30+.16*smooth(u,-.2,1.2),0),(0,0,0)),f); c.data.dof.focus_distance=3.30-.16*float(smooth(u,-.2,1.2)); c.data.dof.keyframe_insert('focus_distance',frame=f)
