"""Procedural Hawrami klash, v3: every stitch, sole strip, stud and cord is real geometry (built from the user's reference photo)."""
from lib import *
L=.272
def wid(y):
    v=np.clip(y/L,0,1)
    e=(1-(1-np.clip(v/.13,0,1))**2.3)**(1/2.2)*.0395; f=(1-(1-np.clip((1-v)/.40,0,1))**2.05)**(1/2.0)*.0540
    m=np.interp(v,[0,.12,.25,.43,.56,.70,.82,1],[.0395,.0395,.0385,.0350,.0430,.0530,.0535,.0535]); return np.minimum(np.minimum(e,f),m)
_yy=np.linspace(0,L,600); _w=wid(_yy); 
for _ in range(60): _w[1:-1]=(_w[:-2]+_w[1:-1]*2+_w[2:])/4
def W(y): return np.interp(y,_yy,_w)
def cx(y): v=np.clip(y/L,0,1); return .004*np.sin(np.pi*(v-.12))*(v>.12)-.007*smooth(v,.5,1)   # banana (left shoe: big toe +x)
def spring(y): v=np.clip(y/L,-.02,1.03); return .017*np.clip((v-.66)/.34,0,1.1)**2+.002*np.clip((.12-v)/.12,0,1)**2
def Hh(y):
    v=np.clip(y/L,0,1); h=np.interp(v,[0,.2,.44,.52,.62,.75,.88,1],[.090,.088,.080,.0700,.0590,.0475,.0385,.032])
    e=(1-(1-np.clip(v/.10,0,1))**3)**(1/3); f=(1-(1-np.clip((1-v)/.2,0,1))**2.2)**(1/2.2)
    return h*e*f
_h=Hh(_yy); 
for _ in range(20): _h[3:-3]=((np.roll(_h,1)+2*_h+np.roll(_h,-1))/4)[3:-3]
def H(y): return np.interp(y,_yy,_h)
Z0=.0175
def surf(y,t,off=0.):
    c,s=np.cos(t),np.sin(t); w=W(y)+off; h=H(y)+off
    x=w*np.sign(c)*np.abs(c)**.80*(1-.10*np.clip(s,0,1)**2); z=h*np.abs(s)**.86
    lean=1-.0*z
    return np.stack([cx(y)+x*lean,y+0*t+(y/L-.5)*2*off,Z0+spring(y)+z],-1)

from scipy.spatial import Voronoi
YO=.462*L; ZB=.0225
LODS={'hi':(.00128,.00140,6,6),'mid':(.00185,.0020,4,5),'lo':(.0028,.0030,3,4)}; ROW,COL=LODS['hi'][:2]
def edge(y):
    v=y/L; return np.interp(v,[0,.04,.12,.24,.34,.42,.47],[.0725,.0710,.0600,.0480,.0425,.0405,.0400])
def bow(t): return .0095*np.abs((np.asarray(t)-np.pi/2)/(np.pi/2))**1.7        # courses sweep towards the toe at the sides
def rho(y,t): return y-bow(t)
def opened(y,t,p):                    # True where there is no fabric (the shoe mouth)
    return (rho(y,t)<YO)&(p[...,2]-Z0-spring(y)>edge(y))
cut=lambda y,p,t=None: (y<YO)&(p[...,2]-Z0-spring(y)>edge(y))
def frame(y,t,e=1e-4):
    p=surf(y,t); dt=surf(y,t+e)-surf(y,t-e); y1=np.clip(y+e*3,0,L); y0=np.clip(y-e*3,0,L); dy=surf(y1,t)-surf(y0,t)
    T=dt/(np.linalg.norm(dt,axis=-1,keepdims=True)+1e-12); N=np.cross(dy,dt); N/=np.linalg.norm(N,axis=-1,keepdims=True)+1e-12
    out=p-np.stack([cx(y),y*0+np.clip(y,.03,L-.05),Z0+0*y+.012],-1); N=N*np.sign((N*out).sum(-1,keepdims=True)); return p,T,N,np.cross(N,T)
def proto(row,col,seg,ns):
    """a single needle-looped stitch: a short plump strand leaning across the course"""
    u=np.linspace(0,1,seg+1); P=np.stack([(-1.02+2.04*u)*col,(-.52+1.04*u)*row*.80,-.00034+.00060*np.sin(np.pi*u)*(row/.00128)],-1); r=row*.53*(.50+.52*np.sin(np.pi*np.clip(u,.05,.95))**.8); return tube(P,r,ns)
class Weave:
    """collects stitch frames, then instances the prototype in one go"""
    def __init__(s,lod,seed=1): s.row,s.col,s.seg,s.ns=LODS[lod]; s.P=[];s.T=[];s.B=[];s.N=[];s.S=[]; s.rng=np.random.default_rng(seed)
    def add(s,p,T,N,scale=1.): n=len(p); T=T-N*(T*N).sum(1,keepdims=True); T/=np.linalg.norm(T,axis=1,keepdims=True)+1e-12; s.P.append(p);s.T.append(T);s.N.append(N);s.B.append(np.cross(N,T)); s.S.append(np.broadcast_to(scale,(n,)))
    def course(s,X,Nx,closed=False,scale=1.,phase=0.,skip=None,keep=None):
        """stitches along a polyline X with surface normals Nx"""
        if closed: X=np.vstack([X,X[:1]]); Nx=np.vstack([Nx,Nx[:1]])
        a=np.r_[0,np.cumsum(np.linalg.norm(np.diff(X,axis=0),axis=1))]; n=int(a[-1]/(s.col*(scale if np.isscalar(scale) else 1))); 
        if n<2: return
        u=(np.arange(n)+.5+phase*.5)*a[-1]/n%a[-1]; f=lambda A,q:np.stack([np.interp(q,a,A[:,c]) for c in range(3)],1); p=f(X,u); q=f(X,np.minimum(u+3e-4,a[-1])); q0=f(X,np.maximum(u-3e-4,0)); N=f(Nx,u); N/=np.linalg.norm(N,axis=1,keepdims=True); k=np.ones(n,bool)
        if skip: k&=(np.arange(n)%skip[0])>=skip[1]
        if keep is not None: k&=keep(p,u)
        s.add(p[k],(q-q0)[k],N[k],scale)
    def build(s):
        P,T,B,N=[np.vstack(q) for q in(s.P,s.T,s.B,s.N)]; S=np.concatenate(s.S); n=len(P); r=s.rng; V,F,U=proto(s.row,s.col,s.seg,s.ns); rot=r.normal(0,.11,n)[:,None]; T2=T*np.cos(rot)+B*np.sin(rot); B2=B*np.cos(rot)-T*np.sin(rot); q=(S*r.normal(1,.055,n))[:,None]; P=P+N*r.normal(0,.00007,(n,1))+T*r.normal(0,.00008,(n,1))
        hz=(V[:,2]-V[:,2].min())/np.ptp(V[:,2]); wy=np.abs(V[:,1])/np.abs(V[:,1]).max(); wx=np.abs(V[:,0])/np.abs(V[:,0]).max(); cr_=np.clip(1.15-1.45*hz+.35*wy**3+.30*wx**4,0,1); s.crev=np.tile(cr_,n)*np.repeat(r.uniform(.75,1.,n),len(V))
        W=P[:,None]+V[None,:,0,None]*(T2*q)[:,None]+V[None,:,1,None]*(B2*q)[:,None]+V[None,:,2,None]*(N*q)[:,None]; Fq=(F[None]+np.arange(n)[:,None,None]*len(V)).reshape(-1,4); return W.reshape(-1,3).astype(np.float32),Fq,np.tile(U*[1/.0026,1],(n,1)),np.repeat(r.random(n),len(V)),n
def contour(z,off=0.,n=None):
    """closed height contour of the last (runs round toe, sides and heel)"""
    yy=np.concatenate([np.geomspace(.0002,.03,170),np.linspace(.031,L-.03,320),L-np.geomspace(.03,.0002,170)]); h=H(yy); k=h>z*1.002; yy=yy[k]; tt=np.arcsin(np.clip(z/h[k],0,1)**(1/.86)); y=np.r_[yy,yy[::-1]]; t=np.r_[tt,np.pi-tt[::-1]]; p,_,N,_=frame(y,t); return p+N*off,N,y,t
def upper(lod='hi',seed=1,part=None):
    w=Weave(lod,seed); row=w.row
    # 1) toe / side band: heavy courses, lifted, ending in a folded ridge; a line of needle holes near the sole
    zs=np.arange(.0012,ZB,row*.98)
    for k,z in enumerate(zs):
        g=k%3; off=.00075+[0,.00034,.00010][g]; p,N,y,t=contour(z,off); hole=k==int(.0050/row) or k==int(.0085/row); w.course(p,N,True,1.04,k%2,skip=(5,1) if hole else None)
    # 2) quarters and heel: courses parallel to the mouth, up to the rolled edge
    if not part:
        for k,z in enumerate(np.arange(ZB+.0004,.074,row*.98)):
            p,N,y,t=contour(z,[0,.00022,0][k%3]); zz=p[:,2]-Z0-spring(p[:,1]); ok=(rho(y,t)<YO+.0002)&(zz<edge(y)-.0004)
            # split into runs
            idx=np.nonzero(ok)[0]
            if len(idx)<4: continue
            for run in np.split(idx,np.nonzero(np.diff(idx)>1)[0]+1):
                if len(run)>3: w.course(p[run],N[run],False,1.,k%2)
    # 3) vamp: fine cross courses with a raised rib every third row, bowed towards the toe
    y0=part[0] if part else YO; ms=surf(np.linspace(y0,L-.0003,3000),np.full(3000,np.pi/2)); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(ms,axis=0),axis=1))]; R=np.interp(np.arange(row*.5,s[-1],row),s,np.linspace(y0,L-.0003,3000))
    for k,r in enumerate(R):
        t=np.linspace(.12,np.pi-.12,260); y=np.clip(r+bow(t),0,L-.0002); p,_,N,_=frame(y,t); z=p[:,2]-Z0-spring(y); ok=z>ZB+.0002
        if part and k==0: ok&=t<part[1]
        idx=np.nonzero(ok)[0]
        if len(idx)<4: continue
        i,j=idx[0],idx[-1]; w.course(p[i:j+1]+N[i:j+1]*[0,.00036,.00008][k%3],N[i:j+1],False,1.,k%2)
    return w
def mouth(off=0.,n=260):
    """closed mouth line: along the quarters, round the heel, and across the tongue on the bowed course"""
    yy=np.r_[np.geomspace(.0004,.02,30),np.linspace(.0205,YO+.0095,120)]; T=[];K=[]
    for y in yy:
        t=np.linspace(.0,np.pi/2,700); z=surf(np.full_like(t,y),t)[:,2]-Z0-spring(y); i=np.argmax(z>edge(y)); ok=z.max()>edge(y) and rho(y,t[i])<YO; T.append(t[i]);K.append(ok)
    K=np.array(K); yy=yy[K]; T=np.array(T)[K]; tm=np.linspace(T[-1],np.pi-T[-1],90)[1:-1]; y=np.r_[yy,YO+bow(tm),yy[::-1]]; t=np.r_[T,tm,np.pi-T[::-1]]; p,_,N,_=frame(y,t); P=p+N*off
    Q=np.vstack([P,P[:1]]); NN=np.vstack([N,N[:1]]); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Q,axis=0),axis=1))]; s=np.linspace(0,d[-1],n,endpoint=False); f=lambda A:np.stack([np.interp(s,d,A[:,c]) for c in range(3)],1); P,N=f(Q),f(NN)
    for _ in range(3): P=(np.roll(P,1,0)+2*P+np.roll(P,-1,0))/4; N=(np.roll(N,1,0)+2*N+np.roll(N,-1,0))/4
    return P,N/np.linalg.norm(N,axis=1,keepdims=True)
def rolled_edge(w):
    """rolled hem of the mouth, itself covered in stitches"""
    E,N=mouth(.0002); T=np.roll(E,-1,0)-np.roll(E,1,0); T/=np.linalg.norm(T,axis=1,keepdims=True); S=np.cross(T,N); S/=np.linalg.norm(S,axis=1,keepdims=True); R_=.00225; m=max(6,int(2*np.pi*R_/w.row/1.02))
    for k in range(m): a=2*np.pi*k/m; D=N*np.cos(a)+S*np.sin(a); w.course(E+D*R_*(1-.12*np.sin(a)**2),D,True,1.02,k%2)
    return E,N,S
def outline(n=220,off=0.):
    a=np.linspace(0,np.pi,n//2+1); y=L*(1-np.cos(a))/2; R=np.stack([cx(y)+W(y),y],1); Lf=np.stack([cx(y)-W(y),y],1)[::-1]; P=np.vstack([R,Lf[1:-1]]); Q=np.vstack([P,P[:1]]); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Q,axis=0),axis=1))]; s=np.linspace(0,d[-1],n,endpoint=False); P=np.stack([np.interp(s,d,Q[:,k]) for k in(0,1)],1)
    for _ in range(3): P=(np.roll(P,1,0)+2*P+np.roll(P,-1,0))/4
    T=np.roll(P,-1,0)-np.roll(P,1,0); T/=np.linalg.norm(T,axis=1,keepdims=True); N=np.stack([T[:,1],-T[:,0]],1); return P+N*off,N
_sr=np.random.default_rng(77); _SW=_sr.normal(.00125,.00022,400).clip(.0008,.0019); _SE=np.cumsum(_SW)-.002; _SH=_sr.normal(0,1,400); _SC=_sr.random(400)
def strip(y,x=0.):
    """which packed cloth strip a point of the sole belongs to -> (height -1..1, tone 0..1, edge 0..1)"""
    q=y+.00022*np.sin(x*70+y*55)+.00013*np.sin(x*260+y*300); i=np.clip(np.searchsorted(_SE,q),1,399); a=(q-_SE[i-1])/(_SE[i]-_SE[i-1]); return _SH[i]*np.clip(np.minimum(a,1-a)*4,0,1),_SC[i],np.clip(1-np.minimum(a,1-a)*5,0,1)
def zone(x,y):
    """1 = red cloth, 0 = blue: heel arc, waist band, toe"""
    v=y/L; w=np.maximum(W(y),.012); arc=np.hypot((x-cx(y))/.0335,(y-.0015)/.0245); heel=(arc<1.0); waist=(v>.452-.012*(x/w))&(v<.505-.012*(x/w)); toe=v>.815+.018*(x/w)**2; return (heel|waist|toe).astype(float)
def sole(g,w,lod):
    P,N=outline({'hi':1500,'mid':700,'lo':300}[lod]); hgt,tone,ed=strip(P[:,1],P[:,0]); hi=lod!='lo'
    prof=[(-.010,.0010),(-.003,.0003),(.0002,.0004),(.0019,.0018),(.0026,.0048),(.0027,.0088),(.0021,.0128),(.0002,.0146),(-.003,.0150)]
    Q=np.stack([np.concatenate([P+N*(o+(.00030*hgt-.00022*ed)*(o>0))[:,None] if hi else P+N*o,(z+spring(P[:,1]))[:,None]],1) for o,z in prof],1); V,F,U=grid(Q,True); m=len(prof); g.addx(V,F,2,U,rnd=np.repeat(tone,m),edgef=np.repeat(ed,m),zone=np.repeat(zone(P[:,0],P[:,1]),m))
    ny,nx={'hi':(1000,110),'mid':(420,60),'lo':(160,26)}[lod]; y=np.linspace(.0002,L-.0002,ny); x=np.linspace(-1,1,nx); W1=np.maximum(W(y)-.0028,.0002); X=cx(y)[:,None]+W1[:,None]*x[None]; Yg=np.broadcast_to(y[:,None],X.shape); h,t,e=strip(Yg,X); d=np.abs(X-cx(y)[:,None]); ends=(smooth(y,.026,.036)*(1-smooth(y,L-.034,L-.024)))[:,None]
    ch=.0038*np.exp(-(d/.0078)**4)*ends+.0016*np.exp(-((d-.0066)/.0010)**2)*ends*0; Z=spring(y)[:,None]+.0003+ch-.00026*h*(ch<.001)+.00030*e*hi; V,F,U=grid(np.stack([X,Yg,Z],-1)); g.addx(V,F,2,U,rnd=t.ravel(),edgef=np.clip(e.ravel()+.9*(np.abs(d-.0072)<.0009).ravel()*ends.repeat(nx,1).ravel(),0,1),zone=zone(X,Yg).ravel())
    # foot bed (same packed strips seen from inside)
    X2=cx(y)[:,None]+W(y)[:,None]*x[None]*.985; h,t,e=strip(Yg,X2); V,F,U=grid(np.stack([X2,Yg,np.broadcast_to(spring(y)[:,None]+Z0+.0014,X2.shape)+.00024*h-.0003*e],-1)); g.addx(V,F,2,U,rnd=t.ravel(),edgef=e.ravel(),zone=(np.hypot(X2/.034,Yg/.034)<1).astype(float).ravel())
    # welt: two stitched courses joining upper and sole, and a thin bound line at the ground
    P2,N2=outline(500); n3=np.c_[N2,np.zeros(500)]; up=np.array([0,0,1.])
    for o,z,a,sc in((.0026,.0152,.2,1.55),(.0029,.0170,.35,1.55),(.0021,.0190,.6,1.35),(.0020,.0010,-.5,.9)): w.course(np.c_[P2+N2*o,z+spring(P2[:,1])],n3*math.cos(a)+up*math.sin(a),True,sc)
    # flat braided tape down the centre, wrapped with a thick coil between waist and ball
    yc=np.linspace(.029,L-.026,240); C=np.stack([cx(yc),yc,spring(yc)+.0010],1); 
    for k,(dx,dz,a) in enumerate(((-.0030,.0002,-.5),(-.0018,-.0007,-.15),(-.0006,-.0010,0),(.0006,-.0010,0),(.0018,-.0007,.15),(.0030,.0002,.5))): w.course(C+[dx,0,dz],np.tile([math.sin(a),0,-math.cos(a)],(240,1)),False,1.0,k%2)
    V,F,U=grid(np.stack([np.stack([cx(yc)+o,yc,spring(yc)+z],1) for o,z in((-.0034,.0016),(-.003,-.0002),(.003,-.0002),(.0034,.0016))],1)); g.addx(V,F,1,U)
    n=15; yh=np.linspace(.472*L,.80*L,n*30); a=np.arange(n*30)/30*2*np.pi; j=np.interp(np.arange(n*30)/30,np.arange(n+1),np.random.default_rng(5).normal(0,.0004,n+1)); X=np.stack([cx(yh)+(.0062+j)*np.cos(a),yh+j,spring(yh)+.0020+.0038*np.sin(a)],1); D=np.stack([np.cos(a),0*a,np.sin(a)],1); Tn=np.gradient(X,axis=0); Tn/=np.linalg.norm(Tn,axis=1,keepdims=True); Bn=np.cross(Tn,D)
    V,F,U=tube(X,.0023,8); g.addx(V,F,1,U)
    for k in range(9): b=2*np.pi*k/9; Dk=D*np.cos(b)+Bn*np.sin(b); w.course(X+Dk*.0026,Dk,False,1.05,k%2)
    # knot and loop where the tape enters at the heel, frayed ends
    rng=np.random.default_rng(8)
    for q in range(3): u=np.linspace(0,2*np.pi,40); X=np.stack([cx(.030)+.0056*np.cos(u+q),.0305+.0040*np.sin(u)+q*.0012,spring(.03)-.0004+.0022*np.sin(2*u+q)],1); Dn=np.tile([0,0,-1.],(40,1)); V,F,U=tube(X,.0014,7); g.addx(V,F,1,U); w.course(X+[0,0,-.0012],Dn,False,1.1); w.course(X+[0,.0011,-.0004],Dn,False,1.1,1)
    # studs: irregular rawhide / horn chips packed like a mosaic
    for ye,sg,ax,ay in((.0012,1,.0285,.0200),(L-.0012,-1,.0300,.0215)):
        gx,gy=np.meshgrid(np.arange(-.036,.0361,.0031),np.arange(-.004,.030,.0029)); pts=np.stack([gx.ravel(),gy.ravel()],1)+rng.normal(0,.00062,(gx.size,2)); vo=Voronoi(pts)
        for i,(px,py) in enumerate(pts):
            reg=vo.regions[vo.point_region[i]]
            if -1 in reg or len(reg)<3 or (px/ax)**2+(max(py,0)/ay)**2>1 or py<.0008: continue
            yy=ye+sg*py; 
            if abs(px)>W(yy)-.0018: continue
            C2=vo.vertices[reg]; c=C2.mean(0); ang=np.argsort(np.arctan2(*(C2-c).T[::-1])); C2=(C2[ang]-c)*rng.uniform(.84,.95); k=len(C2); hh=rng.uniform(.0010,.0021); base=np.array([cx(yy)+px,yy]); rings=[]
            for s_,z_ in((1.,.0008),(1.,-hh*.6),(.86,-hh*.95),(.45,-hh*1.03),(.01,-hh*1.0)): rings.append(np.c_[base+(C2*s_)*[1,sg]+(c-pts[i])*[1,sg],np.full(k,spring(yy)+z_)])
            V,F,U=grid(np.stack([np.vstack(rings)[r::k] for r in range(k)]),True); g.addx(V,F,6,U,rnd=np.full(len(V),rng.random()),smooth=False); cc_=len(V)
def fibres(g,p,d,ln,rad,m,rng,curl=.8,k=6,rnd=None):
    """loose threads as thin tubes"""
    for i in range(len(p)):
        q=d[i]+rng.normal(0,curl,3); u=np.linspace(0,1,k)[:,None]; X=p[i]+ln[i]*(d[i]*u+.5*(q-d[i])*u**2+.18*rng.normal(0,1,3)*np.sin(u*5)*u); V,F,U=tube(X,rad*np.linspace(1,.45,k),4); g.addx(V,F,m,U*[300,1],rnd=np.full(len(V),rng.random() if rnd is None else rnd[i]))
class G3(Geo):
    def __init__(s): super().__init__(); s.X={'edgef':[],'zone':[],'crev':[]}
    def addx(s,V,F,m=0,uv=None,rnd=.5,smooth=True,**k):
        super().add(V,F,m,uv,rnd)
        for q in s.X: s.X[q].append(np.broadcast_to(k.get(q,0.),(len(V),)))
def seam(w,g):
    """raised seam from the tongue edge down the vamp, a small knot, and the thin tail"""
    y=np.linspace(YO+.0004,.655*L,90); q=surf(y,np.full_like(y,np.pi/2-.02),0.); N=frame(y,np.full_like(y,np.pi/2-.02))[2]; S=np.array([1.,0,0])
    for k,(dx,h) in enumerate(((-.0011,.0005),(-.0004,.0011),(.0004,.0011),(.0011,.0005))): w.course(q+N*h+S*dx,N,False,1.05,k%2)
    y2=np.linspace(.655*L,.735*L,40); q2=surf(y2,np.full_like(y2,np.pi/2-.02),.0008); N2=frame(y2,np.full_like(y2,np.pi/2-.02))[2]; w.course(q2,N2,False,.95)
    c=surf(np.array([.657*L]),np.array([np.pi/2-.02]),.0010)[0]; u=np.linspace(0,2*np.pi,16)
    for a in(0,1.2): X=c+np.stack([.0013*np.cos(u),.0011*np.sin(u+a),.0006*np.sin(2*u)],1); V,F,U=tube(X,.00055,6); g.addx(V,F,0,U*[190,1])
def live_loops(w,g,part,rng):
    y0,tc=part; t=np.linspace(.62,np.pi-.62,int(.075/(w.col*1.5)))
    for a in t:
        y=np.array([y0+bow(a)-.0002]); p,T,N,B=[q[0] for q in frame(y,np.array([a]))]; u=np.linspace(0,np.pi,10); ww=.00095*rng.normal(1,.12); hh=.0030*rng.normal(1,.2); tl=rng.normal(0,.35); P=p+N*.0002+T*(ww*np.cos(u))[:,None]-(B*np.cos(tl)*.92-N*.45+T*np.sin(tl)*.5)*(hh*np.sin(u))[:,None]*np.sign(B[1]); V,F,U=tube(P,.00046,6); g.addx(V,F,0,U*[300,1],rnd=rng.random())
# ---------------- materials ----------------
def yarn_mat(name,wear=0.,base=(.84,.815,.755),stain=(.27,.185,.115)):
    m,n=mat(name); M=n.math; uv=n.coord('UV'); ob=n.coord('Object'); r=n.attr('rnd'); d=n.attr('dirt'); sp=n.new('ShaderNodeSeparateXYZ',i={0:uv}); ply=M('ADD',M('MULTIPLY',M('SINE',M('ADD',M('MULTIPLY',sp.outputs[0],12.),M('MULTIPLY',sp.outputs[1],12.566))),.5),.5)
    fib=n.noise(1.,n.map(uv,(5.,46.,1.)),3,.7,.5); fz=n.noise(3200,ob,2,.7); fib=M('ADD',M('MULTIPLY',fib,.75),M('MULTIPLY',fz,.30)); blot=n.noise(34,ob,6,.62); fine=n.noise(210,ob,4,.7); warm=n.noise(9,ob,3)
    c=n.mix(M('MULTIPLY',r,.55),base+(1,),tuple(x*.88 for x in base)+(1,)); c=n.mix(M('MULTIPLY',warm,.30),c,(.90,.84,.70,1),'MULTIPLY'); c=n.mix(M('MULTIPLY',M('SUBTRACT',1,ply),.16),c,tuple(x*.55 for x in base)+(1,)); c=n.mix(M('MULTIPLY',M('SUBTRACT',fib,.35),.25,True),c,(1,.98,.94,1))
    f=M('ADD',M('MULTIPLY',d,wear*1.05),M('MULTIPLY',n.ramp(blot,[(.42,0),(.72,1)]),wear*.50)); f=M('MULTIPLY',f,n.ramp(fine,[(.25,.40),(.68,1)]),True); c=n.mix(f,c,stain+(1,)); c=n.mix(wear*.66,c,(.70,.55,.35,1),'MULTIPLY')
    cv=n.attr('crev'); deep=tuple(a*(.40-.16*wear)+b*.20*wear for a,b in zip((base[0]*1.,base[1]*.93,base[2]*.80),stain)); c=n.mix(M('MULTIPLY',cv,.80+.12*wear),c,deep+(1,))          # shade and dust between the stitches, kept in the albedo so it survives denoising
    h=M('ADD',M('MULTIPLY',ply,.6),M('MULTIPLY',fib,1.)); 
    for k,v in{'Base Color':c,'Roughness':.88,'Sheen Weight':.30,'Sheen Roughness':.45,'Sheen Tint':(1,.97,.90,1),'Normal':n.bump(h,.85,.00016),'Specular IOR Level':.22}.items(): n.set(n.b,k,v)
    return m
def strip_mat(name,wear=0.):
    """dyed cotton cloth packed on edge: tone per strip, frayed dark joints, ground-in dust"""
    m,n=mat(name); M=n.math; ob=n.coord('Object'); r=n.attr('rnd'); e=n.attr('edgef'); z=n.attr('zone'); fr=n.noise(1.,n.map(ob,(260,1500,1500)),4,.75,.6); fr2=n.noise(1.,n.map(ob,(1400,900,1400)),3,.7); big=n.noise(26,ob,6,.65)
    blue=n.mix(r,(.012,.075,.30,1),(.030,.150,.46,1)); red=n.mix(r,(.34,.010,.014,1),(.56,.028,.030,1)); c=n.mix(n.ramp(z,[(.45,0),(.55,1)]),blue,red); c=n.mix(M('MULTIPLY',e,.72),c,(.006,.012,.035,1)); c=n.mix(n.ramp(fr,[(.60,0),(.78,.50)]),c,(.40,.50,.68,1)); c=n.mix(n.ramp(fr,[(.20,.6),(.34,0)]),c,(.008,.014,.04,1)); d=n.ramp(big,[(.36,0),(.70,1)]); c=n.mix(M('MULTIPLY',M('MULTIPLY',d,n.ramp(fr2,[(.3,.4),(.6,1)])),.72*wear),c,(.21,.155,.10,1)); c=n.mix(.25*wear,c,(.62,.56,.46,1),'MULTIPLY')
    for k,vv in{'Base Color':c,'Roughness':.93,'Sheen Weight':.35,'Specular IOR Level':.15,'Normal':n.bump(M('ADD',M('ADD',fr,M('MULTIPLY',fr2,.6)),M('MULTIPLY',e,-.9)),.85,.00045)}.items(): n.set(n.b,k,vv)
    return m
def stud_mat():
    m,n=mat('Studs'); ob=n.coord('Object'); f=n.noise(700,ob,5,.75); s_=n.noise(1.,n.map(ob,(300,2200,300)),3); r=n.attr('rnd'); c=n.ramp(r,[(0,(.012,.012,.014)),(.45,(.050,.048,.048)),(.75,(.13,.125,.12)),(1,(.26,.245,.22))]); c=n.mix(n.ramp(f,[(.52,0),(.72,.55)]),c,(.34,.32,.29,1)); c=n.mix(n.ramp(s_,[(.30,.6),(.42,0)]),c,(.01,.01,.01,1))
    for k,vv in{'Base Color':c,'Metallic':.15,'Roughness':n.ramp(f,[(.3,.34),(.7,.68)]),'Specular IOR Level':.5,'Normal':n.bump(n.math('ADD',f,s_),.7,.0004)}.items(): n.set(n.b,k,vv)
    return m
def tuft_mat():
    m,n=mat('HeelTuft'); r=n.attr('rnd'); c=n.ramp(r,[(0,(.012,.010,.012)),(.24,(.030,.014,.008)),(.42,(.16,.075,.030)),(.60,(.42,.015,.014)),(.74,(.55,.36,.18)),(.90,(.70,.64,.52))],'CONSTANT'); n.set(n.b,'Base Color',c); n.set(n.b,'Roughness',.9); n.set(n.b,'Sheen Weight',.5); return m
STAGES={'new':0.,'path':.26,'wed':.40,'old':.95}
def build(name='Klash',stage='new',seed=1,fuzz=0,col=None,flex=True,part=None,lod='hi',seg=None,ns=None):
    """right shoe (medial side = -x); mirror x for the left"""
    wv=STAGES[stage]; g=G3(); w=upper(lod,seed,part); rng=np.random.default_rng(seed+10)
    if part: live_loops(w,g,part,rng); E=None
    else: seam(w,g); E,EN,ES=rolled_edge(w)
    sole(g,w,lod)
    # folded ridge between vamp and toe band
    p,N,y,t=contour(ZB,.0011); k=(y>(YO-.012 if not part else part[0]-.004)); idx=np.nonzero(k)[0]; 
    order=np.argsort(np.where(t[idx]<np.pi/2,-1,1)*(L+.01-y[idx])); idx=idx[order]
    for q,(dz,o) in enumerate(((0,.0004),(-.0007,.0009),(-.0014,.0004))): w.course(p[idx]+N[idx]*o+[0,0,dz],N[idx],False,1.12,q%2)
    SV,SF,SU,SR,ns_=w.build(); nv=len(SV)
    # ground cloth behind the stitches + inner lining
    yy=np.r_[np.geomspace(.0004,.02,18),np.linspace(.0225,L-.02,110),L-np.geomspace(.018,.0004,18)]; tt=np.linspace(0,np.pi,96); Yg,Tg=np.meshgrid(yy,tt,indexing='ij')
    for off,mi in((-.00035,7),(-.0021,1)):
        Q=surf(Yg,Tg,off); BV,BF,BU=grid(Q); yc_=Yg.ravel()[BF].mean(1); tc_=Tg.ravel()[BF].mean(1); pc=surf(yc_,tc_); keep=~opened(yc_,tc_,pc)
        if part: keep=(pc[:,2]-Z0-spring(yc_)<ZB)|(rho(yc_,tc_)>part[0]+.0005)
        g.addx(BV,BF[keep],mi,BU.reshape(-1,4,2)[keep]*[90,60])
    if not part:
        # hanging / pull loop at the heel
        a=np.linspace(0,np.pi,40); lp=np.stack([.0062*np.cos(a),-.0002-.025*np.sin(a)**.8,Z0+.0665+.002*np.sin(a)],1) if stage=='old' else np.stack([.0050*np.cos(a),-.0012-.0015*np.sin(a),Z0+.0660+.013*np.sin(a)],1); V,F,U=tube(lp,.0010,7); g.addx(V,F,0,U*[190,1],.4); V,F,U=tube(lp+[0,-.0016,.0003],.0009,7); g.addx(V,F,0,U*[190,1],.6)
        # woollen tufts packed inside the heel
        n=900 if lod=='hi' else 260; a=rng.uniform(-1.15,1.15,n); rr=np.interp(np.abs(a),[0,1.15],[.0135,.030]); px=.030*np.sin(a)*rng.uniform(.75,1,n); py=.020-.016*np.cos(a)+rng.uniform(0,.008,n); pz=Z0+.004+rng.uniform(0,.030,n)**1.0*np.cos(a*.6); q=np.stack([px,py,pz],1); d=np.stack([-np.sin(a)*.5,np.cos(a),rng.normal(.35,.5,n)],1); fibres(g,q,d,rng.uniform(.004,.013,n),.00028,8,rng,.9,6,rnd=np.clip((a+1.15)/2.3*.5+rng.random(n)*.6,0,1))
        # frayed threads at the tongue corners and a few broken ends elsewhere
        nf=(70 if lod=='hi' else 20)*(1+int(2*wv)); c=E[np.argmin(np.abs(E[:,1]-(YO+.004))+1e3*(E[:,0]<0))],E[np.argmin(np.abs(E[:,1]-(YO+.004))+1e3*(E[:,0]>0))]
        for k_ in c: q=k_+rng.normal(0,.0022,(nf,3)); d=rng.normal(0,.7,(nf,3))+[-.6*np.sign(k_[0]),-.3,.5]; fibres(g,q,d,rng.gamma(2.,.0018,nf).clip(.001,.008),.00008,0,rng,.7,5)
        nb=int((60+260*wv)*(1 if lod=='hi' else .3)); i=rng.integers(0,nv,nb); q=SV[i].astype(float); o=q-np.stack([cx(q[:,1]),np.clip(q[:,1],.03,L-.05),np.full(nb,.03)],1); o/=np.linalg.norm(o,axis=1,keepdims=True); fibres(g,q,o+rng.normal(0,.5,(nb,3)),rng.gamma(2.,.0010,nb).clip(.0005,.006),.00006,0,rng,1.,5)
    # loose blue threads on the sole
    nb=160 if lod=='hi' else 40; yy=rng.uniform(.03,L-.03,nb); xx=cx(yy)+rng.uniform(-1,1,nb)*(W(yy)-.004); q=np.stack([xx,yy,spring(yy)],1); d=np.stack([rng.choice([-1,1],nb)*1.,rng.normal(0,.4,nb),-.25+0*yy],1); Zf=(rng.random(nb)<.5); fibres(g,q,d,rng.uniform(.002,.007,nb),.00014,2,rng,.5,5)
    g0=G3(); g0.addx(SV,SF,0,SU,SR,crev=w.crev); 
    for k in('V','M','U','A'): setattr(g0,k,getattr(g0,k)+getattr(g,k))
    g0.F=g0.F+[f+nv for f in g.F]; g0.n+=g.n; g0.X={q:g0.X[q]+g.X[q] for q in g0.X}
    return _finish(name,g0,nv,wv,stage,fuzz,flex,col,lod)
def _finish(name,g,nv,w,stage,fuzz,flex,col,lod):
    allV=np.vstack(g.V).astype(float); hgt=allV[:,2]-spring(allV[:,1])-Z0; dirt=np.exp(-np.clip(hgt,0,1)/.011)+.50*smooth(allV[:,1],.80*L,L)+.25*np.exp(-((allV[:,1]-YO-.004)/.006)**2)
    if w>.5:       # decades of wear: creases across the ball, slack heel, slight twist
        z=np.clip(hgt,0,1); lat=allV[:,0]-cx(allV[:,1]); crease=sum(np.exp(-((allV[:,1]-c-.12*lat-.0015*np.sin(lat*210))/.0050)**2)*a for c,a in((.60*L,.0032),(.650*L,.0027),(.552*L,.0022),(.695*L,.0014)))
        top=smooth(z,.018,.045); off=np.zeros_like(allV); off[:,2]-=crease*top; sag=smooth(z,.02,.07)*(1-smooth(allV[:,1],YO-.05,YO+.035)); off[:,2]-=.0065*sag; off[:,0]+=-.15*lat*sag+.0035*np.sin(allV[:,1]*60)*sag+.0010*np.sin(allV[:,1]*130+lat*90)*top; allV=allV+off
    i=0
    for q in range(len(g.V)): k=len(g.V[q]); g.V[q]=allV[i:i+k]; i+=k
    lin=cloth_layer_mat('Lining',(.66,.62,.53)); under=cloth_layer_mat('UnderCloth_'+stage,tuple(x*(1-.45*w) for x in(.62,.58,.50)))
    mats=[yarn_mat('Yarn_'+stage,w),lin,strip_mat('Strips_'+stage,w),under,under,under,stud_mat(),under,tuft_mat()]
    o=g.build(name,mats,{'dirt':np.clip(dirt,0,1),'sy':allV[:,1],**{k:np.concatenate(v) for k,v in g.X.items()}},col=col)
    if fuzz: add_fuzz(o,g,nv,fuzz,mats[0],col)
    if flex:
        o.shape_key_add(name='Basis'); k=o.shape_key_add(name='bend'); k.data.foreach_set('co',bend(allV,math.radians(30)).astype(np.float32).ravel()); k.slider_max=1.4; k.value=0.
    return o
def add_fuzz(o,g,nv,count,m,col=None):
    """halo of stray cotton fibres"""
    rng=np.random.default_rng(3); V=np.asarray(g.V[0],float); F=g.F[0]; i=rng.integers(0,len(F),count); q=V[F[i]]; w=rng.dirichlet((1,1,1,1),count)[:,:,None]; p=(q*w).sum(1); c=np.stack([cx(p[:,1]),np.clip(p[:,1],.03,L-.05),np.full(count,.03)],1); N=p-c; N/=np.linalg.norm(N,axis=1,keepdims=True); ln=rng.gamma(2.,.00042,count).clip(.0002,.0035); d=N*.8+rng.normal(0,.6,(count,3)); d/=np.linalg.norm(d,axis=1,keepdims=True); d2=d+rng.normal(0,1.,(count,3)); K=5; u=np.linspace(0,1,K)[None,:,None]; P=p[:,None]+ln[:,None,None]*(d[:,None]*u+.5*(d2-d)[:,None]*u**2)
    cu=bpy.data.hair_curves.new(o.name+'_fuzz'); cu.add_curves([K]*count); cu.points.foreach_set('position',P.astype(np.float32).ravel()); cu.points.foreach_set('radius',np.tile(np.linspace(.000022,.000008,K),count).astype(np.float32)); cu.materials.append(m); f=bpy.data.objects.new(o.name+'_fuzz',cu); (col or bpy.context.scene.collection).objects.link(f); f.parent=o; return f
def bend(co,ang,y0=.66*L):
    """toe-off flex: toes rotate up about ball line at floor level"""
    f=smooth(co[:,1],y0-.03,y0+.03)*ang; z=co[:,2]; y=co[:,1]-y0; r=np.clip(y,-.03,None); out=co.copy(); a=f
    out[:,1]=np.where(co[:,1]>y0-.03,y0+(y*np.cos(a)-z*np.sin(a)),co[:,1]); out[:,2]=np.where(co[:,1]>y0-.03,y*np.sin(a)*(y>0)+z*np.cos(a),z)
    return out
def leather_mat(name,col=(.085,.042,.022),wear=.3,scale=1.):
    m,n=mat(name); ob=n.coord('Object'); v=n.voro(420*scale,ob,'DISTANCE_TO_EDGE'); cr=n.ramp(v,[(0,0),(.09,1)]); big=n.noise(30*scale,ob,6,.62); sc=n.noise(90,n.map(ob,(1,.12,1)),6,.7); fine=n.noise(900,ob,3,.6)
    c=n.mix(n.ramp(big,[(.3,0),(.75,1)]),col+(1,),tuple(x*1.9 for x in col)+(1,)); c=n.mix(n.math('MULTIPLY',n.ramp(sc,[(.55,0),(.75,1)]),wear),c,tuple(min(1,x*3.2+.03) for x in col)+(1,)); c=n.mix(n.math('MULTIPLY',n.math('SUBTRACT',1,cr),.5),c,tuple(x*.3 for x in col)+(1,))
    h=n.math('ADD',n.math('MULTIPLY',cr,.6),n.math('ADD',n.math('MULTIPLY',big,1.2),n.math('MULTIPLY',fine,.25)))
    ro=n.ramp(n.math('ADD',n.math('MULTIPLY',big,.6),n.math('MULTIPLY',sc,.4)),[(.3,.42),(.7,.78)])
    for k,vv in{'Base Color':c,'Roughness':ro,'Normal':n.bump(h,.6,.0005),'Specular IOR Level':.4}.items(): n.set(n.b,k,vv)
    return m
def cloth_layer_mat(name,col=(.42,.36,.27)):
    m,n=mat(name); ob=n.coord('Object'); st=n.noise(260,n.map(ob,(.15,.15,3)),4,.7); f=n.noise(700,ob,3,.6); r=n.attr('rnd')
    c=n.mix(st,tuple(x*.45 for x in col)+(1,),col+(1,)); c=n.mix(n.math('MULTIPLY',r,.4),c,(.10,.13,.20,1))
    for k,vv in{'Base Color':c,'Roughness':.93,'Normal':n.bump(n.math('ADD',st,n.math('MULTIPLY',f,.4)),.7,.0006),'Sheen Weight':.2}.items(): n.set(n.b,k,vv)
    return m
