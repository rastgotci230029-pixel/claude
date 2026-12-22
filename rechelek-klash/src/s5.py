"""Shot 5: a child's hand reaches up and touches the klash (then cut to black + logo, done as shot 6)."""
from room import *
FR=105
RENDER=dict(spp=12)
TOUCH=52
def build(s):
    s.frame_start=0; s.frame_end=FR-1; hg=room(s,FR); lights(s); area(s,(-.55,-.75,1.25),C+[-.05,-.1,-.1],.5,3.2,(.55,.68,1.)); area(s,(.65,-.75,1.75),C+[0,-.1,-.08],.35,5.,(1,.70,.42))
    bpy.context.view_layer.update(); k=bpy.data.objects['KlashOldR']; MW=np.array(k.matrix_world)
    def sp(y,t,o=0.):
        p,T,N,B=[q[0] for q in klash.frame(np.array([y]),np.array([t]))]; return (MW@np.r_[p+N*o,1])[:3], MW[:3,:3]@N
    h=CHILD(); g=Grip(h,'R'); sk=skin_mat('ChildSkin','skin_young_caucasian_female.jpg',0.,(.93,.88,.83),.10)
    # pads of index, middle, ring on the toe-box of the left shoe
    P2,N2=sp(.203,1.18,.0065); P3,_=sp(.200,1.52,.0065); P4,_=sp(.206,1.86,.0075); P1,_=sp(.240,.70,.016); tg={2:(P2,2.),3:(P3,2.),4:(P4,1.4),1:(P1,.35)}
    fd=np.array([-.05,.42,.90]); pn=np.array([.05,.92,-.30]); rest=[16,14,2,14,12,0,18,16,-2,26,26,-4]+[0,8,8,6,0]
    M,q=g.solve(tg,g.aim(fd,pn),P3-np.array([-.01,.05,.128]),rest,reg=.9); print('contact normal',N2.round(2))
    keep=np.linalg.norm(h.P-h.head['wrist.R'],axis=1)<.20; ids=np.unique(h.F[keep[h.F].all(1)]); G=h.fk(g.pose(q),M); o=h.object('ChildHand',h.skin(G),[sk],keep)
    q_rel=q.copy(); q_rel[[0,3,6,9]]+=[-7,-9,-6,8]; q_rel[[1,4,7,10]]+=[16,18,20,16]; q_rel[12]+=10; o.shape_key_add(name='Basis'); r=o.shape_key_add(name='relaxed'); r.data.foreach_set('co',h.skin(h.fk(g.pose(q_rel),M))[ids].astype(np.float32).ravel())
    q_st=q.copy(); q_st[[0,3,6,9]]+=[5,6,5,4]; q_st[[1,4,7]]+=[-6,-7,-6]; r2=o.shape_key_add(name='stroke'); r2.data.foreach_set('co',h.skin(h.fk(g.pose(q_st),M))[ids].astype(np.float32).ravel())
    sl=knit_sleeve(h,G); rig=bpy.data.objects.new('ArmRig',None); s.collection.objects.link(rig); o.parent=rig; sl.parent=rig
    w=G['wrist.R']@np.r_[h.head['wrist.R'],1]; piv=np.array(w[:3])-[0,.02,.22]
    for f in range(0,FR,2):
        u=smooth(f,2,TOUCH)**.9; back=1-u; st=smooth(f,TOUCH+4,FR-8); jit=hand(f/FPS,21)*(.0016*back+.0004)
        mv=np.array([.030,-.075,-.205])*back+np.array([.002,.0,-.016])*st+jit[:3]; R=rv(np.array([-.22,.10,.16])*back+np.array([.03,0,.02])*st+jit[3:]*3); T=np.eye(4); T[:3,:3]=R; T[:3,3]=piv-R@piv+mv; key_mat(rig,Matrix(T),f)
        r.value=float(1-smooth(f,TOUCH-22,TOUCH)); r.keyframe_insert('value',frame=f); r2.value=float(st); r2.keyframe_insert('value',frame=f)
        t=(f-TOUCH)/FPS; sw=0 if t<0 else math.exp(-1.5*t)*math.sin(6.2*t)*.030+.010*smooth(t,0,.3); hg[0].rotation_euler=(-.35*sw,.075+sw,0); hg[0].keyframe_insert('rotation_euler',frame=f)
    dust(s,(0,-.35,1.45),(.7,.6,.8),130,.0003,FR,8,drift=(.004,.001,-.002)); c=camera(s,62,2.4); c.data.dof.aperture_blades=0; F0=np.array(P3)
    for f in range(0,FR,3):
        u=smooth(f/FR,-.1,1.1); n=hand(f/FPS,9); L0=np.array([.36,-.72,1.36])*(1-u)+np.array([.30,-.64,1.375])*u+n[:3]*.0035; T0=np.array([-.045,-.05,1.425])*(1-u)+np.array([-.035,-.05,1.435])*u+n[3:]*.0025; key_mat(c,look(L0,T0,.01*n[1]),f); c.data.dof.focus_distance=float(np.linalg.norm(L0-F0)); c.data.dof.keyframe_insert('focus_distance',frame=f)
def knit_sleeve(h,G):
    e=h.head['lowerarm01.R']; w=h.head['wrist.R']; d=(e-w)/np.linalg.norm(e-w); a=np.linspace(0,2*np.pi,160,endpoint=False); u=np.linspace(0,1,120); n=np.cross(d,[0,0,1.]); n/=np.linalg.norm(n); b=np.cross(d,n); U,A=np.meshgrid(u,a); cuff=smooth(U,.20,.26)
    r=.0245+.006*cuff+.012*U+.0012*(1-cuff)*np.sin(A*32)+.0030*cuff*np.sin(U*34+1.4*np.sin(A))*np.exp(-U)+.002*np.sin(3*A+5*U); P=w+d*(.028+U*.21)[...,None]+r[...,None]*(np.cos(A)[...,None]*n+np.sin(A)[...,None]*b); V,F,uv=grid(P,True); M=G['lowerarm01.R']; V=(M[:3,:3]@V.T).T+M[:3,3]
    m,q=mat('Knit'); U_=q.coord('UV'); sp=q.new('ShaderNodeSeparateXYZ',i={0:U_}); X=q.math; x=X('MULTIPLY',sp.outputs[0],52.); y=X('MULTIPLY',sp.outputs[1],62.); tri=X('ABSOLUTE',X('SUBTRACT',X('FRACT',x),.5)); v=X('FRACT',X('ADD',y,X('MULTIPLY',tri,1.1))); hgt=X('MULTIPLY',X('SINE',X('MULTIPLY',v,math.pi)),X('SINE',X('MULTIPLY',X('FRACT',X('MULTIPLY',x,2.)),math.pi))); f=q.noise(900,q.coord('Object'),3,.7)
    c=q.mix(hgt,(.10,.028,.012,1),(.42,.13,.045,1)); 
    for k,vv in{'Base Color':c,'Roughness':.9,'Sheen Weight':.5,'Normal':q.bump(X('ADD',hgt,X('MULTIPLY',f,.3)),1.,.0014)}.items(): q.set(q.b,k,vv)
    o=mesh('Sleeve',V,F,[m],uv=uv); x=o.modifiers.new('S','SOLIDIFY'); x.thickness=.003; return o
