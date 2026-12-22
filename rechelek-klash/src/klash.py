"""Procedural klash: real yarn stitches on a shoe last + stitched layered sole."""
from lib import *
L=.272
def wid(y):
    v=np.clip(y/L,0,1)
    e=(1-(1-np.clip(v/.13,0,1))**2.3)**(1/2.2)*.0395; f=(1-(1-np.clip((1-v)/.34,0,1))**2.2)**(1/1.9)*.0535
    m=np.interp(v,[0,.12,.25,.43,.56,.70,.82,1],[.0395,.0395,.0385,.0350,.0430,.0530,.0535,.0535]); return np.minimum(np.minimum(e,f),m)
_yy=np.linspace(0,L,600); _w=wid(_yy); 
for _ in range(12): _w[1:-1]=(_w[:-2]+_w[1:-1]*2+_w[2:])/4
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
def edge(y): # opening height above sole
    v=y/L; return np.interp(v,[0,.05,.14,.27,.38,.46,.50],[.071,.068,.057,.047,.0455,.050,.053])
YO=.470*L
def cut(y,p): return (y<YO)&(p[...,2]-Z0-spring(y)>edge(y))
def frame(y,t,e=1e-4):
    p=surf(y,t); dt=surf(y,t+e)-surf(y,t-e); y1=np.clip(y+e*3,0,L); y0=np.clip(y-e*3,0,L); dy=surf(y1,t)-surf(y0,t)
    T=dt/(np.linalg.norm(dt,axis=-1,keepdims=True)+1e-12); N=np.cross(dy,dt); N/=np.linalg.norm(N,axis=-1,keepdims=True)+1e-12
    out=p-np.stack([cx(y),y*0+np.clip(y,.03,L-.05),Z0+0*y+.012],-1); s=np.sign((N*out).sum(-1,keepdims=True)); N=N*s
    B=np.cross(N,T); return p,T,N,B
ZB=.0245                       # perimeter rows run around the shoe below this height, vamp rows cross above it
def stitch_proto(seg=6,ns=6,r=.00112,ln=.0024):
    """one twined stitch: short plump strand lying along the row, slanted like cord ply"""
    u=np.linspace(0,1,seg+1); P=np.stack([(-.78+1.56*u)*ln,(-.36+.72*u)*.0021*np.sin(np.pi*(.5*u+.25))**0,-.0006+.0011*np.sin(np.pi*u)],-1)
    rr=r*(.42+.62*np.sin(np.pi*np.clip(u,.03,.97))**.7); V,F,U=tube(P,rr,ns); return V,F,U*[1/.0040,1]
ROW=.00245; COL=.0024
def upper(rowp=ROW,colp=COL,seg=6,ns=6,seed=1,wear=0.,part=None):
    rng=np.random.default_rng(seed); ys=[];ts=[];Ts=[];flip=[]
    # A) perimeter rows (height contours): U-shaped courses round toe, sides and heel
    for k,z in enumerate(np.arange(.0016,ZB,rowp*.93)):
        yy=np.concatenate([np.geomspace(.0002,.03,160),np.linspace(.031,L-.03,300),L-np.geomspace(.03,.0002,160)]); h=H(yy); ok=h>z*1.002; yy=yy[ok]; tt=np.arcsin(np.clip(z/h[ok],0,1)**(1/.86))
        Y=np.r_[yy,yy[::-1]]; T=np.r_[tt,np.pi-tt[::-1]]; q=surf(Y,T); q=np.vstack([q,q[:1]]); a=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]; n=int(a[-1]/colp); u=(np.arange(n)+.5*(k%2))*a[-1]/n; Y2=np.r_[Y,Y[0]];T2=np.r_[T,T[0]]; pos=np.stack([np.interp(u,a,q[:,c]) for c in range(3)],1); fw=np.stack([np.interp((u+.0008)%a[-1],a,q[:,c]) for c in range(3)],1)
        ys.append(np.interp(u,a,Y2)); ts.append(np.interp(u,a,T2)); Ts.append(fw-pos)
    # B) courses crossing the vamp / quarters
    yy=np.linspace(.0003,L-.0003,4000); m=surf(yy,np.full_like(yy,.95)); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(m,axis=0),axis=1))]; nr=int(s[-1]/rowp); Y=np.interp((np.arange(nr)+.5)*s[-1]/nr,s,yy)
    for y in Y:
        if H(y)<ZB: continue
        t0=np.arcsin((ZB/H(y))**(1/.86)); t=np.linspace(t0,np.pi-t0,400); q=surf(np.full_like(t,y),t); a=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]; n=int(round(a[-1]/colp))
        if n<2: continue
        u=(np.arange(n)+.5)*a[-1]/n; tt=np.interp(u,a,t); ys.append(np.full(n,y)); ts.append(tt); Ts.append(np.zeros((n,3)))
    y=np.concatenate(ys);t=np.concatenate(ts);T0=np.concatenate(Ts); y=np.clip(y+rng.normal(0,.00009,len(y)),.0002,L-.0002); p,T,N,B=frame(y,t); per=np.abs(T0).sum(1)>0
    T1=T0-N*(T0*N).sum(1,keepdims=True); T1/=np.linalg.norm(T1,axis=1,keepdims=True)+1e-12; T=np.where(per[:,None],T1,T); B=np.where(per[:,None],np.cross(N,T1),B); ok=~cut(y,p)
    if part: ok&=per&(y>part[0]-.05)|(y>part[0]+rowp*(t<part[1]))
    y,t,p,T,N,B=[q[ok] for q in(y,t,p,T,N,B)]
    PV,PF,PU=stitch_proto(seg,ns); n=len(y); rot=rng.normal(0,.06,n); s1=rng.normal(1,.05,n)[:,None]; T2=T*np.cos(rot)[:,None]+B*np.sin(rot)[:,None]; B2=B*np.cos(rot)[:,None]-T*np.sin(rot)[:,None]
    V=p[:,None]+(PV[None,:,0,None]*(T2*s1)[:,None]+PV[None,:,1,None]*B2[:,None]+PV[None,:,2,None]*N[:,None]*s1[:,None])+N[:,None]*rng.normal(.0002,.00010,(n,1,1))
    F=(PF[None]+np.arange(n)[:,None,None]*len(PV)).reshape(-1,4); return V.reshape(-1,3),F,np.tile(PU,(n,1)),np.repeat(rng.random(n),len(PV)),y,t
def edge_curve(n=150,off=.0006):
    yy=np.r_[np.geomspace(.0004,.02,25),np.linspace(.021,YO,60)]; T=[]
    for y in yy:
        t=np.linspace(0,np.pi/2,500); q=surf(np.full_like(t,y),t); z=q[:,2]-Z0-spring(y); i=np.argmax(z>edge(y)); T.append(t[i] if z.max()>edge(y) else np.pi/2)
    T=np.array(T); a=surf(yy,T,off); b=surf(yy,np.pi-T,off); tm=np.linspace(T[-1],np.pi-T[-1],40)[1:-1]; P=np.vstack([a,surf(np.full(38,YO),tm,off),b[::-1]])
    # resample closed & smooth
    for _ in range(2):
        d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(np.vstack([P,P[:1]]),axis=0),axis=1))]; Q=np.vstack([P,P[:1]]); s=np.linspace(0,d[-1],n,endpoint=False); P=np.stack([np.interp(s,d,Q[:,k]) for k in range(3)],1)
        for _ in range(2): P=(np.roll(P,1,0)+2*P+np.roll(P,-1,0))/4
    return P
def outline(n=220,off=0.):
    a=np.linspace(0,np.pi,n//2+1); y=L*(1-np.cos(a))/2; R=np.stack([cx(y)+W(y),y],1); Lf=np.stack([cx(y)-W(y),y],1)[::-1]; P=np.vstack([R,Lf[1:-1]])
    Q=np.vstack([P,P[:1]]); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Q,axis=0),axis=1))]; s=np.linspace(0,d[-1],n,endpoint=False); P=np.stack([np.interp(s,d,Q[:,k]) for k in(0,1)],1)
    for _ in range(3): P=(np.roll(P,1,0)+2*P+np.roll(P,-1,0))/4
    T=np.roll(P,-1,0)-np.roll(P,1,0); T/=np.linalg.norm(T,axis=1,keepdims=True); N=np.stack([T[:,1],-T[:,0]],1); return P+N*off,N
def sole(g):
    """compressed cloth strips (blue / red) edge-on, white cord welt, coiled centre cord, studs at toe and heel"""
    P,N=outline(320); rng=np.random.default_rng(4)
    prof=[(-.012,.0010),(-.004,.0002),(.0004,.0004),(.0022,.0022),(.0027,.0055),(.0026,.0100),(.0018,.0135),(-.002,.0142)]
    Q=np.stack([np.concatenate([P+N*o,(z+spring(P[:,1]))[:,None]],1) for o,z in prof],1); V,F,U=grid(Q,True); g.add(V,F,2,U,.5)
    y=np.linspace(.0002,L-.0002,160); x=np.linspace(-1,1,30); W1=np.maximum(W(y)-.0035,.0002); chan=.0042*np.exp(-(x*np.maximum(W(y),.02)[:,None]/.010)**2)*(smooth(y,.02,.05)*(1-smooth(y,L-.05,L-.02)))[:,None]
    Q=np.stack([cx(y)[:,None]+W1[:,None]*x[None],np.broadcast_to(y[:,None],(160,30)),spring(y)[:,None]+chan+.0002],-1); V,F,U=grid(Q); g.add(V,F,2,U,.5)
    Q2=np.stack([cx(y)[:,None]+W(y)[:,None]*x[None]*.99,np.broadcast_to(y[:,None],(160,30)),np.broadcast_to(spring(y)[:,None]+Z0+.0012,(160,30))],-1); V,F,U=grid(Q2); g.add(V,F,5,U,.5)
    # white cords: welt between sole and upper (3 plied courses) + thin edge cord at the ground line
    for o,z,r in((.0022,.0150,.00125),(.0026,.0172,.00115),(.0012,.0190,.0010),(.0016,.0016,.0008)):
        k=len(P); ph=np.arange(k*3)/(k*3)*2*np.pi*150; X=np.concatenate([P+N*o,(z+spring(P[:,1]))[:,None]],1); X=np.stack([np.interp(np.arange(k*3)/3,np.arange(k+1),np.r_[X[:,c],X[0,c]]) for c in range(3)],1); Nn=np.stack([np.interp(np.arange(k*3)/3,np.arange(k+1),np.r_[N[:,c],N[0,c]]) for c in(0,1)]+[np.zeros(k*3)],1)
        for q in(0,np.pi): V,F,U=tube(X+Nn*(np.cos(ph+q)*r*.62)[:,None]+np.array([0,0,1.])*(np.sin(ph+q)*r*.62)[:,None],r*.80,6,True); g.add(V,F,4,U*[190,1],.4+.1*q)
    # centre cord along the sole
    def cord(X,r,m=4,tw=420.):
        X=np.asarray(X); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(X,axis=0),axis=1))]; T=np.gradient(X,axis=0); T/=np.linalg.norm(T,axis=1,keepdims=True); up=np.array([0,0,1.]); S=np.cross(T,up); S/=np.linalg.norm(S,axis=1,keepdims=True)+1e-9; Up=np.cross(S,T)
        for q in(0,2.094,4.189): V,F,U=tube(X+S*(r*.5*np.cos(d*tw+q))[:,None]+Up*(r*.5*np.sin(d*tw+q))[:,None],r*.62,7); g.add(V,F,m,U*[190,1],.3+.1*q)
    yc=np.linspace(.030,L-.026,260); cord(np.stack([cx(yc),yc,spring(yc)+.0016],1),.0024)
    n=17; yh=np.linspace(.47*L,.83*L,n*26); a=np.arange(n*26)/26*2*np.pi; X=np.stack([cx(yh)+.0058*np.cos(a),yh,spring(yh)+.0026+.0036*np.sin(a)],1)
    V,F,U=tube(X,.0024,9); g.add(V,F,4,U*[190,1],.55)
    for dx in(-1,1): th=np.linspace(0,2*np.pi,30,endpoint=False); V,F,U=tube(np.stack([cx(.034)+dx*.004+.0042*np.cos(th),.036+.004*np.sin(th),spring(.034)+.002+.0015*np.cos(th*2)],1),.0021,8,True); g.add(V,F,4,U*[190,1],.5)
    # studs
    for ye,sg in((.0045,1),(L-.0045,-1)):
        for i in range(7):
            for j in range(-7,8):
                yy=ye+sg*i*.0033; xx=j*.0037+(i%2)*.0018; w=W(yy)*(1 if i else .8)-.002
                if abs(xx)>w or (xx/.026)**2+(i/6.2)**2>1: continue
                c=np.array([cx(yy)+xx+rng.normal(0,.0002),yy+rng.normal(0,.0002),spring(yy)+.0004]); th=np.linspace(0,2*np.pi,9)[:-1]; ph=np.linspace(0,np.pi/2,4); sr=.0017*rng.normal(1,.08); Pp=np.stack([np.stack([c[0]+sr*np.sign(np.cos(th))*np.abs(np.cos(th))**.6*np.cos(p),c[1]+sr*.85*np.sign(np.sin(th))*np.abs(np.sin(th))**.6*np.cos(p),np.full(8,c[2]-.0013*np.sin(p))],1) for p in ph],1); V,F,U=grid(Pp,True); g.add(V,F,6,U,rng.random())
def outline_n(P,i):
    T=P[(i+1)%len(P)]-P[i-1]; T/=np.linalg.norm(T); return np.array([T[1],-T[0]])

# ---- materials ----
def yarn_mat(name,wear=0.,base=(.80,.76,.68),stain=(.30,.21,.13)):
    m,n=mat(name); uv=n.coord('UV'); ob=n.coord('Object'); r=n.attr('rnd'); d=n.attr('dirt')
    sep=n.new('ShaderNodeSeparateXYZ',i={0:uv}); ply=n.math('SINE',n.math('ADD',n.math('MULTIPLY',sep.outputs[0],26.),n.math('MULTIPLY',sep.outputs[1],12.566)))
    ply=n.math('ADD',n.math('MULTIPLY',ply,.5),.5)
    fib=n.noise(1400,n.map(ob,(1,1,1)),3,.7); blot=n.noise(38,ob,5,.6); fine=n.noise(160,ob,4,.65)
    c=n.mix(n.math('MULTIPLY',r,.5),base+(1,),tuple(x*.86 for x in base)+(1,)); c=n.mix(n.math('MULTIPLY',ply,.16),c,(1,.97,.9,1)); 
    c=n.mix(n.math('MULTIPLY',n.math('SUBTRACT',1,ply),.22),c,tuple(x*.55 for x in base)+(1,))
    # dirt: low on shoe + blotches
    f=n.math('ADD',n.math('MULTIPLY',d,wear*1.1),n.math('MULTIPLY',n.ramp(blot,[(.42,0),(.72,1)]),wear*.55)); f=n.math('MULTIPLY',f,n.ramp(fine,[(.25,.35),(.7,1)]),True)
    c=n.mix(f,c,stain+(1,)); c=n.mix(wear*.45,c,(.62,.48,.30,1),'MULTIPLY')
    h=n.math('ADD',n.math('MULTIPLY',ply,1.),n.math('MULTIPLY',fib,.8)); 
    for k,v in{'Base Color':c,'Roughness':.86,'Sheen Weight':.35,'Sheen Roughness':.4,'Normal':n.bump(h,.75,.00022),'Specular IOR Level':.25}.items(): n.set(n.b,k,v)
    return m
def leather_mat(name,col=(.085,.042,.022),wear=.3,scale=1.):
    m,n=mat(name); ob=n.coord('Object'); v=n.voro(420*scale,ob,'DISTANCE_TO_EDGE'); cr=n.ramp(v,[(0,0),(.09,1)]); big=n.noise(30*scale,ob,6,.62); sc=n.noise(90,n.map(ob,(1,.12,1)),6,.7); fine=n.noise(900,ob,3,.6)
    c=n.mix(n.ramp(big,[(.3,0),(.75,1)]),col+(1,),tuple(x*1.9 for x in col)+(1,)); c=n.mix(n.math('MULTIPLY',n.ramp(sc,[(.55,0),(.75,1)]),wear),c,tuple(min(1,x*3.2+.03) for x in col)+(1,)); c=n.mix(n.math('MULTIPLY',n.math('SUBTRACT',1,cr),.5),c,tuple(x*.3 for x in col)+(1,))
    h=n.math('ADD',n.math('MULTIPLY',cr,.6),n.math('ADD',n.math('MULTIPLY',big,1.2),n.math('MULTIPLY',fine,.25)))
    ro=n.ramp(n.math('ADD',n.math('MULTIPLY',big,.6),n.math('MULTIPLY',sc,.4)),[(.3,.42),(.7,.78)])
    for k,vv in{'Base Color':c,'Roughness':ro,'Normal':n.bump(h,.6,.0005),'Specular IOR Level':.4}.items(): n.set(n.b,k,vv)
    return m
def strip_mat(name,wear=0.,bed=False):
    """dyed cloth strips packed edge-on: blue body, red bands at heel, waist and toe"""
    m,n=mat(name); M=n.math; sy=n.attr('sy'); ob=n.coord('Object'); v=M('DIVIDE',sy,L); v=M('ADD',v,M('MULTIPLY',M('SUBTRACT',n.noise(30,ob,2),.5),.012))
    B=(.006,.050,.27); R=(.40,.006,.010); c=n.ramp(v,[(0,R),(.075,B),(.435,R),(.495,B),(.80,R)],'CONSTANT') if not bed else n.ramp(v,[(0,R),(.06,B)],'CONSTANT')
    lay=M('ADD',M('MULTIPLY',sy,1/.0013),M('MULTIPLY',n.noise(45,ob,3),1.1)); fr=M('FRACT',lay); rid=M('SINE',M('MULTIPLY',fr,math.pi)); idn=n.new('ShaderNodeTexWhiteNoise',noise_dimensions='1D'); n.l.new(M('FLOOR',lay),idn.inputs['W']); f=n.noise(900,ob,3,.7); wv=n.noise(1.,n.map(ob,(1500,300,1500)),2)
    c=n.mix(M('MULTIPLY',idn.outputs[0],.35),c,(.7,.75,.85,1),'MULTIPLY'); c=n.mix(M('MULTIPLY',M('SUBTRACT',1,rid),.55),c,(.006,.010,.022,1)); c=n.mix(M('MULTIPLY',f,.16),c,(.45,.5,.6,1)); d=n.ramp(n.noise(24,ob,6,.65),[(.38,0),(.7,1)]); c=n.mix(M('MULTIPLY',d,(.18 if bed else .75)*wear),c,(.16,.115,.075,1))
    for k,vv in{'Base Color':c,'Roughness':.9,'Sheen Weight':.3,'Specular IOR Level':.2,'Normal':n.bump(M('ADD',rid,M('MULTIPLY',M('ADD',f,wv),.35)),.8,.0006)}.items(): n.set(n.b,k,vv)
    return m
def stud_mat():
    m,n=mat('Studs'); ob=n.coord('Object'); f=n.noise(500,ob,4,.7); r=n.attr('rnd'); c=n.mix(r,(.035,.036,.04,1),(.16,.165,.175,1)); c=n.mix(n.math('MULTIPLY',f,.4),c,(.28,.27,.26,1))
    for k,vv in{'Base Color':c,'Metallic':.75,'Roughness':.45,'Normal':n.bump(f,.5,.0004)}.items(): n.set(n.b,k,vv)
    return m
def cloth_layer_mat(name,col=(.42,.36,.27)):
    m,n=mat(name); ob=n.coord('Object'); st=n.noise(260,n.map(ob,(.15,.15,3)),4,.7); f=n.noise(700,ob,3,.6); r=n.attr('rnd')
    c=n.mix(st,tuple(x*.45 for x in col)+(1,),col+(1,)); c=n.mix(n.math('MULTIPLY',r,.4),c,(.10,.13,.20,1))
    for k,vv in{'Base Color':c,'Roughness':.93,'Normal':n.bump(n.math('ADD',st,n.math('MULTIPLY',f,.4)),.7,.0006),'Sheen Weight':.2}.items(): n.set(n.b,k,vv)
    return m
STAGES={'new':0.,'path':.30,'wed':.42,'old':1.0}
def build(name='Klash',stage='new',seed=1,seg=6,ns=6,fuzz=0,col=None,flex=True,part=None):
    """left shoe; mirror x for right."""
    w=STAGES[stage]; g=Geo(); V,F,U,r,y,t=upper(seg=seg,ns=ns,seed=seed,part=part)
    nv=len(V)
    # sag / crumple for worn pair
    g.add(V,F,0,U,r)
    # backing cloth just below the stitches
    yy=np.r_[np.geomspace(.0004,.02,16),np.linspace(.024,L-.02,70),L-np.geomspace(.018,.0004,16)]; tt=np.linspace(0,np.pi,64); yy=yy if not part else yy[yy>part[0]+.001]; Yg,Tg=np.meshgrid(yy,tt,indexing='ij'); Q=surf(Yg,Tg,-.0009); BV,BF,BU=grid(Q); keep=~(cut(Yg.ravel()[BF].mean(1),surf(Yg.ravel()[BF].mean(1),Tg.ravel()[BF].mean(1)))); g.add(BV,BF[keep],1,BU.reshape(-1,4,2)[keep]*20,.5)
    if part: live_loops(g,part)
    else: seam(g)
    # opening rim: two plied cords, wrapped
    E=edge_curve(170) if not part else None
    if not part: rim(g,E,stage=='old')
    sole(g)
    return _finish(name,g,nv,w,stage,fuzz,flex,col)
def rim(g,E,hang=False):
    C=E.mean(0); k=np.arange(170); ph=k/170*2*np.pi*34; Tn=np.roll(E,-1,0)-np.roll(E,1,0); Tn/=np.linalg.norm(Tn,axis=1,keepdims=True); up=np.array([0,0,1.]); S=np.cross(Tn,up); S/=np.linalg.norm(S,axis=1,keepdims=True)
    E=np.repeat(E,1,0)
    n2=170*5; s=np.linspace(0,170,n2,endpoint=False); wrap=lambda A:np.stack([np.interp(s,np.arange(171),np.r_[A[:,c],A[0,c]]) for c in range(3)],1); E2,S2=wrap(E),wrap(S); ph=s/170*2*np.pi*30
    for q in(0,2*np.pi/3,4*np.pi/3):
        P=E2+S2*(.0013*np.cos(ph+q))[:,None]+up*(.0013*np.sin(ph+q))[:,None]; V,F,U=tube(P,.00125,7,True); g.add(V,F,0,U*[190,1],.5+.1*q)
    # heel pull-loop
    a=np.linspace(0,np.pi,24); lp=np.stack([.0055*np.cos(a),-.0015-.0015*np.sin(a),Z0+.060+.020*np.sin(a)],1)
    if hang: lp=np.stack([.0065*np.cos(a),-.0002-.026*np.sin(a)**.8,Z0+.0655+.002*np.sin(a)],1)
    for dy in(0,.0022):
        V,F,U=tube(lp+[0,-dy,0],.0013,7); g.add(V,F,0,U*[190,1],.4)
def _finish(name,g,nv,w,stage,fuzz,flex,col):
    allV=np.vstack(g.V); hgt=allV[:,2]-spring(allV[:,1])-Z0; dirt=np.exp(-np.clip(hgt,0,1)/.012)+.45*smooth(allV[:,1],.8*L,L)
    if w>.5: # collapse & soften old shoe
        rng=np.random.default_rng(9); z=np.clip(hgt,0,1); lat=allV[:,0]-cx(allV[:,1])
        crease=sum(np.exp(-((allV[:,1]-c-.12*lat)/.0055)**2)*a for c,a in((.60*L,.0034),(.655*L,.0028),(.545*L,.0024)))
        top=smooth(z,.018,.045); off=np.zeros_like(allV); off[:,2]-=crease*top; sag=smooth(z,.02,.07)*(1-smooth(allV[:,1],YO-.05,YO+.035)); off[:,2]-=.007*sag; off[:,0]-=.16*lat*sag+.004*np.sin(allV[:,1]*60)*sag
        i=0
        for q in range(len(g.V)): n=len(g.V[q]); g.V[q]=g.V[q]+off[i:i+n]; i+=n
    mats=[yarn_mat('Yarn_'+stage,w),cloth_layer_mat('Lining',(.62,.58,.50)),strip_mat('Strips_'+stage,w),cloth_layer_mat('Mid_'+stage),yarn_mat('Cord_'+stage,w*.9,(.76,.72,.63)),strip_mat('Bed_'+stage,w,True),stud_mat()]
    o=g.build(name,mats,{'dirt':np.clip(dirt,0,1),'sy':allV[:,1]},col=col)
    if fuzz: add_fuzz(o,g,nv,fuzz,mats[0],col)
    if flex:
        co=np.vstack(g.V); o.shape_key_add(name='Basis'); 
        k=o.shape_key_add(name='bend'); k.data.foreach_set('co',bend(co,math.radians(30)).astype(np.float32).ravel()); k.slider_max=1.4; k.value=0.
    return o
def bend(co,ang,y0=.66*L):
    """toe-off flex: toes rotate up about ball line at floor level"""
    f=smooth(co[:,1],y0-.03,y0+.03)*ang; z=co[:,2]; y=co[:,1]-y0; r=np.clip(y,-.03,None); out=co.copy(); a=f
    out[:,1]=np.where(co[:,1]>y0-.03,y0+(y*np.cos(a)-z*np.sin(a)),co[:,1]); out[:,2]=np.where(co[:,1]>y0-.03,y*np.sin(a)*(y>0)+z*np.cos(a),z)
    return out
def add_fuzz(o,g,nv,count,m,col=None):
    """stray cotton fibres as hair curves"""
    rng=np.random.default_rng(3); V=g.V[0]; F=g.F[0]; i=rng.integers(0,len(F),count); q=V[F[i]]; w=rng.dirichlet((1,1,1,1),count)[:,:,None]; p=(q*w).sum(1); N=np.cross(q[:,1]-q[:,0],q[:,3]-q[:,0]); N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-12
    c=np.stack([cx(p[:,1]),np.clip(p[:,1],.03,L-.05),np.full(count,.03)],1); out=(p-c); N*=np.sign((N*out).sum(1,keepdims=True)); 
    ln=rng.gamma(2.,.0006,count).clip(.0003,.0045); d=N+rng.normal(0,.55,(count,3)); d/=np.linalg.norm(d,axis=1,keepdims=True); d2=d+rng.normal(0,.8,(count,3)); K=5; u=np.linspace(0,1,K)[None,:,None]
    P=p[:,None]+ln[:,None,None]*(d[:,None]*u+.5*(d2-d)[:,None]*u**2)
    cu=bpy.data.hair_curves.new(o.name+'_fuzz'); cu.add_curves([K]*count); cu.points.foreach_set('position',P.astype(np.float32).ravel()); cu.points.foreach_set('radius',np.tile(np.linspace(.000035,.000012,K),count).astype(np.float32)); cu.materials.append(m)
    f=bpy.data.objects.new(o.name+'_fuzz',cu); (col or bpy.context.scene.collection).objects.link(f); f.parent=o; return f

def live_loops(g,part):
    """open loops standing on the unfinished edge row"""
    rng=np.random.default_rng(5); y0,tc=part; tt=np.linspace(.36,np.pi-.36,52)
    for t in tt:
        y=np.array([y0-.0004+ROW*(t<tc)]); p,T,N,B=[q[0] for q in frame(y,np.array([t]))]; u=np.linspace(0,np.pi*1.0,12); w=.0017*rng.normal(1,.12); hh=.0043*rng.normal(1,.18); tilt=rng.normal(0,.35)
        P=p+N*.0004+T*(w*np.cos(u))[:,None]*1.0-(B*np.cos(tilt)*.92-N*.45+T*np.sin(tilt)*.5)*(hh*np.sin(u))[:,None]
        V,F,U=tube(P,.00082,7); g.add(V,F,0,U*[190,1],rng.random())

def seam(g):
    """centre ridge running from the tongue edge down the vamp"""
    y=np.linspace(YO+.0005,.735*L,120); q=surf(y,np.full_like(y,np.pi/2),.0006); 
    for dx in(-.0011,.0011): V,F,U=tube(q+[dx,0,.0007],.0014*(1-.5*smooth(y,.70*L,.735*L)),7); g.add(V,F,0,U*[190,1],.4)
    rng=np.random.default_rng(6)
    for yy in np.arange(YO+.002,.725*L,.0026):
        c=surf(np.array([yy]),np.array([np.pi/2]),.0010)[0]; u=np.linspace(-1,1,6); V,F,U=tube(np.stack([c[0]+.0024*u,c[1]+.0008*u+0*u,c[2]+.0009*(1-u**2)-.0004],1),.00075,6); g.add(V,F,0,U*[190,1],rng.random())
