"""Wedding wardrobe (Sulaymaniyah / Hawraman): layered women's dress with faqyana sleeve tails, gold plate belt, coin crown and coin strings on long hair;
men's shal suit with shirt collar and print sash. Faces, brows, lashes and hair from the CC0 MakeHuman proxies."""
from wear import *; from rig import *
PX=os.path.join(ROOT,'assets/mh/proxies/')
def proxy(h,name):
    m,a=mhpack.load(PX+name+'.pack'); n=m['vertexCount']; B=np.stack([h.P[:,0],h.P[:,2],-h.P[:,1]],1)*10       # back to MakeHuman space (dm, y up)
    sc=np.array([abs(B[v1][k]-B[v2][k])/d for k,(v1,v2,d) in enumerate(m['scale'])]); r=a['refs'].reshape(n,3); w=a['weights'].reshape(n,3); V=(B[r]*w[...,None]).sum(1)+a['offsets'].reshape(n,3)*sc; V=np.stack([V[:,0],-V[:,2],V[:,1]],1)*.1; F=a['faceVerts'].reshape(-1,4).astype(int); U=a['uvs'].reshape(-1,2)[a['faceUVs'].astype(int)].reshape(-1,4,2); return V,F,U
def headvid(h): return int(np.argmax(np.where((np.arange(len(h.P))<NB),h.P[:,2],-9)))
def rigid(h,name,V,F,U,mat,vid=None): return Part(name,V,F,U,mat,None,np.full(len(V),headvid(h) if vid is None else vid))
def moustache(h,seed=0,full=1.):
    m=None; rng=np.random.default_rng(seed); P=h.P[:NB]; H=h.head['head']; q=P[(np.abs(P[:,0])<.012)&(P[:,2]>H[2]-.02)&(P[:,2]<H[2]+.09)]; k=np.argmin(q[:,1]); nose=q[k]; T=cKDTree(P); N=vnormals(h.P[:NB],h.F); g=Geo()
    for i in range(int(900*full)):
        x=rng.normal(0,.017); x=np.clip(x,-.036,.036); z=nose[2]-.020-abs(x)*.16+rng.normal(0,.0028); d,j=T.query([x,nose[1]+.010+x*x*7,z]); p=P[j]*.35+np.array([x,P[j][1],z])*.65; n=N[j]*np.sign(-N[j][1]+1e-6); s=np.sign(x) if abs(x)>.002 else rng.choice([-1,1]); d0=n*.6+np.array([s*.7,0,-.55])+rng.normal(0,.12,3); ln=rng.uniform(.007,.013); u=np.linspace(0,1,4)[:,None]; X=p+n*.0005+ln*(d0*u+np.array([s*.2,.15,-.45])*u**2); V,F,U=tube(X,.00016*np.array([1,1,.8,.3]),3); g.add(V,F,0,U,rng.random())
    return np.vstack(g.V),np.vstack(g.F),np.vstack(g.U).reshape(-1,4,2)
class Hair:
    """strands (thin ribbons) flowing on a simulated guide sheet -> real secondary motion"""
    def __init__(s,B,A,n=6500,K=15,seed=0,length=1.,thick=.036,wave=.017,narrow=.74):
        r=np.random.default_rng(seed); L_=230; la=np.sort(r.uniform(-1,1,L_)); lp=r.uniform(0,6.28,(L_,3)); k=r.integers(0,L_,n); a0=np.clip(la[k]+r.normal(0,.026,n),-.99,.99); dep=r.random(n)**.8; s0=r.uniform(.0,.17,n); s1=np.clip(r.normal(.93,.055,n),.7,1.)*length; u=np.linspace(0,1,K); S=s0[:,None]+(s1-s0)[:,None]*u[None]; body=np.clip((S-.26)/.35,0,1); a=a0[:,None]*(1-(1-narrow)*body**.8); w=np.clip((S-.20)/.5,0,1)
        a=a+w*(.045*np.sin(S*19+lp[k,0][:,None])+.02*np.sin(S*43+lp[k,1][:,None]))+r.normal(0,.006,(n,1)); s.off=dep[:,None]*thick*(.22+.78*np.clip((S-.10)/.25,0,1))*(1-.35*np.clip(S-.8,0,1)*5)+w*wave*np.sin(S*23+lp[k,2][:,None])+.004; s.n,s.K,s.B,s.A=n,K,B,A; fi=np.clip(S,0,.9999)*(B-1); ai=(np.clip(a,-1,.9999)+1)/2*(A-1); s.i=fi.astype(int); s.j=np.minimum(ai.astype(int),A-2); s.fi=fi-s.i; s.fj=ai-s.j; s.i=np.minimum(s.i,B-2); wd=.00042*(1-.75*u**3); s.w=np.broadcast_to(wd,(n,K))*r.uniform(.7,1.3,(n,1))
        o=np.arange(n)[:,None]*K*2; q=np.arange(K-1)[None]*2; f=o+q; s.F=np.stack([f,f+1,f+3,f+2],-1).reshape(-1,4); uu=np.stack([np.stack(np.broadcast_arrays(r.random((n,1)),(q/2+d)/(K-1)),-1) for d in(0,0,1,1)],2); s.U=uu.reshape(-1,4,2)
    def frame(s,V):
        G=V.reshape(s.B,s.A,3).astype(float); du=np.gradient(G,axis=0); dv=np.gradient(G,axis=1); N=np.cross(dv,du); N/=np.linalg.norm(N,axis=-1,keepdims=True)+1e-9; c=G[:12].mean((0,1))-[0,0,.10]; 
        if ((G[:14]-c)*N[:14]).sum(-1).mean()<0: N=-N
        dv/=np.linalg.norm(dv,axis=-1,keepdims=True)+1e-9
        def f(X): a,b,c_,d=X[s.i,s.j],X[s.i,s.j+1],X[s.i+1,s.j],X[s.i+1,s.j+1]; p,q=s.fi[...,None],s.fj[...,None]; return (a*(1-q)+b*q)*(1-p)+(c_*(1-q)+d*q)*p
        P=f(G)+f(N)*s.off[...,None]; T=f(dv)*s.w[...,None]; return np.stack([P-T,P+T],2).reshape(-1,3).astype(np.float32)
class Coins:
    """gold coins on threads, following the guide sheet"""
    def __init__(s,B,A,cols=(-.46,-.23,0.,.23,.46),s0=.25,s1=.70,step=.040,r=.0100,off=.050):
        s.B,s.A=B,A; s.pos=[(a,q,r*(1 if i%2 else 1.18)) for i,a in enumerate(cols) for q in np.arange(s0+(i%2)*.02,s1-.05*abs(a)*3,step)]; k=14; s.off=off; t=np.linspace(0,2*np.pi,k,endpoint=False); s.ring=np.stack([np.cos(t),np.sin(t)],1); s.k=k; n=len(s.pos); f=[]; o=np.arange(n)*(4*k); j=np.arange(k); j2=(j+1)%k
        for q in o: f+= [np.stack([q+j,q+j2,q+k+j2,q+k+j],1),np.stack([q+k+j,q+k+j2,q+2*k+j2,q+2*k+j],1),np.stack([q+2*k+j,q+2*k+j2,q+3*k+j2,q+3*k+j],1)]
        s.F=np.vstack(f); s.F[:, :]=s.F; s.U=np.zeros((len(s.F),4,2)); s.nv=n*(4*k)
    def frame(s,V):
        G=V.reshape(s.B,s.A,3).astype(float); du=np.gradient(G,axis=0); dv=np.gradient(G,axis=1); N=np.cross(dv,du); N/=np.linalg.norm(N,axis=-1,keepdims=True)+1e-9; c=G[:12].mean((0,1))-[0,0,.10]; N=N if ((G[:14]-c)*N[:14]).sum(-1).mean()>0 else -N; out=[]
        for a,q,r in s.pos: i=int(q*(s.B-1)); j=int((a*(1-.35*min(1,max(0,(q-.26)/.35)))+1)/2*(s.A-1)); p=G[i,j]+N[i,j]*s.off*(.45+.55*min(1,max(0,(q-.1)/.25))); u=du[i,j]/(np.linalg.norm(du[i,j])+1e-9); v=np.cross(N[i,j],u); n=N[i,j]; R_=s.ring; b=p+(R_[:,:1]*u+R_[:,1:]*v)*r; out+=[b,b+n*.0014,p+(R_[:,:1]*u+R_[:,1:]*v)*r*.80+n*.0010,p+(R_[:,:1]*u+R_[:,1:]*v)*r*.02+n*.0016]
        return np.vstack(out).astype(np.float32)
def disc(g,p,n,r,up,th=.0013,k=16,m=0):
    n=n/np.linalg.norm(n); u=up-n*(up@n); u/=np.linalg.norm(u); v=np.cross(n,u); t=np.linspace(0,2*np.pi,k,endpoint=False); R_=np.cos(t)[:,None]*u+np.sin(t)[:,None]*v; rings=[(1,-th/2),(1,th/2),(.86,th/2),(.80,th*.15),(.30,th*.35),(.02,th*.9)]; X=np.stack([p+R_*r*a+n*z for a,z in rings],1); V,F,U=grid(X,True); g.add(V,F,m,U)
def crown(h,seed=0):
    """coin crown: velvet band, two overlapping rows of coins, pendants on the brow"""
    q=h.P[:NB]; q=q[q[:,2]>h.head['head'][2]-.01]; top=q[:,2].max(); g=Geo(); g2=Geo(); z0=top-.072; n=30
    def ring(th,dz,ex): z=z0+dz-.020*np.cos(th)*-1*.0+.022*(1+np.cos(th))/2*1.; b=q[np.abs(q[:,2]-(z0+dz))<.02]; a=np.abs(b[:,0]).max()+ex; y0,y1=b[:,1].min(),b[:,1].max(); c=(y0+y1)/2; r=(y1-y0)/2+ex; return np.array([a*np.sin(th),c-r*np.cos(th),z])
    T=np.linspace(0,2*np.pi,120,endpoint=False); X=np.stack([np.stack([ring(t,dz,ex) for dz,ex in((-.016,.010),(-.013,.015),(.013,.015),(.016,.010))]) for t in T]); V,F,U=grid(X,True); g2.add(V,F,0,U*[3,.2])
    for row,(dz,ex,r,m) in enumerate(((.004,.018,.0118,34),(-.015,.019,.0104,38),(.021,.015,.0080,44))):
        for i in range(m): t=2*np.pi*(i+.5*(row%2))/m; p=ring(t,dz,ex); n_=np.array([np.sin(t),-np.cos(t),.05]); disc(g,p,n_,r,np.array([0,0,1.]))
    for i in range(-7,8): t=i*.13; p=ring(t,-.033-.004*(7-abs(i))/7,.016); disc(g,p,np.array([np.sin(t),-np.cos(t),0]),.0075,np.array([0,0,1.]))
    f=lambda G:(np.vstack(G.V),np.vstack(G.F),np.vstack(G.U).reshape(-1,4,2)); return f(g),f(g2)
def goldbelt(h):
    """kemer: hinged embossed gold plates with a big front clasp and hanging coins"""
    H=h.head; z=H['upperleg01.R'][2]+.115; b=h.P[:NB]; b=b[np.abs(b[:,0])<.25]; q=b[np.abs(b[:,2]-z)<.03]; a=np.abs(q[:,0]).max()+.036; y0,y1=q[:,1].min(),q[:,1].max(); c=(y0+y1)/2; r=(y1-y0)/2+.036; g=Geo(); n=22; up=np.array([0,0,1.]); vid=int(np.argmin(np.linalg.norm(h.P[:NB]-[0,y1,z],axis=1)))
    for i in range(n):
        t=2*np.pi*i/n; big=1.5 if i==0 else 1.; e=np.array([np.sin(t),-np.cos(t),0]); p=np.array([a*np.sin(t),c-r*np.cos(t),z-.004]); n_=np.array([np.sin(t)*r,-np.cos(t)*a,0]); n_/=np.linalg.norm(n_); s_=np.cross(up,n_); w,hh=.0195*big,.026*big; k=28; th=np.linspace(0,2*np.pi,k,endpoint=False); sq=lambda v:np.sign(v)*np.abs(v)**.5; O=sq(np.cos(th))[:,None]*s_*w+sq(np.sin(th))[:,None]*up*hh; X=np.stack([p+O*q_+n_*d for q_,d in((1.,.0),(1.,.0030),(.90,.0045),(.82,.0026),(.60,.0032),(.52,.0062),(.30,.0085),(.02,.0092))],1); V,F,U=grid(X,True); g.add(V,F,0,U)
        for j in range(8): ph=2*np.pi*j/8; disc(g,p+(math.cos(ph)*s_*w*.70+math.sin(ph)*up*hh*.70)+n_*.0036,n_,.0028*big,up,.0018,8)
        for sx in(-.5,.5): d=p+s_*w*sx*1.05-up*(hh+.012+.004*(i%2)); disc(g,d+n_*.004,n_,.0092,up); V,F,U=tube(np.array([d+n_*.004+up*.009,d+n_*.0035+up*.016]),.0011,5); g.add(V,F,0,U)
    return np.vstack(g.V),np.vstack(g.F),np.vstack(g.U).reshape(-1,4,2),vid
def faqyana(h,S,ln=.66,n=24,m=44):
    """long triangular sleeve tail hanging from the forearm"""
    H=h.head; e=H['lowerarm01.'+S]; w=H['wrist.'+S]; u=np.linspace(0,1,n); s=np.linspace(0,1,m); a=e+(w-e)*.18; b=w+(w-e)*.02; P=np.zeros((m,n,3))
    for i,t in enumerate(s): wd=(1-.86*t**1.15); mid=a*.42+b*.58; P[i]=mid+(a+(b-a)*u[:,None]-mid)*wd; P[i][:,2]-=t*ln*(1-.10*np.abs(u-.6))+.030; P[i][:,1]+=.018*np.sin(u*19)*min(1,t*3)
    V,F,U=grid(P); pin=np.zeros((m,n)); pin[0]=1; pin[1]=.8; sel=np.nonzero((np.arange(len(h.P))<NB)&(np.sign(h.P[:,0])==np.sign(w[0])))[0]; top=cKDTree(h.P[sel]).query(P[0])[1]; vid=np.tile(sel[top],m); return V,F,U.reshape(-1,4,2)*[ln,.22],pin.ravel(),vid
def jamadani(h,seed):
    """turban worn properly: the front edge on the hairline, low over the nape"""
    V,F,U=turban(h,seed,8,.030,True,.115); q=h.P[:NB]; q=q[q[:,2]>h.head['head'][2]+.06]; cy=(q[:,1].min()+q[:,1].max())/2+.012; bb=(q[:,1].max()-q[:,1].min())/2; f=smooth((cy-V[:,1])/bb,-.9,1.); V=V.copy(); V[:,2]+=.012+.062*f; V[:,1]+=.010*f; return V,F,U
def collar_z(h): return h.head['neck01'][2]-.010
def collar(h):
    H=h.head; P=h.P[:NB]; z0=collar_z(h); g=Geo(); q=P[(np.abs(P[:,2]-z0-.02)<.012)&(np.abs(P[:,0])<.10)]; a=np.abs(q[:,0]).max()+.007; y0,y1=q[:,1].min(),q[:,1].max(); c=(y0+y1)/2; r=(y1-y0)/2+.007; t=np.linspace(.28,2*np.pi-.28,70); X=np.stack([np.stack([(a+o)*np.sin(t),c-(r+o)*np.cos(t),np.full(70,z0+z)-.018*np.cos(t)],1) for z,o in((-.016,.014),(.0,.005),(.024,.001),(.031,.003),(.026,.0055),(.004,.012))],1); V,F,U=grid(X); vid=int(np.argmin(np.linalg.norm(P-[0,y1,z0+.01],axis=1))); return V,F,U.reshape(-1,4,2),vid
class W(Char):
    """kinds: f (woman, hair+coins), fs (woman, sheer scarf), m, ml (leader), mu (musician / guest man)"""
    def __init__(s,name,human,motion,kind,frames=(0,181),seed=0,stache=0.,propbone=None):
        s.name=name; s.h=human; s.rig=Rig(human); s.mo=motion; s.kind=kind; s.frames=frames; h=human; P=[]; near=lambda V:cKDTree(h.P[:NB]).query(V)[1]; s.propbone=propbone or 'root'
        if kind[0]=='f':
            V,F,U,p=skirt2(h); sk=Part('skirt',V,F,U,'dress',p,near(V),0,0,dict(mass=.22,bend=.10)); P.append(sk); K,N=74,190
            ov=Overlay(K,N); q=Part('overlay',ov.frame(V),ov.F,ov.U,'sheer',None,None); q.derive=('skirt',ov.frame); P.append(q)
            V,F,U,p=jacket(h,.011,.0,zlo=.05); b=Part('bodice',V,F,U,'bodice',None,near(V)); b.attrs={'arm':smooth(np.abs(V[:,0]),abs(h.head['upperarm01.L'][0])-.005,abs(h.head['upperarm01.L'][0])+.035)}; P.append(b)
            V,F,U,vid=goldbelt(h); P.append(rigid(h,'belt',V,F,U,'gold',vid))
            for S in 'LR': V,F,U,p,vid=faqyana(h,S); P.append(Part('faq'+S,V,F,U,'sheer2',p,vid,0,0,dict(mass=.07,bend=.03)))
            V,F,U,p=scarf(h,.50,.42); B_,A_=70,34; g=Part('guide',V,F,U,'none',p,np.full(len(V),headvid(h)),0,0,dict(mass=.16,bend=.25)); g.hidden=True; P.append(g)
            H_=Hair(B_,A_,6500,15,seed,1. if seed%3 else .86); q=Part('hair',H_.frame(V),H_.F,H_.U,'hair',None,None); q.derive=('guide',H_.frame); P.append(q)
            if kind=='f': C_=Coins(B_,A_); q=Part('coins',C_.frame(V),C_.F,C_.U,'gold',None,None); q.derive=('guide',C_.frame); P.append(q)
            else:
                sh=Offset(.055,B_,A_); kp=np.abs(np.linspace(-1,1,A_)[(F%A_)]).max(1)<.80; q=Part('veil',sh.frame(V),F[kp],np.asarray(U)[kp],'veil',None,None); q.derive=('guide',sh.frame); P.append(q)
            (V,F,U),(V2,F2,U2)=crown(h,seed); P.append(rigid(h,'crown',V,F,U,'gold')); P.append(rigid(h,'band',V2,F2,U2,'velvet'))
        else:
            import wear; wear.PLEAT=.055; V,F,U,p=trousers(h,1.22,.040); wear.PLEAT=0.; P.append(Part('trousers',V,F,U,'shal',p,near(V),0,.0,dict(mass=.30,bend=.40))); V,F,U,p=jacket(h); P.append(Part('jacket',V,F,U,'choxa',p,near(V),0,.0,dict(mass=.28,bend=.7)) if kind in('m','ml') else Part('jacket',V,F,U,'choxa',None,near(V)))
            P[-1].attrs={'cut':smooth(V[:,2],collar_z(h)+.006,collar_z(h)+.012)}
            V,F,U=sash(h,9,seed,.032,.0165); P.append(Part('sash',V,F,U,'sash',None,near(V))); V,F,U=jamadani(h,3+seed); P.append(Part('turban',V,F,U,'turban',None,near(V))); V,F,U,vid=collar(h); P.append(rigid(h,'collar',V,F,U,'shirt',vid)); V,F,U=proxy(h,'hair_short02'); P.append(rigid(h,'shair',V,F,U,'shair'))
            if stache: V,F,U=moustache(h,seed,stache); P.append(rigid(h,'stache',V,F,U,'stache'))
            if kind=='ml': V,F,U,p=dasmal(h); P.append(Part('dasmal',V,F,U,'dasmal',p,np.full(len(V),near(h.tail['finger2-3.R'][None])[0]),0,0,dict(mass=.05,bend=.02)))
        for nm,px in(('eyes','eyes_high-poly'),('brows','eyebrows_eyebrow001' if kind[0]=='f' else 'eyebrows_eyebrow006'),('lashes','eyelashes_eyelashes02' if kind[0]=='f' else 'eyelashes_eyelashes01')): V,F,U=proxy(h,px); P.append(rigid(h,nm,V,F,U,nm))
        s.parts=P
class Overlay:
    """sheer outer robe floating over the satin skirt, open at the front"""
    def __init__(s,K,N,open_=.16):
        s.K,s.N=K,N; th=np.linspace(0,2*np.pi,N,endpoint=False); i=np.arange(K-1)[:,None]; j=np.arange(N)[None]; F=np.stack(np.broadcast_arrays(i*N+j,i*N+(j+1)%N,(i+1)*N+(j+1)%N,(i+1)*N+j),-1).reshape(-1,4); U=np.stack([np.stack(np.broadcast_arrays((j+a)*2.1/N,(i+b)*.98/(K-1)),-1) for a,b in((0,0),(1,0),(1,1),(0,1))],2).reshape(-1,4,2); jj=np.broadcast_to(j,(K-1,N)).ravel(); t=(th[jj]+np.pi)%(2*np.pi)-np.pi; keep=np.abs(t)>open_; s.F=F[keep]; s.U=U[keep]; s.th=th
    def frame(s,V):
        G=V.reshape(s.K,s.N,3).astype(float); C=G.mean(1,keepdims=True); R_=G-C; R_[...,2]=0; r=np.linalg.norm(R_,axis=-1,keepdims=True)+1e-9; t=np.linspace(0,1,s.K)[:,None]; o=.006+.050*t**1.2+.018*t*np.sin(11*s.th[None]+1.3+3*t)+.012*t*np.sin(23*s.th[None]-2*t); G=G+R_/r*o[...,None]; G[...,2]+=.012*t; return G.reshape(-1,3).astype(np.float32)
class Offset:
    def __init__(s,o,B,A): s.o,s.B,s.A=o,B,A
    def frame(s,V): G=V.reshape(s.B,s.A,3).astype(float); du=np.gradient(G,axis=0); dv=np.gradient(G,axis=1); N=np.cross(dv,du); N/=np.linalg.norm(N,axis=-1,keepdims=True)+1e-9; c=G[:12].mean((0,1))-[0,0,.10]; N=N if ((G[:14]-c)*N[:14]).sum(-1).mean()>0 else -N; t=np.linspace(0,1,s.B)[:,None,None]; return (G+N*s.o*(.35+.65*np.clip((t-.05)/.25,0,1))+np.linspace(-1,1,s.A)[None,:,None]*np.gradient(G,axis=1)*3.0*np.clip(t-.2,0,1)).reshape(-1,3).astype(np.float32)
def skirt2(h,K=74,N=190):
    H=h.head; z0=H['upperleg01.R'][2]+.125; b=h.P[:NB]; b=b[np.abs(b[:,0])<.25]; q=b[np.abs(b[:,2]-z0)<.03]; a=np.abs(q[:,0]).max()+.020; y0,y1=q[:,1].min(),q[:,1].max(); c=(y0+y1)/2; bb=(y1-y0)/2+.020; th=np.linspace(0,2*np.pi,N,endpoint=False); P=[]
    for t in np.linspace(0,1,K): z=z0-t*(z0-.040); fl=.23*t**.85+.045*smooth(t,0,.12); pl=1+.075*smooth(t,.03,.45)*np.sin(21*th+1.5*np.sin(2*th))+.012*(1-smooth(t,.0,.3))*np.sin(60*th); P.append(np.stack([(a+fl)*pl*np.sin(th),c-(bb+fl)*pl*np.cos(th),np.full(N,z)],1))
    V,F=ringmesh(np.array(P)); i=np.repeat(np.arange(K-1),N); j=np.tile(np.arange(N),K-1); du=2.1/N; dv=.98/(K-1); U=np.stack([np.stack([(j+p)*du,(i+q_)*dv],1) for p,q_ in((0,0),(1,0),(1,1),(0,1))],1); pin=np.zeros(len(V)); pin[:2*N]=1; pin[2*N:3*N]=.5; return V,F,U,pin
DN=.60
def body(g,age,mus,wt,w,g2=None,extra=None):
    d=macro(g,age,mus,wt,w); 
    if g2: d=add(d,macro(*g2[:4],g2[4]))
    if extra: d=add(d,extra)
    return Human(d)
SMILE={'expression/units/caucasian/mouth-corner-puller':.55}
_mk=lambda f:(lambda:_smile(f))
def _smile(f):
    h=f(); i,d=target('expression/units/caucasian/mouth-corner-puller'); D=np.stack([d[:,0],-d[:,2],d[:,1]],1)*.1*.55; h.P[i]+=D; return h
DAD,MAN2,WOMAN,OLD=[_mk(q) for q in(DAD,MAN2,WOMAN,OLD)]
GV=lambda amp=1.,ph=0.,lead=False:(lambda r,f:govend(r,f,DN,amp,ph,lead))
CAST={
 'dadx':lambda:W('dadx',DAD(),GV(1.),'m',seed=0,stache=1.),
 'manx':lambda:W('manx',MAN2(),GV(.92,.5),'m',seed=1,stache=1.),
 'many':lambda:W('many',body('male','young','averagemuscle','minweight',.7,('male','young','maxmuscle','averageweight',.3)),GV(1.05,-.6),'m',seed=2),
 'leadx':lambda:W('leadx',MAN2(),GV(1.,0.,True),'ml',seed=3,stache=1.),
 'womx':lambda:W('womx',WOMAN(),GV(.72,.3),'f',seed=1),
 'womy':lambda:W('womy',body('female','young','averagemuscle','minweight',.6,('female','young','averagemuscle','averageweight',.4)),GV(.80,-.5),'f',seed=3),
 'womz':lambda:W('womz',body('female','young','averagemuscle','averageweight',.6,('female','old','averagemuscle','averageweight',.4)),GV(.65,.1),'fs',seed=2),
 'drum':lambda:W('drum',MAN2(),drummer,'mu',seed=4,stache=1.2,propbone='spine05'),
 'pipe':lambda:W('pipe',body('male','old','averagemuscle','averageweight',.5,('male','young','averagemuscle','minweight',.5)),piper,'mu',seed=5,stache=1.,propbone='head'),
 'clapm':lambda:W('clapm',DAD(),lambda r,f:clap(r,f,1.),'mu',seed=6,stache=.9),
 'clapf':lambda:W('clapf',WOMAN(),lambda r,f:clap(r,f,-.5,1.10),'f',seed=4),
 'sitm':lambda:W('sitm',OLD(),lambda r,f:sit(r,f,.4),'mu',seed=7,stache=1.3),
}
