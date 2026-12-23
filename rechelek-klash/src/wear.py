"""Traditional clothes: shal u shapik, sash, turban; women's dress + scarf. Cloth is simulated in Blender, then cached to PC2."""
from rig import *; from mats import *
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation as Ro, Slerp
CA=os.path.join(ROOT,'caches')
def rest_attr(o,V): a=o.data.attributes.new('rest','FLOAT_VECTOR','POINT'); a.data.foreach_set('vector',np.asarray(V,np.float32).ravel())
class Part:
    def __init__(s,name,V,F,uv,mat,pin=None,vid=None,sub=0,solid=0.,sim=None): s.name=name;s.V=np.asarray(V,float);s.F=F;s.uv=uv;s.mat=mat;s.pin=pin;s.vid=vid;s.sub=sub;s.solid=solid;s.sim=sim
def ringmesh(P):
    """P (k rings, n, 3) closed in n -> V,F, uv metres"""
    k,n,_=P.shape; i=np.arange(k-1)[:,None]; j=np.arange(n)[None]; j2=(j+1)%n; F=np.stack([i*n+j,i*n+j2,(i+1)*n+j2,(i+1)*n+j],-1).reshape(-1,4); return P.reshape(-1,3),F
PLEAT=0.
def trousers(h,wide=1.,hem=.004):
    H=h.head; N1=44; N2=20; hz=H['upperleg01.R'][2]; yc=(H['upperleg01.R'][1]); zw=hz+.13; zc=hz-.17-.12*(wide-1)
    body=h.P[:NB]; tors=body[(np.abs(body[:,0])<.25)]
    V=[];F=[];U=[]; n0=0; per=2*N1
    th=np.linspace(0,2*np.pi,per,endpoint=False)          # 0 = front(-y), increasing to +x side (body left)
    zz=np.linspace(zw,zc,22); P=[]
    for z in zz:
        q=tors[np.abs(tors[:,2]-z)<.03]; rx_=np.abs(q[:,0]).max(); y0,y1=q[:,1].min(),q[:,1].max(); t=smooth(zw-z,.02,.22); a=rx_+.014+.045*t*wide; b=(y1-y0)/2+.016+.050*t*wide; c=(y0+y1)/2; pl=1+PLEAT*smooth(zw-z,.03,.10)*np.cos(38*th+.6*np.sin(3*th)); P.append(np.stack([a*pl*np.sin(th),c-b*pl*np.cos(th),np.full(per,z)],1))
    P=np.array(P); v,f=ringmesh(P); V.append(v); F.append(f); s_=th*.17; j=np.tile(np.arange(per),21); i=np.repeat(np.arange(21),per); du=2*np.pi*.17/per; dv=(zw-zc)/21; U.append(np.stack([np.stack([j*du,i*dv],1),np.stack([(j+1)*du,i*dv],1),np.stack([(j+1)*du,(i+1)*dv],1),np.stack([j*du,(i+1)*dv],1)],1)); base=21*per; nv=len(v)
    fc=P[-1][0]; bc=P[-1][N1]; w=np.linspace(0,1,N2+2)[1:-1,None]; crotch=bc*(1-w)+fc*w; crotch[:,2]-=.02*np.sin(np.pi*w[:,0]); V.append(crotch); cid=np.arange(nv,nv+N2); nv+=N2
    cuff=[]
    for S in 'LR':
        # ring order: front centre -> outer side -> back centre -> crotch back->front
        out=base+(np.arange(N1+1) if S=='L' else (per-np.arange(N1+1))%per); ring=np.r_[out,cid]; n=len(ring); allV=np.vstack(V); R0=allV[ring]; ang=np.r_[np.linspace(0,np.pi,N1+1),np.pi+np.linspace(0,np.pi,N2+2)[1:-1]]; sg=1 if S=='L' else -1
        k_=H['lowerleg01.'+S]; a_=H['foot.'+S]; Kn=62; prev=ring; zs=np.linspace(zc,a_[2]+hem,Kn+1)[1:]
        for m,z in enumerate(zs):
            t=(zc-z)/(zc-zs[-1]); hp=H['upperleg01.'+S]; c=hp+(k_-hp)*((hp[2]-z)/(hp[2]-k_[2])) if z>k_[2] else k_+(a_-k_)*((k_[2]-z)/(k_[2]-a_[2])); r=np.interp(t,[0,.25,.5,.75,.92,1],[.125,.132*wide,.136*wide,.126*wide,.100*wide**.5,.073]); c=c+np.array([sg*.012*(1-t),.012,0]); C=np.stack([c[0]+sg*r*np.sin(ang),c[1]-r*1.05*np.cos(ang),np.full(n,z)],1); b=smooth(t,0,.20); X=R0+(np.array([0,0,z-zc])); X=X*(1-b)+C*b; ids=np.arange(nv,nv+n); V.append(X); nv+=n
            jj=np.arange(n); j2=(jj+1)%n; q=np.stack([prev[jj],prev[j2],ids[j2],ids[jj]],1); q=q if S=='L' else q[:,::-1]; du=2*np.pi*.125/n; dv=(zc-zs[-1])/Kn; v0=(zw-zc)+m*dv; uu=np.stack([np.stack([jj*du,0*jj+v0],1),np.stack([(jj+1)*du,0*jj+v0],1),np.stack([(jj+1)*du,0*jj+v0+dv],1),np.stack([jj*du,0*jj+v0+dv],1)],1); F.append(q); U.append(uu if S=='L' else uu[:,::-1]); prev=ids
        cuff.append(prev)
    V=np.vstack(V);F=np.vstack(F);U=np.concatenate(U); pin=np.zeros(len(V)); pin[V[:,2]>zw-.035]=1; 
    for c in cuff: pin[c]=1; pin[c-len(c)]=.85
    return V,F,U,pin
def body_sub(h,mask):
    q=mask[h.F].all(1); F=h.F[q]; used=np.unique(F); re=np.full(len(h.P),-1); re[used]=np.arange(len(used)); return used,re[F],h.U[q]
def vnormals(V,F):
    n=np.cross(V[F[:,2]]-V[F[:,0]],V[F[:,3]]-V[F[:,1]]); o=np.zeros_like(V); [np.add.at(o,F[:,k],n) for k in range(4)]; return o/(np.linalg.norm(o,axis=1,keepdims=True)+1e-12)
def subdiv(V,F,U):
    """one linear quad subdivision (uv per corner)"""
    E=np.sort(np.stack([F,np.roll(F,-1,1)],-1).reshape(-1,2),1); ue,inv=np.unique(E,axis=0,return_inverse=True); n=len(V); m=len(ue); em=(V[ue[:,0]]+V[ue[:,1]])/2; fc=V[F].mean(1); e=inv.reshape(-1,4)+n; c=np.arange(len(F))+n+m; G=[];W=[]; uc=U.mean(1)
    for k in range(4): G.append(np.stack([F[:,k],e[:,k],c,e[:,k-1]],1)); W.append(np.stack([U[:,k],(U[:,k]+U[:,(k+1)%4])/2,uc,(U[:,k]+U[:,k-1])/2],1))
    return np.vstack([V,em,fc]),np.vstack(G),np.concatenate(W)
def lap(V,F,it,lam=.5,fix=None):
    E=np.vstack([F[:,[k,(k+1)%4]] for k in range(4)]); E=np.vstack([E,E[:,::-1]]); V=V.copy()
    for _ in range(it):
        o=np.zeros_like(V); c=np.zeros(len(V)); np.add.at(o,E[:,0],V[E[:,1]]); np.add.at(c,E[:,0],1); D=(o/np.maximum(c,1)[:,None]-V)*lam; 
        if fix is not None: D[fix]*=.25
        V+=D
    return V
def jacket(h,off=.020,sleeve_to=.005,ztop=None,zlo=None):
    H=h.head; zb=H['upperleg01.R'][2]+(.07 if zlo is None else zlo); nk=H['neck01'][2]+.035; P=h.P; idx=np.arange(len(P)); m=(idx<NB)&(P[:,2]>zb)&(P[:,2]<nk+.02)
    for S in 'LR': w=H['wrist.'+S]; e=H['lowerarm01.'+S]; d=(w-e)/np.linalg.norm(w-e); m&=~(((P-w)@d>-sleeve_to+.0)&(np.sign(P[:,0])==np.sign(w[0]))&(np.linalg.norm(P-w,axis=1)<.35))
    hand=np.zeros(len(P),bool)
    used,F,U=body_sub(h,m); V=P[used].copy(); N=vnormals(V,F); V0=V.copy(); V=lap(V+N*off,F,14); 
    UV=np.zeros((len(F),4,2)); arm=np.abs(V0[:,0])>np.abs(H['upperarm01.L'][0])*1.0; yc=H['spine02'][1]
    fa=arm[F].mean(1)>.5
    ut=np.stack([np.arctan2(V0[:,0],-(V0[:,1]-yc))*.165,V0[:,2]],1); ua=np.zeros((len(V0),2))
    for S in 'LR':
        a=H['upperarm01.'+S]; e=H['wrist.'+S]; d=(e-a)/np.linalg.norm(e-a); x=np.cross(d,[0,1.,0]); x/=np.linalg.norm(x); y=np.cross(d,x); q=V0-a; s=np.sign(V0[:,0])==np.sign(a[0]); ua[s]=np.stack([np.arctan2(q@y,q@x)*.062,q@d],1)[s]
    UV[~fa]=ut[F[~fa]]; UV[fa]=ua[F[fa]]
    for f_,per in((~fa,2*np.pi*.165),(fa,2*np.pi*.062)): u=UV[f_][...,0]; u=u-np.round((u-u[:,:1])/per)*per; UV[f_,:,0]=u
    V,F,UV=subdiv(V,F,UV); V=lap(V,F,3,.4)
    pin=np.zeros(len(V)); pin[V[:,2]<zb+.03]=1; pin[V[:,2]>nk-.02]=1
    for S in 'LR': w=H['wrist.'+S]; e=H['lowerarm01.'+S]; d=(w-e)/np.linalg.norm(w-e); sd=np.sign(V[:,0])==np.sign(w[0]); c=sd&((V-w)@d>((V[sd]-w)@d).max()-.030); pin[c&(np.linalg.norm(V-w,axis=1)<.2)]=1; s=H['upperarm01.'+S]; pin[np.linalg.norm(V-(s+[0,0,.05]),axis=1)<.055]=np.maximum(pin[np.linalg.norm(V-(s+[0,0,.05]),axis=1)<.055],.55)
    return V,F,UV,pin
def pastak(h,vox=.0046,seed=4):
    """Hawrami pastak sculpted as one thick felt solid (signed-distance field -> marching cubes):
    shoulder line sweeps up into blunt tubular horns; bound edges, lining side and seam distance are stored as attributes."""
    from skimage.measure import marching_cubes; from scipy.ndimage import gaussian_filter as gf, map_coordinates
    H=h.head; hz=H['upperleg01.R'][2]; sx=abs(H['upperarm01.L'][0]); sz=H['upperarm01.L'][2]; nk=H['neck01'][2]; yc=H['spine02'][1]
    JV,JF,_,_=jacket(h); JN=vnormals(JV,JF); m=(np.abs(JV[:,0])<sx+.012)&(JV[:,2]>hz-.03); JV,JN=JV[m],JN[m]
    lo=np.array([-(sx+.20),JV[:,1].min()-.12,hz-.16]); hi=np.array([sx+.20,JV[:,1].max()+.12,nk+.22]); n=np.ceil((hi-lo)/vox).astype(int); ax=[lo[k]+vox*np.arange(n[k]) for k in range(3)]; X,Y,Z=np.meshgrid(*ax,indexing='ij'); Q=np.stack([X,Y,Z],-1).reshape(-1,3).astype(np.float32)
    d,i=cKDTree(JV).query(Q,k=4,workers=-1); sd=np.einsum('nkj,nkj->nk',Q[:,None]-JV[i],JN[i]).mean(1); far=d.mean(1); sd=np.where(np.abs(sd)<far*.35,np.sign(sd)*far,sd); D=sd.reshape(X.shape); D=gf(D,3.2)
    rng=np.random.default_rng(seed); nz=lambda s_:(lambda a:a/np.abs(a).max())(gf(rng.normal(size=X.shape),s_/vox))
    th=np.arctan2(X,Y-yc); AX=np.abs(X); body_off=D-.012
    # designed felt shell: broad board-flat back and fronts, wider than the body at the shoulders, tucked under the arms
    yb1=JV[:,1].max(); yf1=JV[:,1].min(); zc=[hz-.15,hz-.09,hz+.10,sz-.27,sz-.15,sz-.03,sz+.09]; hw=np.interp(Z,zc,[.262,.250,.214,.202,.214,.236,.238]); bk=np.interp(Z,zc,[yb1+.082,yb1+.074,yb1+.040,yb1+.030,yb1+.026,yb1+.010,yb1-.008])-yc; fr_=yc-np.interp(Z,zc,[yf1-.070,yf1-.062,yf1-.034,yf1-.020,yf1-.010,yf1+.012,yf1+.030]); hd_=np.where(Y>yc,bk,fr_)
    zt=np.interp(AX,[0,.065,.13,.20,.26],[nk+.002,nk-.012,sz+.066,sz+.064,sz+.074]); z1=sz-.065; roof=(1-np.clip((Z-z1)/np.maximum(zt-z1,.02),0,1.4)**2.6); roof=np.sign(roof)*np.abs(roof)**(1/2.6); hd_=hd_*np.clip(roof,.02,1)
    ex=np.where(Y>yc,3.6,3.0); q_=((AX/hw)**ex+(np.abs(Y-yc)/hd_)**ex)**(1/ex); G_=(q_-1)*np.minimum(hw,np.maximum(hd_,.05)); G_=np.maximum(G_,(Z-zt)*.8); G_=gf(G_,1.6)
    k=.030; w=np.clip(.5+.5*(G_-body_off)/k,0,1); D=G_*(1-w)+body_off*w-k*w*(1-w)
    down=smooth(sz-Z,.10,.55); D=D-(.0075*down*np.sin(4*th+.8)*(np.abs(th)<2.4)+.0055*nz(.050)+.0026*nz(.016)+.0012*nz(.008))      # hand-felted unevenness
    # horns: quadratic sweep neck -> shoulder -> up and out
    t=np.linspace(0,1,28)[:,None]; P0,P1,P2=np.array([.165,yc+.004,sz+.030]),np.array([.238,yc+.002,sz+.050]),np.array([.318,yc-.004,sz+.158]); C=(1-t)**2*P0+2*t*(1-t)*P1+t*t*P2; r=np.interp(t[:,0],[0,.4,.7,1],[.034,.042,.034,.0262]); hd=np.full(X.shape,9.,np.float32); hu=np.zeros(X.shape,np.float32)
    sel=(Z>sz-.10)
    for a,b,ra,rb,ta,tb in zip(C[:-1],C[1:],r[:-1],r[1:],t[:-1,0],t[1:,0]):
        ab=b-a; L2=ab@ab; q=np.stack([AX[sel]-a[0],(Y[sel]-a[1])*.86,Z[sel]-a[2]],-1); u=np.clip((q@ab)/L2,0,1); dd=np.linalg.norm(q-u[:,None]*ab,axis=1)-(ra+(rb-ra)*u); k=dd<hd[sel]; tmp=hd[sel]; tmp[k]=dd[k]; hd[sel]=tmp; tu=hu[sel]; tu[k]=(ta+(tb-ta)*u)[k]; hu[sel]=tu
    k=.050; w=np.clip(.5+.5*(D-hd)/k,0,1); D=D*(1-w)+hd*w-k*w*(1-w)
    # cut-outs (positive = keep)
    vz=(Z-hz)/(nk-hz); fw=np.interp(vz,[-.2,0,.25,.6,.85,1.05],[.150,.128,.098,.072,.060,.060]); front=np.where(Y<yc,AX-fw-.004*np.sin(Z*31),.5)
    nr=np.sqrt((X/1.0)**2+((Y-(H['neck01'][1]+.004))/1.05)**2); yb_=smooth(Y,yc-.03,yc+.05); neck=np.where(Z>nk-.10+.085*yb_,nr-.088+.020*yb_,.5)
    ay=(Y-(yc-.004))/.072; az=(Z-(sz-.112))/.138; arm=np.where(AX>.125,((np.abs(ay)**2.5+np.abs(az)**2.5)**.4-1)*.078,.5); hem=Z-(hz-.050)-.006*np.sin(3*th+1)-.016*np.cos(th)*(Y<yc)
    keep=np.minimum.reduce([front,neck,arm,hem]); bind=np.clip(1-keep/.0085,0,1); bind=np.clip(bind*3,0,1)
    T=.0052+.0016*bind; S=np.abs(D+.0052)-T; F=np.maximum(S,-keep); F=np.where(np.abs(F)>.03,np.sign(F)*.03,F); F=gf(F,.55)
    V,Fc,_,_=marching_cubes(F,0.,spacing=(vox,)*3); g=(V/vox).T; smp=lambda A_:map_coordinates(A_,g,order=1); at=dict(edge=smp(np.clip(keep,-.02,.2)),inner=smooth(-(smp(D)+.0052),.0004,.0022),horn=smp(np.where(hd<.014,hu,0.))); V=V+lo
    # keep the largest pieces only
    from scipy.sparse import csr_matrix; from scipy.sparse.csgraph import connected_components as cc
    nc,lab=cc(csr_matrix((np.ones(len(Fc)*2),(np.r_[Fc[:,0],Fc[:,1]],np.r_[Fc[:,1],Fc[:,2]])),shape=(len(V),)*2),directed=False); big=np.bincount(lab)>4000; kv=big[lab]; re=np.cumsum(kv)-1; Fc=re[Fc[kv[Fc].all(1)]]; V=V[kv]; at={a:b[kv] for a,b in at.items()}
    E=np.vstack([Fc[:,[0,1]],Fc[:,[1,2]],Fc[:,[2,0]]]); 
    for lam in(.5,-.52,.5,-.52): o=np.zeros_like(V); c=np.zeros(len(V)); np.add.at(o,E[:,0],V[E[:,1]]); np.add.at(c,E[:,0],1); V=V+(o/c[:,None]-V)*lam      # Taubin: removes voxel stepping, keeps volume
    # felt nap: stray fibres that catch the back light
    a,b,c=V[Fc[:,0]],V[Fc[:,1]],V[Fc[:,2]]; N=np.cross(b-a,c-a); N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-12
    if ((a-np.array([0,yc,0]))*N*[1,1,0]).sum(1)[at['inner'][Fc[:,0]]<.2].mean()<0: N=-N; Fc=Fc[:,::-1]
    ok=np.nonzero(at['inner'][Fc].max(1)<.2)[0]; f=rng.choice(ok,11000); w=rng.dirichlet((1,1,1),len(f)); p=(V[Fc[f]]*w[...,None]).sum(1); dr=N[f]+rng.normal(0,.75,(len(f),3)); dr/=np.linalg.norm(dr,axis=1,keepdims=True); L_=rng.gamma(2.2,.0016,len(f)).clip(.001,.010)[:,None]; sd_=np.cross(dr,rng.normal(size=(len(f),3))); sd_/=np.linalg.norm(sd_,axis=1,keepdims=True); hw=.00016; tip=p+dr*L_+rng.normal(0,.3,(len(f),3))*L_; FV=np.stack([p-sd_*hw,p+sd_*hw,tip],1).reshape(-1,3); FF=np.arange(len(FV)).reshape(-1,3)+len(V)
    ex={'edge':.1,'inner':0.,'horn':0.}; A2={k_:np.r_[v_,np.repeat(at[k_][Fc[f,0]],3) if k_!='edge' else np.repeat(at[k_][Fc[f,0]],3)] for k_,v_ in at.items()}
    return np.vstack([V,FV]),np.vstack([Fc,FF]),A2
def sash(h,wraps=8,seed=0,ease=.034,rad=.017):
    H=h.head; rng=np.random.default_rng(seed); z0=H['upperleg01.R'][2]+.075; body=h.P[:NB]; b=body[np.abs(body[:,0])<.25]; Vs=[];Fs=[];Us=[];n=0
    for w in range(wraps):
        z=z0+w*.0155+rng.normal(0,.002); q=b[np.abs(b[:,2]-z)<.03]; a=np.abs(q[:,0]).max()+ease+.004*math.sin(w*2.1); y0,y1=q[:,1].min(),q[:,1].max(); c=(y0+y1)/2; bb=(y1-y0)/2+ease+.004*math.cos(w*1.7); K=150; th=np.linspace(0,2*np.pi,K,endpoint=False); ph=rng.random(4)*6.28
        z_=z+.010*np.sin(th+ph[0])+.004*np.sin(3*th+ph[1]); r=1+.018*np.sin(2*th+ph[2])+.01*np.sin(7*th+ph[3]); C=np.stack([a*r*np.sin(th),c-bb*r*np.cos(th),z_],1); out=np.stack([np.sin(th)*bb,-np.cos(th)*a,0*th],1); out/=np.linalg.norm(out,axis=1,keepdims=True); M=18; al=np.linspace(0,2*np.pi,M,endpoint=False)
        fold=1+.10*np.sin(5*al[None]+3*np.sin(th[:,None]*2+ph[0])+ph[1])+.05*np.sin(9*al[None]-th[:,None]*4); X=C[:,None]+out[:,None]*(np.cos(al)*rad*.62*fold)[...,None]+np.array([0,0,1.])*(np.sin(al+.35*np.sin(th[:,None]*3+ph[2]))*rad*1.0*fold)[...,None]
        V,F=ringmesh(np.concatenate([X,X[:1]],0)); i=np.repeat(np.arange(K),M); j=np.tile(np.arange(M),K); du=2*np.pi*.17/K; dv=.075/M; U=np.stack([np.stack([i*du,j*dv+w*.075],1),np.stack([i*du,(j+1)*dv+w*.075],1),np.stack([(i+1)*du,(j+1)*dv+w*.075],1),np.stack([(i+1)*du,j*dv+w*.075],1)],1); Vs.append(V);Fs.append(F+n);Us.append(U);n+=len(V)
    # hanging tail with fringe
    return np.vstack(Vs),np.vstack(Fs),np.concatenate(Us)
def turban(h,seed=0,wraps=8,rad=.024,tassel=True,fr=.085):
    q=h.P[:NB]; q=q[q[:,2]>h.head['head'][2]+.06]; top=q[:,2].max(); c=np.array([0,(q[:,1].min()+q[:,1].max())/2+.012,top-.075]); a=np.abs(q[:,0]).max()+.004; bb=(q[:,1].max()-q[:,1].min())/2+.0; rng=np.random.default_rng(seed); Vs=[];Fs=[];Us=[];n=0
    for w in range(wraps):
        f_=w/(wraps-1); tl=(1 if w%2 else -1)*rng.uniform(.12,.42)*(1-.3*f_); tz=rng.uniform(-.28,.28); z=-.020+.062*f_; K=160; th=np.linspace(0,2*np.pi,K,endpoint=False); ph=rng.random(4)*6.28; g=1.10+(.10 if fr<.1 else .17)*math.sin(math.pi*min(1,f_*1.15+.1))-.20*f_**2; C=np.stack([a*g*np.sin(th),-bb*g*.98*np.cos(th),z+tl*.085*np.cos(th)+tz*.085*np.sin(th)+.004*np.sin(2*th+ph[0])],1)+c; out=np.stack([np.sin(th),-np.cos(th),0*th],1); M=22; al=np.linspace(0,2*np.pi,M,endpoint=False); tw=th[:,None]*2+ph[1]; rr=rad*(1+.18*np.sin(2*th+ph[2]))[:,None]
        fold=1+.10*np.sin(5*al[None]+tw)+.05*np.sin(9*al[None]-tw*1.4+ph[3]); X=C[:,None]+out[:,None]*(np.cos(al)*rr*.80*fold)[...,None]+np.array([0,0,1.])*(np.sin(al)*rr*1.05*fold)[...,None]; V,F=ringmesh(np.concatenate([X,X[:1]],0)); i=np.repeat(np.arange(K),M); j=np.tile(np.arange(M),K); du=.6/K; dv=.13/M; U=np.stack([np.stack([i*du,j*dv],1),np.stack([i*du,(j+1)*dv],1),np.stack([(i+1)*du,(j+1)*dv],1),np.stack([(i+1)*du,j*dv],1)],1); Vs.append(V);Fs.append(F+n);Us.append(U);n+=len(V)
    # cap dome
    ph=np.linspace(0,np.pi/2,14); th=np.linspace(0,2*np.pi,48,endpoint=False); X=np.stack([np.stack([a*.98*np.sin(th)*np.cos(p),-bb*.98*np.cos(th)*np.cos(p),np.full(48,(.030 if fr<.1 else .046)+.058*np.sin(p))],1) for p in ph])+c; V,F=ringmesh(X); Vs.append(V);Fs.append(F+n);Us.append((V-c)[F][...,:2]+(0 if fr<.1 else np.array([10.,10.])));n+=len(V)
    if tassel:
        for i in range(70 if fr<.1 else 150):
            t=(rng.uniform(.55,1.55) if fr<.1 else rng.normal(.93,.055))*np.pi; p=c+np.array([a*(1.18 if fr<.1 else 1.34)*np.sin(t),-bb*(1.16 if fr<.1 else 1.32)*np.cos(t),-.018 if fr<.1 else rng.normal(-.004,.012)]); ln=rng.uniform(.5*fr,fr); u=np.linspace(0,1,6); P=p+np.stack([.012*np.sin(t)*u+rng.normal(0,.003)*u,-.012*np.cos(t)*u+rng.normal(0,.003)*u,-ln*u],1); V,F,_=tube(P,np.linspace(.0022,.0014,6),5); Vs.append(V);Fs.append(F+n);Us.append(np.zeros((len(F),4,2))+(rng.random()*.1 if fr<.1 else .055));n+=len(V)
    if fr>.1:
        for q in range(5): u=np.linspace(0,1,14); a0=rng.uniform(0,6.28); kc=c+np.array([a*1.36*np.sin(.93*np.pi),-bb*1.34*np.cos(.93*np.pi),.012]); P=kc+np.stack([.020*np.cos(a0+u*3.6),.012*np.sin(a0*2+u*3)+.004,.020*np.sin(a0+u*3.6)],1); V,F,_=tube(P,.0115*np.sin(np.pi*np.clip(u,.12,.88)),10); Vs.append(V);Fs.append(F+n);Us.append(np.zeros((len(F),4,2))+.055);n+=len(V)
    if fr>.1: Vs=[(v-c)*[1.13,1.13,1.18]+c for v in Vs]
    return np.vstack(Vs),np.vstack(Fs),np.concatenate(Us)
def skirt(h):
    H=h.head; z0=H['upperleg01.R'][2]+.11; b=h.P[:NB]; b=b[np.abs(b[:,0])<.25]; q=b[np.abs(b[:,2]-z0)<.03]; a=np.abs(q[:,0]).max()+.022; y0,y1=q[:,1].min(),q[:,1].max(); c=(y0+y1)/2; bb=(y1-y0)/2+.022; N=150; K=62; th=np.linspace(0,2*np.pi,N,endpoint=False); P=[]
    for t in np.linspace(0,1,K): z=z0-t*(z0-.045); fl=.21*t**.8+.035*smooth(t,0,.15); pl=1+.055*smooth(t,.05,.5)*np.sin(16*th+1.5*np.sin(2*th)); P.append(np.stack([(a+fl)*pl*np.sin(th),c-(bb+fl*1.0)*pl*np.cos(th),np.full(N,z)],1))
    V,F=ringmesh(np.array(P)); i=np.repeat(np.arange(K-1),N); j=np.tile(np.arange(N),K-1); du=1.8/N; dv=(z0-.045)/(K-1); U=np.stack([np.stack([j*du,i*dv],1),np.stack([(j+1)*du,i*dv],1),np.stack([(j+1)*du,(i+1)*dv],1),np.stack([j*du,(i+1)*dv],1)],1); pin=np.zeros(len(V)); pin[:2*N]=1; return V,F,U,pin
def scarf(h,length=.62,width=.50):
    """headscarf: over the crown, down the back"""
    q=h.P[:NB]; q=q[q[:,2]>h.head['head'][2]+.05]; top=q[:,2].max(); yf,yb=q[:,1].min(),q[:,1].max(); cy=(yf+yb)/2; ry=(yb-yf)/2+.012; rx_=np.abs(q[:,0]).max()+.012; cz=top-.10; rz_=.112; A=34; B=70; u=np.linspace(-1,1,A); s=np.linspace(0,1,B); P=np.zeros((B,A,3)); arc=1.95
    for i,t in enumerate(s):
        d=t*(length+.26); th=-.75+d/.118       # angle from top, negative=front
        if th<1.75: cyl=np.array([cy+ry*math.sin(th),cz+rz_*math.cos(th)]); 
        else: e=(th-1.75)*.118; cyl=np.array([cy+ry*math.sin(1.75)+.045*min(1,e/.12)+.02*e,cz+rz_*math.cos(1.75)-e])
        w=np.interp(t,[0,.25,1],[.92,1.02,1.25]); lat=u*1.45*w; x=rx_*np.sin(np.clip(lat,-1.6,1.6))*1.02+np.sign(u)*np.maximum(np.abs(lat)-1.6,0)*.1; drop=(1-np.cos(np.clip(lat,-1.7,1.7)))*.085
        if th<1.75: k=max(0,math.cos(th)); P[i]=np.stack([x,cyl[0]+0*u-(0 if th<0 else 0),cyl[1]-drop*k-0*u],1); P[i][:,1]+=-np.sign(math.sin(th))*drop*.9*(1-k)*0
        else: P[i]=np.stack([x*1.18,cyl[0]-(np.abs(u)**2)*.06,cyl[1]+0*u],1)
    V,F,U=grid(P); pin=np.zeros((B,A)); sel=s*(length+.26)<.24; pin[sel]=1; pin[~sel&(s*(length+.26)<.29)]=.5; return V,F[:,::-1],(U.reshape(-1,4,2)*[length+.26,width])[:,::-1][:,:,::-1],pin.ravel()
def dasmal(h,S='R'):
    """handkerchief waved by the line leader"""
    t=h.tail['finger2-3.'+S]; n=26; u=np.linspace(0,.30,n); X,Z=np.meshgrid(u,u,indexing='ij'); P=np.stack([t[0]-X*.7-.0,t[1]-X*.1+0*X,t[2]-Z-.35*X*0],-1); P[...,0]+=.01*np.sin(Z*30); V,F,U=grid(P); pin=np.zeros((n,n)); pin[:4,:4]=1; return V,F,U.reshape(-1,4,2)*.3,pin.ravel()
# ------------ character -------------
def half_hair(pc,F,U,K=15,step=2,gain=1.7):
    """every second strand, a little wider: same coverage for half the memory"""
    q=pc.replace('_hair.pc2','_hairlo.pc2'); k2=2*K
    if not os.path.exists(q):
        A,st=rpc2(pc); n=A.shape[1]//k2; A=np.asarray(A).reshape(len(A),n,K,2,3)[:,::step].astype(np.float32); c=A.mean(3,keepdims=True); A=c+(A-c)*gain; pc2(q,A.reshape(len(A),-1,3),st)
    A,_=rpc2(q); n2=A.shape[1]//k2; f=n2*(K-1); return np.array(A[0],dtype=float),F[:f],U.reshape(-1,(K-1),4,2)[::step].reshape(-1,4,2)[:f],q
class Char:
    def __init__(s,name,human,motion,kind,frames,sub=.0):
        s.name=name; s.h=human; s.rig=Rig(human); s.mo=motion; s.kind=kind; s.frames=frames; h=human; P=[]
        def near(V): return cKDTree(h.P[:NB]).query(V)[1]
        if kind in('man','elder','leader'):
            V,F,U,p=trousers(h,1.20,.040) if kind!='elder' else trousers(h,1.38); tr=Part('trousers',V,F,U,'shal',p,near(V),0,.0,dict(mass=.32,bend=.45)); tz=tr
            V,F,U,p=jacket(h); P+=[tr,Part('jacket',V,F,U,'shal',p,near(V),0,.0,dict(mass=.3,bend=.8))]
            V,F,U=sash(h) if kind!='elder' else sash(h,7,2,.020,.013); P.append(Part('sash',V,F,U,'sash',None,near(V))); V,F,U=turban(h,3) if kind!='elder' else turban(h,1,8,.034,True,.115); P.append(Part('turban',V,F,U,'turban',None,near(V)))
            if kind=='elder': V,F,AT=pastak(h); TM_=(np.arange(len(h.P))<NB)&(np.abs(h.P[:,0])<.15)&(h.P[:,2]>h.head['upperleg01.R'][2]+.02); q=Part('pastak',V,F,np.zeros((len(F),3,2)),'felt',None,np.nonzero(TM_)[0][cKDTree(h.P[TM_]).query(V)[1]]); q.attrs=AT; P.append(q)
        else:
            V,F,U,p=skirt(h); P.append(Part('skirt',V,F,U,'dress',p,near(V),0,0,dict(mass=.25,bend=.12))); V,F,U,p=jacket(h,.014,.0,zlo=.05); P.append(Part('bodice',V,F,U,'vest',None,near(V))); V,F,U,p=scarf(h); vid=np.full(len(V),near(np.array([[0,h.P[:NB,1].mean(),h.P[:NB,2].max()]]))[0]); P.append(Part('scarf',V,F,U,'scarf',p,vid,0,0,dict(mass=.12,bend=.05)))
            V,F,U=sash(h,3,5,.030,.013); P.append(Part('belt',V,F,U,'belt',None,near(V)))
        if kind=='leader': V,F,U,p=dasmal(h); P.append(Part('dasmal',V,F,U,'dasmal',p,np.full(len(V),near(h.tail['finger2-3.R'][None])[0]),0,0,dict(mass=.06,bend=.02)))
        s.parts=P
    def pose_at(s,f,PRE=22,F0=-14):
        """motion with a pre-roll blended out of the rest pose"""
        if f>=F0: return s.mo(s.rig,f)
        t=(f-(F0-PRE))/PRE; t=float(np.clip(t,0,1)); t=t*t*(3-2*t); p,G,b=s.mo(s.rig,F0); q={k:Slerp([0,1],Ro.from_matrix([np.eye(3),v]))(t).as_matrix() for k,v in p.items()}; Rr=G['root'][:3,:3]; hc=(s.rig.hip['R']+s.rig.hip['L'])/2; end=(G['root']@np.r_[hc,1])[:3]
        M=np.eye(4); M[:3,:3]=Rr; M[:3,3]=end+np.array([0,0,.0])-Rr@hc; return q,s.h.fk(q,M),b
    def skinp(s,G,V,vid):
        h=s.h; M=np.stack([G[b] for b in h.bones]); 
        if not hasattr(s,'_W'):
            from scipy.sparse import csr_matrix
            s._W=csr_matrix((h.wV,h.wB.astype(int),h.wO),shape=(len(h.P),len(h.bones))); 
        W=s._W[vid]; W=np.asarray(W.todense()); W/=W.sum(1,keepdims=True); T=np.tensordot(W,M,1); return np.einsum('nij,nj->ni',T[:,:3],np.c_[V,np.ones(len(V))])
    def path(s,p): return os.path.join(CA,f'{s.name}_{p}.pc2')
    def bake(s,only=None):
        import time; F0,F1=s.frames; PRE0=-36; fr=list(range(PRE0,F1+1)); Gs=[s.pose_at(f) for f in fr]; t0=time.time(); h=s.h; ids=np.arange(NB); body=[h.skin(g[1])[:NB] for g in Gs]; k0=fr.index(F0)
        np.savez(os.path.join(CA,s.name+'_shoes.npz'),prop=np.stack([g[1][getattr(s,'propbone','root')] for g in Gs[k0:]]),R=np.stack([s.rig.shoe(g[1],'R') for g in Gs[k0:]]),L=np.stack([s.rig.shoe(g[1],'L') for g in Gs[k0:]]),bR=[g[2]['R'] for g in Gs[k0:]],bL=[g[2]['L'] for g in Gs[k0:]],start=F0)
        pc2(s.path('body'),body[k0:],F0)
        sc=reset(); sc.frame_start=PRE0; sc.frame_end=F1; tmp=os.path.join(CA,'_tmp_'+s.name); pc2(tmp+'_b.pc2',body,PRE0); bo=mesh('body',h.P[:NB],h.F); use_cache(bo,tmp+'_b.pc2',PRE0); c=bo.modifiers.new('C','COLLISION'); bo.collision.thickness_outer=.006; bo.collision.cloth_friction=12
        sims=[]
        for p in s.parts:
            if only and p.name not in only: continue
            if getattr(p,'derive',None): continue
            X=[s.skinp(g[1],p.V,p.vid) for g in Gs]
            if p.sim is None: pc2(s.path(p.name),X[k0:],F0); continue
            pc2(tmp+f'_{p.name}.pc2',X,PRE0); o=mesh(p.name,X[0],p.F); vg=o.vertex_groups.new(name='pin')
            for w in np.unique(p.pin):
                if w>0: vg.add(np.nonzero(p.pin==w)[0].tolist(),float(w),'REPLACE')
            use_cache(o,tmp+f'_{p.name}.pc2',PRE0); m=o.modifiers.new('Cloth','CLOTH'); q=m.settings; q.quality=6; q.mass=p.sim['mass']; q.air_damping=1.5; q.tension_stiffness=q.compression_stiffness=18; q.shear_stiffness=6; q.bending_stiffness=p.sim['bend']; q.tension_damping=q.compression_damping=6; q.shear_damping=4; q.vertex_group_mass='pin'; q.pin_stiffness=6; m.collision_settings.distance_min=.006; m.collision_settings.collision_quality=3; m.collision_settings.use_self_collision=False; m.point_cache.frame_start=PRE0; m.point_cache.frame_end=F1; sims.append((p,o,[]))
        for f in fr:
            sc.frame_set(f); dg=bpy.context.evaluated_depsgraph_get()
            if f>=F0:
                for p,o,L_ in sims: e=o.evaluated_get(dg); me=e.to_mesh(); a=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',a); L_.append(a.reshape(-1,3).copy()); e.to_mesh_clear()
        for p,o,L_ in sims:
            A=np.stack(L_); 
            if len(A)>4: A[1:-1]=(A[:-2]+2*A[1:-1]+A[2:])/4*.5+A[1:-1]*.5   # light temporal smoothing
            pc2(s.path(p.name),A,F0)
        for p in s.parts:
            if getattr(p,'derive',None): src=rpc2(s.path(p.derive[0]))[0]; pc2(s.path(p.name),np.stack([p.derive[1](f_) for f_ in src]),F0)
        import glob; [os.remove(q) for q in glob.glob(tmp+'*')]; print('BAKED',s.name,'%.0fs'%(time.time()-t0),flush=True)
    def fit(s,S):
        """place and size the klash on this person's foot: heel 6 mm inside the back edge, toes clear of the tip"""
        import klash; P=s.h.P; M=s.rig.shoe(s.h.fk({},np.eye(4)),S); w=(np.arange(len(P))<NB)&(P[:,0]*np.sign(M[0,3])>0)&(P[:,2]<.24); q=(np.linalg.inv(M)@np.c_[P[w],np.ones(w.sum())].T).T[:,:3]; lo=q[q[:,2]<.075]; y0,y1=lo[:,1].min(),lo[:,1].max(); k=float(np.clip((y1-y0+.013)/klash.L,.93,1.06)); dy=y0-.006; return dict(k=k,dy=float(dy),L=(q-[0,dy,0])/k,w=w)
    def load(s,sc,mats,offset=(0,0,0),shoes=None,skin=None,tag='',lite=False):
        """mats: dict partmat->material. returns list of objects. lite: far characters (no subdivision, half the hair, shared shoes, no deform blur)"""
        F0=s.frames[0]; out=[]; root=bpy.data.objects.new(s.name+tag,None); sc.collection.objects.link(root); root.location=offset
        for p in s.parts:
            if getattr(p,'hidden',False): continue
            key=f'{s.name}_{p.name}'; 
            V_,F_,U_,pc=p.V,p.F,np.asarray(p.uv).reshape(-1,4,2),s.path(p.name)
            if lite and p.name=='hair': V_,F_,U_,pc=half_hair(pc,F_,U_)
            o=mesh(key+tag,V_,F_,[mats[p.mat]],uv=U_.reshape(-1,2),attrs=getattr(p,'attrs',None)); use_cache(o,pc,F0); rest_attr(o,V_)
            if not lite and p.sim is not None and p.name in('trousers','jacket','skirt','scarf','dasmal'): m=o.modifiers.new('S','SUBSURF'); m.levels=m.render_levels=1
            if p.name in('trousers','jacket','skirt','scarf','dasmal'): m=o.modifiers.new('T','SOLIDIFY'); m.thickness=.0022; m.offset=1
            o.parent=root; out.append(o)
        if skin:
            h=s.h; H=h.head; P=h.P; keep=np.zeros(len(P),bool); idx=np.arange(len(P)); keep[(idx<NB)&(P[:,2]>H['neck01'][2]-.02)&(np.abs(P[:,0])<.14)]=True
            for S in 'LR': w=H['wrist.'+S]; keep[(idx<NB)&(np.linalg.norm(P-w,axis=1)<.23)&(((P-w)@((H['lowerarm01.'+S]-w)/np.linalg.norm(H['lowerarm01.'+S]-w)))<.09)]=True
            if s.kind[0]=='f': keep[(idx<NB)&(np.abs(P[:,0])>abs(H['upperarm01.L'][0])-.03)&(P[:,2]>.9)]=True
            sock=(idx<NB)&(P[:,2]<.24)&(P[:,2]>.035)
            if shoes:                      # drop what the shoe covers: everything more than 1 cm under the mouth line, and all of the toes
                import klash
                for S in 'RL': fit=s.fit(S); q=fit['L']; k=fit['w']; y=np.clip(q[:,1],0,klash.L-1e-3); inside=(q[:,2]-klash.Z0-klash.spring(y)<klash.edge(y)-.010)|(q[:,1]>klash.YO-.004); j=np.nonzero(k)[0]; sock[j[inside]]=False
            layers=[('skin',keep,skin,1),('sock',sock,mats['sock'],1)]
            if 'choxa' in mats and s.kind[0]=='m':      # cloth underlayer: whatever shows through a stretched shoulder is still jacket
                from wed import collar_z
                un=(idx<NB)&(P[:,2]>H['upperleg01.R'][2]+.06)&(P[:,2]<collar_z(h)+.004)
                un&=np.abs(P[:,0])<abs(H['wrist.L'][0])-.07
                layers.append(('under',un,mats['choxa'],1))
            for nm,k,m,sb in layers:
                # keep full vertex list so the cache indices match, but only the wanted faces
                F=h.F[k[h.F].all(1)]; U=h.U[k[h.F].all(1)]; o=mesh(f'{s.name}_{nm}{tag}',P[:NB],F,[m],uv=U.reshape(-1,2)); a=o.data.attributes.new('rest','FLOAT_VECTOR','POINT'); a.data.foreach_set('vector',P[:NB].astype(np.float32).ravel())
                for q in('knk','along','back'): o.data.attributes.new(q,'FLOAT','POINT')
                use_cache(o,s.path('body'),F0); 
                if nm=='sock': 
                    d=o.modifiers.new('D','DISPLACE'); d.strength=.0012; d.mid_level=0
                o.parent=root; out.append(o)
                if not lite: m2=o.modifiers.new('S','SUBSURF'); m2.levels=m2.render_levels=sb
        if shoes:
            FT={S:s.fit(S) for S in 'RL'}; Z=np.load(os.path.join(CA,s.name+'_shoes.npz'))
            for S in 'RL':
                o=bpy.data.objects.new(f'{s.name}_klash{S}{tag}',shoes.data if lite else shoes.data.copy()); sc.collection.objects.link(o); o.parent=root; kb=o.data.shape_keys.key_blocks['bend']; sx=1 if S=='R' else -1
                kf=FT[S]['k']; TF=Matrix.Translation((0,FT[S]['dy'],0)); o.rotation_mode='QUATERNION'; o.scale=(sx*kf,kf,kf); pq=None
                for i in range(len(Z['R'])):
                    f=F0+i; l,q,_=(Matrix(Z[S][i])@TF@Matrix.Scale(sx,4,(1,0,0))).decompose()
                    if pq is not None and pq.dot(q)<0: q=-q
                    pq=q; o.location=l; o.rotation_quaternion=q; o.keyframe_insert('location',frame=f); o.keyframe_insert('rotation_quaternion',frame=f)
                    if not lite: kb.value=float(Z['b'+S][i]); kb.keyframe_insert('value',frame=f)
                out.append(o)
        if lite:
            for o in out: o.cycles.use_deform_motion=False
        return out
