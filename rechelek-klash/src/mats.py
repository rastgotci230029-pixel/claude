"""Set materials: wool shal, wood, brass, glass, stone, soil, plaster..."""
from lib import *
def shal_mat(name,a=(.20,.13,.075),b=(.42,.33,.22),c=(.07,.045,.03),pitch=.009,vec=None):
    """hand-woven Kurdish shal: narrow warp stripes, coarse plain weave. UV in metres."""
    m,n=mat(name); uv=n.coord('UV') if vec is None else n.attr(vec,'Vector'); M=n.math; sp=n.new('ShaderNodeSeparateXYZ',i={0:uv}); u,v=sp.outputs[0],sp.outputs[1]
    wob=M('MULTIPLY',n.noise(60,uv,3),.0012); uu=M('ADD',u,wob); st=M('FRACT',M('DIVIDE',uu,pitch)); 
    col=n.ramp(st,[(0,a),(.40,a),(.46,b),(.60,b),(.64,c),(.70,c),(.74,b),(.86,b),(.90,a)])
    wa=M('SINE',M('MULTIPLY',u,2*math.pi/.0011)); wb=M('SINE',M('MULTIPLY',v,2*math.pi/.0011)); wv=M('MULTIPLY',wa,wb); wv=M('ADD',M('MULTIPLY',wv,.5),.5)
    f=n.noise(1500,uv,3,.7); bl=n.noise(14,uv,5,.6); c0=n.mix(M('MULTIPLY',wv,.38),col,tuple(x*.35 for x in a)+(1,)); c0=n.mix(M('MULTIPLY',n.ramp(bl,[(.35,0),(.75,1)]),.35),c0,tuple(x*.55 for x in a)+(1,)); c0=n.mix(M('MULTIPLY',f,.25),c0,b+(1,))
    for k,vv in{'Base Color':c0,'Roughness':.92,'Sheen Weight':.45,'Sheen Roughness':.5,'Specular IOR Level':.15,'Normal':n.bump(M('MULTIPLY',M('ADD',wv,M('MULTIPLY',f,.8)),M('MINIMUM',1.,M('DIVIDE',.7,n.new('ShaderNodeCameraData').outputs['View Distance']))),.6,.0005,n.bump(n.noise(38,uv,4),.5,.004))}.items(): n.set(n.b,k,vv)
    return m
def wood_mat(name,dark=(.045,.022,.011),light=(.20,.105,.052),axis=0,scale=1.,rough=.5,gap=None):
    m,n=mat(name); ob=n.coord('Object'); M=n.math; sc=[9*scale]*3; sc[axis]=.8*scale; q=n.map(ob,sc); w=n.noise(1.6,q,3,.5,.6); rings=M('FRACT',M('MULTIPLY',w,9.)); rings=n.ramp(rings,[(0,0),(.55,.75),(.9,1),(1,0)]); s2=[240*scale]*3; s2[axis]=6*scale; fib=n.noise(1.,n.map(ob,s2),4,.7); wear=n.noise(6*scale,ob,6,.65)
    f=M('ADD',M('MULTIPLY',rings,.55),M('MULTIPLY',fib,.45)); c=n.mix(f,dark+(1,),light+(1,)); c=n.mix(M('MULTIPLY',n.ramp(wear,[(.4,0),(.7,1)]),.45),c,tuple(x*.6 for x in dark)+(1,))
    h=M('ADD',M('MULTIPLY',fib,.8),M('MULTIPLY',rings,.35))
    for k,vv in{'Base Color':c,'Roughness':n.ramp(M('ADD',M('MULTIPLY',fib,.4),M('MULTIPLY',wear,.6)),[(.3,rough-.12),(.7,rough+.2)]),'Normal':n.bump(h,.45,.0008)}.items(): n.set(n.b,k,vv)
    return m
def metal_mat(name,col=(.8,.55,.25),rough=.28,scr=.4):
    m,n=mat(name); ob=n.coord('Object'); a=n.noise(40,ob,6,.65); b=n.noise(500,n.map(ob,(1,1,.05)),3); c=n.mix(n.math('MULTIPLY',n.ramp(a,[(.45,0),(.72,1)]),.6*scr*2),col+(1,),tuple(x*.25 for x in col)+(1,))
    for k,vv in{'Base Color':c,'Metallic':1.,'Roughness':n.ramp(a,[(.3,rough),(.7,min(1,rough+scr))]),'Normal':n.bump(b,.12*scr,.0004)}.items(): n.set(n.b,k,vv)
    return m
def glass_mat(name,tint=(1,.97,.93),rough=.03):
    """cheap thin glass: mostly transparent + fresnel gloss (no caustic noise)"""
    m=bpy.data.materials.new(name); m.use_nodes=True; n=NT(m.node_tree); n.n.clear(); o=n.new('ShaderNodeOutputMaterial'); t=n.new('ShaderNodeBsdfTransparent',i={0:tint+(1,)}); g=n.new('ShaderNodeBsdfGlossy',i={'Roughness':rough}); f=n.new('ShaderNodeFresnel',i={'IOR':1.35}); x=n.new('ShaderNodeMixShader',i={0:f.outputs[0]}); n.l.new(t.outputs[0],x.inputs[1]); n.l.new(g.outputs[0],x.inputs[2]); n.l.new(x.outputs[0],o.inputs[0]); return m
def plaster_mat(name,col=(.33,.27,.21),scale=1.,strength=.6):
    m,n=mat(name); ob=n.coord('Object'); a=n.noise(5*scale,ob,8,.62); b=n.noise(60*scale,ob,6,.7); c=n.mix(n.ramp(a,[(.3,0),(.7,1)]),tuple(x*.62 for x in col)+(1,),col+(1,)); c=n.mix(n.math('MULTIPLY',b,.25),c,tuple(x*.5 for x in col)+(1,))
    for k,vv in{'Base Color':c,'Roughness':.9,'Normal':n.bump(n.math('ADD',a,n.math('MULTIPLY',b,.35)),strength,.012/scale)}.items(): n.set(n.b,k,vv)
    return m
def kilim_mat(name):
    m,n=mat(name); uv=n.coord('UV'); M=n.math; sp=n.new('ShaderNodeSeparateXYZ',i={0:uv}); u,v=sp.outputs[0],sp.outputs[1]
    cell=.12; tri=lambda q,p:M('ABSOLUTE',M('SUBTRACT',M('FRACT',M('DIVIDE',q,p)),.5)); st=lambda q:M('DIVIDE',M('FLOOR',M('MULTIPLY',q,220)),220)
    d=M('ADD',tri(st(u),cell),tri(st(v),cell)); band=M('FRACT',M('MULTIPLY',d,2.2)); c=n.ramp(band,[(0,(.30,.025,.02)),(.18,(.02,.03,.075)),(.34,(.50,.38,.22)),(.46,(.38,.12,.02)),(.62,(.05,.03,.02)),(.8,(.30,.025,.02))],'CONSTANT')
    w=M('MULTIPLY',M('SINE',M('MULTIPLY',u,2*math.pi/.0028)),M('SINE',M('MULTIPLY',v,2*math.pi/.0014))); f=n.noise(700,uv,4,.7); c=n.mix(M('MULTIPLY',f,.5),c,(.02,.015,.01,1))
    for k,vv in{'Base Color':c,'Roughness':.95,'Sheen Weight':.3,'Normal':n.bump(M('ADD',w,f),.7,.0012)}.items(): n.set(n.b,k,vv)
    return m
def haze(s,center,size,density,color=(1,.9,.78),aniso=.55,name='Haze'):
    x,y,z=size; V=np.array([(i,j,k) for i in(-.5,.5) for j in(-.5,.5) for k in(-.5,.5)])*[x,y,z]+center; F=np.array([[0,1,3,2],[4,6,7,5],[0,4,5,1],[2,3,7,6],[0,2,6,4],[1,5,7,3]])
    m=bpy.data.materials.new(name); m.use_nodes=True; n=NT(m.node_tree); n.n.clear(); o=n.new('ShaderNodeOutputMaterial'); v=n.new('ShaderNodeVolumeScatter',i={'Color':color+(1,),'Density':density,'Anisotropy':aniso}); n.l.new(v.outputs[0],o.inputs[1])
    ob=mesh(name,V,F,[m],smooth=False); return ob
def dust(s,center,size,count,rad,frames,seed=0,strength=0.,drift=(.004,.002,.006),color=(1,.85,.6)):
    """animated dust motes: one mesh, 2 shape positions (start/end) + slow sway"""
    rng=np.random.default_rng(seed); P=(rng.random((count,3))-.5)*size+center; ico=np.array([(1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1)],float); fi=np.array([(0,2,4),(2,1,4),(1,3,4),(3,0,4),(2,0,5),(1,2,5),(3,1,5),(0,3,5)])
    r=rad*rng.lognormal(0,.5,count); V=(P[:,None]+ico[None]*r[:,None,None]); F=(fi[None]+6*np.arange(count)[:,None,None]).reshape(-1,3)
    if strength: m=emis('Dust',color+(1,),strength)
    else: m,n=mat('Dust'); n.set(n.b,'Base Color',color+(1,)); n.set(n.b,'Roughness',.8)
    o=mesh('Dust',V.reshape(-1,3),F,[m]); T=frames/FPS; d=np.array(drift)*T*3+rng.normal(0,1,(count,3))*np.linalg.norm(drift)*T*1.2; o.shape_key_add(name='Basis'); k=o.shape_key_add(name='move'); k.data.foreach_set('co',(V+d[:,None]).astype(np.float32).ravel()); k.value=0; k.keyframe_insert('value',frame=0); k.value=1; k.keyframe_insert('value',frame=frames)
    k2=o.shape_key_add(name='sway'); k2.data.foreach_set('co',(V+rng.normal(0,.012,(count,1,3))*np.mean(size)).astype(np.float32).ravel())
    for f in range(0,frames+1,10): k2.value=.5+.5*math.sin(f/FPS*1.1); k2.keyframe_insert('value',frame=f)
    return o
def spline_obj(name,npts,rad,m,frames,fn,bevel=2):
    """animated thread: fn(frame)->(npts,3); poly spline via shape-key-free mesh tube cache: keyframed curve points."""
    cu=bpy.data.curves.new(name,'CURVE'); cu.dimensions='3D'; cu.bevel_depth=rad; cu.bevel_resolution=bevel; cu.resolution_u=8; sp=cu.splines.new('NURBS'); sp.points.add(npts-1); sp.use_endpoint_u=True; sp.order_u=4; cu.materials.append(m)
    o=bpy.data.objects.new(name,cu); bpy.context.scene.collection.objects.link(o)
    for f in frames:
        for p,c in zip(sp.points,fn(f)): p.co=(*c,1); p.keyframe_insert('co',frame=f)
    return o
