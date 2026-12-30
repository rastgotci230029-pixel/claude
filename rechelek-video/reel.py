"""خەج و سیامەند: vertical reel for Rechelek, everything built and rendered in Blender (Cycles CPU).
  python reel.py render [shot ...]   render missing frames (resumable; skips existing)
  python reel.py test OUT.jpg k...   one still per shot (k = shot or shot@fraction), tiled
  python reel.py finish              sound + captions + cross-dissolves -> out/khej_siyamend_reel.mp4"""
import sys,os,time,subprocess,warnings;warnings.filterwarnings('ignore')
HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE)
import numpy as np
FPS=15;OUT=30;W,H=720,1280;XF=.6
CAP=["خەج و سیامەند — ئەفسانەیەکی کۆنی کوردی","سیامەند هەتیو بوو؛ چیا دایکی بوو.","خەجێ کچی ماڵێکی گەورە بوو، حەوت برای هەبوو.","لە سەر کانی یەکتریان بینی.","براکان ڕازی نەبوون.","شەوێک خەجێ کڵاشەکانی گرتە دەست و دەرچوو.","لە سیپان، دوور لە هەمووان، ژیانێکیان دروست کرد.","ڕۆژێک گایەکی کێوی، یاری نێرێکی گەنجی زەوت کرد.","خەجێ گریا. سیامەند کەوانەکەی هەڵگرت.","گای بریندار لە هەڵدێرەکەوە فڕێی دا خوارەوە.","«من جارێک ماڵم هەڵبژارد. دووەم جار هەڵنابژێرمەوە.»","دەڵێن بەهاران لەوێ دوو گوڵ دەڕوێن، تەنیشت بە تەنیشت."]
DUR=[4.8,4.4,5.0,4.4,3.8,5.2,5.4,5.4,5.0,5.0,6.2,5.8,4.2]
N=[round(d*FPS) for d in DUR];START=[sum(N[:i])/FPS-XF*i for i in range(len(N)+1)]
fdir=lambda k:f'{HERE}/frames/s{k:02d}'
def setup():
    global bpy,P_,Wd
    import bpy
    bpy.ops.wm.read_factory_settings(use_empty=True)
    import world as Wd;globals().update({k:v for k,v in vars(Wd).items() if not k.startswith('__')})
    s=bpy.context.scene;s.render.engine='CYCLES';c=s.cycles;c.device='CPU';c.samples=SPP;c.use_adaptive_sampling=True;c.adaptive_threshold=.06;c.use_denoising=True;c.denoiser='OPENIMAGEDENOISE';c.denoising_prefilter='FAST'
    c.max_bounces=3;c.diffuse_bounces=1;c.glossy_bounces=2;c.transmission_bounces=2;c.transparent_max_bounces=12;c.caustics_reflective=c.caustics_refractive=False;c.sample_clamp_indirect=4
    s.render.use_persistent_data=True;s.render.resolution_x,s.render.resolution_y=W,H;s.render.threads_mode='AUTO';s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
    s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=95
def camera(pos,tgt,lens=35,f=None,focus=None,clip=40000):
    from mathutils import Vector
    s=bpy.context.scene
    if not s.camera: o=bpy.data.objects.new('cam',bpy.data.cameras.new('cam'));s.collection.objects.link(o);s.camera=o
    o=s.camera;o.location=pos;o.rotation_euler=(Vector(tgt)-Vector(pos)).to_track_quat('-Z','Y').to_euler();o.data.lens=lens;o.data.clip_end=clip;o.data.clip_start=.05
    if f: o.data.dof.use_dof=True;o.data.dof.aperture_fstop=f;o.data.dof.focus_distance=focus
def cam(a,b,u,lens=35,**k):
    e=u*u*(3-2*u)*.35+u*.65;lerp=lambda p,q:np.array(p,float)*(1-e)+np.array(q,float)*e
    camera(lerp(a[0],b[0]),lerp(a[1],b[1]),lens if not isinstance(lens,tuple) else lens[0]*(1-e)+lens[1]*e,**k)
def stand(p,sep=.10,lx=.27,ly=.0,lz=.80):
    k=p.kk;z=p.b.head['foot.L'][2];q={}
    for S,g in(('L',1),('R',-1)): q['arm'+S]=(V3(g*lx,ly,lz)*k,V3(g*.5,1,0));q['leg'+S]=(V3(g*sep*k,0,z),V3(g*.06,-1,0))
    return q
def breathe(p,q,t,ph=0,a=1.):
    q=dict(q);b=.012*sin(1.7*t+ph)*a;q['spine03']=rot((1,0,0),b)@q.get('spine03',np.eye(3));q['head']=rot((0,0,1),.05*sin(.6*t+ph)*a)@q.get('head',np.eye(3));return q
def kneel(p,bow=.0):
    k=p.kk;z=p.b.head['foot.L'][2];r=p.b.head['root'][2]
    q={'root':(V3(0,0,-r+.36*k),np.eye(3)),'footRL':rot((1,0,0),1.1),'footRR':rot((1,0,0),1.1),'spine04':rot((1,0,0),bow*.5),'spine02':rot((1,0,0),bow*.5)}
    for S,g in(('L',1),('R',-1)): q['leg'+S]=(V3(g*.10*k,.24*k,.10*k),V3(g*.15,-1,-.25));q['arm'+S]=(V3(g*.13,-.30,.50)*k,V3(g*.6,.8,-.2))
    return q
def wind(d,g=1.):
    d=np.array(d,float);return lambda t:d*(1+.5*sin(1.3*t)+.35*sin(3.1*t+1)+.2*sin(5.3*t))*g
def bow_mesh(M):
    b=newobj('bow',np.zeros((40*8,3)),gf(40,8,True),[M['wood']]);s=newobj('bstring',np.zeros((3*6,3)),gf(3,6,True),[M['string']]);a=newobj('arrow',np.zeros((2*6,3)),gf(2,6,True),[M['wood']])
    def tb(c,r,n):
        c=np.array(c,float);t=nrm(np.gradient(c,axis=0));A=nrm(np.cross(t,V3(.31,.2,.93)));B=np.cross(t,A);th=np.linspace(0,2*pi,n,False);r=np.broadcast_to(r,(len(c),));return (c[:,None]+r[:,None,None]*(A[:,None]*np.cos(th)[None,:,None]+B[:,None]*np.sin(th)[None,:,None])).reshape(-1,3)
    def up(grip,d,u,pull,arrow=True):
        """grip point, aim dir d, up dir u, pull 0..1"""
        d=nrm(np.array(d,float));u=nrm(np.array(u,float)-(np.array(u)@d)*d);s_=np.linspace(-1,1,40);h=.66-.07*pull;dep=.20+.13*pull
        c=grip+np.outer(s_*h,u)-np.outer(dep*np.abs(s_)**1.8-.05*np.exp(-((np.abs(s_)-1)/.12)**2),d);setv(b,tb(c,.013-.007*np.abs(s_),8))
        nk=grip-d*(.20+.48*pull);setv(s,tb([c[0],nk if pull>.02 else (c[0]+c[-1])/2,c[-1]],.0022,6));setv(a,tb([nk,nk+d*.80],.0045,6));a.hide_render=not arrow;return nk
    return up
class Upd(list): pass
def dust(P,n,seed,size=.012,col=(1,.8,.55,1.5)):
    """floating motes; returns updater"""
    rs=np.random.RandomState(seed);V,F=ico(1);p=np.array(P[0])+(np.array(P[1])-P[0])*rs.rand(n,3);v=rs.randn(n,3)*.12+[.15,0,.05];s_=size*rs.uniform(.4,1.2,n);M=mat('nofog_mote',(.5,.4,.3),emis=col);o=newobj('motes',(V[None]*s_[:,None,None]+p[:,None]).reshape(-1,3),(F[None]+(np.arange(n)*len(V))[:,None,None]).reshape(-1,3),[M]);o.visible_shadow=False
    a,b=np.array(P[0]),np.array(P[1])
    return lambda t:setv(o,(V[None]*s_[:,None,None]+(a+np.mod(p+v*t+.1*np.sin(t*.8+p[:,[1,2,0]]*3)-a,b-a))[:,None]).reshape(-1,3))
def brothers(M,n=7,seed=0):
    rs=np.random.RandomState(seed);o=[]
    for i in range(n): o.append(Person('brother',M,seed=11+i,height=1.70+.13*rs.rand(),colors=dict(suit=['suit2','suit3','suit'][i%3],turban=['turban','turban2'][i%4==2],sash=['sash2','sash'][i%5==1])))
    return o
def crossed(p): # hands clasped behind the back
    q=stand(p,sep=.11);k=p.kk
    for S,g in(('L',1),('R',-1)): q['arm'+S]=(V3(g*.045,.215,.93)*k,V3(g*1.,.5,-.2))
    return q
# light presets
DAWN=dict(zen=(.10,.17,.33),hor=(.62,.36,.22),glow=(1.5,.62,.18),clouds=.75,cloud_col=(.95,.45,.25))
NIGHT=dict(zen=(.004,.010,.030),hor=(.028,.050,.095),glow=(.05,.08,.14),clouds=.35,cloud_col=(.03,.045,.08),stars=1.4)
# ================= shots: each returns update(t,u)
def far(y,y0,z): return z-1500*(1-ss(y0*.7,y0*2.1,y))
def valley(x,y,edge=12,drop=330,a=.0):
    w=edge+1.2*vn(x*.35,x*0+3,5)+.5*vn(x*1.3,x*0,6);d=ss(0,1,(y-w)/3.);far=ss(200,2600,y)
    return -drop*(1-np.exp(-np.maximum(y-w,0)/60))*d+.35*fbm(x*.25,y*.25,5,2)*(1-d)+far*(fbm(x/1500,y/1500,8,12,ridge=True)*230)+a*(y-edge)*(1-d)
def s1():
    bpy.context.scene.view_settings.exposure=.25
    sky((.28,1,.105),(1,.62,.32),3.4,**DAWN,glow_p=22,fog=(1/5200,-200,420),strength=1.)
    H=lambda x,y:np.maximum(valley(x,y,10.5),far(y,1500,sipan(x,y,-150))) if np.ndim(x) else float(valley(np.array([x*1.]),np.array([y*1.]),10.5)[0])
    HH=lambda x,y:valley(x,y,10.5);terrain(H,terrain_mat());grass(HH,2600,(-6,6),(2.4,10.6),h=.26);rockfield(HH,160,(-6,6),(3,11),smax=.38)
    M=people_mats();a=Person('siyamend',M);b=Person('khej',M);la=V3(-.40,8.6,0);lb=V3(.36,8.55,0);la[2]=H(*la[:2]);lb[2]=H(*lb[:2])
    qa=stand(a);qb=stand(b);qa['armR']=(V3(-.40,.02,.82)*1.0,V3(-.5,1,0));qb['armL']=(V3(.33,.0,.82),V3(.5,1,0));qb['head']=rot((0,0,1),-.35)
    w=wind((1.6,.3,.1));b.settle(qb,lb,pi+.1,floor=lb[2]+.015,wind=w,n=60)
    mc=[mistcard(-300,1500,-160,3200,420,(.95,.62,.42),.75,1),mistcard(300,3400,-130,6000,700,(.9,.6,.45),.7,2),mistcard(0,420,-150,900,170,(.85,.55,.40),.55,3)];d=dust(((-3,5,.2),(3,10,3)),70,1,.006,(1,.6,.3,2))
    def up(t,u):
        a.place(breathe(a,qa,t),la,pi-.12);b.place(breathe(b,qb,t,1),lb,pi+.1);b.cloth(1/FPS,wind=w,floor=lb[2]+.015,t0=t+4,)
        for i,(o,l,wv) in enumerate(mc): l.default_value[0]=i*3.1+t*.012;wv.default_value=t*.05
        d(t);cam(((-.5,1.2,1.75),(-.05,9,2.1)),((.25,2.5,1.9),(0,9,2.25)),u,35)
    return up
def s2():
    sky((.75,-.35,.45),(.55,.68,1.),1.5,zen=(.018,.04,.115),hor=(.13,.17,.30),glow=(.16,.22,.36),clouds=.6,cloud_col=(.12,.14,.24),stars=.7,moon=(-.215,1,.285),fog=(1/7500,-100,500),sun_ang=.02)
    H=lambda x,y:np.maximum(valley(x,y,9.5,240),far(y,1200,sipan(x,y,100,6200,2350,4600)));HH=lambda x,y:valley(x,y,9.5,240)
    terrain(H,terrain_mat(snow=(500,1000)));grass(HH,2200,(-5,5),(2,9.6),h=.24);rockfield(HH,200,(-5,5),(3,10),smax=.5)
    M=people_mats();a=Person('boy',M);l=V3(.0,6.6,0);l[2]=HH(*[np.array([q]) for q in l[:2]])[0];q=stand(a);q['armR']=(V3(-.34,-.20,.88)*a.kk,V3(-.6,.6,-.3));q['curlR']=.9
    st=mat('staff',(.16,.09,.045),.7,bump=(30,.5,'n'));c=np.array([[-.36,-.22,0],[-.345,-.21,.6],[-.355,-.215,1.25]])*a.kk;S=a.tube('staff',c,.013,st,'root')
    kid=Ibex(.55,.22,False,0,3);kl=V3(.95,7.3,0);kl[2]=HH(*[np.array([q_]) for q_ in kl[:2]])[0]
    mc=[mistcard(0,1100,-150,2600,330,(.20,.26,.42),.7,1),mistcard(0,2800,-60,5200,600,(.22,.28,.45),.7,2)]
    def up(t,u):
        a.place(breathe(a,q,t),l,pi-.25);kid.pose(kl,2.2,nod=.12*sin(t*1.1));
        for i,(o,L,wv) in enumerate(mc): L.default_value[0]=i*3+t*.015;wv.default_value=t*.05
        cam(((.5,.8,1.0),(.05,8,1.7)),((.1,1.9,1.35),(.05,8,2.0)),u,35)
    return up
def flat(y1=60,amp=.12):
    return lambda x,y:amp*fbm(x*.3,y*.3,5,2)*ss(0,3,y)+ss(18,220,y)*(fbm(x/170,y/170,7,8,ridge=True)*30+24)+ss(400,2500,y)*(fbm(x/1500,y/1500,8,18,ridge=True)*330+230)
def s3():
    sky((-.75,-.62,.34),(1,.66,.38),4.2,zen=(.13,.22,.42),hor=(.62,.44,.32),glow=(1.1,.55,.25),clouds=.6,cloud_col=(.9,.6,.45),fog=(1/2600,0,300),fogc=(.62,.46,.36))
    H=flat();terrain(H,terrain_mat(snow=(5e4,6e4),grassy=.8,grass=(.16,.13,.06)));house(-5.5,13.2,Hh=5.7,lit=.16);grass(H,1500,(-6,6),(3,13),h=.16,avoid=lambda x,y:(np.abs(x)<1.7+.3*np.sin(y)));rockfield(H,170,(-6,6),(3,13),smax=.16,smin=.02)
    tree((-6.6,17,0),8,4);tree((6.5,21,0),12,7,poplar=True)
    M=people_mats();k=Person('khej',M);B=brothers(M);h1=lambda x,y:float(H(np.array([x]),np.array([y]))[0]);kl=V3(-.2,8.6,h1(-.2,8.6));w=wind((.5,.2,0));qk=stand(k);qk['armL']=(V3(.10,-.17,.93)*k.kk,V3(.8,.5,0));qk['armR']=(V3(-.08,-.18,.92)*k.kk,V3(-.8,.5,0));k.settle(qk,kl,.12,floor=kl[2]+.015,wind=w,n=60)
    X=[-2.02,-1.46,-.90,.52,1.02,1.52,2.02];Y=[10.0,10.5,10.9,11.3,10.9,10.5,10.0]
    BL=[(p,V3(x,y,h1(x,y)),crossed(p) if i in(1,3,6) else stand(p,sep=.11),-.12*x) for i,(p,x,y) in enumerate(zip(B,X,Y))];d=dust(((-3,4,.2),(3,11,4)),80,1,.006,(1,.7,.4,1.5))
    def up(t,u):
        for i,(p,l,q,yw) in enumerate(BL): p.place(breathe(p,q,t,i),l,yw)
        k.place(breathe(k,qk,t),kl,.12);k.cloth(1/FPS,wind=w,floor=kl[2]+.015,t0=t+4);d(t);cam(((-.9,1.6,1.5),(0,10,2.35)),((.3,2.6,1.6),(0,10,2.25)),u,32)
    return up
def s4():
    bpy.context.scene.view_settings.exposure=.55;sky((-.65,-.45,.62),(1,.88,.70),4.2,zen=(.13,.26,.50),hor=(.55,.60,.62),glow=(1.1,.9,.6),clouds=.5,cloud_col=(.9,.86,.8),fog=(1/900,0,120),fogc=(.55,.60,.58))
    pc=V3(0,6.3,0);pr=lambda x,y:np.hypot((x-pc[0])/1.05,(y-pc[1])/1.0)*(1+.08*vn(x*1.5,y*1.5,4));f=flat(amp=.10);H=lambda x,y:f(x,y)-.42*ss(1.12,.80,pr(x,y))+ss(7.6,9.6,y)*(1.7+.5*vn(x*.5,y*.3,4))
    terrain(H,terrain_mat(snow=(5e4,6e4),grass=(.06,.085,.02),grass2=(.12,.12,.04),grassy=.75),r0=.6);av=lambda x,y:pr(x,y)<1.12;grass(H,4600,(-5,5),(1.6,13),h=.30,cols=((.07,.13,.02),(.20,.23,.06)),avoid=av)
    rs=np.random.RandomState(2);th=np.linspace(0,2*pi,30,False)+rs.randn(30)*.06;R_=1.13+rs.randn(30)*.04;rocks(np.c_[pc[0]+1.05*R_*np.cos(th),pc[1]+R_*np.sin(th),rs.rand(30)*.04-.02],rs.uniform(.13,.24,30),4)
    m,wv,bp=water_mat((.012,.035,.03),6,.35);n=60;t_=np.linspace(0,2*pi,n,False);o=newobj('pool',np.c_[1.12*np.cos(t_),1.08*np.sin(t_),0*t_],np.arange(n)[None],[m]);o.location=(pc[0],pc[1],-.13)
    # stone face with wooden spout
    rs2=np.random.RandomState(5);wallstones((-1.5,8.05),(1.5,8.05),-.2,1.75,[(1.38,1.62,.78,.95)],rs2);boxes('spout',[(V3(0,7.75,.80),V3(.17,.75,.035)),(V3(-.085,7.75,.84),V3(.03,.75,.10)),(V3(.085,7.75,.84),V3(.03,.75,.10))],mat('timber',(.085,.05,.028),.6,bump=(30,.6,'n')));boxes('cope',[(V3(0,8.1,1.82),V3(3.3,.5,.14))],mat('cope',(.24,.19,.14),.95,bump=(12,.7,'n'),var=4))
    sm=mat('stream',(.75,.85,.88),.05,spec=.8,trans=.6);ST=newobj('stream',np.zeros((30*10,3)),gf(30,10,True),[sm]);fo,Fo=ico(1);foam=newobj('foam',np.zeros((90*len(fo),3)),(Fo[None]+(np.arange(90)*len(fo))[:,None,None]).reshape(-1,3),[mat('foam',(.8,.88,.9),.2)])
    tree((-3.4,9.6,1.2),7.5,3,nl=14000);tree((3.7,10.8,1.5),9,8,nl=14000);tree((-1.1,17,1.8),13,5,poplar=True);tree((.9,19,1.8),14,6,poplar=True)
    M=people_mats();a=Person('siyamend',M);k=Person('khej',M);h1=lambda x,y:float(H(np.array([x]),np.array([y]))[0]);la=V3(1.02,7.42,h1(1.02,7.5));lk=V3(-1.0,7.30,h1(-1.0,7.4));qa=stand(a);qa['armL']=(V3(.20,-.22,1.02)*a.kk,V3(.8,.6,0));qk=stand(k);ya,yk=-pi/2+.35,pi/2-.45;w=wind((.35,.1,0))
    qk['armL']=(V3(.13,-.29,.96)*k.kk,V3(.9,.5,0));qk['armR']=(V3(-.13,-.27,.90)*k.kk,V3(-.9,.5,0));qk['head']=rot((1,0,0),.06)
    prof=np.array([[.0,.0],[.055,0],[.10,.07],[.115,.14],[.095,.21],[.05,.26],[.042,.30],[.06,.325],[.05,.322]]);th=np.linspace(0,2*pi,28,False);zz=np.linspace(0,8,40);pr_=np.stack([np.interp(zz,range(9),prof[:,i]) for i in(0,1)],1);JV=np.concatenate([np.c_[r*np.cos(th),r*np.sin(th),np.full(28,z)] for r,z in pr_])+V3(0,-.275,.84);jar=k.rigid('jar',JV*k.kk,gf(40,28,True),mat('clay',(.30,.12,.055),.7,bump=(30,.3,'n'),var=6),'root')
    k.settle(qk,lk,yk,floor=lk[2]+.015,wind=w,n=60);d=dust(((-2.5,4,.1),(2.5,9,3)),90,2,.006,(1,.9,.6,1.5))
    def up(t,u):
        z=np.linspace(0,1,30);c=np.c_[.006*np.sin(z*20-t*9),7.40-.22*z**.55,.83-.96*z];r=(.028-.012*z**.4)*(1+.22*np.sin(z*30-t*22)+.12*np.sin(z*71-t*31));tt=np.linspace(0,2*pi,10,False);setv(ST,(c[:,None]+np.stack([np.outer(r*1.3,np.cos(tt)),np.outer(r,np.sin(tt)),0*np.outer(r,tt)],-1)).reshape(-1,3))
        r_=np.random.RandomState(7);ph=np.mod(r_.rand(90)+t*1.6,1);a_=r_.rand(90)*6.28;v=.10+.14*r_.rand(90);P=np.c_[v*ph*np.cos(a_),7.17+v*ph*np.sin(a_),-.13+.30*ph*(1-ph)*(.5+r_.rand(90))];setv(foam,(fo[None]*(.009*(1-ph*.6)*r_.uniform(.4,1.3,90))[:,None,None]+P[:,None]).reshape(-1,3))
        wv.default_value=t*.9;e=ss(.15,.6,u);q=dict(qa);q['head']=rot((0,0,1),0*e);qq=dict(qk);qq['head']=rot((1,0,0),.28*(1-e));a.place(breathe(a,q,t,0,.6),la,ya);k.place(breathe(k,qq,t,2,.6),lk,yk);k.cloth(1/FPS,wind=w,floor=lk[2]+.015,t0=t+4);d(t)
        cam(((-.55,.6,1.25),(0,7,1.45)),((.35,1.5,1.45),(0,7,1.35)),u,35,f=4.,focus=5.6)
    return up
def s5():
    sky((.35,1,.09),(1,.40,.20),2.2,zen=(.045,.06,.11),hor=(.36,.15,.10),glow=(.95,.26,.08),clouds=.95,cloud_col=(.16,.07,.065),glow_p=12,fog=(1/1500,0,200),fogc=(.30,.14,.11))
    H=lambda x,y:flat(amp=.2)(x,y)+.5*ss(3,8,y);terrain(H,terrain_mat(snow=(5e4,6e4)));grass(H,2200,(-6,6),(1.6,11),h=.24);rockfield(H,130,(-6,6),(2,10),smax=.3)
    f=bpy.data.lights.new('fill','AREA');f.energy=170;f.size=5;f.color=(.55,.68,1);o=bpy.data.objects.new('fill',f);o.location=(-3.5,1.0,4);o.rotation_euler=(.85,0,-.5);bpy.context.scene.collection.objects.link(o)
    M=people_mats();B=brothers(M,7,1);h1=lambda x,y:float(H(np.array([x]),np.array([y]))[0]);X=[0,-.80,.84,-1.62,1.70,-2.5,2.55];Y=[6.3,6.75,6.8,7.4,7.45,8.2,8.3];st=mat('staff',(.10,.06,.03),.7);BL=[]
    for i,(p,x,y) in enumerate(zip(B,X,Y)):
        q=crossed(p) if i in(0,3,4) else stand(p,sep=.115)
        if i in(1,2,6): g=-1 if i!=2 else 1;s_='R' if g<0 else 'L';q['arm'+s_]=(V3(g*.36,-.22,1.12)*p.kk,V3(g*.7,.5,-.4));q['curl'+s_]=1.;p.tube('staff',np.array([[g*.375,-.24,0],[g*.372,-.245,.9],[g*.378,-.24,1.75]])*p.kk,.015,st,'root')
        BL.append((p,V3(x,y,h1(x,y)),q,-.10*x))
    mc=mistcard(0,14,1,26,5,(.30,.15,.12),.55,1)
    def up(t,u):
        for i,(p,l,q,yw) in enumerate(BL): p.place(breathe(p,q,t,i*1.3),l,yw)
        mc[1].default_value[0]=t*.02;mc[2].default_value=t*.08;cam(((-.7,1.4,.85),(0,6.5,1.95)),((.45,2.1,.8),(0,6.5,1.95)),u,34)
    return up
def walkpose(p,ph,sp):
    k=p.kk;z=p.b.head['foot.L'][2];L=.30*k;q={'root':(V3(0,0,-.035-.012*cos(2*ph)),rot((0,0,1),.05*sin(ph)))}
    for S,g,o in(('L',1,0),('R',-1,pi)):
        f=((ph+o)/(2*pi))%1
        if f<.6: y=-L+2*L*f/.6;h=0;pt=.0+.45*ss(.42,.6,f)
        else: v=(f-.6)/.4;y=L-2*L*(v*v*(3-2*v));h=.10*sin(pi*v)*k;pt=.5*(1-v)-.25*sin(pi*v)
        q['leg'+S]=(V3(g*.07*k,y,z+h+.05*pt),V3(0,-1,0));q['footR'+S]=rot((1,0,0),pt)
        q['arm'+S]=(V3(g*.24,-.05-.16*sin(ph+o+pi*.6)*(1 if S=='R' else .5),.84)*k,V3(g*.5,1,0))
    return q
def s6():
    sky((.60,-.62,.60),(.55,.70,1.),1.9,**NIGHT,fog=(1/420,0,60),fogc=(.040,.068,.125),fogs=(.06,.10,.17),sun_ang=.015)
    H=lambda x,y:flat(amp=.10)(x,y);terrain(H,terrain_mat(snow=(5e4,6e4)));grass(H,3800,(-7,9),(2.2,15),h=.30,avoid=lambda x,y:np.abs(y-6.2-.25*np.sin(x))<.55);rockfield(H,200,(-7,9),(3,14),smax=.32);house(-8.2,21,W=9,Hh=5.2,lit=.9);tree((4.7,17,.2),8,3);tree((-7.6,16,0),9,6)
    for x in(-6,-3.7): 
        l=bpy.data.lights.new('win','POINT');l.energy=260;l.color=(1,.5,.18);l.shadow_soft_size=.3;o=bpy.data.objects.new('win',l);o.location=(x+1,19.4,2.3);bpy.context.scene.collection.objects.link(o)
    M=people_mats();k=Person('khej',M,colors=dict(shoes=False));sp=1.05;yaw=pi/2-.12;d=V3(sin(yaw),-cos(yaw),0);w=wind((-.9,.1,.05));h1=lambda x,y:float(H(np.array([x]),np.array([y]))[0])
    sh=[k.shoe(M['klash'],S,True) for S in 'LR'];Z=[np.array([v.co for v in o.data.vertices]) for o in sh];per=1.12
    def pos(t): p=V3(-2.7,6.2,0)+d*sp*t;p[2]=h1(p[0],p[1]);return p
    def pz(t):
        q=walkpose(k,2*pi*t/per,sp);q['armR']=(V3(-.26,-.20,.93)*k.kk,V3(-.5,1,-.2));q['curlR']=1.0;q['head']=rot((0,0,1),-.55*ss(2.0,2.9,t)*(1-ss(3.9,4.7,t)));return q
    k.settle(pz(0),pos(0),yaw,n=50,floor=pos(0)[2]+.01,wind=w)
    for i in range(20): tt=-.67+i/30;k.place(pz(tt),pos(0),yaw);k.cloth(1/30,wind=w,floor=pos(0)[2]+.01)
    mc=[mistcard(0,13,.7,30,3.2,(.055,.09,.16),.6,1),mistcard(0,19,1.0,40,4.5,(.055,.09,.16),.6,2)];last=[0]
    def up(t,u):
        for q in(t-1/FPS/2,t): k.place(pz(q),pos(q),yaw);k.cloth(1/FPS/2,wind=w,floor=pos(q)[2]+.01,t0=q+4)
        hd=k.b.P['wrist.R']+k.b.R['wrist.R']@(k.b.tail['wrist.R']-k.b.head['wrist.R'])*1.0;R=rot((0,0,1),yaw)
        for i,(o,z) in enumerate(zip(sh,Z)): r=R@rot((0,0,1),.3*(i*2-1))@rot((1,0,0),1.25+.1*sin(2*pi*t/per+i));setv(o,(z-[0,.06,.05])@r.T+hd+V3(0,0,-.03)+R@V3((i-.5)*.07,0,0))
        for i,(o,l,wv) in enumerate(mc): l.default_value[0]=i*3+t*.02;wv.default_value=t*.08
        x=pos(t)[0]*.80;cam(((x-.1,.7,1.25),(x+.15,7.2,1.75)),((x+.0,1.0,1.35),(x+.15,7.2,1.75)),u,33)
    return up
def s7():
    sky((-.6,.5,.35),(.5,.62,1.),.55,zen=(.012,.028,.085),hor=(.17,.13,.17),glow=(.25,.17,.2),clouds=.4,cloud_col=(.14,.10,.14),stars=1.2,fog=(1/7000,-50,500),fogc=(.15,.13,.19))
    H=lambda x,y:np.maximum(valley(x,y,13,260),far(y,1200,sipan(x,y,350,6000,2300,4300)));HH=lambda x,y:valley(x,y,13,260);terrain(H,terrain_mat(snow=(400,950)));grass(HH,2200,(-5,5),(2,12.6),h=.18,avoid=lambda x,y:np.hypot(x-.05,y-6.4)<1.2);rockfield(HH,170,(-5,5),(2.5,12),smax=.3,avoid=lambda x,y:np.hypot(x,y-6.6)<1.5)
    h1=lambda x,y:float(HH(np.array([x*1.]),np.array([y*1.]))[0]);tent(-1.55,9.8,lambda x,y:h1(float(x),float(y)),tentmat(),yaw=.12,W=4.8,D=3.2,h=2.0)
    boxes('poles',[(V3(-1.55+q*cos(.12),9.8+q*sin(.12),1.0+h1(-1.5,9.8)),V3(.06,.06,2.1)) for q in(-1.5,0,1.5)],mat('timber',(.085,.05,.028),.8))
    F=V3(.05,6.4,h1(.05,6.4));rs=np.random.RandomState(3);th=np.linspace(0,6.283,11,False);rocks(np.c_[F[0]+.36*np.cos(th),F[1]+.36*np.sin(th),F[2]+0*th+.03],rs.uniform(.09,.14,11),2);lg=mat('log',(.03,.018,.012),.9,bump=(30,.7,'n'),emis=(1,.2,.03,.25));boxes('logs',[(F+V3(0,0,.07+.03*i),V3(.55,.07,.07),rot((0,0,1),i*1.1)@rot((0,1,0),.18)) for i in range(4)],lg)
    fl=[flame(F+V3(dx,dy,.08),h,i) for i,(dx,dy,h) in enumerate(((0,0,.85),(-.10,.05,.62),(.11,-.04,.58)))];L=bpy.data.lights.new('fire','POINT');L.color=(1,.42,.12);L.shadow_soft_size=.16;lo=bpy.data.objects.new('fire',L);bpy.context.scene.collection.objects.link(lo)
    M=people_mats();a=Person('siyamend',M);k=Person('khej',M);la=V3(1.12,6.75,h1(1.12,6.75));lk=V3(-1.0,6.7,h1(-1.0,6.7));qa=kneel(a,.12);qk=kneel(k,.14);ya,yk=-pi/2+.40,pi/2-.45;w=wind((.35,.15,0));qa['armL']=(V3(.18,-.42,.62)*a.kk,V3(.8,.5,-.4))
    k.settle(qk,lk,yk,n=80,floor=lk[2]+.012,wind=w);V,Fi=ico(1);n=60;em=newobj('embers',np.zeros((n*len(V),3)),(Fi[None]+(np.arange(n)*len(V))[:,None,None]).reshape(-1,3),[mat('nofog_ember',(1,.3,.05),emis=(1,.30,.04,14))]);em.visible_shadow=False
    up_=bow_mesh(M);up_(V3(1.95,7.6,.66+la[2]),(-.35,.4,0),(.35,.12,1),0,False);mc=mistcard(0,900,-120,2200,280,(.16,.16,.26),.6,1)
    def up(t,u):
        for i,(o,l,wv) in enumerate(fl): l.default_value=(i*3.3,-t*1.5,0);wv.default_value=t*1.3+i
        L.energy=95*(1+.18*sin(t*11)+.12*sin(t*17.3+1)+.1*sin(t*29));lo.location=F+V3(.03*sin(t*9),.03*sin(t*13),.42);r=np.random.RandomState(1);ph=np.mod(r.rand(n)+t*(.25+.25*r.rand(n)),1);P=F+np.c_[(r.rand(n)-.5)*.3+.25*ph*np.sin(ph*7+r.rand(n)*6),(r.rand(n)-.5)*.3+.12*np.sin(ph*5+3*r.rand(n)),.3+ph*2.4];setv(em,(V[None]*(.0042*(1-ph)*r.uniform(.4,1.2,n))[:,None,None]+P[:,None]).reshape(-1,3))
        a.place(breathe(a,qa,t),la,ya);k.place(breathe(k,qk,t,2),lk,yk);k.cloth(1/FPS,wind=w,floor=lk[2]+.012,t0=t+4);mc[1].default_value[0]=t*.02;cam(((-.5,.9,1.3),(0,8,1.75)),((.4,1.7,1.45),(.05,8,1.8)),u,35)
    return up
def ridge(x,y): return .5*fbm(x*.22,y*.22,5,2)+.9*ss(4,10,y)-ss(12.5,17,y)*0-np.where(y>12,300*(1-np.exp(-np.maximum(y-12-1.5*vn(x*.4,x*0,3),0)/40)),0)
def s8():
    sky((.55,.75,.42),(1,.88,.70),4.8,zen=(.16,.30,.56),hor=(.62,.62,.60),glow=(1.15,.95,.7),clouds=.65,cloud_col=(.95,.92,.88),fog=(1/3800,-150,420),fogc=(.60,.63,.66))
    H=lambda x,y:np.maximum(ridge(x,y)+ss(250,2500,y)*fbm(x/1400,y/1400,8,12,ridge=True)*260,far(y,1500,sipan(x,y,-500,7000,2200,4800)));terrain(H,terrain_mat(grassy=.80),warp=.3);grass(ridge,1500,(-7,7),(3,12),h=.17);rockfield(ridge,260,(-7,7),(3.5,12.5),smax=.62)
    h1=lambda x,y:float(ridge(np.array([x*1.]),np.array([y*1.]))[0]);big=Ibex(1.22,1.05,True,.55,1);fem=Ibex(.86,.32,False,.05,2);yng=Ibex(.86,.55,True,.15,3,headdown=.15);mc=[mistcard(0,700,-120,1700,240,(.75,.76,.78),.7,1),mistcard(0,1900,-120,4200,420,(.75,.77,.80),.7,2)];d=dust(((-3,6,.8),(4,11,2.4)),70,3,.008,(1,.9,.7,.8))
    def up(t,u):
        xb=.15+.42*t;xf=1.35+.42*t;yb=9.6;hh=lambda x,y:sum(h1(x+q,y) for q in(-.35,0,.35))/3
        big.pose(V3(xb-1.0,yb,hh(xb-1.0,yb)),-.08,t*4.6,.30,nod=.10+.05*sin(t*4.6));fem.pose(V3(xf-.75,10.5,hh(xf-.75,10.5)),.05,t*5.3+1,.32,nod=.04*sin(t*5));yng.pose(V3(-1.55,7.6,hh(-1.55,7.6)),.55,None,nod=.10*sin(t*.9)-.10*ss(.4,.8,u))
        for i,(o,l,wv) in enumerate(mc): l.default_value[0]=i*3+t*.015;wv.default_value=t*.05
        d(t);cam(((-.7,.2,1.7),(-.15,9,2.05)),((-.1,.9,1.75),(.15,9,2.05)),u,38)
    return up
def s9():
    bpy.context.scene.view_settings.exposure=.75
    sky((-.6,.55,.30),(.80,.72,.78),2.3,zen=(.055,.085,.16),hor=(.25,.24,.30),glow=(.45,.36,.36),clouds=.9,cloud_col=(.20,.19,.24),fog=(1/2600,-60,300),fogc=(.24,.24,.31))
    H=lambda x,y:np.maximum(valley(x,y,12,300),far(y,1500,sipan(x,y,-700,7200,2100,4800)));HH=lambda x,y:valley(x,y,12,300);terrain(H,terrain_mat(),warp=.2);grass(HH,2300,(-5,5),(2,12),h=.22);rockfield(HH,230,(-5,5),(2.5,12),smax=.5,avoid=lambda x,y:(np.abs(x)<1.7)&(np.abs(y-6.6)<1.1))
    M=people_mats();a=Person('siyamend',M);k=Person('khej',M);h1=lambda x,y:float(HH(np.array([x*1.]),np.array([y*1.]))[0]);la=V3(.62,7.2,h1(.62,7.2));lk=V3(-.72,6.3,h1(-.72,6.3));w=wind((-1.1,1.2,.0));yk=.75;ya=-.55
    qk=kneel(k,.42);qk['head']=rot((1,0,0),.42);kk=k.kk
    for S,g in(('L',1),('R',-1)): qk['curl'+S]=.25
    def face(q):
        k.place(q,lk,yk);R=rot((0,0,1),yk);h=k.b.pt('head',(k.b.head['eye.L']+k.b.head['eye.R'])/2+V3(0,-.045,-.115)*kk);p=(h-lk)@R;return p
    p=face(qk)
    for S,g in(('L',1),('R',-1)): qk['arm'+S]=(p+V3(g*.040,-.0,-.03)*kk,V3(g*.8,-.1,-1))
    k.settle(qk,lk,yk,n=80,floor=lk[2]+.012,wind=w);U=bow_mesh(M)
    # aim along local +x (his left), torso side-on
    aim=nrm(V3(1,-.10,.16));base=stand(a,sep=.22);base['headturn']=0
    def up(t,u):
        e=ss(.10,.42,u);p_=ss(.42,.85,u);q=dict(base);q.pop('headturn');z=1.40*a.kk;sh=V3(.16,-.19,z+.09);grip=V3(.36,-.12,.95)*(1-e)+(sh+aim*.60)*e;q['armL']=(grip-aim*.07*e,V3(.2,.3,-1));dr=grip-aim*(.20+.48*p_);q['armR']=(V3(-.20,-.10,.9)*(1-e)+(dr-aim*.07+V3(0,0,0))*e,V3(-.7,.55,.25));q['curlL']=1.;q['curlR']=1.;q['head']=rot((0,0,1),1.15*e);q['spine02']=rot((0,0,1),-.18*e)
        a.place(breathe(a,q,t,0,.5),la,ya);R=rot((0,0,1),ya);ad=R@(aim*e+V3(.55,-.4,-.4)*(1-e));g=a.b.P['wrist.L']+(a.b.R['wrist.L']@(a.b.tail['wrist.L']-a.b.head['wrist.L']))*.8;U(g,ad,V3(0,0,1),p_*.98,e>.55)
        qq=dict(qk);sb=.03*sin(t*5.5)*(.6+.4*sin(t*1.3));qq['spine02']=rot((1,0,0),sb)@qk['spine02'];qq['armL']=(qk['armL'][0]+V3(0,-sb*.35,-sb*.1),qk['armL'][1]);qq['armR']=(qk['armR'][0]+V3(0,-sb*.35,-sb*.1),qk['armR'][1]);k.place(qq,lk,yk);k.cloth(1/FPS,wind=w,floor=lk[2]+.012,t0=t+4)
        cam(((.55,1.2,1.2),(0,7,1.55)),((-.25,1.8,1.35),(0,7,1.55)),u,35)
    return up
def cliff(x,y): # plateau on the left, sheer drop on the right
    e=.62+.10*y+.75*fbm(y*.42+3,x*.22,6,8)*ss(34,17,y);d=np.maximum(x-e,(y-17-2*fbm(x*.25,y*.25,4,1))*.8);g=.30*fbm(x*.3,y*.3,5,2)+.035*(y-5)*ss(3,9,y);p=np.maximum(d,0)
    return g-ss(-.5,.15,d)*.22-np.minimum(p*6.5+1.3*fbm(x*.9,y*.9,5,21,ridge=True)*ss(.1,1.2,p)*np.minimum(p,3),300)
def cliffworld():
    H=lambda x,y:np.maximum(np.maximum(cliff(x,y),-330)+ss(350,2600,y)*fbm(x/1400,y/1400,8,12,ridge=True)*260,far(y,1500,sipan(x,y,900,7600,2250,4800)));terrain(H,terrain_mat(rock=(.21,.18,.155)),nr=1000);g=lambda x,y:cliff(x,y)<-.45
    grass(cliff,1900,(-5,3),(2,16),h=.20,avoid=lambda x,y:g(x,y)|(np.hypot(x+.4,y-5.2)<.75));rockfield(cliff,300,(-5,3),(2.5,16),smax=.42,avoid=g);return lambda x,y:float(cliff(np.array([x*1.]),np.array([y*1.]))[0])
def s10():
    bpy.context.scene.view_settings.exposure=.6
    sky((.3,1,.16),(.9,.80,.80),2.6,zen=(.075,.095,.15),hor=(.40,.37,.39),glow=(.75,.60,.52),clouds=.95,cloud_col=(.30,.28,.31),glow_p=8,fog=(1/900,-60,130),fogc=(.38,.36,.39))
    h1=cliffworld();M=people_mats();U=bow_mesh(M);by=5.3;bx=-.30;U(V3(bx,by,h1(bx,by)+.13),(.85,-.45,.0),(.42,.85,.02),0,False);boxes('arrows',[(V3(bx-.42+.16*i,by-.55+.1*i,h1(bx-.4,by-.5)+.10),V3(.78,.009,.009),rot((0,0,1),.5+.9*i)) for i in range(2)],M['wood'])
    L=bpy.data.lights.new('fill','AREA');L.energy=60;L.size=1.6;L.color=(1,.80,.6);o_=bpy.data.objects.new('fill',L);o_.location=(-1.6,3.2,2.6);o_.rotation_euler=(.75,-.35,0);bpy.context.scene.collection.objects.link(o_)
    I=Ibex(1.22,1.05,True,.6,1,headdown=.25);ix,iy=-.75,12.2;mc=[mistcard(5.0,9,-.2,13,6.,(.50,.47,.48),.75,1),mistcard(4,14,1.2,20,6,(.50,.47,.48),.62,2),mistcard(1.5,4.6,-.9,7,2.6,(.52,.49,.50),.34,3)];d=dust(((-1,4,.0),(3,8,2.5)),70,3,.005,(.8,.7,.6,.7))
    V,F=rockmesh(np.random.RandomState(4),2);pb=[newobj('peb',V*r,F,[rock_mat()]) for r in(.05,.035,.03,.045)]
    def up(t,u):
        I.pose(V3(ix-.10*t,iy+.13*t,h1(ix,iy)+.0),1.9+.12*u,t*3.2,.16,nod=.22+.05*sin(t*1.5))
        for i,o in enumerate(pb):
            q=max(0,t-.5*i-.2);o.location=(.75+.12*i+.55*q,5.7+.5*i,h1(.4,5.7+.5*i)+.10-min(q*q*2.2,40));o.rotation_euler=(q*4,q*3,i);o.hide_render=q==0
        for i,(o,l,wv) in enumerate(mc): l.default_value[0]=i*3+t*.03;l.default_value[1]=i-t*.045;wv.default_value=t*.09
        d(t);cam(((-.95,.6,1.75),(.35,8,.95)),((-.65,1.7,1.95),(.55,8,.75)),u,33)
    return up
def s11():
    sky((.55,-.2,.62),(.58,.70,1.),1.5,zen=(.008,.018,.055),hor=(.055,.085,.16),glow=(.08,.12,.2),clouds=.4,cloud_col=(.06,.08,.14),stars=1.2,moon=(.225,1,.215),fog=(1/2200,-80,160),fogc=(.075,.11,.20),fogs=(.10,.15,.25),sun_ang=.015)
    h1=cliffworld();M=people_mats();n=(44,64);u_,v_=np.meshgrid(np.linspace(0,.75,n[0]),np.linspace(0,1.15,n[1]),indexing='ij');X=np.stack([v_-1.7,6.0+.14*np.sin(v_*7+u_*3)+u_*.15,1.75+u_*.95+.05*np.sin(v_*5)],-1);c=Cloth(X,np.zeros(n,bool),False,rest=np.stack([u_,v_,0*u_],-1),g=0.,bend=.05,damp=.985);o=mesh('scarf',X.reshape(-1,3),gridfaces(*n,False),M['scarf'],sub=1,solid=.0015,rest=np.c_[u_.ravel(),v_.ravel(),0*u_.ravel()])
    mc=[mistcard(3,30,-7,60,14,(.12,.17,.29),.8,1),mistcard(0,320,-70,900,130,(.13,.18,.30),.85,2),mistcard(0,1500,-140,4200,420,(.12,.17,.28),.8,3),mistcard(4.5,8,-1.6,12,5,(.12,.17,.28),.6,4)];st=dict(t=-.8)
    def adv(dt):
        t=st['t'];x=c.x;f=np.stack([1.9*np.sin(2.6*t+x[...,0]*3.2+x[...,2]*2),1.5*np.sin(2.1*t+x[...,0]*4+1),1.7*np.sin(3.0*t-x[...,0]*4.5+x[...,1]*3)],-1);cm=x.reshape(-1,3).mean(0);tgt=V3(-1.25+.42*(t+.8),6.4+.25*t,2.15-.10*t+.12*sin(1.2*t));c.v+=((tgt-cm)*1.6)*dt*3;c.v+=f*dt*2.2;c.v*=.985;c.step(np.zeros((0,3)),[],dt,it=8,sub=1);st['t']+=dt
    for i in range(24): adv(1/30)
    def up(t,u):
        for i in range(2): adv(1/FPS/2)
        setv(o,c.x.reshape(-1,3))
        for i,(q,l,wv) in enumerate(mc): l.default_value[0]=i*3+t*.02;wv.default_value=t*.06
        cam(((-.75,.7,1.6),(.35,8,1.95)),((-.45,1.2,1.75),(.45,8,2.15)),u,34)
    return up
def flower(M,loc,seed,col):
    """red mountain tulip: returns grow(g,t)"""
    rs=np.random.RandomState(seed);sm=mat('stem',(.10,.17,.045),.5);pm=mat('petal',vcol=True,rough=.45,sheen=.2);T=pm.node_tree;b=T.nodes['Principled BSDF'];tr=T.nodes.new('ShaderNodeBsdfTranslucent');T.links.new(b.inputs['Base Color'].links[0].from_socket,tr.inputs[0]);ms=T.nodes.new('ShaderNodeMixShader');ms.inputs[0].default_value=.5;T.links.new(b.outputs[0],ms.inputs[1]);T.links.new(tr.outputs[0],ms.inputs[2]);T.links.new(ms.outputs[0],T.nodes['Material Output'].inputs[0])
    st=newobj('stem',np.zeros((30*8,3)),gf(30,8,True),[sm]);a,b_=np.meshgrid(np.linspace(0,1,16),np.linspace(-1,1,13),indexing='ij');f=_q2(16,13);c=np.array(col)*((.55+.6*a.ravel()**1.5)*(1+.16*np.sin(b_.ravel()*17+a.ravel()*3)+.35*np.abs(b_.ravel())**4))[:,None];c[a.ravel()<.16]=(.05,.035,.01);P=[newobj('petal',np.zeros((16*13,3)),f,[pm],{'Col':('c',c)}) for i in range(6)];[o.modifiers.new('s','SUBSURF') for o in P];L=[newobj('leafb',np.zeros((16*13,3)),f,[mat('blade',(.09,.16,.06),.45)]) for i in range(3)]
    lean=rs.uniform(-.05,.05);A=rs.rand()*6
    def grow(g,t,sway):
        h=.30*g;s_=np.linspace(0,1,30);cv=np.c_[(lean+sway)*s_**2*g+.006*np.sin(s_*5),.01*s_,h*s_]+loc;th=np.linspace(0,6.283,8,False);r=.0042*(1-.25*s_);setv(st,(cv[:,None]+np.stack([np.outer(r,np.cos(th)),np.outer(r,np.sin(th)),0*np.outer(r,th)],-1)).reshape(-1,3));top=cv[-1];tl=rot((0,1,0),(lean+sway)*3.2);op=.16+.50*ss(.35,1.,g);k=.105*(.45+.55*g)
        for i,o in enumerate(P):
            w=.50*np.sin(np.clip(a*.93+.05,0,1)**.8*pi)**.72*(1-.25*a**4);ang=op*(np.sin(a*pi*.62))*1.05*(1.0 if i%2 else .88);z=a*np.cos(op*.55*a);r_=.035+.56*np.sin(a*pi*.60)*(1+[.0,.06,-.05,.03,-.03,.07][i])+.018*np.sin(b_*7+i)*a*(.62+op)-.12*a**3*(1-op);ph=b_*w*1.35;x=r_*np.cos(ph)*(1.05 if i%2 else .97);y=r_*np.sin(ph)*1.05;q=np.stack([x,y,z*1.12+.02*np.sin(b_*3)*a],-1).reshape(-1,3)*k;setv(o,(q@rot((0,0,1),A+i*pi/3).T)@tl.T+top-V3(0,0,.004))
        for i,o in enumerate(L): l=(.24-.03*i)*g;w=.017*np.sin(np.clip(a*.95+.03,0,1)*pi)**.7;x=l*.42*a**1.6;z=l*a*(1-.28*a**2);q=np.stack([x,b_*w,z+np.abs(b_)*w*.5],-1).reshape(-1,3);setv(o,q@rot((0,0,1),A+i*2.2).T+loc)
    return grow
def _q2(r,c): I=np.arange(r*c).reshape(r,c);return np.stack([I[:-1,:-1],I[:-1,1:],I[1:,1:],I[1:,:-1]],-1).reshape(-1,4)
def s12():
    bpy.context.scene.view_settings.exposure=.45
    sky((-.22,1,.13),(1,.66,.36),4.2,zen=(.13,.21,.40),hor=(.66,.42,.28),glow=(1.5,.70,.26),clouds=.6,cloud_col=(1.,.58,.38),fog=(1/5200,-150,420),glow_p=20)
    g=lambda x,y:.05*fbm(x*1.3,y*1.3,5,2)+.02*vn(x*6,y*6,3)-np.where(y>3.2,np.minimum((y-3.2)*2.5,320),0);H=lambda x,y:np.maximum(g(x,y)+ss(200,2600,y)*fbm(x/1500,y/1500,8,12,ridge=True)*230,far(y,1500,sipan(x,y,250,7400,2400,5000)))
    terrain(H,terrain_mat(grass=(.07,.09,.025),grass2=(.14,.13,.045)),r0=.35,nr=850);grass(g,3000,(-2.2,2.2),(.75,3.3),h=.13,cols=((.09,.14,.03),(.24,.24,.07)),avoid=lambda x,y:np.hypot(x,y-1.5)<.13);rockfield(g,150,(-2,2),(.8,3.3),smin=.012,smax=.13,avoid=lambda x,y:np.hypot(x,y-1.5)<.22)
    h1=lambda x,y:float(g(np.array([x]),np.array([y]))[0]);f1=flower(None,V3(-.080,1.50,h1(-.08,1.5)-.005),2,(.62,.030,.012));f2=flower(None,V3(.085,1.53,h1(.085,1.53)-.005),5,(.80,.20,.015))
    f=bpy.data.lights.new('fill','AREA');f.energy=2.2;f.size=1.2;f.color=(1,.85,.7);o=bpy.data.objects.new('fill',f);o.location=(.7,.5,.9);o.rotation_euler=(.9,0,.6);bpy.context.scene.collection.objects.link(o)
    mc=[mistcard(0,1300,-140,3200,360,(.95,.66,.48),.75,1),mistcard(0,3000,-120,6000,600,(.95,.66,.48),.7,2)];d=dust(((-.6,1.0,0),(.6,2.4,.8)),60,4,.0014,(1,.75,.4,3))
    def up(t,u):
        e=.30+.70*ss(0,.62,u);f1(e,t,-.012+.012*sin(t*1.5));f2(.96*ss(-.25,.72,u)*.9+.1,t,.012+.012*sin(t*1.4+.5));d(t)
        for i,(o,l,wv) in enumerate(mc): l.default_value[0]=i*3+t*.015;wv.default_value=t*.05
        cam(((-.10,.62,.24),(0,1.5,.235)),((.07,.78,.21),(0,1.5,.262)),u,30,f=5.6,focus=.82)
    return up
def s13():
    from PIL import Image;from skimage.measure import find_contours
    im=Image.open(HERE+'/assets/logo.png').convert('RGBA');im=np.asarray(Image.alpha_composite(Image.new('RGBA',im.size,'white'),im).convert('RGB')).astype(float)/255;sat=im.max(2)-im.min(2);O=sat>.35;K=(im.max(2)<.5)&~O
    from scipy.ndimage import gaussian_filter as gf_
    w=bpy.data.worlds.new('w');bpy.context.scene.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(1,.985,.96,1);w.node_tree.nodes['Background'].inputs[1].default_value=.62;Wd.FOG=None;bpy.context.scene.view_settings.view_transform='Standard';bpy.context.scene.view_settings.look='None'
    objs=[];mk=mat('black',(.006,.006,.006),.38,spec=.35);mo=mat('orange',(.80,.145,.004),.38,spec=.3)
    for m,mt in((K,mk),(O,mo)):
        import mapbox_earcut as ec
        cs=[c[:-1] for c in find_contours(gf_(m.astype(float),1.2),.5)];ar=[np.sum(c[:,0]*np.roll(c[:,1],-1)-np.roll(c[:,0],-1)*c[:,1])/2 for c in cs];big=[k for k in range(len(cs)) if abs(ar[k])>80];from matplotlib.path import Path;sg=np.sign(ar[max(big,key=lambda k:abs(ar[k]))]);V=[];F=[];n0=0
        for k in big:
            if np.sign(ar[k])!=sg: continue
            rings=[cs[k]]+[cs[q] for q in big if np.sign(ar[q])!=sg and Path(cs[k]).contains_point(cs[q][0])];pts=np.concatenate(rings);end=np.cumsum([len(r) for r in rings]);tr=ec.triangulate_float64(pts,end.astype(np.uint32)).reshape(-1,3).astype(int);N_=len(pts);xy=np.c_[(pts[:,1]-627)/300,(650-pts[:,0])/300];V+=[np.c_[xy,np.full(N_,.05)],np.c_[xy,np.full(N_,-.06)]];a_=0
            t3=xy[tr];cr=np.cross(np.c_[t3[:,1]-t3[:,0],np.zeros(len(tr))],np.c_[t3[:,2]-t3[:,0],np.zeros(len(tr))])[:,2];tr[cr<0]=tr[cr<0][:,::-1];F+=(tr+n0).tolist()
            for b_ in end: I=np.arange(a_,b_);Jn=np.r_[I[1:],a_];F+=np.c_[I,Jn,Jn+N_,I+N_].__add__(n0).tolist();a_=b_
            n0+=2*N_
        objs.append(mesh('logo',np.concatenate(V),F,mt,smooth=False))
    newobj('paper',[(-30,-30,-.065),(30,-30,-.065),(30,30,-.065),(-30,30,-.065)],[(0,1,2,3)],[mat('paper',(.90,.885,.86),.9,bump=(9,.05,'n'))]);l=bpy.data.objects.new('k',bpy.data.lights.new('k','AREA'));l.data.energy=260;l.data.size=2.2;l.location=(-3.2,4.4,5.5);l.data.color=(1,.95,.88);l.rotation_euler=(-.62,-.48,0);bpy.context.scene.collection.objects.link(l)
    def up(t,u):
        for i,o in enumerate(objs): e=1-(1-min(1,max(0,(t-.15-i*.45)/.9)))**3;o.location=(0,0,.9*(1-e));o.scale=(1,1,1) if e>0 else (0,0,0);
        e=1-(1-min(1,t/3.2))**3;x,y,z=-.7*(1-e),-.8*(1-e),7.7-.45*u;camera((0,0,1),(0,0,0),50);c=bpy.context.scene.camera;c.location=(x,y,z);c.rotation_euler=(-np.arctan2(y,z),np.arctan2(x,z),0)
        l.location.x=-3.2+1.4*u
    return up
SH=[s1,s2,s3,s4,s5,s6,s7,s8,s9,s10,s11,s12,s13]
def build(k):
    setup();up=SH[k-1]()
    if k!=13: Wd.apply_fog()
    return up
def rnd(path):
    s=bpy.context.scene;s.render.filepath=path+'.part.jpg';bpy.ops.render.render(write_still=True);os.replace(path+'.part.jpg',path)
def render(ks):
    for k in ks:
        d=fdir(k);os.makedirs(d,exist_ok=True);todo=[i for i in range(N[k-1]) if not os.path.exists(f'{d}/{i:04d}.jpg')]
        if not todo: continue
        t0=time.time();up=build(k);print('shot',k,'build',round(time.time()-t0),'todo',len(todo),flush=True)
        for i in range(N[k-1]):  # stepping every frame keeps cloth state identical on resume
            up(i/FPS,i/(N[k-1]-1))
            if i in todo: bpy.context.scene.cycles.seed=i;rnd(f'{d}/{i:04d}.jpg')
        print('shot',k,'done',round(time.time()-t0),flush=True)
def test(out,ks):
    from PIL import Image;ims=[]
    for a in ks:
        k,_,f=a.partition('@');k=int(k);f=float(f or .5);t0=time.time();up=build(k);t1=time.time();n=N[k-1]-1;j=round(f*n)
        for i in(range(max(0,j-12),j+1) if k in(6,9,11) else [j]): up(i/FPS,i/n)
        p=f'{HERE}/frames/t{k}.jpg'
        if os.environ.get('WARM'): rnd(p);up((i+1)/FPS,i/n)
        t2=time.time();rnd(p);print(k,'build %.0f upd %.1f render %.1f'%(t1-t0,t2-t1,time.time()-t2),flush=True);ims.append(Image.open(p).convert('RGB').resize((432,768)))
    c=min(5,len(ims));r=-(-len(ims)//c);S=Image.new('RGB',(432*c,768*r))
    for i,m in enumerate(ims): S.paste(m,(i%c*432,i//c*768))
    S.save(out)
SPP=int(os.environ.get('SPP',6))
if __name__=='__main__':
    os.makedirs(HERE+'/frames',exist_ok=True);os.makedirs(HERE+'/out',exist_ok=True);a=sys.argv[1:] or ['render']
    if a[0]=='render': render([int(x) for x in a[1:]] or list(range(1,14)))
    elif a[0]=='test': test(a[1],a[2:])
    elif a[0]=='finish': import finish;finish.run()
