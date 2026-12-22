"""Shot 2: grandfather walks a stony mountain path at dawn."""
from outdoor import *; from chars import *; from village import *
FR=180
RENDER=dict(spp=6)
AZ=math.radians(11); EL=math.radians(9.0); SUN=np.array([math.sin(AZ)*math.cos(EL),math.cos(AZ)*math.cos(EL),math.sin(EL)])
def H_(x,y):
    """full terrain height, equals ground() on the path"""
    p=ground(x,y); off=np.abs(x-.02*np.sin(y)); w=smooth(off,.42,1.1); wf=smooth(-x,1.1,4.); L_=np.clip(-x-.5,0,None); R_=np.clip(x-.62,0,None); far=L_*.42+.05*L_**1.5-R_*.55-.16*R_**1.6
    det=.055*fbm(x*1.3+5,y*1.3,5,3)+.020*fbm(x*5,y*5,4,9); return p+far+det*(w*1.7+.05)+wf*(.55*fbm(x*.55,y*.55,6,31,ridged=True)-.35)+.25*wf*fbm(x*1.7,y*1.7,5,33)+.0045*fbm(x*14,y*14,3,20)*(1+2*w)-.012*np.exp(-(x/.35)**2)
def build(s):
    s.frame_start=0; s.frame_end=FR-1; rng=np.random.default_rng(12)
    sm=soil_mat('Soil'); rk=rock_mat('Limestone'); rk2=rock_mat('Stone2',(.17,.145,.12),(.36,.315,.26),.2,2.2)
    # near terrain, dense around the path
    x=np.concatenate([-np.geomspace(14,1.0,70),np.linspace(-.98,1.25,150),np.geomspace(1.27,30,80)]); y=np.concatenate([np.linspace(-4.5,9,560),np.geomspace(9.1,46,90)]); X,Y=np.meshgrid(x,y,indexing='ij'); Z=H_(X,Y); V,F,U=grid(np.stack([X,Y,Z],-1)); mesh('Terrain',V,F[:,::-1] if False else F,[sm],uv=U)
    mountains(s,mount_mat('Mount'),-62,62,5,peak=1250,valley=-300,near=24.)
    rocks=[rock(f'Rock{i}',i+3,rk if i%2 else rk2,4,rng.uniform(.45,.75)) for i in range(7)]; 
    for r in rocks: r.location=(0,-60,-90)
    # stepping stones: flat slabs whose tops sit exactly under the soles
    for i,(sx,sy,h,a,b,rz_) in enumerate(_STONES()):
        src=rocks[i%7]; bz=max(v.co.z for v in src.data.vertices); V=np.empty(len(src.data.vertices)*3); src.data.vertices.foreach_get('co',V); V=V.reshape(-1,3).copy(); V/= [np.abs(V[:,0]).max(),np.abs(V[:,1]).max(),np.abs(V[:,2]).max()]; r2=np.hypot(V[:,0],V[:,1]); top=V[:,2]>0; V[:,2]=np.where(top,np.minimum(V[:,2]*2.4,1.)+.05*(noise2(V[:,0]*3+i,V[:,1]*3,i)),V[:,2]); V=V*[a*.78,b*1.05,1]; V[:,2]=np.where(V[:,2]>0,V[:,2]*(h+.004),V[:,2]*.05); F=np.array([p.vertices[:] for p in src.data.polygons]); o=mesh('Slab',V,F,[rk]); o.location=(sx,sy,float(ground(sx,sy))-.004); o.rotation_euler=(.05,0,rz_)
    foot=np.array([(q[0],q[1]) for q in _STONES()])
    k=0
    while k<900:
        u=rng.random(); px=rng.normal(0,1.0) if u<.5 else rng.uniform(-9,4); py=rng.uniform(-2.6,9.5) if u<.85 else rng.uniform(9,30); sz=rng.lognormal(-3.55,.62) if abs(px)<.55 else rng.lognormal(-2.7,.75)
        if abs(px)<.5 and (np.hypot(*(foot-[px,py]).T).min()<.17+sz or sz>.055): k+=.2; continue
        if abs(px)<.75 and sz>.12: continue
        if -1.5<px<0 and sz>.07: continue
        z=float(H_(np.array(px),np.array(py))); inst(s,rocks[rng.integers(7)],(px,py,z-.15*sz),(rng.normal(0,.3),rng.normal(0,.3),rng.uniform(0,6.3)),sz,'rk'); k+=1
    for px,py,sz in((-2.2,1.9,.52),(-2.6,4.6,.9),(-1.75,7.0,.45),(1.25,4.4,.33),(-2.8,7.5,1.3),(1.05,1.55,.20),(1.5,7.2,.5)): inst(s,rocks[int(sz*50)%7],(px,py,float(H_(np.array(px),np.array(py)))-.1*sz),(.2,.1,px*3),sz,'boulder')
    gm=grass_mat('DryGrass'); tf=[tuft(f'Tuft{i}',i,gm,70 if i<4 else 40,[.16,.22,.27,.33,.12][i]) for i in range(5)]
    for t in tf: t.location=(0,-60,-90)
    k=0
    while k<2100:
        px=rng.normal(0,.75) if rng.random()<.5 else rng.uniform(-9,3.2); py=rng.uniform(-2.4,8.5) if rng.random()<.86 else rng.uniform(8,24)
        cl=noise2(np.array(px*1.1),np.array(py*1.1),77); 
        if cl<-.12+(.42 if abs(px)<.30 else 0) or np.hypot(*(foot-[px,py]).T).min()<.14: k+=.3; continue
        if -1.9<px<-.12 and py<5.2: continue
        if px<-.9 and px>-1.7 and 1.0<py<5.8 and rng.random()<.6: continue          # keep the lens corridor clear
        inst(s,tf[4 if abs(px)<.34 else rng.integers(5)],(px,py,float(H_(np.array(px),np.array(py)))),(rng.normal(0,.12),rng.normal(0,.12),rng.uniform(0,6.3)),rng.uniform(.65,1.3),'gr'); k+=1
    country(s,rng,rocks,foot)
    # the grandfather
    shoe=klash.build('KlashSrc','path',lod='mid'); shoe.location=(0,-60,-90); mats=dict(shal=shal_mat('ShalElder',(.034,.029,.029),(.066,.057,.055),(.016,.013,.013),.0062),sash=wrap_mat('SashOlive',(.20,.17,.045),(.105,.088,.022),.017),turban=wrap_mat('TurbanOlive',(.120,.115,.024),(.016,.015,.022),.078),sock=sock_mat('WoolSock',(.20,.165,.125)),felt=felt_mat('Pastak'))
    if not os.environ.get('NOCHAR'): CH['elder']().load(s,mats,shoes=shoe,skin=skin_mat('ElderSkin','skin_old_caucasian_male.jpg',.8,(.80,.64,.52),.0))
    # light
    sky(s,SUN,((.62,.42,.30),(.30,.36,.47),(.085,.15,.29),(1.,.62,.30),(.95,.62,.46)),.62,1.35,1.0,3.3); sunlamp(s,SUN,5.2,(1,.66,.38),1.4); sunlamp(s,np.array([-.55,-.62,.56]),.85,(.80,.86,1.),50)
    fogify(SUN,(.50,.50,.55,1),(1.0,.70,.45,1),.0011,z0=-60,H=110.,near=3.,haze=.00017)
    dust(s,(0,3.0,.8),(2.6,6.,1.5),200,.0007,FR,3,drift=(.02,.01,.008),color=(1,.85,.65))
    c=camera(s,30,3.2); v=STRIDE/CYC; Ls=[];Ts=[];Fd=[]
    for f in range(0,FR,3):
        u=smooth(f/FR,.16,.96); yb=v*f; n=hand(f/FPS,14)*(1-.72*u)            # calmer once the sky fills the frame
        g0=float(ground(0,yb)); a=math.radians(-20+(-16)*u); d=.86*(1-u)+1.88*u; L0=np.array([.05+d*math.sin(a),yb+.02-d*math.cos(a),g0+.10*(1-u)+.62*u-.055*d])+n[:3]*.007; T0=np.array([.02,yb+.10,g0+.12])*(1-u)+np.array([.10,yb+.10,g0+.93])*u+n[3:]*.006; key_mat(c,look(L0,T0,.008*n[1]),f); fo=np.array([0,yb-.05,ground(0,yb)+.08])*(1-u)+np.array([0,yb,.55+ground(0,yb)])*u; c.data.dof.focus_distance=float(np.linalg.norm(L0-fo)); c.data.dof.keyframe_insert('focus_distance',frame=f)
    s.view_settings.exposure=.35; c.data.lens=30; s.render.use_motion_blur=True; s.render.motion_blur_shutter=.45; sunpos(s,c,SUN,range(0,FR),os.path.join(ROOT,'work','sun_s2.json'))
def country(s,rng,rocks,foot):
    """wildflowers on the verge, a dry-stone terrace wall, the stepped village waking up across the valley, birds"""
    gs=leaf_mat('Stem2',(.075,.095,.03),(.17,.17,.06)); P=(((.62,.045,.02),(.03,.015,.012),5,.024,.24),((.30,.13,.50),(.55,.38,.06),6,.016,.28),((.82,.78,.68),(.80,.50,.05),11,.018,.21),((.80,.52,.07),(.45,.22,.02),8,.015,.19)); fl=[flower(f'WF{k}',k+7,petal_mat(f'WP{k}',a),petal_mat(f'WC{k}',b),gs,n_,r_,h_) for k,(a,b,n_,r_,h_) in enumerate(P)]; [setattr(o,'location',(0,-60,-90)) for o in fl]; k=0
    while k<330:
        px=(rng.uniform(.30,2.6) if rng.random()<.72 else rng.uniform(-3.2,-1.9)); py=rng.uniform(-1.2,9.); c=noise2(np.array(px*.9+9),np.array(py*.9),41)
        if c<.0 and rng.random()<.75: k+=.25; continue
        if np.hypot(*(foot-[px,py]).T).min()<.16: k+=.25; continue
        inst(s,fl[int(rng.choice(4,p=[.22,.26,.30,.22]))],(px,py,float(H_(np.array(px),np.array(py)))-.012),(rng.normal(0,.12),rng.normal(0,.12),rng.uniform(0,6.3)),rng.uniform(.7,1.2),'wf'); k+=1
    for y0 in np.arange(2.2,9.,1.1): p=(2.55,y0,float(H_(np.array(2.55),np.array(y0)))-.08); q=(2.6,y0+1.12,float(H_(np.array(2.6),np.array(y0+1.12)))-.08); stonewall(s,rocks,p,q,.50,rng,.36,.12)
    # opposite slope with the village
    x=np.linspace(4,125,150); y=np.linspace(52,150,130); X,Y=np.meshgrid(x,y,indexing='ij'); env=smooth(X,4,34)*(1-.55*smooth(X,85,125)); zf=lambda X,Y:-34+(Y-52)*.60*(.35+.65*smooth(X,4,34)*(1-.55*smooth(X,85,125)))+2.2*fbm(X*.05,Y*.05,5,51); hm=soil_mat('Slope2',(.115,.095,.055),(.25,.205,.125),.4); mesh('Slope',*grid(np.stack([X,Y,zf(X,Y)+.25*fbm(X*.6,Y*.6,4,9)],-1))[:2],[hm])
    ds=drystone_mat('DryStone2'); rf=plaster_mat('RoofMud2',(.33,.255,.175),1.2,.7); wd=wood_mat('Beam2',(.05,.03,.018),(.16,.10,.06),1,1.2,.75); bl=wood_mat('BlueWood2',(.012,.060,.105),(.045,.16,.24),2,1.5,.6); wn=emis('LitWin2',(1,.52,.20,1),2.6); wn.cycles.emission_sampling='NONE'; dk=metal_mat('DarkGlass2',(.05,.06,.08),.15,.1)
    for row in range(8):
        yr=95+row*4.7; xx=33+rng.uniform(0,4)+abs(row-3.5)*2.2
        while xx<88-abs(row-3)*3.0:
            w=rng.uniform(4.4,7.4)
            if rng.random()<.88: house(s,(xx+w/2,yr+rng.uniform(-.5,.5),float(zf(np.array(xx+w/2),np.array(yr)))+.1),w,rng.uniform(3.6,4.6),rng.uniform(2.4,2.75),-.32+rng.normal(0,.07),(ds,rf,wd,bl,wn,dk),rng,.30)
            xx+=w+rng.uniform(.1,1.5)
    lw=leaf_mat('Walnut2',(.05,.065,.018),(.16,.15,.04)); lp=leaf_mat('Poplar2',(.08,.09,.02),(.27,.21,.045)); T=[]
    for k in range(3): r2=np.random.default_rng(k+80); o=leaves(f'RT{k}',r2.normal(0,1,(22,3))*[1.1,1.1,.75]+[0,0,2.9],np.full(22,.85),3600,lw,k+30,.16); T.append(o); o2=leaves(f'PT{k}',np.stack([np.zeros(16),np.zeros(16),np.linspace(1.,9.5,16)],1),.95*np.sin(np.linspace(.35,2.95,16))+.12,3400,lp,k+20,.15); T.append(o2)
    [setattr(o,'location',(0,-60,-90)) for o in T]
    for i in range(120): xx,yy=rng.uniform(8,115),rng.uniform(56,140); inst(s,T[rng.integers(6)],(xx,yy,float(zf(np.array(xx),np.array(yy)))-.4),(0,0,rng.uniform(0,6)),rng.uniform(.6,1.1),'vt')
    # birds
    bm,n=mat('Bird'); n.set(n.b,'Base Color',(.02,.018,.018,1)); u=np.linspace(-1,1,13)
    for i in range(9):
        w=lambda up:grid(np.stack([np.stack([u*.42,-.10*np.abs(u)**1.5+c*(.085*(1-np.abs(u)**1.3)+.012),up*np.abs(u)**1.15*.30-.10*np.abs(u)**3*(up>0)],1) for c in(-1,0,1)],1)); V,F,_=w(1.); o=mesh(f'Bird{i}',V,F,[bm]); o.shape_key_add(name='Basis'); k=o.shape_key_add(name='down'); k.data.foreach_set('co',w(-.55)[0].astype(np.float32).ravel()); p0=np.array([15+rng.normal(0,2.2),30+rng.normal(0,3),9.2+rng.normal(0,.9)]); vel=np.array([1.5,.4,.10]); ph=rng.uniform(0,6.28); fr=rng.uniform(2.3,3.); o.rotation_euler=(0,0,-1.3)
        for f in range(0,FR,2): t=f/FPS; k.value=.5+.5*math.sin(2*math.pi*fr*t+ph); k.keyframe_insert('value',frame=f); o.location=p0+vel*t+np.array([.12*math.sin(t+ph),0,.10*math.sin(1.7*t+ph)]); o.keyframe_insert('location',frame=f)
def _STONES():
    import rig; return rig._ST
