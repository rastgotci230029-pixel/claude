"""Modern apartment at night; the old klash in a wooden box frame."""
from human import *; import klash; from mats import *
C=np.array([.06,0,1.50]); FW,FH=.40,.50
def box(a,b): 
    (x0,y0,z0),(x1,y1,z1)=a,b; V=[(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0),(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)]; return np.array(V,float),np.array([[0,3,2,1],[4,5,6,7],[0,1,5,4],[1,2,6,5],[2,3,7,6],[3,0,4,7]])
def rbox(name,a,b,m,r=.004,seg=3):
    V,F=box(a,b); o=mesh(name,V,F,[m],smooth=False); x=o.modifiers.new('B','BEVEL'); x.width=r; x.segments=seg; o.modifiers.new('W','WEIGHTED_NORMAL'); return o
def room(s,frames):
    rng=np.random.default_rng(11)
    # wall with soft roller texture, ends at a corner; window bay beyond
    m,n=mat('Paint'); ob=n.coord('Object'); a=n.noise(420,ob,4,.6); b=n.noise(3,ob,4); 
    for k,v in{'Base Color':n.mix(b,(.235,.205,.175,1),(.29,.255,.215,1)),'Roughness':.72,'Normal':n.bump(n.math('ADD',a,n.math('MULTIPLY',n.noise(110,ob,3),1.2)),.28,.0012)}.items(): n.set(n.b,k,v)
    rbox('Wall',(-.265,0,-.2),(3,.16,3.2),m,.006)
    fl=wood_mat('Floor',(.05,.028,.016),(.18,.11,.065),1,1.,.35); rbox('FloorB',(-4,-4,-.05),(3,2.2,0),fl,.002)
    rbox('Ceil',(-4,-4,2.75),(3,2.2,2.9),m,.002)
    dk=metal_mat('WinFrame',(.05,.05,.055),.4,.2)
    for x in(-2.2,-1.25,-.30): rbox('Mull',(x-.025,1.9,0),(x+.025,1.97,2.75),dk,.003)
    rbox('Sill',(-4,1.88,0),(0,1.98,.12),dk,.003); rbox('Trans',(-4,1.9,2.6),(0,1.97,2.75),dk,.003)
    mesh('Glass',[(-4,1.93,0),(0,1.93,0),(0,1.93,2.75),(-4,1.93,2.75)],np.array([[0,1,2,3]]),[glass_mat('Pane',(.93,.96,1.),.0)],smooth=False)
    # sheer curtain fold beside the bay
    u=np.linspace(0,1,160); z=np.linspace(.02,2.7,12); U,Z=np.meshgrid(u,z,indexing='ij'); P=np.stack([-.62+.30*U,1.74+.035*np.sin(U*58)+.012*np.sin(U*131+Z),Z],-1); V,F,uv=grid(P); cm=bpy.data.materials.new('Sheer'); cm.use_nodes=True; q=NT(cm.node_tree); q.n.clear(); o_=q.new('ShaderNodeOutputMaterial'); t=q.new('ShaderNodeBsdfTransparent'); d=q.new('ShaderNodeBsdfDiffuse',i={0:(.55,.50,.44,1)}); x=q.new('ShaderNodeMixShader',i={0:.62}); q.l.new(t.outputs[0],x.inputs[1]); q.l.new(d.outputs[0],x.inputs[2]); q.l.new(x.outputs[0],o_.inputs[0]); mesh('Curtain',V,F,[cm],uv=uv)
    city(s,rng)
    # sideboard with books, bowl, lamp
    wd=wood_mat('Walnut',(.045,.022,.011),(.20,.105,.052),0,1.2,.34); rbox('Sideboard',(-.20,-.42,.05),(1.7,-.02,.86),wd,.006); 
    cols=[(.18,.05,.03),(.05,.09,.10),(.32,.25,.15),(.10,.06,.05)]; zz=.86
    for i,cx_ in enumerate(cols):
        hb=[.028,.022,.034,.018][i]; w=[.24,.22,.20,.17][i]; r=rng.normal(0,.06); bm=cloth=klash.cloth_layer_mat(f'Book{i}',cx_); pg=klash.cloth_layer_mat(f'Pg{i}',(.55,.48,.36))
        o=rbox('BookC',(-w/2,-.085,0),(w/2,.085,hb),bm,.003); o2=rbox('BookP',(-w/2+.004,-.0865,.003),(w/2+.0008,.081,hb-.003),pg,.001)
        for t_ in(o,o2): t_.location=(-.055,-.20,zz); t_.rotation_euler=(0,0,r)
        zz+=hb+.0005
    lathe('Bowl',[(0,.0),(.03,0),(.034,.004),(.05,.02),(.066,.045),(.070,.058),(.066,.058),(.060,.045),(.04,.018),(0,.010)],leather_c(),(-.05,-.20,zz))
    lm=metal_mat('LampM',(.55,.38,.18),.25,.3); lathe('TLbase',[(0,0),(.07,0),(.07,.012),(.012,.02),(.008,.30),(0,.30)],lm,(.50,-.22,.86))
    sh=bpy.data.materials.new('Shade'); sh.use_nodes=True; q=NT(sh.node_tree); q.n.clear(); o_=q.new('ShaderNodeOutputMaterial'); uv=q.coord('UV'); w1=q.noise(1.,q.map(uv,(900,40,1)),2); w2=q.noise(1.,q.map(uv,(60,500,1)),2); e=q.new('ShaderNodeEmission',i={0:q.mix(q.math('MULTIPLY',w1,w2),(1,.50,.20,1),(1,.72,.42,1)),1:3.2}); q.l.new(e.outputs[0],o_.inputs[0]); lathe('Shade',[(.13,.26),(.095,.46)],sh,(.50,-.22,.86))
    l=bpy.data.lights.new('TL','POINT'); l.energy=9; l.color=(1,.62,.32); l.shadow_soft_size=.09; o=bpy.data.objects.new('TL',l); s.collection.objects.link(o); o.location=(.50,-.30,1.34)
    # box frame
    oak=[wood_mat('OakH',(.050,.024,.012),(.21,.115,.056),0,1.6,.42),wood_mat('OakV',(.050,.024,.012),(.21,.115,.056),2,1.6,.42)]
    prof=[(0,0),(0,-.074),(.004,-.078),(.018,-.078),(.024,-.074),(.024,-.012),(.024,0)]
    for side in range(4):
        L_=FW if side%2==0 else FH; pts=[]
        for e in(-1,1): pts.append([(e*(L_/2-ins),y_,ins) for ins,y_ in prof])
        P=np.array(pts,float); P=np.stack([P[0]*(1-t)+P[1]*t for t in np.linspace(0,1,24)]); other=(FH if side%2==0 else FW)/2; X=np.stack([P[...,0],P[...,1],-(other-P[...,2])],-1); a_=side*math.pi/2; R=rot([0,-1,0],a_); V=(X.reshape(-1,3)@R.T)+C; _,F,uv=grid(P); o=mesh('Frame',V,F,[oak[side%2]],uv=uv,smooth=False)
    # backing: grandfather's shal cloth
    bk=shal_mat('BackShal',(.040,.030,.024),(.105,.080,.055),(.018,.013,.011),.011); g=np.meshgrid(np.linspace(-FW/2+.02,FW/2-.02,60),np.linspace(-FH/2+.02,FH/2-.02,70),indexing='ij'); Y=-.006+.0016*np.sin(g[0]*70+2*np.sin(g[1]*11))*np.sin(g[1]*9+1); V,F,uv=grid(np.stack([g[0],Y,g[1]],-1)+C); mesh('Backing',V,F,[bk],uv=uv*[FW,FH])
    # the pair, hung by the heel loops
    k=klash.build('KlashOld','old',fuzz=16000,flex=False,seg=7,ns=7); fz=bpy.data.objects['KlashOld_fuzz']; k2=bpy.data.objects.new('KlashOldR',k.data); s.collection.objects.link(k2); f2=bpy.data.objects.new('fz2',fz.data); s.collection.objects.link(f2); f2.parent=k2; f2.matrix_parent_inverse=Matrix.Identity(4)
    br=metal_mat('Nail',(.72,.48,.2),.3,.5); objs=[]
    for i,(o,sx,x,rz,yaw) in enumerate(((k2,-1,-.078,.05,.14),(k,1,.080,-.06,-.12))):
        piv=C+np.array([x,-.092,.172 if i==0 else .180]); e=bpy.data.objects.new(f'Hang{i}',None); s.collection.objects.link(e); e.location=piv; e.rotation_euler=(0,rz,0); objs.append(e); o.parent=e
        # shoe local: +y(toe)->down, +z(top)->out of the wall(-y)
        B=Matrix(((1,0,0),(0,0,-1),(0,-1,0))).to_4x4(); B=Matrix(((1,0,0,0),(0,0,-1,0),(0,-1,0,0),(0,0,0,1)))
        lp=Vector((0,-.0235,klash.Z0+.0665)); M=Matrix.Rotation(yaw,4,'Z')@B@Matrix.Scale(sx,4,(1,0,0)); o.matrix_local=Matrix.Translation(-(M@lp))@M
        V,F,U=tube(np.array([[0,.086,-.0015],[0,.0,-.0005],[0,-.006,.0005],[0,-.0095,.004]])+piv,[.0019,.0019,.0020,.0034],14); mesh('Nail',V,F,[br])
    return objs
def leather_c(): return plaster_mat('Ceramic',(.12,.16,.17),6.,.25)
def lathe(name,pts,m,loc):
    pts=np.array(pts,float); a=np.linspace(0,2*np.pi,64,endpoint=False); P=np.stack([pts[None,:,0]*np.cos(a)[:,None],pts[None,:,0]*np.sin(a)[:,None],np.broadcast_to(pts[None,:,1],(64,len(pts)))],-1)+np.array(loc); V,F,U=grid(P,True); return mesh(name,V,F,[m],uv=U)
def city(s,rng):
    """buildings with lit windows far below/away; every window is geometry so it blooms into real lens bokeh"""
    bm,n=mat('Bldg'); n.set(n.b,'Base Color',(.02,.025,.035)); n.set(n.b,'Emission Color',(.010,.016,.032)); n.set(n.b,'Emission Strength',1.)
    ems=[emis(f'Win{i}',c+(1,),st) for i,(c,st) in enumerate([((1,.55,.20),44),((1,.76,.48),36),((.70,.84,1),26),((1,.38,.10),60),((1,.10,.05),60)])]
    for m in ems+[bm]: m.cycles.emission_sampling='NONE'
    g=Geo(); w=Geo()
    for i in range(420):
        y=130*(1+5*rng.random()**1.6); x=rng.uniform(-.75,.02)*y; wd=rng.uniform(12,30); h=rng.uniform(22,75)+(rng.random()<.12)*50; base=-60; V,F=box((x-wd/2,y,base),(x+wd/2,y+wd,base+h)); g.add(V,F,0)
        nx,nz=int(wd/3.2),int(h/3.4); q=rng.random((nx,nz))<rng.uniform(.15,.5); ii,jj=np.nonzero(q); k=len(ii)
        if not k: continue
        px=x-wd/2+1.6+ii*3.2; pz=base+2+jj*3.4; sz=.25+.0011*y; V=np.stack([np.stack([px+a*sz,np.full(k,y-.1),pz+b*sz],-1) for a,b in((-1,-1),(1,-1),(1,1),(-1,1))],1).reshape(-1,3); F=np.arange(4*k).reshape(-1,4); c=rng.choice(4,k,p=[.42,.33,.15,.10]); 
        w.V.append(V); w.F.append(F+w.n); w.M.append(c); w.U.append(np.zeros((4*k,2))); w.A.append(np.zeros(4*k)); w.n+=4*k
    for i in range(1100):   # street lights / traffic
        y=rng.uniform(90,700); x=rng.uniform(-.75,.02)*y; z=-60+rng.uniform(4,9); sz=.25+.0012*y; V=np.array([(x-sz,y,z-sz),(x+sz,y,z-sz),(x+sz,y,z+sz),(x-sz,y,z+sz)]); w.add(V,[[0,1,2,3]],int(rng.choice([3,0,4],p=[.6,.28,.12])))
    g.build('City',[bm],smooth=False); w.build('CityLights',ems,smooth=False)
def lights(s):
    w=bpy.data.worlds.new('W'); s.world=w; w.use_nodes=True; b=w.node_tree.nodes['Background']; b.inputs[0].default_value=(.030,.045,.10,1); b.inputs[1].default_value=.8
    area(s,C+[.10,-.42,.62],C+[0,-.02,.02],.10,7.5,(1,.74,.48))          # picture light above
    area(s,(-1.5,.9,1.9),C,1.1,16,(.42,.58,1.),1.6)                        # cool city glow
    area(s,(1.2,-2.3,2.2),(0,0,1.3),1.2,14,(1,.72,.48))                 # room fill
