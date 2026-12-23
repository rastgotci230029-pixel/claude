"""Shot 1: old hands weaving a new klash."""
from human import *; import klash; from mats import *
from rig import rz
FR=150
RENDER=dict(spp=10)
def sleeve(h,G,S,m,seed=0,start=.045,ln=.24,r0=.036,r1=.058):
    e=h.head['lowerarm01.'+S]; w=h.head['wrist.'+S]; d=(e-w)/np.linalg.norm(e-w); rng=np.random.default_rng(seed); a=np.linspace(0,2*np.pi,96,endpoint=False); u=np.r_[np.linspace(.012,0,4),np.linspace(0,1,70)]
    n=np.cross(d,[0,0,1.]); n/=np.linalg.norm(n); b=np.cross(d,n); U,A=np.meshgrid(u,a,indexing='xy'); ph=rng.random(8)*6.28
    r=r0+(r1-r0)*np.clip(U,0,1)**.7; fold=.0042*np.sin(U*46+1.6*np.sin(A+ph[0])+ph[1])*np.exp(-U*2.2)*(1+.5*np.sin(2*A+ph[2]))+.003*np.sin(3*A+U*9+ph[3])*U+.0022*np.sin(5*A-U*22+ph[4])
    r=r+fold; r[:,:4]-=np.linspace(.0035,0,4); P=w+d*(start+U*ln)[...,None]+r[...,None]*(np.cos(A)[...,None]*n+np.sin(A)[...,None]*b); V,F,uv=grid(P,True); uv=uv*[2*np.pi*.045,ln]
    M=G['lowerarm01.'+S]; V=(M[:3,:3]@V.T).T+M[:3,3]; o=mesh('Sleeve'+S,V,F,[m],uv=uv); x=o.modifiers.new('S','SOLIDIFY'); x.thickness=.0025; return o
def build(s,quick=False):
    s.frame_start=0; s.frame_end=FR-1
    PART=(.118,1.35); k=klash.build('Klash','new',fuzz=26000,flex=False,part=PART)
    tilt=Matrix.Translation((0,0,.055))@Matrix.Rotation(math.radians(9),4,'X'); k.matrix_world=tilt; TM=np.array(tilt)
    W_=lambda p:(TM@np.r_[p,1])[:3]; D_=lambda d:TM[:3,:3]@np.asarray(d,float)
    h=OLD(); sk=skin_mat('OldSkin','skin_old_caucasian_male.jpg',1.,(.80,.66,.54)); wool=shal_mat('ShalSleeve')
    # ---- left hand (screen right): cradles the toe half, thumb on the vamp
    g=Grip(h,'L'); y=lambda y,t,o:W_(klash.surf(np.array([y]),np.array([t]),o)[0])
    und=lambda x,yy:W_([x,yy,klash.spring(yy)-.0085])
    tg={1:(y(.150,2.02,.0085),2.),2:(und(.014,.176),1.5),3:(und(.018,.153),1.5),4:(und(.018,.130),1.5),5:(und(.012,.108),1.2)}
    R0=g.aim(D_((.62,.62,-.10)),D_((.42,-.25,.80))); M,q=g.solve(tg,R0,W_([-.085,.075,.012]),[25,30,0]*4+[-10,10,15,10,0]); PL=g.pose(q); GL=h.fk(PL,M)
    keep=np.linalg.norm(h.P-h.head['wrist.L'],axis=1)<.24; oL=h.object('HandL',h.skin(GL),[sk],keep); sleeve(h,GL,'L',wool,1)
    # ---- hook, local: tip at origin, shaft along +Z
    E0=klash.surf(np.array([PART[0]]),np.array([PART[1]]),.0012)[0]; E=W_(E0); ax=np.array([.46,-.42,.78]); ax/=np.linalg.norm(ax)
    gg=Geo(); z=np.r_[np.linspace(0,.055,26)]; rr=np.interp(z,[0,.002,.004,.0065,.009,.055],[.0004,.0011,.0013,.0009,.0013,.0017]); V,F,U=tube(np.c_[np.interp(z,[0,.002,.0045,.007],[.0016,.0009,0,0]),z*0,z],rr,14); gg.add(V,F,0,U)
    z=np.linspace(.052,.152,30); rr=np.interp(z*.135/.152,[.052*.888,.054,.060,.075,.100,.125,.133,.135],[.002,.0042,.0040,.0050,.0058,.0050,.0035,.0008]); V,F,U=tube(np.c_[z*0,z*0,z],rr,20); gg.add(V,F,1,U); V,F,U=tube(np.c_[np.zeros(6),np.zeros(6),np.linspace(.0505,.0575,6)],[.002,.0046,.0048,.0048,.0046,.0044],20); gg.add(V,F,2,U)
    hook=gg.build('Hook',[metal_mat('Steel',(.62,.60,.57),.22,.25),wood_mat('HookWood',(.07,.03,.014),(.30,.16,.075),2,4,.35),metal_mat('Brass',(.75,.50,.20),.25,.5)])
    zq=Vector(ax).to_track_quat('Z','Y').to_matrix().to_4x4(); HM0=np.array(Matrix.Translation(E)@zq)
    # ---- right hand holds the hook like a pen
    g2=Grip(h,'R'); sx=np.cross(ax,[0,0,1.]); sx/=np.linalg.norm(sx); sy=np.cross(ax,sx)
    def on(z,a,r): return E+ax*z+(sx*math.cos(a)+sy*math.sin(a))*r
    # choose contact angles: thumb toward camera-left/inner, index on top, middle below
    fd=np.array([-.86,.16,-.48]); pn=np.array([-.30,-.55,-.62]); ctr=lambda v:math.atan2(np.dot(v,sy),np.dot(v,sx)); cs=np.array([-.15,.85,.45])   # cs = camera-side/top of shaft
    tg={1:(on(.063,ctr(-cs+[-.3,0,.3]),.0125),2.2),2:(on(.060,ctr(cs),.0125),2.2),3:(on(.077,ctr(cs+[-.3,0,-.3]),.0130),1.8),4:(on(.094,ctr(cs+[-.5,0,-.5]),.0145),1.2),5:(on(.110,ctr(cs+[-.6,0,-.7]),.016),1.)}
    def extra(G):  # shaft rests near the index knuckle
        kn=(G['finger2-1.R']@np.r_[h.head['finger2-1.R'],1])[:3]; v=kn-E; r=v-ax*(v@ax); return [ .6*(np.linalg.norm(r)-.022)]
    M2,q2=g2.solve(tg,g2.aim(fd,pn),E+ax*.105+np.array([.085,-.035,.045]),[45,45,0,50,50,0,60,60,0,65,65,0]+[-5,10,20,25,0],extra); GR=h.fk(g2.pose(q2),M2)
    keep=np.linalg.norm(h.P-h.head['wrist.R'],axis=1)<.24; VR=h.skin(GR); oR=h.object('HandR',VR,[sk],keep); sR=sleeve(h,GR,'R',wool,2)
    # finger micro-motion as shape key
    q3=q2.copy(); q3[[0,1,3,4]]+=[-7,9,-5,8]; q3[12:16]+=[0,4,5,6]; oR.shape_key_add(name='Basis'); kk=oR.shape_key_add(name='squeeze'); kk.data.foreach_set('co',h.skin(h.fk(g2.pose(q3),M2))[h.used if False else np.unique(h.F[keep[h.F].all(1)])].astype(np.float32).ravel()); kk.value=0
    rig=bpy.data.objects.new('HookRig',None); s.collection.objects.link(rig); hook.matrix_world=Matrix(HM0)
    for o in(hook,oR,sR): o.parent=rig
    tipL=np.array(Matrix.Identity(4)); CY=72.
    def cyc(f):
        c=(f+16)/CY; n=int(c); u=c-n; st=np.array([-.0034*n*.9,0,0])
        up=np.interp(u,[0,.16,.24,.36,.44,.72,.80,1.],[.026,.004,-.007,-.007,.004,.052,.054,.026]); up=np.mean([np.interp((u+d)%1,[0,.16,.24,.36,.44,.72,.80,1.],[.026,.004,-.007,-.007,.004,.052,.054,.026]) for d in np.linspace(-.05,.05,9)])
        tw=.35*smooth(u,.24,.40)*(1-smooth(u,.75,1)); pull=smooth(u,.44,.72)*(1-smooth(u,.8,1)); return st,up,tw,pull,u,n
    E1=E
    def rigm(f):
        st,up,tw,pull,u,n=cyc(f); jit=hand(f/FPS,7)*np.array([.0005]*3+[.006]*3); mv=D_(st)+ax*up*.75+np.array([.10,-.05,.55])*max(up,0)*.55+jit[:3]; R=rv(ax*tw+np.array([.12,.25,0])*pull*.5+jit[3:]); piv=E+ax*.12
        T=np.eye(4); T[:3,:3]=R; T[:3,3]=piv-R@piv+mv+0; tip=(T@np.r_[E,1])[:3]; 
        want=E+D_(st)+ax*up*.75+np.array([.10,-.05,.55])*max(up,0)*.55; T[:3,3]+=(want-tip)*1.; return T
    for f in range(0,FR,2):
        T=rigm(f); key_mat(rig,Matrix(T),f); st,up,tw,pull,u,n=cyc(f); kk.value=float(smooth(u,.3,.45)*(1-smooth(u,.7,.95))); kk.keyframe_insert('value',frame=f)
    # ---- thread
    ym=klash.yarn_mat('ThreadNew',0.); iL=(GL['finger2-2.L']@np.r_[h.head['finger2-2.L'],1])[:3]
    tipf=lambda f:(rigm(f)@np.r_[E+ax*.004,1])[:3]
    def loop(side):
        def fn(f):
            t=tipf(f); st=cyc(f)[0]; e=E+D_(st)+D_([side*.0016,0,.0]); u=np.linspace(0,1,8)[:,None]; bow=np.sin(np.pi*u)*side*.0018*np.array([[1,.2,0]]); P=e*(1-u)+t*u+bow; P[0]=e-D_([0,0,.004]); return P
        return fn
    fr=range(0,FR,2); spline_obj('LoopA',8,.00085,ym,fr,loop(1)); spline_obj('LoopB',8,.00085,ym,fr,loop(-1))
    ball=np.array([.115,-.02,.034])
    def feed(f):
        t=tipf(f); e=E+D_(cyc(f)[0])+np.array([.004,-.004,-.004]); u=np.linspace(0,1,12)[:,None]; sag=.045-.028*cyc(f)[3]; P=e*(1-u)+(ball+[0,.01,.028])*u; P[:,2]-=np.sin(np.pi*u[:,0]**.8)*sag*.8; P[:,1]+=np.sin(np.pi*u[:,0])*.012; P[:,2]=np.maximum(P[:,2],.0+.002+0*P[:,2]); return P
    spline_obj('Feed',12,.00085,ym,fr,feed)
    # ball of cotton thread
    rng=np.random.default_rng(2); gb=Geo()
    for i in range(46):
        a=rng.normal(size=3); a/=np.linalg.norm(a); b=np.cross(a,rng.normal(size=3)); b/=np.linalg.norm(b); c=np.cross(a,b); th=np.linspace(0,2*np.pi,48,endpoint=False); off=rng.normal(0,.006); R_=math.sqrt(max(.032**2-off**2,1e-6))+rng.normal(0,.0006); P=ball+a*off+R_*(np.cos(th)[:,None]*b+np.sin(th)[:,None]*c)
        for d in(-.0018,0,.0018): V,F,U=tube(P+a*d,.0010,6,True); gb.add(V,F,0,U*[190,1],rng.random())
    V,F,U=grid(np.stack([ball+.0315*np.stack([np.sin(p)*np.cos(t:=np.linspace(0,2*np.pi,33)),np.sin(p)*np.sin(t),np.cos(p)+0*t],1) for p in np.linspace(0,np.pi,17)])); gb.add(V,F,0,U,.5); gb.build('ThreadBall',[ym],{'dirt':np.zeros(gb.n)})
    extras(s,ym,wool)
    # ---- table, cloth, room
    mesh('Table',[(-.9,-.62,-.003),(.9,-.62,-.003),(.9,.6,-.003),(-.9,.6,-.003),(-.9,-.62,-.05),(.9,-.62,-.05),(.9,.6,-.05),(-.9,.6,-.05)],np.array([[0,1,2,3],[0,4,5,1],[1,5,6,2],[2,6,7,3],[3,7,4,0]]),[wood_mat('TableWood',(.035,.016,.008),(.17,.085,.04),0,1.3,.45)],smooth=False)
    x=np.linspace(-1,1,140); yy=np.linspace(0,1,120); X,Y=np.meshgrid(x*.42,yy*.80-.40,indexing='ij'); Zc=.004+.0028*np.sin(X*42+3*np.sin(Y*13))*np.sin(Y*27+X*8)+.002*np.sin(X*90+Y*33); V,F,uv=grid(np.stack([X,Y,Zc],-1)); mesh('Kilim',V,F,[kilim_mat('Kilim')],uv=uv*[.84,.80])
    mesh('Wall',[(-3,-1.5,-1),(3,-1.5,-1),(3,-1.5,2.5),(-3,-1.5,2.5)],np.array([[0,1,2,3]]),[plaster_mat('MudWall',(.30,.20,.12))],smooth=False)
    # chest silhouette of the weaver, far out of focus
    a=np.linspace(0,2*np.pi,60,endpoint=False); zz=np.linspace(-.1,.75,40); A_,Z_=np.meshgrid(a,zz,indexing='ij'); r1=.21+.03*np.sin(Z_*5)+.006*np.sin(Z_*60+3*np.sin(A_*2)); P=np.stack([r1*np.cos(A_),-.60+r1*.62*np.sin(A_),Z_],-1); V,F,uv=grid(P,True); mesh('Chest',V,F,[wool],uv=uv*[1.3,.85])
    lamp(s,(-.105,-.34,0.004))
    haze(s,(0,-.2,.35),(2.2,2.3,1.3),.11)
    dust(s,(0,.05,.2),(.5,.6,.34),260,.00022,FR,1,drift=(.003,.001,.004),color=(1,.93,.8))
    # ---- light
    w=bpy.data.worlds.new('W'); s.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.05,.07,.12,1); w.node_tree.nodes['Background'].inputs[1].default_value=.35
    area(s,(.55,.25,.55),(0,.12,.07),.12,5.2,(1,.60,.28))            # second lamp, camera left
    area(s,(-.25,-.55,.60),(0,.10,.08),.14,5.5,(1,.56,.24))         # rim from the visible lamp side
    area(s,(-.8,.7,.7),(0,.12,.05),.6,1.1,(.45,.62,1))              # faint blue window fill
    c=camera(s,58,11)
    for f in range(0,FR,3):
        u=smooth(f/FR,-.15,1.15); n=hand(f/FPS,3); L0=np.array([.090,.600,.425])*(1-u)+np.array([.055,.525,.375])*u+n[:3]*.0016; T0=np.array([.006,.085,.122])*(1-u)+np.array([.008,.088,.130])*u+n[3:]*.0012; key_mat(c,look(L0,T0,.012*n[0]),f); c.data.dof.focus_distance=float(np.linalg.norm(L0-(E+[0,.012,.004]))); c.data.dof.keyframe_insert('focus_distance',frame=f)
def extras(s,ym,wool):
    """what a klash maker keeps on the cloth: the finished mate, iron scissors, cotton skeins, a small tea glass"""
    k=klash.build('Mate','new',seed=4,fuzz=0,flex=False,lod='mid'); k.matrix_world=Matrix.Translation((.205,-.300,.006))@Matrix.Rotation(math.radians(152),4,'Z')@Matrix.Scale(-1,4,(1,0,0))
    rng=np.random.default_rng(8); iron=metal_mat('Iron',(.30,.27,.24),.34,.8); g=Geo(); O=np.array([.135,.205,.0105])
    for sd in(1,-1):
        a=math.radians(118)+sd*.17; d=np.array([math.cos(a),math.sin(a),0]); n=np.array([-d[1],d[0],0]); u=np.linspace(0,1,16); w=.0062*(1-u)**.65+.0004; c=O+d*(.082*u)[:,None]+np.array([0,0,sd*.0012]); X=np.stack([c-n*sd*w[:,None]*.25,c+n*sd*w[:,None],c+n*sd*w[:,None]+[0,0,.0016],c-n*sd*w[:,None]*.25+[0,0,.0016]],1); V,F,U=grid(np.concatenate([X,X[:,:1]],1)); g.add(V,F,0,U)
        t=np.linspace(0,1,14)[:,None]; h0=O-d*.052*t+n*(-sd*.011)*t**1.6+np.array([0,0,sd*.0008]); V,F,U=tube(h0,.0026,10); g.add(V,F,0,U); th=np.linspace(0,2*np.pi,40,endpoint=False); rc=O-d*.066+n*(-sd*.019); V,F,U=tube(rc+.0165*(np.cos(th)[:,None]*d*1.15+np.sin(th)[:,None]*n*.85)+[0,0,sd*.0008],.0026,10,True); g.add(V,F,0,U)
    V,F,U=tube(np.array([O+[0,0,-.003],O+[0,0,.0032],O+[0,0,.0042]]),[.0034,.0034,.0015],14); g.add(V,F,0,U); g.build('Scissors',[iron])
    gs=Geo(); c0=np.array([.185,-.115,.012])
    for i in range(64):                    # figure-of-eight cotton skein
        th=np.linspace(0,2*np.pi,72,endpoint=False); r=.034+rng.normal(0,.0035); P=np.stack([r*1.7*np.cos(th),r*.62*np.sin(th)*(1-.45*np.exp(-(np.cos(th)/.30)**2)),.004+.006*rng.random()+.004*np.sin(3*th+rng.uniform(0,6))],1); al=.5; P=P@rz(al).T+c0+np.array([rng.normal(0,.0015),rng.normal(0,.002),-.006]); V,F,U=tube(P,.0009,5,True); gs.add(V,F,0,U*[190,1],rng.random())
    for q in(-.016,-.010,.0,.008): th=np.linspace(0,2*np.pi,30,endpoint=False); P=np.stack([np.full(30,q*.4),.0135*np.cos(th),.007+.0085*np.sin(th)],1)@rz(.5).T+c0-[0,0,.006]; V,F,U=tube(P,.0011,6,True); gs.add(V,F,0,U*[90,1],rng.random())
    gs.build('Skein',[ym],{'dirt':np.zeros(gs.n)})
def lamp(s,loc,scale=1.,light=5.):
    prof=lambda pts,n=64:np.stack([np.array(pts)[:,0:1]*np.array([[math.cos(a),math.sin(a)]]) for a in np.linspace(0,2*np.pi,n,endpoint=False)]) 
    def lathe(name,pts,m):
        pts=np.array(pts,float); a=np.linspace(0,2*np.pi,64,endpoint=False); P=np.stack([pts[None,:,0]*np.cos(a)[:,None],pts[None,:,0]*np.sin(a)[:,None],np.broadcast_to(pts[None,:,1],(64,len(pts)))],-1)*scale+loc; V,F,U=grid(P,True); o=mesh(name,V,F,[m],uv=U); return o
    br=metal_mat('LampBrass',(.70,.43,.16),.25,.45); lathe('LampBase',[(0,0),(.052,0),(.055,.004),(.05,.010),(.03,.016),(.018,.028),(.022,.036),(.045,.048),(.055,.066),(.052,.084),(.032,.098),(.022,.102),(.024,.108),(.030,.111),(.030,.118),(.012,.121),(.008,.126),(.0,.127)],br)
    lathe('LampGlass',[(.026,.116),(.030,.125),(.040,.145),(.041,.160),(.032,.182),(.022,.205),(.0195,.235),(.0205,.262)],glass_mat('LampGlassM'))
    fl=lathe('Flame',[(0,.124),(.006,.128),(.0095,.136),(.0085,.147),(.005,.160),(.002,.170),(0,.175)],emis('FlameM',(1,.50,.14,1),60))
    l=bpy.data.lights.new('LampPt','POINT'); l.color=(1,.52,.2); l.shadow_soft_size=.02; o=bpy.data.objects.new('LampPt',l); s.collection.objects.link(o); o.location=np.array(loc)+[0,.0,.148*scale]
    rng=np.random.default_rng(1)
    for f in range(0,240,4): l.energy=light*(1+.10*math.sin(f*.31)+.07*rng.normal()); l.keyframe_insert('energy',frame=f)
    return o
