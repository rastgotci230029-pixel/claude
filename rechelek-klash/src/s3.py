"""Shot 3: village wedding at sunset - the father dances govend in the same klash."""
from outdoor import *; from chars import *; from room import rbox
FR=180
RENDER=dict(spp=6)
AZ=math.radians(-9); EL=math.radians(9.5); SUN=np.array([math.sin(AZ)*math.cos(EL),math.cos(AZ)*math.cos(EL),math.sin(EL)])
def dress_mat(name,base,gold=(.70,.45,.12),seq=.55):
    """brocade with sequins: tiny randomly tilted metallic flakes"""
    m,n=mat(name); M=n.math; uv=n.coord('UV'); v=n.voro(210,uv,rnd=.55); vc=n.voro(210,uv,out='Color',rnd=.55); fl=n.ramp(v,[(.30,1),(.40,0)]); big=n.voro(13,uv); pat=n.ramp(M('SINE',M('MULTIPLY',big,34.)),[(.45,0),(.6,1)]); c=n.mix(n.noise(9,uv,4),tuple(x*.55 for x in base)+(1,),base+(1,)); c=n.mix(M('MULTIPLY',pat,.55),c,gold+(1,)); mk=M('MULTIPLY',fl,M('ADD',M('MULTIPLY',pat,.6),.4)); mk=M('MULTIPLY',mk,seq); g=n.new('ShaderNodeNewGeometry'); jit=n.new('ShaderNodeVectorMath',operation='SCALE',i={0:n.new('ShaderNodeVectorMath',operation='SUBTRACT',i={0:vc,1:(.5,.5,.5)}).outputs[0],'Scale':.9}).outputs[0]; nn=n.new('ShaderNodeVectorMath',operation='NORMALIZE',i={0:n.new('ShaderNodeVectorMath',operation='ADD',i={0:g.outputs['Normal'],1:n.new('ShaderNodeVectorMath',operation='SCALE',i={0:jit,'Scale':mk}).outputs[0]}).outputs[0]}).outputs[0]
    for k,vv in{'Base Color':n.mix(mk,c,gold+(1,)),'Metallic':M('MULTIPLY',mk,.9),'Roughness':n.mix(mk,(.52,.52,.52,1),(.22,.22,.22,1)),'Sheen Weight':.3,'Normal':nn}.items(): n.set(n.b,k,vv)
    return m
def veil_mat(name,base,edge=(.75,.5,.15)):
    m,n=mat(name); M=n.math; uv=n.coord('UV'); v=n.voro(70,uv); dot=n.ramp(v,[(.12,1),(.17,0)]); c=n.mix(dot,base+(1,),edge+(1,)); n.set(n.b,'Base Color',c); n.set(n.b,'Roughness',.45); n.set(n.b,'Sheen Weight',.5); t=n.new('ShaderNodeBsdfTranslucent',i={0:c}); x=n.new('ShaderNodeMixShader',i={0:.45}); n.l.new(n.b.outputs[0],x.inputs[1]); n.l.new(t.outputs[0],x.inputs[2]); n.l.new(x.outputs[0],n.out.inputs[0]); return m
def puff_mat():
    m=bpy.data.materials.new('Puff'); m.use_nodes=True; n=NT(m.node_tree); n.n.clear(); M=n.math; o=n.new('ShaderNodeOutputMaterial'); uv=n.coord('UV'); oi=n.new('ShaderNodeObjectInfo'); c=n.map(uv,loc=(-.5,-.5,0)); r=n.new('ShaderNodeVectorMath',operation='LENGTH',i={0:c}).outputs['Value']; rad=n.ramp(r,[(.0,1),(.5,0)],'EASE'); off=n.new('ShaderNodeCombineXYZ',i={2:M('MULTIPLY',oi.outputs['Random'],50.)}).outputs[0]; ns=n.noise(3.4,n.new('ShaderNodeVectorMath',operation='ADD',i={0:uv,1:off}).outputs[0],6,.6,.8); a=M('MULTIPLY',M('MULTIPLY',rad,rad),n.ramp(ns,[(.33,0),(.72,1)])); a=M('MULTIPLY',a,oi.outputs['Alpha']); e=n.new('ShaderNodeEmission',i={0:(1.,.50,.22,1),1:1.15}); t=n.new('ShaderNodeBsdfTransparent'); x=n.new('ShaderNodeMixShader',i={0:a}); n.l.new(t.outputs[0],x.inputs[1]); n.l.new(e.outputs[0],x.inputs[2]); n.l.new(x.outputs[0],o.inputs[0]); m.cycles.emission_sampling='NONE'; return m
def house(s,x,y,w,d,h,z,rz_,mm,wd,win,rng):
    root=bpy.data.objects.new('House',None); s.collection.objects.link(root); root.location=(x,y,z); root.rotation_euler=(0,0,rz_); P=[]
    g=np.meshgrid(np.linspace(-w/2,w/2,70),np.linspace(0,h,46),indexing='ij'); V,F,U=grid(np.stack([g[0],-d/2+.05*fbm(g[0]*1.3+x,g[1]*1.3,5,4),g[1]],-1)); P.append(mesh('MudWall',V,F,[mm],uv=U)); P.append(rbox('Body',(-w/2+.02,-d/2+.10,-1),(w/2-.02,d/2,h),mm,.05)); P.append(rbox('Roof',(-w/2-.22,-d/2-.28,h),(w/2+.22,d/2+.2,h+.24),mm,.08))
    for i in range(int(w/.42)): X=-w/2+.25+i*.42; V,F,U=tube(np.array([[X,-d/2-.42,h-.05],[X+.01,0,h-.05]]),.058+rng.normal(0,.006),10); P.append(mesh('Beam',V,F,[wd]))
    for i in range(max(1,int(w/2.2))): X=-w/2+1.0+i*2.1; P.append(rbox('Shutter',(X-.36,-d/2-.07,h*.40),(X+.36,-d/2+.12,h*.40+.92),wd,.012)); P.append(rbox('Lit',(X-.29,-d/2-.08,h*.40+.07),(X+.29,-d/2-.05,h*.40+.85),win,.004)); P.append(rbox('Bar',(X-.018,-d/2-.10,h*.40+.05),(X+.018,-d/2-.06,h*.40+.88),wd,.004))
    for p in P: p.parent=root
def build(s):
    s.frame_start=0; s.frame_end=FR-1; rng=np.random.default_rng(21); sm=soil_mat('Yard',(.12,.080,.048),(.27,.195,.13),.55)
    x=np.concatenate([-np.geomspace(40,3.05,60),np.linspace(-3,3.4,260),np.geomspace(3.45,40,60)]); y=np.concatenate([np.linspace(-6,2.2,320),np.geomspace(2.25,60,90)]); X,Y=np.meshgrid(x,y,indexing='ij'); near=np.exp(-((Y-0)/1.2)**2); Z=.010*fbm(X*1.7,Y*1.7,5,2)*(1-.45*near)+.004*fbm(X*9,Y*9,4,7)-.004-1.6*smooth(Y,14,40); V,F,U=grid(np.stack([X,Y,Z],-1)); mesh('Yard',V,F,[sm],uv=U)
    mountains(s,mount_mat('Hills',(.15,.11,.085),(.22,.155,.075)),-62,62,17,peak=760,valley=-90,near=45.)
    mm=plaster_mat('Mud',(.33,.225,.14),1.,.8); wd=wood_mat('OldBeam',(.055,.033,.02),(.17,.11,.065),1,1.2,.75); win=emis('LitWin',(1,.52,.18,1),3.2)
    for h in((-7.2,8.5,6.5,4,2.9,0,.55),(-8.2,15.5,5,4,2.7,.2,.35),(7.0,9.0,6,4,3.0,0,-.6),(9.4,14,7,4,2.8,1.5,-.4),(-12.5,14,7,5,2.9,2.0,.45),(4.2,19,6,4,2.6,-.6,-.2),(2.9,27,5,4,2.5,-.9,-.1)): house(s,*h,mm,wd,win,rng)
    rk=rock_mat('YardStone'); rs=[rock(f'YR{i}',i+40,rk,3,.6) for i in range(4)]; [setattr(r,'location',(0,-60,-90)) for r in rs]
    for i in range(170):
        px,py=rng.uniform(-4,4),rng.uniform(-3.5,6); sz=rng.lognormal(-4.7,.5)
        if abs(py)<.6 and sz>.011: sz=.008
        inst(s,rs[i%4],(px,py,sz*.2),(0,0,rng.uniform(0,6)),sz)
    # festoon of coloured scarves + warm bulbs across the yard
    cl=[(.55,.02,.03),(.80,.40,.03),(.03,.28,.16),(.32,.03,.30),(.04,.12,.42),(.75,.62,.40)]; vm=[veil_mat(f'Veil{i}',c) for i,c in enumerate(cl)]; blb=emis('Bulb',(1,.62,.25,1),22); cord=yarn=klash.cloth_layer_mat('Rope',(.2,.16,.1))
    for (p,q,sg) in(((-5.0,6.0,3.3),(5.2,6.6,3.4),.75),((-4.4,9.2,3.1),(5.8,8.4,3.2),.6)):
        p,q=np.array(p),np.array(q); u=np.linspace(0,1,80); P=p+(q-p)*u[:,None]; P[:,2]-=sg*4*u*(1-u); V,F,U=tube(P,.008,6); mesh('Rope',V,F,[cord])
        for i in range(24):
            t=(i+.5)/24; c=p+(q-p)*t; c[2]-=sg*4*t*(1-t)
            if i%3==1: V,F,U=grid(np.stack([np.stack([c[0]+.032*np.sin(a)*np.cos(b:=np.linspace(0,2*np.pi,13)),c[1]+.032*np.sin(a)*np.sin(b),c[2]-.05+.04*np.cos(a)+0*b],1) for a in np.linspace(0,np.pi,8)])); mesh('BulbO',V,F,[blb])
            else:
                g=np.meshgrid(np.linspace(-.17,.17,18),np.linspace(0,1,18),indexing='ij'); W=.42*(1-.0*g[1]); V,F,U=grid(np.stack([c[0]+g[0]*(1-.25*g[1]),c[1]+.035*np.sin(g[0]*30+i)*g[1]+.05*g[1]*math.sin(i),c[2]-g[1]*W*(1-np.abs(g[0])/.17*.55)],-1)); mesh('Flag',V,F,[vm[(i*7)%6]],uv=U*.4)
    # ---- dancers
    shoe=klash.build('KlashSrc','wed',seg=5,ns=5); shoe.location=(0,-60,-90); lo=klash.build('KlashLo','wed',seed=3,seg=3,ns=4); lo.location=(0,-60,-90); sk=skin_mat('DSkin','skin_middleage_caucasian_male.jpg',.35,(.80,.64,.52),.0); skw=skin_mat('WSkin','skin_young_caucasian_female.jpg',0,(.86,.70,.58),.0); so=sock_mat('Sock',(.20,.165,.125)); tb=[turban_mat('J1'),turban_mat('J2',(.05,.022,.02),(.55,.50,.42)),turban_mat('J3',(.52,.49,.43),(.045,.04,.04))]; ss=[sash_mat('S1'),sash_mat('S2',(.05,.08,.12),((.5,.3,.1),(.45,.10,.07),(.55,.5,.4))),sash_mat('S3',(.34,.28,.18),((.32,.05,.04),(.08,.16,.10),(.1,.08,.06)))]
    sh=[shal_mat('SD',(.085,.070,.045),(.20,.165,.105),(.035,.028,.02)),shal_mat('SA',(.05,.055,.065),(.14,.15,.17),(.02,.022,.027)),shal_mat('SB',(.18,.125,.075),(.33,.25,.165),(.07,.048,.03)),shal_mat('SC',(.10,.045,.030),(.22,.13,.09),(.04,.02,.014))]
    dr=[dress_mat('D1',(.42,.012,.03)),dress_mat('D2',(.012,.20,.13)),dress_mat('D3',(.20,.018,.26)),dress_mat('D4',(.015,.07,.34))]; ve=[dress_mat('V1',(.03,.02,.02),seq=.8),dress_mat('V2',(.25,.12,.02),seq=.8)]
    line=['manb','woman','manb','woman','dad','woman','manb','woman','leader']; R_=8.5; cache={}
    for i,nm in enumerate(line):
        k=i-4; th=-k*DN/R_; px,py=R_*math.sin(-th),R_*(1-math.cos(th)); ch=cache.setdefault(nm,CH[nm]()); q=i%4
        if nm=='woman': mt=dict(dress=dr[(i//2)%4],vest=ve[(i//2)%2],scarf=vm[[1,4,0,2][(i//2)%4]],belt=ss[(i//2)%3],sock=so)
        else: mt=dict(shal=sh[0 if nm=='dad' else 1+(i%3)],sash=ss[0 if nm=='dad' else (i+1)%3],turban=tb[0 if nm=='dad' else (i+1)%3],sock=so,dasmal=vm[0])
        ob=ch.load(s,mt,offset=(px,py,0),shoes=shoe if nm=='dad' else lo,skin=skw if nm=='woman' else sk,tag=f'_{i}'); ob[0].parent.rotation_euler=(0,0,-th*1.)
    # ---- dust kicked up on each stamp
    pm=puff_mat(); pl=mesh('PuffSrc',[(-.5,-.5,0),(.5,-.5,0),(.5,.5,0),(-.5,.5,0)],np.array([[0,1,2,3]]),[pm],uv=[(0,0),(1,0),(1,1),(0,1)]); pl.location=(0,-60,-90); hits=[]
    for b in np.arange(-6,13,1.):
        for i in range(9): 
            if rng.random()<.30 or (i==4 and b%2==0): hits.append((b*BEAT+rng.uniform(-1,3),(i-4)*DN+.05*b+rng.normal(0,.10),((i-4)*DN)**2/17+rng.normal(-.02,.10)))
    for j,(f0,px,py) in enumerate(hits):
        o=bpy.data.objects.new('puff',pl.data); s.collection.objects.link(o); o.rotation_euler=(math.radians(88),rng.uniform(-3,3),rng.normal(0,.2)); o.rotation_euler[1]=0; life=rng.uniform(38,60); dx=rng.normal(.05,.08); S=rng.uniform(.34,.62)
        for t in(0,.06,.3,.65,1): 
            f=f0+t*life; q=t**.55; o.scale=(S*(.28+q*1.1),S*(.18+q*.72),1); o.location=(px+dx*q,py-.02,.02+S*.36*(.18+q*.72)); o.scale=(o.scale[0]*(0 if t in(0,1) else 1),o.scale[1]*(0 if t in(0,1) else 1),1); o.color=(1,1,1,[0,.52,.34,.13,0][[0,.06,.3,.65,1].index(t)]); [o.keyframe_insert(c_,frame=f) for c_ in('scale','location','color')]
    dust(s,(0,.6,.6),(4.5,4.,1.3),420,.0011,FR,5,drift=(.03,.0,.012),color=(1,.80,.55))
    sky(s,SUN,((.98,.44,.16),(.50,.27,.27),(.10,.115,.25),(1.,.46,.13),(1.,.46,.24)),.62,1.02,1.25,8.1); sunlamp(s,SUN,9.,(1,.52,.22),1.6); area(s,(1.5,-4.5,2.6),(0,0,.8),3.,130,(.70,.74,1.))
    fogify(SUN,(.42,.28,.27,1),(1.,.52,.20,1),.0011,z0=0,H=70.,near=4.,skip=('Puff',))
    c=camera(s,32,2.8)
    for f in range(0,FR,3):
        u=smooth(f/FR,.30,.97); n=hand(f/FPS,31)*(1-.65*u); dx=.30*f/90.; bob=.010*math.sin(2*math.pi*f/BEAT)*(1-u); L0=np.array([-.42+dx,-1.18,.135+bob])*(1-u)+np.array([.10+dx*.8,-4.55,1.22])*u+n[:3]*.008; T0=np.array([.13+dx,.05,.155])*(1-u)+np.array([.0+dx*.8,.3,1.02])*u+n[3:]*.006; key_mat(c,look(L0,T0,.010*n[1]),f); c.data.dof.focus_distance=float(np.linalg.norm(L0-(np.array([.12+dx,0,.1])*(1-u)+np.array([dx,0,.9])*u))); c.data.dof.keyframe_insert('focus_distance',frame=f)
    s.view_settings.exposure=.28; s.render.use_motion_blur=True; s.render.motion_blur_shutter=.45; sunpos(s,c,SUN,range(0,FR),os.path.join(ROOT,'work','sun_s3.json'))
