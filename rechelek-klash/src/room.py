"""The family's apartment today (v2): warm modern Kurdish living room at night. The worn klash hangs in a lit shadow-box; the film's own scenes are the family photographs."""
from human import *; import klash; from mats import *; from village import kilim_tex,kilim_obj,leaves,leaf_mat,pom_mat,fringe_mat
C=np.array([.06,0,1.52]); FW,FH=.42,.52
def lathe(name,pts,m,loc,n=72):
    pts=np.array(pts,float); a=np.linspace(0,2*np.pi,n,endpoint=False); P=np.stack([pts[None,:,0]*np.cos(a)[:,None],pts[None,:,0]*np.sin(a)[:,None],np.broadcast_to(pts[None,:,1],(n,len(pts)))],-1)+np.array(loc); V,F,U=grid(P,True); return mesh(name,V,F,[m],uv=U)
def fabric(name,a,b,scale=1500.,strength=.6,sheen=.35):
    m,n=mat(name); M=n.math; ob=n.coord('Object'); sp=n.new('ShaderNodeSeparateXYZ',i={0:ob}); w=M('MULTIPLY',M('SINE',M('MULTIPLY',M('ADD',sp.outputs[0],sp.outputs[1]),scale)),M('SINE',M('MULTIPLY',sp.outputs[2],scale))); f=n.noise(500,ob,4,.75); c=n.mix(M('ADD',M('MULTIPLY',f,.6),M('MULTIPLY',M('ADD',w,1.),.2)),a+(1,),b+(1,))
    for k,v in{'Base Color':c,'Roughness':.92,'Sheen Weight':sheen,'Specular IOR Level':.15,'Normal':n.bump(M('ADD',w,f),strength,.0010)}.items(): n.set(n.b,k,v)
    return m
def herringbone(name):
    """oak herringbone floor"""
    m,n=mat(name); M=n.math; ob=n.coord('Object'); sp=n.new('ShaderNodeSeparateXYZ',i={0:ob}); x,y=sp.outputs[0],sp.outputs[1]; pw=.075; col=M('FLOOR',M('DIVIDE',x,pw*5)); fx=M('MULTIPLY',M('FRACT',M('DIVIDE',x,pw*5)),5.); sg=M('SUBTRACT',M('MULTIPLY',M('MODULO',M('ABSOLUTE',col),2.),2.),1.); v=M('ADD',M('DIVIDE',y,pw),M('MULTIPLY',sg,fx)); row=M('FLOOR',M('DIVIDE',v,1.4)); fv=M('FRACT',M('DIVIDE',v,1.4)); idv=n.new('ShaderNodeCombineXYZ',i={0:col,1:row}).outputs[0]; rn=n.new('ShaderNodeTexWhiteNoise'); n.l.new(idv,rn.inputs[0]); q=n.new('ShaderNodeVectorMath',operation='ADD',i={0:n.map(ob,(18.,5.,1.),(0,0,.785)),1:n.new('ShaderNodeVectorMath',operation='SCALE',i={0:rn.outputs[1],'Scale':20.}).outputs[0]}).outputs[0]; g=n.noise(1.4,q,7,.65,.6); c=n.mix(g,(.085,.046,.024,1),(.27,.165,.090,1)); c=n.mix(M('MULTIPLY',rn.outputs[0],.45),c,(.13,.075,.042,1)); j=M('MINIMUM',n.ramp(M('MULTIPLY',M('SUBTRACT',.5,M('ABSOLUTE',M('SUBTRACT',fv,.5))),1.),[(0,0),(.025,1)]),n.ramp(M('SUBTRACT',.5,M('ABSOLUTE',M('SUBTRACT',M('DIVIDE',fx,5.),.5))),[(0,0),(.006,1)])); c=n.mix(j,(.015,.009,.006,1),c)
    for k,v_ in{'Base Color':c,'Roughness':n.ramp(g,[(.3,.24),(.7,.40)]),'Coat Weight':.25,'Coat Roughness':.18,'Normal':n.bump(M('ADD',M('MULTIPLY',g,.15),j),.4,.0012)}.items(): n.set(n.b,k,v_)
    return m
def cushion(name,m,loc,rot_,w=.48,t=.15,seed=0,uvs=1.):
    u=np.linspace(-1,1,46); X,Y=np.meshgrid(u,u,indexing='ij'); prof=((1-np.abs(X)**3.2)*(1-np.abs(Y)**3.2)).clip(0)**.52; pinch=1-.055*(np.abs(X*Y))**1.5*-1-.07*(1-np.abs(X)**2)*np.abs(Y)**6-.07*(1-np.abs(Y)**2)*np.abs(X)**6; r=np.random.default_rng(seed); wr=.010*np.sin(X*9+3*Y+seed)*np.abs(X*Y)+.006*np.sin(Y*17-X*5+seed); g=Geo()
    for s_ in(1,-1): V,F,U=grid(np.stack([X*pinch*w/2,Y*pinch*w/2,s_*(prof*t/2+wr*prof)],-1)); g.add(V,F if s_>0 else F[:,::-1],0,(U.reshape(-1,4,2) if s_>0 else U.reshape(-1,4,2)[:,::-1])*uvs)
    e=np.concatenate([np.stack([u,-np.ones(46)],1),np.stack([np.ones(46),u],1),np.stack([u[::-1],np.ones(46)],1),np.stack([-np.ones(46),u[::-1]],1)]); pi=1-.07*(1-np.minimum(np.abs(e[:,0]),np.abs(e[:,1]))**2)*1.; V,F,U=tube(np.c_[e*pi[:,None]*w/2,np.zeros(len(e))],.0055,8,True); g.add(V,F,1,U); o=g.build(name,[m,fabric('Piping'+name,(.30,.20,.10),(.52,.38,.22))]); o.location=loc; o.rotation_euler=rot_; return o
def picture(s,img_,loc,w,h,fm,tilt=0.,ry=0.):
    """framed photograph (a still from the film itself)"""
    e=bpy.data.objects.new('Pic',None); s.collection.objects.link(e); e.location=loc; e.rotation_euler=(tilt,0,ry); b=.016; P=[rbox('PF',(-w/2-b,-.012,-h/2-b),(w/2+b,.010,-h/2),fm,.003),rbox('PF',(-w/2-b,-.012,h/2),(w/2+b,.010,h/2+b),fm,.003),rbox('PF',(-w/2-b,-.012,-h/2),(-w/2,.010,h/2),fm,.003),rbox('PF',(w/2,-.012,-h/2),(w/2+b,.010,h/2),fm,.003)]; mm,n=mat('Mount'); n.set(n.b,'Base Color',(.74,.70,.62,1)); n.set(n.b,'Roughness',.9); P.append(rbox('Mt',(-w/2,-.002,-h/2),(w/2,.004,h/2),mm,.0005)); k=.80; pm,n=mat('Photo'); f=os.path.join(ROOT,img_)
    if os.path.exists(f): t=n.new('ShaderNodeTexImage',i={'Vector':n.coord('UV')}); t.image=bpy.data.images.load(f,check_existing=True); n.set(n.b,'Base Color',t.outputs[0])
    n.set(n.b,'Roughness',.35); V=np.array([(-w/2*k,-.0035,-h/2*k),(w/2*k,-.0035,-h/2*k),(w/2*k,-.0035,h/2*k),(-w/2*k,-.0035,h/2*k)]); P.append(mesh('Ph',V,np.array([[0,1,2,3]]),[pm],uv=[(0,0),(1,0),(1,1),(0,1)],smooth=False)); [setattr(p,'parent',e) for p in P]; return e
def room(s,frames,lod='hi'):
    rng=np.random.default_rng(11)
    # limewashed wall, corner, window bay
    m,n=mat('Limewash'); ob=n.coord('Object'); a=n.noise(3.2,ob,8,.62,.8); b=n.noise(260,ob,4,.6); br=n.noise(1.,n.map(ob,(5,5,42),(0,.5,0)),5,.65,.6); n.set(n.b,'Base Color',n.mix(n.ramp(n.math('ADD',n.math('MULTIPLY',a,.6),n.math('MULTIPLY',br,.4)),[(.32,0),(.68,1)]),(.235,.185,.140,1),(.345,.280,.215,1))); n.set(n.b,'Roughness',.88); n.set(n.b,'Normal',n.bump(n.math('ADD',n.math('MULTIPLY',br,1.),n.math('MULTIPLY',b,.35)),.35,.0022)); rbox('Wall',(-.30,0,-.2),(3.2,.18,3.2),m,.007)
    # fluted oak panel to the right of the frame
    oak=wood_mat('OakFlute',(.070,.036,.018),(.25,.145,.075),2,1.3,.42)
    for i in range(46): x=.72+i*.036; t=np.linspace(0,np.pi,9); P=np.stack([np.stack([np.full(9,x)-.0165*np.cos(t),-.004-.018*np.sin(t),np.full(9,z)],1) for z in(.0,2.75)]); V,F,U=grid(P); mesh('Flute',V,F[:,::-1],[oak],uv=U)
    fl=herringbone('Herringbone'); rbox('FloorB',(-5,-5,-.05),(3.2,2.3,0),fl,.002); cm_,n=mat('Ceil'); n.set(n.b,'Base Color',(.40,.36,.31,1)); n.set(n.b,'Roughness',.95); rbox('Ceil',(-5,-5,2.78),(3.2,2.3,2.95),cm_,.002)
    sk_,n=mat('Skirting'); n.set(n.b,'Base Color',(.12,.085,.06,1)); n.set(n.b,'Roughness',.5); rbox('Skirt',(-.31,-.016,0),(.71,.002,.11),sk_,.004)
    # LED cove line washing the wall from above
    cove=emis('Cove',(1,.58,.28,1),7.); rbox('CoveL',(-.28,-.10,2.735),(3.1,-.085,2.75),cove,.001,1); rbox('CoveB',(-.30,-.16,2.70),(3.2,-.11,2.78),cm_,.004)
    dk=metal_mat('WinFrame',(.05,.045,.04),.4,.2)
    for x in(-3.3,-2.3,-1.30,-.34): rbox('Mull',(x-.022,2.0,0),(x+.022,2.07,2.78),dk,.003)
    rbox('Sill',(-5,1.98,0),(0,2.08,.10),dk,.003); rbox('Trans',(-5,2.0,2.66),(0,2.07,2.78),dk,.003); mesh('Glass',[(-5,2.03,0),(0,2.03,0),(0,2.03,2.78),(-5,2.03,2.78)],np.array([[0,1,2,3]]),[glass_mat('Pane',(.94,.965,1.),.0)],smooth=False)
    # linen curtain, full height
    u=np.linspace(0,1,260); z=np.linspace(.015,2.74,20); U,Z=np.meshgrid(u,z,indexing='ij'); P=np.stack([-.72+.40*U,1.84+.045*np.sin(U*52+.5*np.sin(Z*2))*(1-.25*Z/2.7)+.012*np.sin(U*131+Z),Z],-1); V,F,uv=grid(P); lm=bpy.data.materials.new('Linen'); lm.use_nodes=True; q=NT(lm.node_tree); q.n.clear(); o_=q.new('ShaderNodeOutputMaterial'); w_=q.noise(1.,q.map(q.coord('UV'),(900,60,1)),3); cc=q.mix(w_,(.44,.36,.27,1),(.66,.57,.45,1)); d=q.new('ShaderNodeBsdfDiffuse',i={0:cc}); t=q.new('ShaderNodeBsdfTranslucent',i={0:cc}); x=q.new('ShaderNodeMixShader',i={0:.4}); q.l.new(d.outputs[0],x.inputs[1]); q.l.new(t.outputs[0],x.inputs[2]); q.l.new(x.outputs[0],o_.inputs[0]); mesh('Curtain',V,F,[lm],uv=uv)
    city(s,rng)
    # low walnut sideboard with reeded doors and brass pulls
    wd=wood_mat('Walnut',(.040,.020,.010),(.185,.098,.048),0,1.2,.32); rbox('SBtop',(-.24,-.46,.80),(2.0,-.03,.835),wd,.006); rbox('SBbody',(-.22,-.43,.14),(1.98,-.03,.80),wd,.004); br=metal_mat('Brass',(.80,.56,.24),.20,.35)
    for i in range(119): x=-.205+i*.0182; t=np.linspace(0,np.pi,7); V,F,U=grid(np.stack([np.stack([np.full(7,x+.008)-.0085*np.cos(t),-.431-.010*np.sin(t),np.full(7,z)],1) for z in(.17,.775)])); mesh('Reed',V,F[:,::-1],[wd],uv=U)
    for x in(.32,.36): V,F,U=tube(np.array([[x,-.452,.42],[x,-.456,.43],[x,-.456,.55],[x,-.452,.56]]),.0045,10); mesh('Pull',V,F,[br])
    for x in(-.17,1.92): 
        for y in(-.40,-.07): V,F,U=tube(np.array([[x,y,.14],[x,y,.0]]),[.012,.008],12); mesh('LegS',V,F,[br])
    z0=.835
    # tea tray: two istikan glasses, saucers, sugar
    tg=glass_mat('TeaGlass',(1,.985,.96),.02); tea=bpy.data.materials.new('Tea'); tea.use_nodes=True; q=NT(tea.node_tree); q.n.clear(); o_=q.new('ShaderNodeOutputMaterial'); b=q.new('ShaderNodeBsdfPrincipled',i={'Base Color':(.42,.085,.012,1),'Roughness':.05,'Transmission Weight':.55}); q.l.new(b.outputs[0],o_.inputs[0]); por=plaster_mat('Porcelain',(.78,.75,.70),9.,.05); gd=metal_mat('GoldRim',(.90,.62,.24),.15,.2); lathe('Tray',[(0,0),(.150,0),(.160,.004),(.166,.016),(.162,.017),(.154,.007),(0,.005)],br,(.33,-.27,z0))
    for (x,y) in((.275,-.30),(.385,-.245)):
        lathe('Saucer',[(0,.0),(.026,0),(.050,.008),(.056,.012),(.050,.0105),(.024,.004),(0,.004)],por,(x,y,z0+.005)); lathe('SRim',[(.0545,.0112),(.0565,.0125),(.0545,.0128)],gd,(x,y,z0+.005)); lathe('Istikan',[(0,.002),(.019,.002),(.0215,.006),(.0205,.022),(.0165,.040),(.0190,.060),(.0250,.080),(.0262,.084),(.0252,.084),(.0178,.060),(.0152,.040),(.0190,.022),(.0,.008)],tg,(x,y,z0+.010)); lathe('TeaL',[(0,.009),(.0182,.010),(.0184,.022),(.0148,.040),(.0172,.058),(.0205,.069),(0,.069)],tea,(x,y,z0+.010)); lathe('GRim',[(.0255,.0835),(.0268,.0845),(.0255,.0852)],gd,(x,y,z0+.010)); V,F,U=tube(np.array([[x+.030,y-.028,z0+.020],[x+.042,y+.012,z0+.0215],[x+.044,y+.036,z0+.021]]),[.0042,.0016,.0018],8); mesh('Spoon',V,F,[br])
    # bowl of pomegranates
    pm=pom_mat(); lathe('Bowl',[(0,.0),(.050,0),(.054,.006),(.085,.026),(.118,.062),(.126,.082),(.121,.082),(.112,.062),(.078,.029),(0,.016)],plaster_mat('BowlC',(.075,.12,.13),6.,.25),(-.055,-.245,z0)); g=Geo()
    for i,(x,y,z,r) in enumerate(((-.095,-.27,.085,.044),(-.015,-.262,.083,.043),(-.052,-.190,.086,.045),(-.050,-.250,.150,.042))): c=np.array([x,y,z0+z]); a=np.linspace(0,np.pi,26); X=np.stack([np.stack([c[0]+r*np.sin(a)*np.cos(k)*(1+.025*np.cos(6*k)),c[1]+r*np.sin(a)*np.sin(k)*(1+.025*np.cos(6*k)),c[2]+r*.95*np.cos(a)],1) for k in np.linspace(0,2*np.pi,36,endpoint=False)]); V,F,U=grid(X,True); g.add(V,F,0,U,rng.random()); up=np.array([.35*(-1)**i,-.5,.75]); up/=np.linalg.norm(up); q=Vector(up).to_track_quat('Z','Y').to_matrix(); X=np.stack([np.array([[.011*np.cos(k),.011*np.sin(k),r*.90],[(.012+.006*(j%2))*np.cos(k),(.012+.006*(j%2))*np.sin(k),r+.016]])@np.array(q).T+c for j,k in enumerate(np.linspace(0,2*np.pi,12,endpoint=False))]); V,F,U=grid(X,True); g.add(V,F,0,U,.15)
    g.build('Poms',[pm])
    # books + a small kilim runner under the tray
    zz=z0; cols=[(.17,.045,.028),(.045,.085,.095),(.32,.24,.14)]
    for i,c_ in enumerate(cols): hb=[.030,.024,.034][i]; w=[.25,.23,.20][i]; r=rng.normal(0,.07); bm=klash.cloth_layer_mat(f'Book{i}',c_); pg=klash.cloth_layer_mat(f'Pg{i}',(.58,.51,.39)); o=rbox('BookC',(-w/2,-.085,0),(w/2,.085,hb),bm,.003); o2=rbox('BookP',(-w/2+.004,-.0865,.003),(w/2+.0008,.081,hb-.003),pg,.001); [setattr(t_,'location',(.80,-.17,zz)) or setattr(t_,'rotation_euler',(0,0,r)) for t_ in(o,o2)]; zz+=hb+.0005
    # family photographs: the grandfather on the mountain path, the father dancing
    bf=metal_mat('PhFrame',(.66,.45,.20),.25,.4); wf=wood_mat('PhWood',(.05,.026,.013),(.20,.115,.058),2,2.,.4); picture(s,'assets/photo_grandfather.png',(.565,-.085,z0+.150),.185,.255,wf,-.16,-.12); picture(s,'assets/photo_wedding.png',(.800,-.135,z0+.0885+.112),.135,.185,bf,-.16,-.26)
    # arched table lamp with linen shade
    lathe('TLbase',[(0,0),(.085,0),(.088,.010),(.070,.022),(.026,.035),(.017,.06),(.022,.12),(.040,.17),(.050,.22),(.040,.275),(.018,.31),(.012,.34),(0,.34)],plaster_mat('LampCer',(.42,.34,.25),7.,.3),(1.16,-.24,z0)); sh=bpy.data.materials.new('Shade'); sh.use_nodes=True; q=NT(sh.node_tree); q.n.clear(); o_=q.new('ShaderNodeOutputMaterial'); uv=q.coord('UV'); w1=q.noise(1.,q.map(uv,(900,40,1)),2); w2=q.noise(1.,q.map(uv,(60,500,1)),2); vv=q.new('ShaderNodeSeparateXYZ',i={0:uv}).outputs[1]; gr=q.ramp(vv,[(0,.55),(.45,1.),(1,.5)]); e=q.new('ShaderNodeEmission',i={0:q.mix(q.math('MULTIPLY',w1,w2),(1,.48,.19,1),(1,.70,.40,1)),1:q.math('MULTIPLY',gr,3.4)}); q.l.new(e.outputs[0],o_.inputs[0]); lathe('ShadeL',[(.150,.33),(.112,.55)],sh,(1.16,-.24,z0)); l=bpy.data.lights.new('TL','POINT'); l.energy=12; l.color=(1,.60,.30); l.shadow_soft_size=.10; o=bpy.data.objects.new('TL',l); s.collection.objects.link(o); o.location=(1.16,-.34,z0+.52)
    # floor lamp between the window and the sofa
    fx,fy=-1.52,1.30; lathe('FLbase',[(0,0),(.13,0),(.135,.012),(.02,.022),(.0095,.05),(.0095,1.42),(0,1.42)],br,(fx,fy,0),40); s2=sh.copy(); lathe('FLshade',[(.20,1.30),(.155,1.62)],s2,(fx,fy,0)); l=bpy.data.lights.new('FL','POINT'); l.energy=16; l.color=(1,.58,.28); l.shadow_soft_size=.12; o=bpy.data.objects.new('FL',l); s.collection.objects.link(o); o.location=(fx,fy-.02,1.72); l2=l.copy(); l2.energy=9; o=bpy.data.objects.new('FL2',l2); s.collection.objects.link(o); o.location=(fx+.02,fy-.05,1.22)
    # olive tree by the window
    tc=plaster_mat('Terracotta',(.36,.17,.095),5.,.4); lathe('Pot',[(0,0),(.15,0),(.165,.03),(.205,.36),(.225,.40),(.225,.43),(.205,.43),(.195,.39),(0,.37)],tc,(-.92,1.18,0)); bk=wood_mat('OliveBark',(.055,.042,.03),(.18,.145,.105),2,2.,.8); r2=np.random.default_rng(6); g=Geo(); tips=[]
    def br_(p,d,L_,r,lev):
        u=np.linspace(0,1,7)[:,None]; P=p+d*L_*u+r2.normal(0,.2,3)*L_*.35*u**2; V,F,U=tube(P,r*np.linspace(1,.65,7),8); g.add(V,F,0,U); 
        if lev>=3: tips.append(P[-1]); tips.append(P[4]); return
        for _ in range(3): a=d+r2.normal(0,.6,3)+[0,0,.15]; a/=np.linalg.norm(a); br_(P[-1] if r2.random()<.7 else P[5],a,L_*r2.uniform(.6,.8),r*.6,lev+1)
    br_(np.array([-.92,1.18,.38]),np.array([.08,0,1.]),.62,.020,0); g.build('OliveW',[bk]); T_=np.array(tips); leaves('OliveL',T_,np.full(len(T_),.12),5200,leaf_mat('OliveLeaf',(.060,.082,.040),(.21,.24,.15),.3),4,.021)
    # sofa corner with kilim cushions and throw, and the rug
    bc=fabric('Boucle',(.40,.33,.25),(.62,.54,.43),900.,.9); rbox('SofaB',(-2.75,-1.70,.14),(-1.02,-.72,.42),bc,.05,5); rbox('SofaS',(-2.62,-1.74,.40),(-1.10,-.86,.58),bc,.07,6); rbox('SofaBk',(-2.75,-.92,.36),(-1.02,-.66,.92),bc,.09,6); rbox('SofaA',(-1.24,-1.72,.36),(-.98,-.70,.70),bc,.08,6)
    kt=kilim_tex('KilimTex'); cushion('CushK',kt,(-1.52,-1.04,.80),(math.radians(68),.05,.20),.50,.16,1,.62); cushion('CushR',fabric('RustVelvet',(.20,.045,.018),(.36,.10,.042),2000.,.3,.9),(-1.95,-1.06,.79),(math.radians(70),-.06,-.12),.48,.16,2); kilim_obj('Rug',1.9,2.9,(-.75,-1.55,.0),.10,kt,3,.0025)
    lathe('CTop',[(0,0),(.36,0),(.37,.012),(.36,.026),(0,.026)],wd,(-.62,-1.75,.36)); lathe('CLeg',[(.0,0),(.14,0),(.15,.02),(.05,.06),(.045,.34),(.12,.36),(0,.36)],wd,(-.62,-1.75,0))
    objs=klash_frame(s,lod); picture_light(s,br); return objs
def picture_light(s,br):
    """slim brass picture light over the frame"""
    z=C[2]+FH/2+.075; V,F,U=tube(np.array([[C[0],-.0,z-.02],[C[0],-.05,z+.022],[C[0],-.12,z+.030],[C[0],-.165,z+.018]]),.0055,12); mesh('PLarm',V,F,[br]); V,F,U=tube(np.array([[C[0]-.15,-.170,z+.012],[C[0]-.149,-.170,z+.012],[C[0]+.149,-.170,z+.012],[C[0]+.15,-.170,z+.012]]),[.004,.0125,.0125,.004],20); mesh('PLtube',V,F,[br]); lathe('PLrose',[(0,0),(.022,0),(.022,.006),(0,.008)],br,(C[0],0,z-.02)).rotation_euler=(0,0,0); rbox('PLglow',(C[0]-.135,-.176,z-.0015),(C[0]+.135,-.164,z+.0005),emis('PLe',(1,.70,.40,1),24),.0002,1); area(s,(C[0],-.172,z-.004),(C[0],-.055,C[2]-.05),.26,4.6,(1,.72,.44),.014)
def klash_frame(s,lod):
    oak=[wood_mat('FrH',(.042,.021,.010),(.185,.10,.049),0,1.8,.36),wood_mat('FrV',(.042,.021,.010),(.185,.10,.049),2,1.8,.36)]; br=bpy.data.materials['Brass']; D=.082
    prof=[(0,0),(0,-D+.004),(.003,-D),(.010,-D-.003),(.019,-D-.001),(.023,-D+.006),(.026,-D+.007),(.028,-D+.012),(.028,-.012),(.028,0)]
    for side in range(4):
        L_=FW if side%2==0 else FH; P=np.array([[(e*(L_/2-ins),y_,ins) for ins,y_ in prof] for e in(-1,1)],float); P=np.stack([P[0]*(1-t)+P[1]*t for t in np.linspace(0,1,30)]); oth=(FH if side%2==0 else FW)/2; X=np.stack([P[...,0],P[...,1],-(oth-P[...,2])],-1); R=rot([0,-1,0],side*math.pi/2); V=(X.reshape(-1,3)@R.T)+C; _,F,uv=grid(P); mesh('Frame',V,F,[oak[side%2]],uv=uv,smooth=False)
        # thin brass fillet inside the frame
        o2=oth-.031; l2=L_/2-.031; Q=np.array([[-l2,-D+.013,-o2],[l2,-D+.013,-o2]])@R.T+C; V,F,U=tube(np.linspace(Q[0],Q[1],4),.0016,8); mesh('Fillet',V,F,[br])
    bk=shal_mat('BackShal',(.034,.027,.022),(.092,.072,.050),(.015,.012,.010),.0085); g=np.meshgrid(np.linspace(-FW/2+.02,FW/2-.02,90),np.linspace(-FH/2+.02,FH/2-.02,110),indexing='ij'); Y=-.006+.0014*np.sin(g[0]*70+2*np.sin(g[1]*11))*np.sin(g[1]*9+1)+.0008*np.sin(g[0]*31-g[1]*47); V,F,uv=grid(np.stack([g[0],Y,g[1]],-1)+C); mesh('Backing',V,F,[bk],uv=uv*[FW,FH])
    # brass name plate
    rbox('Plate',(C[0]-.052,-.0125,C[2]-FH/2+.050),(C[0]+.052,-.0085,C[2]-FH/2+.074),br,.001,2); pp=plate_text()
    if pp: im=bpy.data.images.load(pp,check_existing=True); m_=bpy.data.materials.new('PlateT'); m_.use_nodes=True; n=NT(m_.node_tree); n.b=[q for q in n.n if q.type=='BSDF_PRINCIPLED'][0]; t=n.new('ShaderNodeTexImage',i={'Vector':n.coord('UV')}); t.image=im; n.set(n.b,'Base Color',(.035,.022,.010,1)); n.set(n.b,'Alpha',t.outputs[1]); mesh('PlateTx',np.array([(-.050,-.0129,-.011),(.050,-.0129,-.011),(.050,-.0129,.011),(-.050,-.0129,.011)])+[C[0],0,C[2]-FH/2+.062],np.array([[0,1,2,3]]),[m_],uv=[(0,0),(1,0),(1,1),(0,1)],smooth=False)
    k=klash.build('KlashOld','old',fuzz=30000 if lod=='hi' else 0,flex=False,lod=lod); fz=bpy.data.objects.get('KlashOld_fuzz'); k2=bpy.data.objects.new('KlashOldR',k.data); s.collection.objects.link(k2)
    if fz: f2=bpy.data.objects.new('fz2',fz.data); s.collection.objects.link(f2); f2.parent=k2; f2.matrix_parent_inverse=Matrix.Identity(4)
    objs=[]
    for i,(o,sx,x,rz_,yaw) in enumerate(((k2,-1,-.080,.05,.14),(k,1,.082,-.06,-.12))):
        piv=C+np.array([x,-.094,.178 if i==0 else .186]); e=bpy.data.objects.new(f'Hang{i}',None); s.collection.objects.link(e); e.location=piv; e.rotation_euler=(0,rz_,0); objs.append(e); o.parent=e; B=Matrix(((1,0,0,0),(0,0,-1,0),(0,-1,0,0),(0,0,0,1))); lp=Vector((0,-.0235,klash.Z0+.0672)); M=Matrix.Rotation(yaw,4,'Z')@B@Matrix.Scale(sx,4,(1,0,0)); o.matrix_local=Matrix.Translation(-(M@lp))@M; V,F,U=tube(np.array([[0,.088,-.0015],[0,.0,-.0005],[0,-.006,.0005],[0,-.0095,.004]])+piv,[.0019,.0019,.0020,.0036],14); mesh('Nail',V,F,[br])
    return objs
def plate_text():
    """engraved caption: 'Grandfather's klash'"""
    from PIL import Image,ImageDraw,ImageFont
    f=os.path.join(ROOT,'assets/fonts/Rabar_038.ttf'); p=os.path.join(ROOT,'work/plate.png')
    if not os.path.exists(f): return None
    T='کڵاشەکەی باپیرە'; im=Image.new('L',(1000,220),0); d=ImageDraw.Draw(im); sz=170
    while True:                       # largest size whose ink fits with a margin, then centre the ink box
        F=ImageFont.truetype(f,sz,layout_engine=ImageFont.Layout.RAQM); b=d.textbbox((0,0),T,font=F,direction='rtl',language='ku')
        if b[2]-b[0]<=850 and b[3]-b[1]<=165: break
        sz-=4
    d.text((500-(b[0]+b[2])/2,110-(b[1]+b[3])/2),T,font=F,fill=255,direction='rtl',language='ku'); assert im.getbbox()[0]>40 and im.getbbox()[2]<960; o=Image.new('RGBA',im.size,(0,0,0,0)); o.putalpha(im); o.save(p); return p
def city(s,rng):
    """buildings with lit windows; every window is geometry so it blooms into real lens bokeh"""
    bm,n=mat('Bldg'); n.set(n.b,'Base Color',(.02,.025,.035)); cd=n.new('ShaderNodeCameraData').outputs['View Distance']; n.set(n.b,'Emission Color',n.mix(n.ramp(n.math('DIVIDE',cd,800.),[(.12,0),(1,1)]),(.008,.013,.028,1),(.085,.060,.070,1))); n.set(n.b,'Emission Strength',1.); ems=[emis(f'Win{i}',c+(1,),st) for i,(c,st) in enumerate([((1,.50,.16),17),((1,.70,.38),14),((.55,.76,1),10),((1,.34,.08),24),((1,.08,.04),28),((.20,.9,.50),14)])]
    for m in ems+[bm]: m.cycles.emission_sampling='NONE'
    g=Geo(); w=Geo()
    for i in range(760):
        y=165*(1+4.6*rng.random()**1.2); x=rng.uniform(-1.15,.02)*y; wd=rng.uniform(12,30); h=rng.uniform(22,75)+(rng.random()<.12)*50; base=-60; V,F=box((x-wd/2,y,base),(x+wd/2,y+wd,base+h)); g.add(V,F,0); nx,nz=int(wd/3.2),int(h/3.4); q=rng.random((nx,nz))<rng.uniform(.18,.55); ii,jj=np.nonzero(q); k=len(ii)
        if not k: continue
        px=x-wd/2+1.6+ii*3.2; pz=base+2+jj*3.4; sz=.23+.0010*y; V=np.stack([np.stack([px+a*sz,np.full(k,y-.1),pz+b*sz],-1) for a,b in((-1,-1),(1,-1),(1,1),(-1,1))],1).reshape(-1,3); w.V.append(V); w.F.append(np.arange(4*k).reshape(-1,4)+w.n); w.M.append(rng.choice(4,k,p=[.44,.33,.13,.10])); w.U.append(np.zeros((4*k,2))); w.A.append(np.zeros(4*k)); w.n+=4*k
    for i in range(1700):
        y=rng.uniform(90,820); x=rng.uniform(-1.15,.02)*y; z=-60+rng.uniform(4,9); sz=.22+.0011*y; w.add(np.array([(x-sz,y,z-sz),(x+sz,y,z-sz),(x+sz,y,z+sz),(x-sz,y,z+sz)]),[[0,1,2,3]],int(rng.choice([3,0,4,5],p=[.56,.28,.11,.05])))
    g.build('City',[bm],smooth=False); w.build('CityLights',ems,smooth=False)
def lights(s):
    w=bpy.data.worlds.new('W'); s.world=w; w.use_nodes=True; b=w.node_tree.nodes['Background']; b.inputs[0].default_value=(.040,.050,.095,1); b.inputs[1].default_value=.8
    area(s,(-1.7,1.3,1.9),C,1.2,17,(.42,.58,1.),1.7); area(s,(.9,-2.6,2.5),(0,0,1.3),1.3,20,(1,.72,.48)); area(s,(-1.9,-1.9,2.5),(-1.5,-1.2,.6),.5,15,(1,.66,.38)); area(s,(-.75,-1.55,1.62),C,.55,3.6,(1,.80,.60))
