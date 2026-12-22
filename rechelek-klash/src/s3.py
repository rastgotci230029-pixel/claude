"""Shot 3 (v2): a big village wedding on a stone terrace above the valley at sunset; the father dances halparke in the same klash."""
from village import *; from wed import *; from wedmats import *; from arc import R_ as RC
FR=180
RENDER=dict(spp=8)
AZ=math.radians(7); EL=math.radians(8.5); SUN=np.array([math.sin(AZ)*math.cos(EL),math.cos(AZ)*math.cos(EL),math.sin(EL)])
LINE=['womy','manx','womx','many','womz','manx','womx','dadx','womy','many','womz','manx','womx','many','womy','leadx']; ID=7
COLS=['teal','violet','royal','rose','emerald','orange','burgundy','champagne','emerald','rose','violet','royal','burgundy','teal','champagne','rose']
def have(n): return os.path.exists(os.path.join(ROOT,'caches',n+'_shoes.npz')) and not os.environ.get('NOCHAR')
def build(s):
    s.frame_start=0; s.frame_end=FR-1; rng=np.random.default_rng(33)
    # ---- terrace
    fm=flag_mat('Flag'); flagstones('Flags',-6.2,6.2,-5.2,7.0,.37,fm,1); flagstones('Flags2',-11,-6.2,-12,7.0,.60,fm,2); flagstones('Flags3',6.2,11,-12,7.0,.60,fm,3); flagstones('Flags4',-6.2,6.2,-13,-5.2,.60,fm,4)
    x=np.linspace(-14,14,300); y=np.linspace(-14,7.4,260); X,Y=np.meshgrid(x,y,indexing='ij'); Z=-.017+.006*fbm(X*2,Y*2,5,3)+.0025*fbm(X*17,Y*17,3,4); mesh('Earth',*grid(np.stack([X,Y,Z],-1))[:2],[soil_mat('Earth',(.105,.072,.046),(.24,.175,.115),.8)])
    rk=rock_mat('WallStone',(.19,.16,.125),(.40,.34,.265),.35,1.8); rs=[rock(f'WR{i}',i+60,rk,3,rng.uniform(.75,.95)) for i in range(8)]; [setattr(r,'location',(0,-60,-90)) for r in rs]
    stonewall(s,rs,(-11,7.35,0),(-1.6,7.35,0),.62,rng); stonewall(s,rs,(1.9,7.35,0),(11,7.35,0),.62,rng); stonewall(s,rs,(-1.6,7.35,-.4),(1.9,7.35,-.4),.40,rng)
    # little stage for musicians and the couple
    flagstones('Stage',-3.4,3.4,4.25,6.95,.42,fm,8,h=.10); st=bpy.data.objects['Stage']; st.location.z=.40; stonewall(s,rs,(-3.4,4.3,-.02),(3.4,4.3,-.02),.36,rng,.30,.115); rbox('StageCore',(-3.35,4.35,0),(3.35,6.95,.375),rk,.03,1)
    kt=kilim_tex(); kilim_obj('K1',1.7,2.5,(.95,5.55,.40),math.pi/2,kt,1); kilim_obj('K2',1.5,2.2,(-1.75,5.6,.40),math.pi/2+.03,kt,2)
    # small loose stones and gravel on the dance floor
    for i in range(240):
        px,py=rng.uniform(-5,5),rng.uniform(-5,4); sz=rng.lognormal(-5.3,.45); inst(s,rs[i%8],(px,py,sz*.2),(0,0,rng.uniform(0,6)),min(sz,.012) if abs(py)<.7 else sz)
    # ---- hillside with the stepped village
    x=2.5-np.geomspace(4.2,100,190); y=np.linspace(-6,110,230); X,Y=np.meshgrid(x,y,indexing='ij'); EX=lambda Y:np.clip((np.asarray(Y)-8.)*.30,0,7.2)            # the hillside swings in behind the terrace
    slope=lambda X,Y:np.clip(-X-9.5+EX(Y),0,None)*.62-3.0*smooth(-Y,-30,6)*0-np.clip(Y-8,0,None)*.10+1.3*fbm(X*.09,Y*.09,5,7)*smooth(-X+EX(Y),10,20)-2.6*(1-smooth(-X+EX(Y),9,13))-26*(1-smooth(-X+EX(Y),7.6,9.6))*smooth(Y,7.5,10); Zs=slope(X,Y)+.18*fbm(X*.8,Y*.8,4,9); hm=soil_mat('Hill',(.13,.10,.055),(.27,.215,.125),.5); mesh('Hillside',*grid(np.stack([X,Y,Zs],-1))[:2],[hm])
    ds=drystone_mat('DryStone'); rf=plaster_mat('RoofMud',(.33,.255,.175),1.2,.7); wd=wood_mat('Beam',(.05,.03,.018),(.16,.10,.06),1,1.2,.75); bl=wood_mat('BlueWood',(.012,.060,.105),(.045,.16,.24),2,1.5,.6); wn=emis('LitWin',(1,.50,.17,1),4.2); wn.cycles.emission_sampling='NONE'; dk=metal_mat('DarkGlass',(.05,.06,.08),.15,.1); MH_=(ds,rf,wd,bl,wn,dk); nh=0
    for row in range(9):
        zr=1.0+row*2.75; yy=6.+rng.uniform(0,3)
        while yy<78:
            w=rng.uniform(4.2,7.5); xr=float(EX(yy))-(9.5+(zr+.10*max(0,yy-8)+1.2)/.62)-rng.uniform(0,.8); 
            if rng.random()<.90-.05*row: house(s,(xr,yy+w/2,zr-.35),w,rng.uniform(3.4,4.6),rng.uniform(2.4,2.75),math.pi/2+rng.normal(0,.06),MH_,rng,.72); nh+=1
            yy+=w+rng.uniform(.1,1.6)
    # ---- valley, mountains, trees
    mountains(s,mount_mat('Mount',(.16,.12,.09),(.22,.165,.085)),-62,62,23,peak=1150,valley=-210,near=10.)
    bk=wood_mat('Bark',(.05,.036,.026),(.16,.12,.085),2,1.6,.85); lf=leaf_mat('PomLeaf'); lp=leaf_mat('PoplarLeaf',(.09,.10,.018),(.34,.25,.045)); lw=leaf_mat('WalnutLeaf',(.05,.075,.016),(.17,.17,.035)); pm=pom_mat()
    tree('Pom',(4.55,3.9,0),3.7,1.0,bk,lf,3,15000,(pm,70),.040); tree('Pom2',(-5.6,5.6,0),3.3,1.0,bk,lf,9,11000,(pm,45),.040); tree('Walnut',(9.2,1.5,0),6.8,1.0,bk,lw,5,16000,None,.085)
    pop=[]; 
    for k in range(3): c=np.stack([np.zeros(16),np.zeros(16),np.linspace(1.6,9.5,16)],1); r=.95*np.sin(np.linspace(.35,2.95,16)); o=leaves(f'Pop{k}',c,r+.12,5200,lp,k+20,.13); V,F,U=tube(np.array([[0,0,-.5],[0,0,4],[0,0,9]]),[.16,.10,.03],8); q=mesh(f'PopT{k}',V,F,[bk]); q.location=o.location=(0,-60,-90); pop.append((o,q))
    rnd=[]; 
    for k in range(3): r2=np.random.default_rng(k+50); c=r2.normal(0,1,(22,3))*[1.1,1.1,.75]+[0,0,2.9]; o=leaves(f'Rnd{k}',c,np.full(22,.85),5200,lw,k+30,.14); o.location=(0,-60,-90); rnd.append(o)
    for i in range(150):
        yy=rng.uniform(10,120); xx=rng.uniform(-.45,.75)*yy; 
        if xx<-9+float(EX(yy)): continue
        zz=-9-.36*(yy-8)+1.5*rng.normal() if yy>14 else -7.; k=i%3; sc=rng.uniform(.7,1.25)
        if rng.random()<.55: [inst(s,q,(xx,yy,zz),(0,0,rng.uniform(0,6)),sc,'pop') for q in pop[k]]
        else: inst(s,rnd[k],(xx,yy,zz),(0,0,rng.uniform(0,6)),sc*.95,'tr')
    for i in range(46): yy=rng.uniform(8,70); q=rng.integers(3); xr=float(EX(yy))-(10.5+rng.uniform(0,24)); inst(s,rnd[q],(xr,yy,float(slope(np.array(xr),np.array(yy)))-.5),(0,0,rng.uniform(0,6)),rng.uniform(.5,.95),'trh')
    # flowers, dry grass at the wall and terrace edges
    gs=leaf_mat('Stem',(.05,.085,.02),(.12,.15,.04)); fl=[flower(f'Fl{k}',k,petal_mat(f'Pet{k}',c),petal_mat(f'Cen{k}',c2),gs,n_,r_,h_) for k,(c,c2,n_,r_,h_) in enumerate((((.75,.035,.02),(.02,.012,.012),5,.027,.32),((.30,.10,.55),(.7,.5,.05),6,.018,.36),((.85,.82,.74),(.85,.55,.05),11,.021,.28),((.85,.55,.05),(.5,.25,.02),8,.018,.24)))]; [setattr(o,'location',(0,-60,-90)) for o in fl]; gm=grass_mat('WGrass',(.17,.16,.05),(.42,.36,.17)); tf=[tuft(f'WT{i}',i+9,gm,45,.24) for i in range(3)]; [setattr(o,'location',(0,-60,-90)) for o in tf]
    def edge_pt():
        q=rng.random()
        if q<.52: return rng.uniform(-10.5,10.5),7.0-abs(rng.normal(0,.16)),0.
        if q<.70: return rng.uniform(-3.5,3.5),4.05-abs(rng.normal(0,.08)),0.
        if q<.85: return -5.2-abs(rng.normal(0,.6)),rng.uniform(-4,7),0.
        return 4.9+abs(rng.normal(0,.6)),rng.uniform(-4,7),0.
    for i in range(620): px,py,pz=edge_pt(); inst(s,fl[rng.choice(4,p=[.36,.24,.24,.16])] if rng.random()<.62 else tf[i%3],(px,py,pz-.01),(rng.normal(0,.1),rng.normal(0,.1),rng.uniform(0,6.3)),rng.uniform(.75,1.35),'fl')
    # ---- lights: bulbs, silk flags, lanterns
    blb=emis('Bulb',(1,.60,.24,1),26); blb.cycles.emission_sampling='NONE'; cord=klash.cloth_layer_mat('Rope',(.10,.075,.05)); pole=wood_mat('Pole',(.06,.036,.02),(.19,.12,.07),2,1.4,.7); vm=[sheer(f'Flag{i}',PAL[c][1],alpha=.75,hem=.40,hemh=.10,tile=.22) for i,c in enumerate(('burgundy','orange','emerald','violet','royal','champagne'))]
    for px,py,h in((-5.3,6.7,4.3),(5.5,6.7,4.4),(-5.7,-.6,4.2),(6.0,-1.0,4.3),(.1,7.1,4.7)): V,F,U=tube(np.array([[px,py,0],[px+.03,py,h*.5],[px,py,h+.1]]),[.055,.048,.038],12); mesh('PoleO',V,F,[pole],uv=U)
    P_=lambda a:np.array(a,float)
    for p,q,sg,fg in((P_((-5.3,6.7,4.3)),P_((.1,7.1,4.7)),.62,1),(P_((.1,7.1,4.7)),P_((5.5,6.7,4.4)),.62,1),(P_((-5.7,-.6,4.2)),P_((.1,7.1,4.7)),1.15,0),(P_((6.0,-1.0,4.3)),P_((.1,7.1,4.7)),1.15,0),(P_((-5.7,-.6,4.2)),P_((-5.3,6.7,4.3)),.6,0),(P_((6.,-1.0,4.3)),P_((5.5,6.7,4.4)),.6,0)):
        u=np.linspace(0,1,70); C=p+(q-p)*u[:,None]; C[:,2]-=sg*4*u*(1-u); V,F,U=tube(C,.006,6); mesh('Rope',V,F,[cord]); n=int(np.linalg.norm(q-p)/.27); g=Geo()
        for i in range(n):
            t=(i+.5)/n; c=p+(q-p)*t; c[2]-=sg*4*t*(1-t)
            if fg and i%3!=1:
                a=np.meshgrid(np.linspace(-.13,.13,12),np.linspace(0,1,14),indexing='ij'); W_=.36; V,F,U=grid(np.stack([c[0]+a[0]*(1-.2*a[1]),c[1]+.03*np.sin(a[0]*30+i)*a[1]+.05*a[1]*math.sin(i*1.7),c[2]-.01-a[1]*W_*(1-np.abs(a[0])/.13*.5)],-1)); mesh('FlagO',V,F,[vm[(i*5)%6]],uv=U*[.26,.40])
            else: g2=np.linspace(0,np.pi,9); V,F,U=grid(np.stack([np.stack([c[0]+.026*np.sin(b)*np.cos(k:=np.linspace(0,2*np.pi,12)),c[1]+.026*np.sin(b)*np.sin(k),c[2]-.052+.036*np.cos(b)],1) if False else np.stack([c[0]+.026*np.sin(b)*np.cos(np.linspace(0,2*np.pi,12)),c[1]+.026*np.sin(b)*np.sin(np.linspace(0,2*np.pi,12)),np.full(12,c[2]-.052+.036*np.cos(b))],1) for b in g2])); g.add(V,F,0,U)
        if g.n: g.build('Bulbs',[blb])
    ml=metal_mat('LanternM',(.45,.30,.13),.3,.4); gl=glass_mat('LanternG'); ff=emis('LanternF',(1,.50,.14,1),70)
    for px,py,pz in((-4.4,7.3,.66),(-2.9,7.3,.66),(3.1,7.3,.66),(4.6,7.3,.66),(-3.1,4.45,.42),(3.1,4.45,.42),(-7.2,7.3,.66),(7.0,7.3,.66)): lantern(s,(px,py,pz),ml,gl,ff,1.35)
    for px,py,pz,e in((-3.1,4.3,.75,14),(3.1,4.3,.75,14),(.1,5.2,3.3,55)): l=bpy.data.lights.new('Pt','POINT'); l.energy=e; l.color=(1,.56,.24); l.shadow_soft_size=.10; o=bpy.data.objects.new('Pt',l); s.collection.objects.link(o); o.location=(px,py,pz)
    people(s,rng,pole)
    # rose petals drifting down
    pt=petal_mat('RosePetal',(.62,.03,.06)); pw=petal_mat('WhitePetal',(.86,.74,.66)); src=[]
    for k,mm in enumerate((pt,pw)): a=np.meshgrid(np.linspace(-1,1,7),np.linspace(0,1,7),indexing='ij'); w=np.sin(np.pi*np.clip(a[1],.06,.97))**.6; V,F,U=grid(np.stack([a[0]*w*.012,a[1]*.026-.013,.006*(a[0]*w)**2+.004*np.sin(a[1]*3)],-1)); o=mesh(f'Petal{k}',V,F,[mm]); o.location=(0,-60,-90); src.append(o)
    for i in range(190):
        o=inst(s,src[i%2],(0,0,0),(0,0,0),rng.uniform(.8,1.5),'petal'); px,py,pz=rng.uniform(-3.2,3.2),rng.uniform(-5.,4.),rng.uniform(.3,5.2); vz=rng.uniform(.38,.62); ph=rng.random(4)*6.28; o.rotation_mode='XYZ'
        for f in range(-6,FR+12,12): t=f/FPS; o.location=(px+.16*math.sin(1.3*t+ph[0])+.10*t,py+.12*math.sin(1.1*t+ph[1]),(pz-vz*t-.02)%5.2+.02); o.rotation_euler=(ph[2]+2.6*t,ph[3]+1.9*t,ph[0]+t); jump=f>-6 and ((pz-vz*t)%5.2)>((pz-vz*(t-12/FPS))%5.2); o.keyframe_insert('location',frame=f); o.keyframe_insert('rotation_euler',frame=f)
        for fc in curves(o):
            for kp in fc.keyframe_points: kp.interpolation='LINEAR'
    dust(s,(0,.4,.8),(6,5.,1.9),520,.0011,FR,5,drift=(.03,.0,.012),color=(1,.80,.55))
    sky(s,SUN,((1.0,.47,.17),(.60,.30,.27),(.115,.13,.28),(1.,.47,.14),(1.,.46,.26)),.80,1.0,1.2,8.1); sunlamp(s,SUN,8.5,(1,.52,.22),1.5); area(s,(2.2,-8.5,4.2),(0,.5,1.),4.,210,(.80,.80,1.)); area(s,(-3.6,-4.8,3.4),(0,0,1.),1.2,95,(1,.66,.36)); area(s,(3.8,-4.6,3.4),(0,0,1.),1.2,80,(1,.66,.36))
    fogify(SUN,(.46,.32,.32,1),(1.,.54,.23,1),.0013,z0=-30,H=70.,near=8.,haze=.00020)
    c=camera(s,36,2.8); c.data.dof.aperture_blades=0
    for f in range(0,FR,3):
        t=f/FR; u=smooth(t,.30,.99); n=hand(f/FPS,31)*(1-.75*u); a0=.60*f/180./RC; dx=RC*math.sin(a0); c.data.lens=40*(1-u)+30*u; c.data.keyframe_insert('lens',frame=f); bob=.006*math.sin(2*math.pi*f/BEAT)*(1-u); L0=np.array([-.50+dx,-.90,.150+bob])*(1-u)+np.array([.30,-6.9,3.05])*u; L0[2]+=.35*math.sin(math.pi*u)*0; L0=L0+n[:3]*.006; T0=np.array([.12+dx,.02,.125])*(1-u)+np.array([.05,2.0,1.28])*u+n[3:]*.005; key_mat(c,look(L0,T0,.008*n[1]),f); fo=np.array([.10+dx,0,.09])*(1-u)+np.array([0,.2,1.])*u; c.data.dof.focus_distance=float(np.linalg.norm(L0-fo)); c.data.dof.keyframe_insert('focus_distance',frame=f)
    s.view_settings.exposure=.25; s.render.use_motion_blur=True; s.render.motion_blur_shutter=.45; sunpos(s,c,SUN,range(0,FR),os.path.join(ROOT,'work','sun_s3.json'))
def curves(o):
    act=o.animation_data.action
    try: return list(act.fcurves)
    except AttributeError: return [c for l in act.layers for st in l.strips for b in st.channelbags for c in b.fcurves]
def people(s,rng,pole):
    hi=klash.build('KlashDad','wed',lod='hi'); hi.location=(0,-60,-90); lo=klash.build('KlashLo','wed',seed=3,lod='lo'); lo.location=(0,-60,-90)
    sk=[skin_mat(f'DSkin{i}',t,o_,c_,.0) for i,(t,o_,c_) in enumerate((('skin_middleage_caucasian_male.jpg',.35,(.80,.62,.48)),('skin_young_caucasian_male.jpg',.1,(.84,.66,.52)),('skin_old_caucasian_male.jpg',.7,(.80,.62,.50))))]; skw=[skin_mat(f'WSkin{i}','skin_young_caucasian_female.jpg',0,c_,.0) for i,c_ in enumerate(((.88,.70,.55),(.80,.62,.48)))]; sh=shared(); CW={}; CM={}; cast={}
    def put(nm,i,loc,rot_,col=None,shoe=None,veil=None):
        if not have(nm): return None
        ch=cast.setdefault(nm,CAST[nm]()); fem=ch.kind[0]=='f'; mt=CW.setdefault(col,None) or CW.__setitem__(col,woman(col,sh,veil)) or CW[col] if fem else CM.setdefault(col,None) or CM.__setitem__(col,man(col,sh)) or CM[col]
        ob=ch.load(s,mt,offset=loc,shoes=shoe or lo,skin=(skw[i%2] if fem else sk[2 if nm in('sitm','pipe') else i%2]),tag=f'_{i}'); r=ob[0].parent; r.rotation_euler=(0,0,rot_); return r
    only=os.environ.get('ONLYDAD')
    for i,nm in enumerate(LINE):
        k=i-ID
        if only and abs(k)>1: continue
        th=k*DN/RC; loc=(RC*math.sin(th),RC*(1-math.cos(th)),0.); put(nm,i,loc,th,COLS[i] if nm[0]=='w' else (0 if i==ID else [1,2,3,4,5][i%5]),hi if i==ID else lo)
    if only: return
    z=.415
    r=put('drum',30,(1.55,5.35,z),math.pi+.12,1); 
    if r:
        Z=np.load(os.path.join(ROOT,'caches','drum_shoes.npz'))['prop']; hd=dohol(plaster_mat('DrumSkin',(.62,.50,.34),7.,.25),wood_mat('DrumWood',(.10,.045,.02),(.34,.17,.08),0,2.,.4),klash.cloth_layer_mat('DrumRope',(.55,.47,.34)),fringe_mat()); h=cast['drum'].h; b=h.P[:NB]; w=h.head['spine05']; fy=b[(np.abs(b[:,0])<.05)&(np.abs(b[:,2]-w[2])<.1)][:,1].min(); c0=np.array([0.,fy-.375,w[2]+.02]); T=np.eye(4); T[:3,3]=c0; hd.parent=r; follow(hd,[Z[i]@T for i in range(len(Z))])
        A,_=rpc2(cast['drum'].path('body')); 
        for S,L_,rad,bn in(('R',.40,.014,.07),('L',.46,.0045,.02)):
            o=stick(pole,L_,rad,bn); o.parent=r; ids=np.argsort(np.linalg.norm(h.P[:NB]-h.head['finger3-2.'+S],axis=1))[:14]; M_=[]
            for i in range(len(A)): p=A[i][ids].mean(0); q=(Z[i]@np.r_[c0+[(-.205 if S=='R' else .205),.05,.08],1])[:3]; dr=q-p; dr/=np.linalg.norm(dr); m_=np.array(Matrix.Translation(p)@Vector(dr).to_track_quat('Z','Y').to_matrix().to_4x4()); M_.append(m_)
            follow(o,M_)
        t=np.linspace(0,1,30); 
    r=put('pipe',31,(.35,5.5,z),math.pi-.10,3)
    if r: Z=np.load(os.path.join(ROOT,'caches','pipe_shoes.npz'))['prop']; h=cast['pipe'].h; mp=mouth_pos(cast['pipe'].rig); o=zurna(wood_mat('ZWood',(.12,.05,.02),(.38,.19,.08),2,3.,.35),bpy.data.materials['Gold'],mp,np.array([0,-.86,-.50])); o.parent=r; follow(o,list(Z))
    # bride and groom on the carpet
    put('clapf',32,(-1.45,5.45,z),math.pi+.12,'bride',veil=(.80,.03,.05)); put('clapm',33,(-2.10,5.55,z),math.pi+.20,5)
    # guests: benches along the wall and both sides
    bench=wood_mat('Bench',(.06,.035,.02),(.20,.125,.07),0,1.4,.6); kt=bpy.data.materials['KilimTex']
    def seat(cx_,cy_,L_,rot_):
        e=bpy.data.objects.new('BenchR',None); s.collection.objects.link(e); e.location=(cx_,cy_,0); e.rotation_euler=(0,0,rot_); P=[rbox('Seat',(-L_/2,-.20,.36),(L_/2,.20,.41),bench,.01)]+[rbox('Leg',(x-.04,-.16,0),(x+.04,.16,.36),bench,.006) for x in(-L_/2+.2,0,L_/2-.2)]; V=np.array([[-L_/2+.1,-.23,.30],[-L_/2+.1,-.21,.425],[-L_/2+.1,.2,.425],[L_/2-.1,-.23,.30],[L_/2-.1,-.21,.425],[L_/2-.1,.2,.425]]); P.append(mesh('Cover',V,np.array([[0,3,4,1],[1,4,5,2]]),[kt],uv=[(0,.0),(1,.0),(1,.12),(0,.12),(0,.12),(1,.12),(1,.45),(0,.45)])); [setattr(p,'parent',e) for p in P]
    gi=50; tog=['clapf','clapm','sitm']; cs=['rose','teal','violet','orange','emerald','royal','champagne','burgundy']
    for sx in(-1,1):
        seat(sx*5.05,1.9,3.0,-sx*math.pi/2); 
        for j in range(4): nm='sitm' if j%2==0 else ('sitm' if j==3 else 'sitm'); put(nm,gi,(sx*4.98,.75+j*.76,0),sx*math.pi/2+rng.normal(0,.08),[2,4,3,1,5,0][(gi)%6]); gi+=1
        for j in range(5): nm=tog[(j+(sx>0))%2]; put(nm,gi,(sx*(5.75+.12*rng.normal()),-.2+j*.74,0),sx*math.pi/2+rng.normal(0,.15),cs[gi%8] if nm=='clapf' else gi%6); gi+=1
        for j in range(3): nm=tog[(j+(sx<0))%2]; put(nm,gi,(sx*(3.95+j*.62),6.35+.08*rng.normal(),0),math.pi+sx*.25+rng.normal(0,.1),cs[gi%8] if nm=='clapf' else gi%6); gi+=1
