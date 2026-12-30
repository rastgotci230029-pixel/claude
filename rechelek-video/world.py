"""Terrain, sky, fog, plants, stone house, tent, water, ibex: all procedural."""
import bpy, numpy as np, colorsys
from people import *
from people import gridfaces as gf
# ---------- noise
def vn(x,y,s=0):
    xi=np.floor(x);yi=np.floor(y);fx=x-xi;fy=y-yi;u=fx*fx*fx*(fx*(fx*6-15)+10);v=fy*fy*fy*(fy*(fy*6-15)+10)
    def h(a,b): 
        n=(a.astype(np.int64)*374761393+b.astype(np.int64)*668265263+s*1274126177)&0xffffffff;n=((n^(n>>13))*1274126177)&0xffffffff;return ((n^(n>>16))&0xffff)/32767.5-1
    a,b,c,d=h(xi,yi),h(xi+1,yi),h(xi,yi+1),h(xi+1,yi+1);return a+(b-a)*u+(c-a)*v+(a-b-c+d)*u*v
def fbm(x,y,o=6,s=0,g=.5,ridge=False):
    if ridge: g=.42
    t=0;a=1;n=0;w=1
    for i in range(o):
        q=vn(x,y,s+i);
        if ridge: q=1.12-np.sqrt((q*1.25)**2+.012);q=q.clip(0,1)**1.6*w;w=(q*1.35).clip(.15,1);q=q*2-.75
        t=t+a*q;n+=a;a*=g;x,y=1.6*x+1.2*y+3.1,-1.2*x+1.6*y+1.7
    return t/n
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def sipan(x,y,cx=300,cy=7500,h=2300,r=5200,base=-320):
    dx,dy=x-cx,y-cy;d=np.hypot(dx,dy)/r;th=np.arctan2(dy,dx);p=np.clip(1-d,0,1)
    prof=p**1.55*1.18;prof=np.minimum(prof,.93+.07*np.tanh((prof-.93)*8)) # blunt volcanic top
    th=th+.55*fbm(x/1700,y/1700,4,61)
    gul=fbm(np.cos(th)*3+dx/1500,np.sin(th)*3+dy/1500,7,31,ridge=True)*ss(.02,.35,d)*(1-ss(.8,1.1,d))
    return base+h*prof+gul*170*ss(.05,.3,p)+fbm(x/1500,y/1500,7,41,ridge=True)*230*ss(.02,.45,d)+fbm(x/160,y/160,4,47)*22
# ---------- shader helpers
FOG=None
def mat(name,base=(.5,.5,.5),rough=.8,vcol=False,bump=None,var=0,spec=.3,sheen=0,emis=None,sss=0,metal=0,trans=0):
    M=bpy.data.materials.new(name);M.use_nodes=True;T=M.node_tree;N=T.nodes;L=T.links;b=N['Principled BSDF']
    b.inputs['Base Color'].default_value=(*base,1);b.inputs['Roughness'].default_value=rough;b.inputs['Specular IOR Level'].default_value=spec;b.inputs['Metallic'].default_value=metal
    if sheen: b.inputs['Sheen Weight'].default_value=sheen
    if sss: b.inputs['Subsurface Weight'].default_value=sss;b.inputs['Subsurface Radius'].default_value=(.02,.008,.004);b.inputs['Subsurface Scale'].default_value=1
    if emis: b.inputs['Emission Color'].default_value=(*emis[:3],1);b.inputs['Emission Strength'].default_value=emis[3]
    if trans: b.inputs['Transmission Weight'].default_value=trans
    src=None
    if vcol: a=N.new('ShaderNodeVertexColor');a.layer_name='Col';src=a.outputs[0]
    if var:
        co=N.new('ShaderNodeAttribute');co.attribute_name='rest';n=N.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=var;n.inputs['Detail'].default_value=5;L.new(co.outputs['Vector'],n.inputs['Vector'])
        mp=N.new('ShaderNodeMapRange');L.new(n.outputs[0],mp.inputs[0]);mp.inputs[1].default_value=.3;mp.inputs[2].default_value=.7;mp.inputs[3].default_value=.62;mp.inputs[4].default_value=1.25
        mx=N.new('ShaderNodeVectorMath');mx.operation='SCALE';L.new(mp.outputs[0],mx.inputs['Scale'])
        if src: L.new(src,mx.inputs[0])
        else: mx.inputs[0].default_value=base
        src=mx.outputs[0]
    if src: L.new(src,b.inputs['Base Color'])
    if bump:
        sc,st,kind=bump;co=N.new('ShaderNodeAttribute');co.attribute_name='rest'
        if kind=='weave':
            w=N.new('ShaderNodeTexWave');w.inputs['Scale'].default_value=sc;w.inputs['Distortion'].default_value=1.5;w.inputs['Detail'].default_value=2;w.bands_direction='DIAGONAL'
        elif kind=='crochet': w=N.new('ShaderNodeTexVoronoi');w.inputs['Scale'].default_value=sc
        else: w=N.new('ShaderNodeTexNoise');w.inputs['Scale'].default_value=sc;w.inputs['Detail'].default_value=8
        L.new(co.outputs['Vector'],w.inputs['Vector']);bp=N.new('ShaderNodeBump');bp.inputs['Strength'].default_value=st;bp.inputs['Distance'].default_value=.01;L.new(w.outputs[0],bp.inputs['Height']);L.new(bp.outputs[0],b.inputs['Normal'])
    return M
def pattern(M,c1,c2,sc,thr=.12):
    """small woven motif dots over cloth"""
    T=M.node_tree;N=T.nodes;L=T.links;b=N['Principled BSDF'];co=N.new('ShaderNodeAttribute');co.attribute_name='rest'
    v=N.new('ShaderNodeTexVoronoi');v.inputs['Scale'].default_value=sc;v.inputs['Randomness'].default_value=.25;L.new(co.outputs['Vector'],v.inputs['Vector'])
    r=N.new('ShaderNodeMapRange');L.new(v.outputs['Distance'],r.inputs[0]);r.inputs[1].default_value=thr;r.inputs[2].default_value=thr*1.4;r.inputs[3].default_value=1;r.inputs[4].default_value=0
    m=N.new('ShaderNodeMix');m.data_type='RGBA';L.new(r.outputs[0],m.inputs[0]);m.inputs[6].default_value=(*c1,1);m.inputs[7].default_value=(*c2,1);L.new(m.outputs[2],b.inputs['Base Color']);return M
def people_mats():
    M=dict(skin=mat('skin',vcol=True,rough=.5,sss=.12,bump=(320,.12,'n')),eye=mat('eye',vcol=True,rough=.08,spec=.6),hair=mat('hair',(.012,.008,.006),.45,bump=(160,.5,'n')),
     suit=mat('suit',(.20,.145,.09),.95,bump=(170,.25,'weave'),var=7,sheen=.15),suit2=mat('suit2',(.085,.085,.095),.95,bump=(170,.25,'weave'),var=7,sheen=.15),suit3=mat('suit3',(.13,.115,.075),.95,bump=(170,.25,'weave'),var=7,sheen=.15),
     shirt=mat('shirt',(.55,.50,.42),.9,bump=(60,.2,'n')),sash=mat('sash',(.42,.10,.018),.85,bump=(120,.3,'weave')),sash2=mat('sash2',(.20,.05,.04),.85,bump=(120,.3,'weave')),
     turban=mat('turban',(.05,.045,.05),.9,bump=(140,.35,'weave')),turban2=mat('turban2',(.09,.02,.02),.9,bump=(140,.35,'weave')),cap=mat('cap',(.42,.37,.29),.9,bump=(120,.4,'crochet')),
     dress=mat('dress',(.17,.012,.022),.55,sheen=.2),vest=mat('vest',(.018,.02,.045),.9,sheen=.4,bump=(150,.2,'n')),gold=mat('gold',(.62,.33,.07),.36,metal=.85),
     scarf=mat('scarf',(.62,.17,.02),.75,bump=(90,.2,'weave')),klash=mat('klash',vcol=True,rough=.95,bump=(230,.5,'crochet')),wood=mat('wood',(.12,.065,.03),.7,bump=(40,.4,'n'),var=14),string=mat('string',(.5,.45,.35),.8))
    pattern(M['dress'],(.17,.012,.022),(.42,.19,.05),55,.10);return M
def newobj(name,v,f,mats=(),attrs={},smooth=True):
    """fast quad mesh"""
    me=bpy.data.meshes.new(name);v=np.asarray(v,np.float32);f=np.asarray(f,np.int32);k=f.shape[1]
    me.vertices.add(len(v));me.vertices.foreach_set('co',v.ravel());me.loops.add(f.size);me.loops.foreach_set('vertex_index',f.ravel());me.polygons.add(len(f));me.polygons.foreach_set('loop_start',np.arange(0,f.size,k,dtype=np.int32))
    me.update(calc_edges=True);me.polygons.foreach_set('use_smooth',np.full(len(f),smooth))
    for a,(t,d) in attrs.items():
        if t=='c': x=me.color_attributes.new(a,'FLOAT_COLOR','POINT');q=np.ones((len(v),4),np.float32);q[:,:3]=d;x.data.foreach_set('color',q.ravel())
        else: x=me.attributes.new(a,'FLOAT_VECTOR','POINT');x.data.foreach_set('vector',np.asarray(d,np.float32).ravel())
    if 'rest' not in attrs: x=me.attributes.new('rest','FLOAT_VECTOR','POINT');x.data.foreach_set('vector',v.ravel())
    o=bpy.data.objects.new(name,me);bpy.context.scene.collection.objects.link(o)
    for m in mats: me.materials.append(m)
    return o
# ---------- sky, sun, fog
def sky(sun_dir,sun_col,sun_e,zen,hor,glow,glow_p=30,sun_ang=.01,clouds=.4,cloud_col=(1,.8,.65),stars=0,moon=None,strength=1.,fog=(1/6000,0,900),fogc=None,fogs=None,below=None):
    S=bpy.context.scene;w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;T=w.node_tree;N=T.nodes;L=T.links
    sd=nrm(V3(*sun_dir));tc=N.new('ShaderNodeTexCoord');G=tc.outputs['Generated']
    def M(op,a,b=None,c=None,cl=False):
        n=N.new('ShaderNodeMath');n.operation=op;n.use_clamp=cl
        for i,x in enumerate((a,b,c)):
            if x is None: continue
            if isinstance(x,(int,float)): n.inputs[i].default_value=x
            else: L.new(x,n.inputs[i])
        return n.outputs[0]
    def mix(f,a,b,t='MIX'):
        n=N.new('ShaderNodeMix');n.data_type='RGBA';n.blend_type=t
        for i,x in((0,f),(6,a),(7,b)):
            if isinstance(x,(int,float)): n.inputs[i].default_value=x
            elif isinstance(x,tuple): n.inputs[i].default_value=(*x,1)
            else: L.new(x,n.inputs[i])
        return n.outputs[2]
    def dot(d): n=N.new('ShaderNodeVectorMath');n.operation='DOT_PRODUCT';L.new(G,n.inputs[0]);n.inputs[1].default_value=d;return n.outputs['Value']
    sp=N.new('ShaderNodeSeparateXYZ');L.new(G,sp.inputs[0]);z=M('MAXIMUM',sp.outputs[2],0.)
    c=mix(M('POWER',M('MINIMUM',M('MULTIPLY',z,1.9),1.),.55),hor,zen)
    ds=M('MAXIMUM',dot(sd),0.);c=mix(M('MULTIPLY',M('POWER',ds,glow_p),.75,cl=True),c,glow);c=mix(M('MULTIPLY',M('POWER',ds,glow_p*14),.8,cl=True),c,tuple(min(3,x*2.2) for x in glow))
    if stars:
        v=N.new('ShaderNodeTexVoronoi');v.inputs['Scale'].default_value=150;L.new(G,v.inputs['Vector']);n=N.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=9;L.new(G,n.inputs['Vector'])
        s_=M('MULTIPLY',M('GREATER_THAN',M('SUBTRACT',M('MULTIPLY',n.outputs[0],.13),v.outputs['Distance']),0.),stars);c=mix(M('MULTIPLY',s_,ss(0,.3,1.)*1.),c,(.8,.88,1.),'ADD')
    if moon:
        md=nrm(V3(*moon));dm=dot(md);n=N.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=55;n.inputs['Detail'].default_value=4;L.new(G,n.inputs['Vector'])
        c=mix(M('MULTIPLY',M('POWER',M('MAXIMUM',dm,0.),500),.35),c,(.45,.6,.95),'ADD')
        rr=cos(.034);disc=M('DIVIDE',M('SUBTRACT',dm,rr),1.5e-5,cl=True);c=mix(disc,c,mix(M('MULTIPLY',M('SUBTRACT',n.outputs[0],.38),3.,cl=True),(1.5,1.45,1.35),(.75,.75,.76)))
    if clouds:
        mp=N.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(1.,1.,4.2);mp.inputs['Location'].default_value=(1.3,.2,.4);L.new(G,mp.inputs[0]);n=N.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=2.6;n.inputs['Detail'].default_value=9;n.inputs['Roughness'].default_value=.6;L.new(mp.outputs[0],n.inputs['Vector'])
        f=M('MULTIPLY',M('SUBTRACT',n.outputs[0],.50),4.2,cl=True);f=M('MULTIPLY',f,clouds);
        c=mix(f,c,mix(M('POWER',ds,6),tuple(.5*a+.5*b for a,b in zip(zen,cloud_col)),cloud_col))
    if below: c=mix(M('MULTIPLY',M('MULTIPLY',sp.outputs[2],-8.),1.,cl=True),c,below)
    b=N['Background'];L.new(c,b.inputs[0]);b.inputs[1].default_value=strength
    l=bpy.data.objects.new('sun',bpy.data.lights.new('sun','SUN'));l.data.energy=sun_e;l.data.color=sun_col;l.data.angle=sun_ang
    from mathutils import Vector
    l.rotation_euler=Vector(sd).to_track_quat('Z','Y').to_euler();S.collection.objects.link(l)
    global FOG;FOG=dict(d=fog[0],h0=fog[1],H=fog[2],c=fogc or hor,s=fogs or glow,sd=sd,k=strength,p=max(4,glow_p/4));return l
def apply_fog(skip=()):
    if not FOG: return
    G=bpy.data.node_groups.new('fog','ShaderNodeTree');G.interface.new_socket('S',in_out='INPUT',socket_type='NodeSocketShader');G.interface.new_socket('S',in_out='OUTPUT',socket_type='NodeSocketShader')
    N=G.nodes;L=G.links;i=N.new('NodeGroupInput');o=N.new('NodeGroupOutput')
    def M(op,a,b=None,cl=False):
        n=N.new('ShaderNodeMath');n.operation=op;n.use_clamp=cl
        for k_,x in enumerate((a,b)):
            if x is None: continue
            if isinstance(x,(int,float)): n.inputs[k_].default_value=x
            else: L.new(x,n.inputs[k_])
        return n.outputs[0]
    lp=N.new('ShaderNodeLightPath');cd=N.new('ShaderNodeCameraData');ge=N.new('ShaderNodeNewGeometry');sp=N.new('ShaderNodeSeparateXYZ');L.new(ge.outputs['Position'],sp.inputs[0])
    hz=M('EXPONENT',M('DIVIDE',M('SUBTRACT',FOG['h0'],sp.outputs[2]),FOG['H']));hz=M('MINIMUM',hz,14.)
    f=M('SUBTRACT',1.,M('EXPONENT',M('MULTIPLY',M('MULTIPLY',cd.outputs['View Distance'],-FOG['d']),hz)));f=M('MULTIPLY',f,lp.outputs['Is Camera Ray'])
    vm=N.new('ShaderNodeVectorMath');vm.operation='DOT_PRODUCT';L.new(ge.outputs['Incoming'],vm.inputs[0]);vm.inputs[1].default_value=-FOG['sd']
    g=M('POWER',M('MAXIMUM',vm.outputs['Value'],0.),FOG['p']);mx=N.new('ShaderNodeMix');mx.data_type='RGBA';L.new(M('MULTIPLY',g,.8),mx.inputs[0]);mx.inputs[6].default_value=(*FOG['c'],1);mx.inputs[7].default_value=(*FOG['s'],1)
    e=N.new('ShaderNodeEmission');L.new(mx.outputs[2],e.inputs[0]);e.inputs[1].default_value=FOG['k'];ms=N.new('ShaderNodeMixShader');L.new(f,ms.inputs[0]);L.new(i.outputs[0],ms.inputs[1]);L.new(e.outputs[0],ms.inputs[2]);L.new(ms.outputs[0],o.inputs[0])
    for m in bpy.data.materials:
        if m.name.startswith('nofog') or not m.node_tree: continue
        T=m.node_tree;out=[n for n in T.nodes if n.type=='OUTPUT_MATERIAL']
        if not out or not out[0].inputs[0].links: continue
        l=out[0].inputs[0].links[0].from_socket;g_=T.nodes.new('ShaderNodeGroup');g_.node_tree=G;T.links.new(l,g_.inputs[0]);T.links.new(g_.outputs[0],out[0].inputs[0])
def mistcard(x,y,z,w,h,col,alpha=.5,seed=0,scale=2.2,strength=1.,rx=pi/2):
    M=bpy.data.materials.new('nofog_mist');M.use_nodes=True;T=M.node_tree;N=T.nodes;L=T.links;N.clear()
    out=N.new('ShaderNodeOutputMaterial');uv=N.new('ShaderNodeTexCoord');mp=N.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(w/h*.45,1,1);mp.inputs['Location'].default_value=(seed*3.1,seed,0);L.new(uv.outputs['Generated'],mp.inputs[0])
    n=N.new('ShaderNodeTexNoise');n.noise_dimensions='4D';n.inputs['Scale'].default_value=scale;n.inputs['Detail'].default_value=6;n.inputs['Roughness'].default_value=.55;n.inputs['Distortion'].default_value=.4;L.new(mp.outputs[0],n.inputs['Vector'])
    sp=N.new('ShaderNodeSeparateXYZ');L.new(uv.outputs['Generated'],sp.inputs[0])
    def M_(op,a,b=None,cl=False):
        q=N.new('ShaderNodeMath');q.operation=op;q.use_clamp=cl
        for k_,x in enumerate((a,b)):
            if x is None: continue
            if isinstance(x,(int,float)): q.inputs[k_].default_value=x
            else: L.new(x,q.inputs[k_])
        return q.outputs[0]
    par=lambda s_:M_('MULTIPLY',M_('MULTIPLY',s_,M_('SUBTRACT',1.,s_)),4.)
    e=M_('POWER',M_('MULTIPLY',par(sp.outputs[0]),par(sp.outputs[1])),1.2);f=M_('MULTIPLY',M_('SUBTRACT',n.outputs[0],.32),2.4,True);f=M_('MULTIPLY',M_('MULTIPLY',f,e),alpha,True)
    lp=N.new('ShaderNodeLightPath');f=M_('MULTIPLY',f,lp.outputs['Is Camera Ray'])
    t=N.new('ShaderNodeBsdfTransparent');em=N.new('ShaderNodeEmission');em.inputs[0].default_value=(*col,1);em.inputs[1].default_value=strength;ms=N.new('ShaderNodeMixShader');L.new(f,ms.inputs[0]);L.new(t.outputs[0],ms.inputs[1]);L.new(em.outputs[0],ms.inputs[2]);L.new(ms.outputs[0],out.inputs[0])
    o=newobj('mist',[(-w/2,-h/2,0),(w/2,-h/2,0),(w/2,h/2,0),(-w/2,h/2,0)],[(0,1,2,3)],[M]);o.location=(x,y,z);o.rotation_euler=(rx,0,0);o.visible_shadow=False
    return o,mp.inputs['Location'],n.inputs['W']
# ---------- terrain
def terrain_mat(snow=(900,1500),grass=(.115,.105,.035),grass2=(.20,.155,.065),rock=(.17,.14,.115),dirt=(.17,.115,.07),grassy=.72):
    M=bpy.data.materials.new('terrain');M.use_nodes=True;T=M.node_tree;N=T.nodes;L=T.links;b=N['Principled BSDF'];b.inputs['Roughness'].default_value=.95;b.inputs['Specular IOR Level'].default_value=.15
    ge=N.new('ShaderNodeNewGeometry');P=ge.outputs['Position'];sn=N.new('ShaderNodeSeparateXYZ');L.new(ge.outputs['Normal'],sn.inputs[0]);sp=N.new('ShaderNodeSeparateXYZ');L.new(P,sp.inputs[0])
    cd=N.new('ShaderNodeCameraData')
    def No(sc,det=6,r=.6): n=N.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=sc;n.inputs['Detail'].default_value=det;n.inputs['Roughness'].default_value=r;L.new(P,n.inputs['Vector']);return n.outputs[0]
    def R(x,a,b_,c=0.,d=1.):
        n=N.new('ShaderNodeMapRange');n.interpolation_type='SMOOTHSTEP';L.new(x,n.inputs[0])
        for i,q in enumerate((a,b_,c,d)): n.inputs[i+1].default_value=q
        return n.outputs[0]
    def mx(f,a,b_):
        n=N.new('ShaderNodeMix');n.data_type='RGBA'
        if isinstance(f,float): n.inputs[0].default_value=f
        else: L.new(f,n.inputs[0])
        for i,x in((6,a),(7,b_)):
            if isinstance(x,tuple): n.inputs[i].default_value=(*x,1)
            else: L.new(x,n.inputs[i])
        return n.outputs[2]
    def M2(op,a,b_):
        n=N.new('ShaderNodeMath');n.operation=op
        for i,x in enumerate((a,b_)):
            if isinstance(x,(int,float)): n.inputs[i].default_value=x
            else: L.new(x,n.inputs[i])
        return n.outputs[0]
    n1=No(.9);n2=No(.012);n3=No(14,5,.65);n4=No(.12)
    rk=mx(R(n1,.35,.65),tuple(x*.55 for x in rock),tuple(x*1.45 for x in rock));rk=mx(R(n4,.4,.65),rk,tuple(x*.9 for x in (rock[0]*1.15,rock[1],rock[2]*.85)))
    gr=mx(R(n2,.38,.62),grass,grass2);gr=mx(R(n1,.42,.66),gr,dirt);gr=mx(R(n3,.35,.7),gr,tuple(x*1.5 for x in grass2))
    sl=M2('ADD',sn.outputs[2],M2('MULTIPLY',M2('SUBTRACT',n4,.5),.45));c=mx(R(sl,grassy-.08,grassy+.10),rk,gr)
    hs=M2('ADD',sp.outputs[2],M2('MULTIPLY',M2('SUBTRACT',n2,.5),900.));sf=M2('MULTIPLY',R(hs,snow[0],snow[1]),R(M2('ADD',sn.outputs[2],M2('MULTIPLY',M2('SUBTRACT',No(.03),.5),.6)),.55,.78));c=mx(sf,c,(.78,.82,.88))
    L.new(c,b.inputs['Base Color'])
    # bump: near detail fades with distance
    near=R(cd.outputs['View Distance'],15.,160.,1.,0.);h=M2('ADD',M2('MULTIPLY',n1,.35),M2('MULTIPLY',M2('MULTIPLY',n3,.05),near));bp=N.new('ShaderNodeBump');bp.inputs['Strength'].default_value=.75;bp.inputs['Distance'].default_value=1.;L.new(h,bp.inputs['Height']);L.new(bp.outputs[0],b.inputs['Normal']);return M
def terrain(H,M,cam=(0,0),yaw=0,na=640,nr=760,r0=.8,r1=16000,half=radians(46),warp=0):
    a=yaw+np.linspace(-half,half,na);r=np.geomspace(r0,r1,nr);rr,aa=np.meshgrid(r,a,indexing='ij');x=cam[0]+rr*np.sin(aa);y=cam[1]+rr*np.cos(aa);z=H(x,y)
    if warp: # rocky lateral displacement on steep faces
        gz=np.clip(np.abs(np.gradient(z,axis=1))/(np.abs(np.gradient(x,axis=1))+1e-3)+np.abs(np.gradient(z,axis=0))/(rr*.013),0,2)/2
        x=x+gz*warp*fbm(y*.7+z*.1,z*.9,5,71,ridge=True);y=y+gz*warp*fbm(x*.7,z*.9+9,5,73,ridge=True)
    return newobj('terrain',np.stack([x,y,z],-1).reshape(-1,3),np.array(gf(nr,na,False))[:,::-1] if False else _q(nr,na),[M])
def _q(r,c):
    I=np.arange(r*c).reshape(r,c);return np.stack([I[:-1,:-1],I[:-1,1:],I[1:,1:],I[1:,:-1]],-1).reshape(-1,4)
def scatter(name,V,F,pts,scale,rs,mats,tilt=.25,col=None,squash=1):
    n=len(pts);a=rs.rand(n)*6.283;tx,ty=rs.randn(2,n)*tilt;c,s_=np.cos(a),np.sin(a);X=V[None]*scale[:,None,None]
    x=X[...,0]*c[:,None]-X[...,1]*s_[:,None];y=X[...,0]*s_[:,None]+X[...,1]*c[:,None];z=X[...,2]*squash;x=x+z*tx[:,None];y=y+z*ty[:,None]
    P=np.stack([x,y,z],-1)+pts[:,None];f=(F[None]+(np.arange(n)*len(V))[:,None,None]).reshape(-1,F.shape[1]);at={}
    if col is not None: q=(col(rs,n)[:,None]*np.ones((1,len(V),1)));q=q*(.45+.75*np.clip(V[:,2]/V[:,2].max(),0,1))[None,:,None];at['Col']=('c',q.reshape(-1,3))
    return newobj(name,P.reshape(-1,3),f,mats,at)
def tuft(rs,n=26,h=.3,sp=.12,w=.0045,seg=3):
    V=[];F=[]
    for i in range(n):
        a=rs.rand()*6.28;p=V3(cos(a),sin(a),0)*sp*rs.rand()**.6;d=V3(cos(a+rs.randn()*.6),sin(a+rs.randn()*.6),0);l=h*rs.uniform(.45,1);b=rs.uniform(.1,.6);s_=V3(-d[1],d[0],0)*w;k=len(V)
        for j in range(seg+1): t=j/seg;c=p+d*l*b*t*t+V3(0,0,l*t*(1-.25*b*t));V+=[c-s_*(1-t*.9),c+s_*(1-t*.9)]
        F+=[(k+2*j,k+2*j+1,k+2*j+3,k+2*j+2) for j in range(seg)]
    return np.array(V),np.array(F)
GRASS=None
def grass(H,n,xr,yr,seed=1,h=.3,cols=((.16,.15,.04),(.30,.23,.09)),avoid=None,dens=None):
    rs=np.random.RandomState(seed);x=rs.uniform(*xr,n);y=yr[0]+(yr[1]-yr[0])*rs.rand(n)**1.4;k=fbm(x*.5,y*.5,3,seed)+rs.randn(n)*.2>-.12
    if avoid is not None: k&=~avoid(x,y)
    e=.15;sl=np.hypot(H(x+e,y)-H(x-e,y),H(x,y+e)-H(x,y-e))/(2*e);k&=sl<.75
    x,y=x[k],y[k];P=np.c_[x,y,H(x,y)-.02]
    M=mat('grass',vcol=True,rough=.6,spec=.2);b=M.node_tree.nodes['Principled BSDF'];b.inputs['Subsurface Weight'].default_value=0
    T=M.node_tree;tr=T.nodes.new('ShaderNodeBsdfTranslucent');T.links.new(b.inputs['Base Color'].links[0].from_socket,tr.inputs[0]);ms=T.nodes.new('ShaderNodeMixShader');ms.inputs[0].default_value=.4;T.links.new(b.outputs[0],ms.inputs[1]);T.links.new(tr.outputs[0],ms.inputs[2]);T.links.new(ms.outputs[0],T.nodes['Material Output'].inputs[0])
    C=np.array(cols)
    for q in range(3):
        m=np.arange(len(P))%3==q;V,F=tuft(rs,h=h);scatter('grass',V,F,P[m],rs.uniform(.6,1.35,m.sum()),rs,[M],.15,lambda r,n_:C[0]+(C[1]-C[0])*r.rand(n_,1))
def ico(sub=3):
    import bmesh;bm=bmesh.new();bmesh.ops.create_icosphere(bm,subdivisions=sub,radius=1);V=np.array([v.co for v in bm.verts]);F=np.array([[v.index for v in f.verts] for f in bm.faces]);bm.free();return V,F
def rockmesh(rs,sub=4):
    V,F=ico(sub);s_=rs.randint(1000);d=nrm(rs.randn(9,3));
    for q in d: k=V@q;V=V-np.outer(np.clip(k-rs.uniform(.45,.8),0,1),q) # planar chips
    V=V*(1+.10*fbm(V[:,0]*1.7+V[:,2],V[:,1]*1.7,5,s_)+.03*fbm(V[:,0]*6+V[:,2]*5,V[:,1]*6,3,s_+9))[:,None];return V*[1,.8,.62],F
def rock_mat(c=(.19,.16,.135)): return mat('rock',c,.92,bump=(9,.7,'n'),var=2.2,spec=.2)
def rocks(P,sc,seed=3,m=None,sub=3):
    rs=np.random.RandomState(seed);m=m or rock_mat();P=np.asarray(P,float);sc=np.asarray(sc,float)
    for q in range(min(5,len(P))): V,F=rockmesh(rs,sub);i=np.arange(len(P))%5==q;scatter('rock',V,F,P[i],sc[i],rs,[m],.12)
def rockfield(H,n,xr,yr,seed=5,smin=.04,smax=.5,avoid=None,m=None):
    rs=np.random.RandomState(seed);x=rs.uniform(*xr,n);y=rs.uniform(*yr,n);k=np.ones(n,bool)
    if avoid is not None: k=~avoid(x,y)
    x,y=x[k],y[k];s_=smin*(smax/smin)**(rs.rand(len(x))**2.6);rocks(np.c_[x,y,H(x,y)+s_*.12],s_,seed,m)
def tree(P,h,seed,leaf=((.05,.085,.018),(.12,.15,.035)),poplar=False,nl=9000):
    rs=np.random.RandomState(seed);V=[];F=[];tips=[]
    def br(p,d,l,r,lev):
        n=6;c=[p];q=p.copy();dd=d.copy()
        for i in range(n): dd=nrm(dd+rs.randn(3)*.13+V3(0,0,.05 if not poplar else .12));q=q+dd*l/n;c.append(q.copy())
        c=np.array(c);rr=np.linspace(r,r*.55,n+1);t=nrm(np.gradient(c,axis=0));a=nrm(np.cross(t,V3(.3,.9,.1)));b=np.cross(t,a);th=np.linspace(0,6.283,7,False);k=len(V)*1
        k=sum(len(v) for v in V);V.append((c[:,None]+rr[:,None,None]*(a[:,None]*np.cos(th)[None,:,None]+b[:,None]*np.sin(th)[None,:,None])).reshape(-1,3));F.extend((np.array(gf(n+1,7,True))+k).tolist())
        if lev>=2: tips.extend(c[2:])
        if lev<4:
            for i in range(rs.randint(3,5) if lev else (13 if poplar else 6)):
                j=rs.randint(2,n+1) if lev or poplar else rs.randint(3,n+1);o=nrm(np.cross(dd,rs.randn(3)));w=.28 if poplar else rs.uniform(.6,1.1);br(c[j],nrm(dd+o*w),l*(.55 if not poplar or lev else .28)*rs.uniform(.7,1.1),rr[j]*.55,lev+1)
    br(np.asarray(P,float),V3(0,0,1),h*(.42 if not poplar else .9),h*(.028 if not poplar else .010),0);newobj('trunk',np.concatenate(V),F,[mat('bark',(.10,.075,.055),.95,bump=(25,.8,'n'))])
    tips=np.array(tips);i=rs.randint(len(tips),size=nl);p=tips[i]+rs.randn(nl,3)*h*(.035 if not poplar else .02);s_=h*.0105*rs.uniform(.6,1.3,nl);u=nrm(rs.randn(nl,3));w=nrm(np.cross(u,rs.randn(nl,3)))
    Q=np.stack([p-u*s_[:,None],p+w*s_[:,None]*.5,p+u*s_[:,None],p-w*s_[:,None]*.5],1).reshape(-1,3);C=np.repeat(np.array(leaf[0])+(np.array(leaf[1])-leaf[0])*rs.rand(nl,1),4,0)
    M=mat('leaf',vcol=True,rough=.5);T=M.node_tree;b=T.nodes['Principled BSDF'];tr=T.nodes.new('ShaderNodeBsdfTranslucent');T.links.new(b.inputs['Base Color'].links[0].from_socket,tr.inputs[0]);ms=T.nodes.new('ShaderNodeMixShader');ms.inputs[0].default_value=.45;T.links.new(b.outputs[0],ms.inputs[1]);T.links.new(tr.outputs[0],ms.inputs[2]);T.links.new(ms.outputs[0],T.nodes['Material Output'].inputs[0])
    newobj('leaves',Q,np.arange(nl*4).reshape(-1,4),[M],{'Col':('c',C)},smooth=False)
# ---------- architecture
def box(c,s_,R=np.eye(3)):
    v=np.array([(x,y,z) for x in(-.5,.5) for y in(-.5,.5) for z in(-.5,.5)])*s_;return v@R.T+c,np.array([(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)])
def wallstones(p0,p1,z0,z1,holes,rs,row=.21):
    """irregular coursed rubble; holes=(u0,u1,z0,z1) in wall coords"""
    p0=np.array(p0,float);p1=np.array(p1,float);L=np.linalg.norm(p1-p0);d=(p1-p0)/L;n=V3(d[1],-d[0]);V0,F0=ico(2);cube=np.sign(V0)*np.abs(V0)**.42;Vs=[];Fs=[];Cs=[];z=z0;k=0
    while z<z1:
        h=row*rs.uniform(.75,1.25);h=min(h,z1-z+.05);u=-rs.rand()*.2
        while u<L:
            w=rs.uniform(.18,.52);cu,cz=u+w/2,z+h/2
            if not any(a-.02<cu<b+.02 and c-.02<cz<e+.02 for a,b,c,e in holes):
                v=cube*[w*.5*.97,.13+rs.rand()*.025,h*.5*.95]*(1+.06*rs.randn(len(cube),1)*.5);v=v*(1+.05*fbm(V0[:,0]*2+u*7,V0[:,2]*2+z*5+V0[:,1],3,3))[:,None];r=rot((0,1,0),rs.randn()*.03);v=v@r.T
                x=p0[0]+d[0]*(cu+v[:,0])-n[0]*(v[:,1]);y=p0[1]+d[1]*(cu+v[:,0])-n[1]*v[:,1];Vs.append(np.c_[x,y,cz+v[:,2]]);Fs.append(F0+k);k+=len(v);c=V3(.34,.27,.195)*rs.uniform(.55,1.2)*(1+rs.randn(3)*.05);Cs.append(np.tile(c,(len(v),1)))
            u+=w
        z+=h
    newobj('stones',np.concatenate(Vs),np.concatenate(Fs),[SM()],{'Col':('c',np.concatenate(Cs))})
def SM(): return bpy.data.materials.get('stonew') or mat('stonew',vcol=True,rough=.95,bump=(14,.8,'n'),var=5,spec=.15)
def boxes(name,L_,m):
    V=[];F=[]
    for i,b in enumerate(L_): v,f=box(*b);V.append(v);F.append(f+8*i)
    o=newobj(name,np.concatenate(V),np.concatenate(F),[m],smooth=False);q=o.modifiers.new('b','BEVEL');q.width=.012;q.segments=2;return o
def house(x0,y0,W=11.,D=6.,Hh=5.6,seed=1,lit=2.,z=0,door=True):
    """two-storey stone village house, front wall along x at y0 (faces -y)"""
    rs=np.random.RandomState(seed);w=bpy.data.materials.get('timber') or mat('timber',(.085,.05,.028),.8,bump=(30,.6,'n'),var=8)
    lm=mat('lamp',(.9,.6,.3),emis=(1.,.42,.10,lit));mud=mat('mud',(.23,.165,.105),.98,bump=(6,.6,'n'),var=3);c=W/2
    hs=[(c-.62,c+.62,0,2.15)];ws=[(c+a-.42,c+a+.42,zz,zz+1.15) for a in(-3.9,-2.2,2.2,3.9) for zz in(3.45,)]+[(c+a-.36,c+a+.36,1.0,1.85) for a in(-3.2,3.2)]+[(c-.55,c+.55,3.0,4.9)]
    wallstones((x0,y0),(x0+W,y0),z,z+Hh,[(a,b,z+e,z+f) for a,b,e,f in hs+ws],rs);wallstones((x0+W,y0),(x0+W,y0+D),z,z+Hh,[],rs);wallstones((x0,y0+D),(x0,y0),z,z+Hh,[],rs)
    boxes('core',[(V3(x0+W/2,y0+D/2+.22,z+Hh/2),V3(W-.3,D-.2,Hh-.1))],mud)
    B=[];P=[]
    for a,b,e,f in hs+ws:
        cx=x0+(a+b)/2;B+=[(V3(cx,y0-.02,z+f+.07),V3(b-a+.5,.36,.15))]
        ishs=(e==0);P.append((V3(cx,y0+.09,z+(e+f)/2),V3(b-a,.02,f-e))) if not ishs else None
        if ishs: B+=[(V3(cx+q*.2,y0+.05,z+(f)/2),V3(.19,.06,f)) for q in range(-3,4)]+[(V3(cx,y0,z+.6),V3(1.2,.06,.12)),(V3(cx,y0,z+1.6),V3(1.2,.06,.12))]
        else: B+=[(V3(cx,y0+.05,z+(e+f)/2),V3(.05,.06,f-e)),(V3(cx,y0+.05,z+(e+f)/2),V3(b-a,.06,.05)),(V3(x0+a,y0+.03,z+(e+f)/2),V3(.07,.1,f-e)),(V3(x0+b,y0+.03,z+(e+f)/2),V3(.07,.1,f-e)),(V3(cx,y0-.06,z+e-.04),V3(b-a+.3,.4,.08))]
    boxes('panes',P,lm)
    # balcony, roof poles and earth roof
    B+=[(V3(x0+c,y0-.75,z+2.86),V3(3.6,1.6,.09))]+[(V3(x0+c+q,y0-.7,z+2.76),V3(.12,1.75,.13)) for q in np.linspace(-1.7,1.7,7)]+[(V3(x0+c+q,y0-1.48,z+3.35),V3(.05,.05,.95)) for q in np.linspace(-1.75,1.75,17)]+[(V3(x0+c,y0-1.48,z+3.84),V3(3.6,.08,.07))]+[(V3(x0+c+q,y0-1.45,z+1.4),V3(.14,.14,2.8)) for q in(-1.7,1.7)]
    B+=[(V3(x0+q,y0-.25,z+Hh+.06),V3(.13+.03*rs.rand(),1.1,.13)) for q in np.linspace(.2,W-.2,24)];boxes('timbers',B,w)
    boxes('roof',[(V3(x0+W/2,y0+D/2-.15,z+Hh+.27),V3(W+.7,D+.9,.30))],mud)
def tent(x,y,H,m,yaw=0,W=5.6,D=3.6,h=2.1):
    U,Vv=np.meshgrid(np.linspace(-1,1,90),np.linspace(-1,1,60));pk=np.max([np.exp(-((U-a)/.10)**2) for a in(-.62,0,.62)],0)
    z=h*(1-np.abs(Vv)**1.25*.86)*(.80+.20*pk*(1-np.abs(Vv)))-.42*h*np.abs(U)**5*(1-np.abs(Vv))-.10*np.sin((U*pi*3.2)+pi/2)*np.abs(Vv)*.6;z+=.02*fbm(U*6,Vv*6,3,4)
    X=U*W/2*(1+.06*np.abs(Vv));Y=Vv*D/2;c,s_=cos(yaw),sin(yaw);P=np.stack([x+X*c-Y*s_,y+X*s_+Y*c,z+H(np.array(x),np.array(y))-.02],-1);o=newobj('tent',P.reshape(-1,3),_q(60,90),[m]);so=o.modifiers.new('s','SOLIDIFY');so.thickness=.012;return o
def tentmat():
    M=mat('goathair',(.022,.018,.016),.98,bump=(70,.8,'n'),sheen=.1);T=M.node_tree;N=T.nodes;b=N['Principled BSDF'];co=N.new('ShaderNodeAttribute');co.attribute_name='rest';w=N.new('ShaderNodeTexWave');w.bands_direction='Y';w.inputs['Scale'].default_value=.55;w.inputs['Distortion'].default_value=.6;T.links.new(co.outputs['Vector'],w.inputs[0]);r=N.new('ShaderNodeValToRGB');r.color_ramp.elements[0].color=(.02,.016,.014,1);r.color_ramp.elements[0].position=.86;r.color_ramp.elements[1].color=(.12,.09,.065,1);r.color_ramp.elements[1].position=.92;T.links.new(w.outputs[0],r.inputs[0]);T.links.new(r.outputs[0],b.inputs['Base Color']);return M
def water_mat(col=(.02,.05,.05),sc=5.,st=.25):
    M=mat('water',col,.04,spec=.6);T=M.node_tree;N=T.nodes;b=N['Principled BSDF'];co=N.new('ShaderNodeNewGeometry');n=N.new('ShaderNodeTexNoise');n.noise_dimensions='4D';n.inputs['Scale'].default_value=sc;n.inputs['Detail'].default_value=3;T.links.new(co.outputs['Position'],n.inputs['Vector']);bp=N.new('ShaderNodeBump');bp.inputs['Strength'].default_value=st;bp.inputs['Distance'].default_value=.05;T.links.new(n.outputs[0],bp.inputs['Height']);T.links.new(bp.outputs[0],b.inputs['Normal']);return M,n.inputs['W'],bp
def flame(P,h=.9,seed=0):
    M=bpy.data.materials.new('nofog_fire');M.use_nodes=True;T=M.node_tree;N=T.nodes;L=T.links;N.clear();out=N.new('ShaderNodeOutputMaterial');uv=N.new('ShaderNodeTexCoord');mp=N.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(1.6,.75,1);L.new(uv.outputs['Generated'],mp.inputs[0]);n=N.new('ShaderNodeTexNoise');n.noise_dimensions='4D';n.inputs['Scale'].default_value=3.;n.inputs['Detail'].default_value=4;n.inputs['Distortion'].default_value=.6;L.new(mp.outputs[0],n.inputs['Vector']);sp=N.new('ShaderNodeSeparateXYZ');L.new(uv.outputs['Generated'],sp.inputs[0])
    def m(op,a,b=None,cl=False):
        q=N.new('ShaderNodeMath');q.operation=op;q.use_clamp=cl
        for k_,x in enumerate((a,b)):
            if x is None: continue
            if isinstance(x,(int,float)): q.inputs[k_].default_value=x
            else: L.new(x,q.inputs[k_])
        return q.outputs[0]
    ax=m('ABSOLUTE',m('SUBTRACT',sp.outputs[0],.5));y=sp.outputs[1];wd=m('MULTIPLY',m('SUBTRACT',1.,m('POWER',y,.8)),.40);f=m('SUBTRACT',m('ADD',wd,m('MULTIPLY',m('SUBTRACT',n.outputs[0],.52),.95)),ax);f=m('MULTIPLY',m('MULTIPLY',f,5.,True),m('MULTIPLY',y,14.,True))
    r=N.new('ShaderNodeValToRGB');e=r.color_ramp.elements;e[0].color=(.7,.06,.005,1);e[1].color=(1,.75,.3,1);e[1].position=.9;q=e.new(.4);q.color=(1,.26,.03,1);L.new(f,r.inputs[0]);em=N.new('ShaderNodeEmission');L.new(r.outputs[0],em.inputs[0]);em.inputs[1].default_value=9;t=N.new('ShaderNodeBsdfTransparent');ms=N.new('ShaderNodeMixShader');L.new(f,ms.inputs[0]);L.new(t.outputs[0],ms.inputs[1]);L.new(em.outputs[0],ms.inputs[2]);L.new(ms.outputs[0],out.inputs[0])
    w=h*.8;o=newobj('flame',[(-w/2,0,0),(w/2,0,0),(w/2,0,h),(-w/2,0,h)],[(0,1,2,3)],[M]);o.location=P;o.visible_shadow=False;o.visible_diffuse=False
    # generated coords on a flat y-plane: map z to y
    cb=N.new('ShaderNodeCombineXYZ');L.new(sp.outputs[0],cb.inputs[0]);L.new(sp.outputs[2],cb.inputs[1]);L.new(cb.outputs[0],mp.inputs[0])
    for l in list(T.links):
        if l.from_socket==sp.outputs[1]: d=l.to_socket;L.new(sp.outputs[2],d)
    return o,mp.inputs['Location'],n.inputs['W']
# ---------- ibex
class Ibex:
    def __init__(s,size=1.,horn=1.,beard=True,dark=0.,seed=0,headdown=0.):
        from skimage.measure import marching_cubes
        d=.014;X,Y,Z=np.meshgrid(np.arange(-.72,1.0,d),np.arange(-.26,.27,d),np.arange(0,1.42,d),indexing='ij');P=np.stack([X,Y,Z],-1);D=None;hd=headdown
        def add(q,k=.05):
            nonlocal D
            if D is None: D=q;return
            h=np.clip(.5+.5*(D-q)/k,0,1);D=D*(1-h)+q*h-k*h*(1-h)
        def el(c,r): r=np.array(r);q=(P-np.array(c))/r;L=np.linalg.norm(q,axis=-1);return (L-1)*r.min()
        def cap(a,b,r1,r2):
            a,b=np.array(a,float),np.array(b,float);ab=b-a;t=np.clip(((P-a)@ab)/(ab@ab),0,1);return np.linalg.norm(P-a-t[...,None]*ab,axis=-1)-(r1+(r2-r1)*t)
        add(el((.26,0,.80),(.25,.155,.235)));add(el((-.02,0,.77),(.36,.165,.20)),.09);add(el((-.34,0,.81),(.215,.15,.20)),.09)
        self_n=(.60,0,1.17-hd*.35);hh=(.63,0,1.235-hd*.42);no=(.87,0,1.09-hd*.5);s.hh=np.array(hh)
        add(cap((.36,0,.90),self_n,.155,.085),.09);add(cap(hh,no,.078,.036),.04);add(cap((.60,0,1.20-hd*.4),(.78,0,1.08-hd*.5),.06,.035),.04)
        for sg in(1,-1):
            add(cap((.33,sg*.085,.70),(.335,sg*.09,.40),.085,.040),.05);add(cap((.335,sg*.09,.40),(.345,sg*.09,.07),.034,.024),.02);add(cap((.345,sg*.09,.06),(.375,sg*.09,.022),.030,.032),.01)
            add(cap((-.36,sg*.085,.74),(-.29,sg*.095,.50),.125,.065),.06);add(cap((-.29,sg*.095,.50),(-.45,sg*.095,.36),.056,.032),.03);add(cap((-.45,sg*.095,.36),(-.42,sg*.095,.07),.030,.024),.02);add(cap((-.42,sg*.095,.06),(-.39,sg*.095,.022),.030,.032),.01)
            add(cap((.585,sg*.06,1.25-hd*.42),(.52,sg*.17,1.27-hd*.42),.026,.012),.02)
        add(cap((-.52,0,.90),(-.60,0,.84),.032,.018),.03)
        if beard: add(cap((.78,0,1.05-hd*.5),(.75,0,.90-hd*.5),.030,.008),.02)
        V,F,_,_=marching_cubes(D,0,spacing=(d,)*3);V+=[-.72,-.26,0];rs=np.random.RandomState(seed)
        z=V[:,2:3];base=V3(.25,.155,.08)*(1-dark)+V3(.085,.055,.035)*dark;C=np.tile(base,(len(V),1));C=np.where((z<.60)&(np.abs(V[:,1:2])<.13)&(z>.5),C*1.3,C);C=C*(1-ss(.42,.30,z)*.62);C=np.where((z>.97)&(V[:,:1]<.2),C*.6,C)
        C*=(1+.25*fbm(V[:,0]*9,V[:,2]*9+V[:,1]*6,4,seed))[:,None];C=np.where((V[:,:1]>.72)&(np.abs(z-(1.13-hd*.5))<.05),C*.6,C)
        m=mat('fur',vcol=True,rough=.95,bump=(120,.55,'n'),sheen=.15);s.V=V;s.o=[(newobj('ibex',V*size,F,[m],{'Col':('c',C)}),V)]
        hm=mat('horn',(.10,.078,.055),.6,bump=(60,.5,'n'));em=mat('ieye',(.01,.006,.003),.1)
        for sg in(1,-1):
            n=110;t=np.linspace(0,1,n);a=np.radians(12+t*(95+45*horn));R=.40*horn;c0=np.array(hh)+[.0,0,.055];cx=c0[0]-R*cos(radians(12));cz=c0[2]-R*sin(radians(12));c=np.c_[cx+R*np.cos(a),sg*(.036+.15*horn*t**1.3),cz+R*np.sin(a)]
            r=(.043*(1-t)**.75+.006)*(.6+.4*horn)*(1+.17*np.abs(np.sin(t*pi*15))**3*(1-t));T=nrm(np.gradient(c,axis=0));A=nrm(np.cross(T,V3(0,1,0)));B=np.cross(T,A);th=np.linspace(0,2*pi,12,False);H_=(c[:,None]+r[:,None,None]*(A[:,None]*np.cos(th)[None,:,None]+.72*B[:,None]*np.sin(th)[None,:,None])).reshape(-1,3);s.o.append((newobj('horn',H_*size,gf(n,12,True),[hm]),H_))
            E,Ff=ico(2);E=E*.013+[.70,sg*.052,1.215-hd*.44];s.o.append((newobj('ieye',E*size,Ff,[em]),E))
        s.size=size
    def pose(s,loc,yaw,ph=None,amp=.42,nod=0,pitch=0):
        R=rot((0,0,1),yaw)@rot((0,1,0),-pitch)
        for o,V in s.o:
            Q=V.copy()
            if ph is not None and o.name.startswith('ibex'):
                for i,(fx,sg) in enumerate(((.34,1),(.34,-1),(-.33,1),(-.33,-1))):
                    p=ph+[0,pi,pi*1.3,pi*.3][i];an=amp*sin(p);kn=amp*1.5*max(0,cos(p));m=ss(.66,.50,V[:,2])*(V[:,1]*sg>0)*(np.abs(V[:,0]-fx)<.26)
                    kz=.40;q=Q-[fx,0,0];low=ss(kz+.06,kz-.06,V[:,2]);dz=q[:,2]-kz;kb=kn*low;q[:,0]=q[:,0]-np.sin(kb)*(-dz);q[:,2]=kz+np.where(low>0,dz*np.cos(kb),dz);z0=.66;dz=q[:,2]-z0;qx=q[:,0]*cos(an)-dz*sin(an)*1.;qz=z0+q[:,0]*sin(an)*.3+dz*cos(an);q[:,0]=qx;q[:,2]=qz;Q=Q*(1-m[:,None])+(q+[fx,0,0])*m[:,None]
            if nod:
                w=ss(.30,.60,V[:,0]) if o.name.startswith('ibex') else np.ones(len(V));w=w*ss(.75,.95,V[:,2]);r=rot((0,1,0),nod);Q=Q*(1-w[:,None])+((Q-[.38,0,.92])@r.T+[.38,0,.92])*w[:,None]
            setv(o,Q*s.size@R.T+loc)
