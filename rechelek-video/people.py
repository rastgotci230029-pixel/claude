"""Rigged people for the reel: MakeHuman CC0 base mesh, posed in numpy, dressed with own Kurdish garments + PBD cloth."""
import bpy, json, os, numpy as np
from math import pi, sin, cos, radians
A=os.path.join(os.path.dirname(os.path.abspath(__file__)),'assets/makehuman')
V3=lambda *a:np.array(a,float)
nrm=lambda v:v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-12)
_c={}
def _load():
    if _c: return _c
    v=[];f=[];g=[];cur=''
    for l in open(A+'/base.obj'):
        if l.startswith('v '): v.append([float(x) for x in l.split()[1:4]])
        elif l.startswith('g '): cur=l.split()[1]
        elif l.startswith('f '): f.append([int(p.split('/')[0])-1 for p in l.split()[1:]]); g.append(cur)
    _c['v']=np.array(v); _c['f']=f; _c['g']=np.array(g)
    _c['sk']=json.load(open(A+'/default.mhskel')); _c['w']=json.load(open(A+'/default_weights.mhw'))['weights']
    return _c
def target(v,name,k=1.):
    for l in open(f'{A}/{name}.target'):
        p=l.split()
        if len(p)==4 and p[0].isdigit(): v[int(p[0])]+=k*np.array([float(x) for x in p[1:]])
def rot(ax,a):
    ax=nrm(np.asarray(ax,float));K=np.array([[0,-ax[2],ax[1]],[ax[2],0,-ax[0]],[-ax[1],ax[0],0]])
    return np.eye(3)+sin(a)*K+(1-cos(a))*K@K
def minrot(a,b):
    a=nrm(a);b=nrm(b);c=np.cross(a,b);s=np.linalg.norm(c);d=a@b
    return np.eye(3) if s<1e-8 else rot(c,np.arctan2(s,d))

class Body:
    def __init__(s,kind='male',height=1.76):
        c=_load();v=c['v'].copy()
        target(v,{'male':'caucasian-male-young','female':'caucasian-female-young','child':'caucasian-male-child'}[kind])
        nb=max(max(f) for f,g in zip(c['f'],c['g']) if g=='body')+1
        k=height/np.ptp(v[:nb,1]); lo=v[:nb,1].min()
        s.rest=np.stack([v[:,0]*k,-v[:,2]*k,(v[:,1]-lo)*k],1); s.k=k*10; s.h=height; s.kind=kind
        if kind!='child': zz=np.clip((s.rest[:,2]/height-.80)/.05,0,1); s.rest[:,0]*=(.90 if kind=='male' else .95)*(1-zz)+zz; s.rest[:,1]*=.94*(1-zz)+zz
        J=c['sk']['joints'];s.bones=c['sk']['bones'];s.head={b:s.rest[J[d['head']]].mean(0) for b,d in s.bones.items()}
        s.tail={b:s.rest[J[d['tail']]].mean(0) for b,d in s.bones.items()}
        s.names=[];q=[b for b in s.bones if not s.bones[b]['parent']]
        ch={}
        for b,d in s.bones.items(): ch.setdefault(d['parent'],[]).append(b)
        while q: b=q.pop(0);s.names.append(b);q+=ch.get(b,[])
        s.ch=ch;s.W=np.zeros((len(v),len(s.names)),np.float32)
        for i,b in enumerate(s.names):
            for vi,w in c['w'].get(b,[]): s.W[int(vi),i]=w
        s.W/=s.W.sum(1,keepdims=True)+1e-9
        s.f=c['f'];s.g=c['g'];s.pose({})
    def pose(s,p):
        """p: bone->3x3 extra rotation (world axes, about joint); arms/legs via 'armL':(wristpos,elbowhint) IK or 'legL'; 'root':(offset,R)"""
        off,R0=p.get('root',(V3(0,0,0),np.eye(3)));G={}
        R={};P={}
        for b in s.names:
            par=s.bones[b]['parent']
            if par is None: R[b]=R0;P[b]=s.head[b]+off
            else: R[b]=R[par];P[b]=P[par]+R[par]@(s.head[b]-s.head[par])
            if b in p: R[b]=R[b]@p[b] if b!='root' else R[b]
            S=b[-1]
            for lim,up,lo,en in(('arm','upperarm01.','lowerarm01.','wrist.'),('leg','upperleg01.','lowerleg01.','foot.')):
                if lim+S in p and b==up+S:
                    tgt,hint=p[lim+S];l1=np.linalg.norm(s.head[lo+S]-s.head[up+S]);l2=np.linalg.norm(s.head[en+S]-s.head[lo+S])
                    d=tgt-P[b];L=min(np.linalg.norm(d),(l1+l2)*.995);d=nrm(d);tgt=P[b]+d*L
                    a=(l1*l1-l2*l2+L*L)/(2*L);h=np.sqrt(max(l1*l1-a*a,0));n=hint-(hint@d)*d;el=P[b]+d*a+nrm(n)*h
                    R[b]=minrot(R[b]@(s.head[lo+S]-s.head[up+S]),el-P[b])@R[b];s._ik=(tgt,)
                    s.__dict__['_t'+lim+S]=tgt
                if lim+S in p and b==lo+S:
                    R[b]=minrot(R[b]@(s.head[en+S]-s.head[lo+S]),s.__dict__['_t'+lim+S]-P[b])@R[b]
                    
            if b.startswith('foot.') and 'leg'+S in p: R[b]=R0@p.get('footR'+S,np.eye(3))
            if b.startswith('wrist.') and 'hand'+S in p: R[b]=p['hand'+S]@R[b]
            if b.startswith('finger') :
                fa,ph=b[6:-2].split('-');cu=p.get('curl'+S,.35)
                if fa!='1' :
                    d=nrm(s.tail[b]-s.head[b]);n=V3(0,-1,0);n=nrm(np.cross(d,n)); R[b]=R[b]@rot(n,-cu*(1. if S=='L' else 1.)*(1 if ph!='3' else .7))
        s.R=R;s.P=P;s.M=np.stack([np.c_[R[b],P[b]-R[b]@s.head[b]] for b in s.names])
        return s
    def skin(s,rest,W): 
        return np.einsum('nij,nj->ni',np.einsum('nb,bij->nij',W,s.M),np.c_[rest,np.ones(len(rest))])
    def sub(s,groups,keep=None):
        fs=[f for f,g in zip(s.f,s.g) if g in groups]
        if keep is not None: fs=[f for f in fs if keep(s.rest[f].mean(0))]
        idx=np.unique(np.concatenate(fs));m={a:i for i,a in enumerate(idx)}
        return idx,[[m[a] for a in f] for f in fs]
    def pt(s,b,p): # rest point -> posed, rigid to bone
        return s.P[b]+s.R[b]@(np.asarray(p,float)-s.head[b])
    def caps(s,rs=1.):
        k=s.h/1.7;o=[]
        for S in 'LR':
            for a,b,r in(('upperleg01.','lowerleg01.',.082),('lowerleg01.','foot.',.055),('upperarm01.','lowerarm01.',.052),('lowerarm01.','wrist.',.042),('clavicle.','upperarm01.',.062)):
                o.append((s.P[a+S],s.P[b+S],r*k*rs))
            o.append((s.P['foot.'+S],s.P['foot.'+S]+s.R['foot.'+S]@V3(0,-.13,-.04)*k,.05*k))
        o+= [(s.P['spine05'],s.P['spine03'],.125*k),(s.P['spine03'],s.P['spine01'],.12*k),(s.P['spine01'],s.P['head'],.06*k)]
        h=s.pt('head',s.head['head']+V3(0,-.005,.10*k)); o.append((h+s.R['head']@V3(0,.03,0),h+s.R['head']@V3(0,-.03,.02),.093*k))
        o.append((s.P['upperleg01.L'],s.P['upperleg01.R'],.115*k))
        return o

def vnormals(v,faces):
    n=np.zeros_like(v)
    q=np.array([f if len(f)==4 else [*f,f[2]] for f in faces])
    fn=np.cross(v[q[:,2]]-v[q[:,0]],v[q[:,3]]-v[q[:,1]])
    for i in range(4): np.add.at(n,q[:,i],fn)
    return nrm(n)
def mesh(name,v,faces,mat,col=None,smooth=True,sub=0,solid=0,rest=None,coll=None):
    me=bpy.data.meshes.new(name);me.from_pydata(np.asarray(v).tolist(),[],[list(map(int,f)) for f in faces])
    me.polygons.foreach_set('use_smooth',[smooth]*len(me.polygons))
    if col is not None:
        a=me.color_attributes.new('Col','FLOAT_COLOR','POINT');c=np.ones((len(v),4),np.float32);c[:,:3]=col;a.data.foreach_set('color',c.ravel())
    r=np.asarray(rest if rest is not None else v,np.float32)
    a=me.attributes.new('rest','FLOAT_VECTOR','POINT');a.data.foreach_set('vector',r.ravel())
    me.update();o=bpy.data.objects.new(name,me);(coll or bpy.context.scene.collection).objects.link(o)
    if mat: me.materials.append(mat)
    if solid: m=o.modifiers.new('so','SOLIDIFY');m.thickness=solid;m.offset=1
    if sub: m=o.modifiers.new('ss','SUBSURF');m.levels=0;m.render_levels=sub
    return o
def smooth(R,f,it=6,k=.5,bit=14):
    q=np.array([x if len(x)==4 else [*x,x[2]] for x in f]);E=np.concatenate([q[:,[i,(i+1)%4]] for i in range(4)]);E=E[E[:,0]!=E[:,1]]
    A_=lambda E:(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,0]])
    u,c=np.unique(np.sort(E,1),axis=0,return_counts=True);B=u[c==1];bd=np.zeros(len(R),bool);bd[B.ravel()]=True
    def lap(R,E,m):
        a,b=A_(E);S=np.zeros_like(R);n=np.zeros(len(R));np.add.at(S,a,R[b]);np.add.at(n,a,1);m=m&(n>0);R=R.copy();R[m]+=k*(S[m]/n[m,None]-R[m]);return R
    for _ in range(it): R=lap(R,u,~bd)
    for _ in range(bit): R=lap(R,B,bd)
    for _ in range(3): R=lap(R,u,~bd)
    return R
def setv(o,v): o.data.vertices.foreach_set('co',np.asarray(v,np.float32).ravel());o.data.update()

class Cloth:
    """grid cloth (rows,cols), optionally ring-closed in cols; Gauss-Seidel PBD, capsule + ground collision"""
    def __init__(s,X,pin,wrap,rest=None,g=9.8,damp=.985,stiff=1.,bend=.25):
        s.x=X.copy();s.v=np.zeros_like(X);s.pin=pin;s.wrap=wrap;s.g=g;s.damp=damp;R=X if rest is None else rest;s.c=[]
        r,c=X.shape[:2];I=np.arange(r*c).reshape(r,c)
        def add(a,b,k):
            a=a.ravel();b=b.ravel();s.c.append((a,b,np.linalg.norm(R.reshape(-1,3)[a]-R.reshape(-1,3)[b],axis=1),k))
        def pairs(dr,dc,k):
            r0=np.arange(r-dr);
            for pr in range(dr+1 if dr else 1):
                rr=r0[(r0//max(dr,1))%2==pr] if dr else r0
                if pr>1 or len(rr)==0: continue
                for pc in range(2 if (dc and not dr) else 1):
                    cc=np.arange(c) if wrap else np.arange(max(0,-dc),c-max(0,dc))
                    if dc and not dr: cc=cc[(cc//dc)%2==pc]
                    a=I[np.ix_(rr,cc)];b=I[np.ix_(rr+dr,(cc+dc)%c)];add(a,b,k)
        pairs(0,1,stiff);pairs(1,0,stiff);pairs(1,1,.5);pairs(1,-1,.5);pairs(0,2,bend);pairs(2,0,bend)
        s.w=np.where(pin.ravel(),0.,1.)
    def step(s,pinpos,caps,dt,wind=V3(0,0,0),it=14,floor=None,sub=2):
        n=s.x.shape;x=s.x.reshape(-1,3);v=s.v.reshape(-1,3);P=s.pin.ravel();x0=x[P].copy();p1=pinpos.reshape(-1,3) if pinpos.shape==n else pinpos
        if p1.shape[0]!=P.sum(): p1=p1[P]
        for ss in range(sub):
            h=dt/sub;v=v*s.damp;v[:,2]-=s.g*h;v+=wind*h
            sp=np.linalg.norm(v,axis=1,keepdims=True);v*=np.minimum(1,3./(sp+1e-9))
            q=x+v*h;q[P]=x0+(p1-x0)*(ss+1)/sub
            for i in range(it):
                for a,b,l,k in s.c:
                    d=q[b]-q[a];L=np.linalg.norm(d,axis=1)+1e-9;wa=s.w[a];wb=s.w[b];ws=wa+wb+1e-9
                    e=(k*(L-l)/L/ws)[:,None]*d; q[a]+=e*wa[:,None];q[b]-=e*wb[:,None]
                if i%3==2 or i==it-1:
                    for A_,B_,r in caps:
                        ab=B_-A_;t=np.clip((q-A_)@ab/(ab@ab+1e-12),0,1);c=A_+t[:,None]*ab;d=q-c;L=np.linalg.norm(d,axis=1)
                        m=(L<r)&~P
                        if m.any(): q[m]=c[m]+d[m]/(L[m,None]+1e-9)*r
                    if floor is not None: 
                        fz=floor(q) if callable(floor) else floor
                        q[:,2]=np.where(P,q[:,2],np.maximum(q[:,2],fz))
            v=(q-x)/h;x=q
        s.x=x.reshape(n);s.v=v.reshape(n);return s.x
def gridfaces(r,c,wrap):
    I=np.arange(r*c).reshape(r,c);C=c if wrap else c-1
    return [(I[i,j],I[i+1,j],I[i+1,(j+1)%c],I[i,(j+1)%c]) for i in range(r-1) for j in range(C)]

def noise1(x,seed): 
    rs=np.random.RandomState(seed);return sum(rs.rand()*.8*np.sin(x*k+rs.rand()*6.28)/k**.5 for k in(1,2,3,5,7,11))

class Person:
    """who: 'siyamend','khej','brother','boy'"""
    def __init__(s,who,mats,seed=0,height=None,colors=None,scarf=True):
        s.who=who;s.o={};s.parts=[];s.cl=[]
        kind={'khej':'female','boy':'child'}.get(who,'male');s.b=b=Body(kind,height or {'khej':1.66,'boy':1.32}.get(who,1.76))
        k=b.h/1.7;s.kk=k;M=mats;c=colors or {};H=b.head;rng=np.random.RandomState(seed)
        z=b.rest[:,2]
        # ---- body skin with painted hair, brows, beard, lips
        nk,wr,fz=H['neck01'][2],H['wrist.L'][0],H['foot.L'][2];shod=who!='khej' or (colors or {}).get('shoes',True)
        idx,fc=b.sub(['body'],lambda p:p[2]>nk-.05*k or (abs(p[0])>wr-.06*k and p[2]>.4*k) or (p[2]<fz+.10*k and (not shod or p[2]>fz*.75)));r=b.rest[idx];hd=H['head'];eL=H['eye.L']
        col=np.tile(V3(.44,.235,.145) if kind!='female' else V3(.50,.285,.19),(len(r),1))
        n=vnormals(r,fc)
        dark=V3(.012,.008,.006)
        ex,ey,ez=np.abs(r[:,0])-abs(eL[0]),r[:,1],r[:,2]-eL[2]
        def sm(a,b_,x): t=np.clip((x-a)/(b_-a),0,1);return t*t*(3-2*t)
        # beard/moustache (men)
        front=r[:,1]<hd[1]+.0*k
        if kind=='male':
            chin=(r[:,2]<eL[2]-.052*k)&(r[:,2]>eL[2]-.135*k)&(r[:,1]<hd[1]+.02)&(np.linalg.norm(r[:,:2]-hd[:2],axis=1)<.16)
            lip=(np.abs(r[:,0])<.022*k)&(np.abs(r[:,2]-(eL[2]-.074*k))<.007*k)&(r[:,1]<eL[1])
            w=(sm(-.05*k,-.066*k,ez)*chin*~lip)[:,None]; w*=.88; col=col*(1-w)+dark*1.6*w
            r=r+n*(w*.004)
        hair=(r[:,2]>eL[2]-.03*k)&((r[:,1]>hd[1]-.02*k+.6*(eL[2]+.05*k-r[:,2]).clip(-.2,.2))|(r[:,2]>eL[2]+.075*k))
        col[hair]=dark;r=r+n*(hair[:,None]*.010)
        lipz=(np.abs(r[:,0])<.024*k)&(np.abs(r[:,2]-(eL[2]-.075*k))<.008*k)&(r[:,1]<eL[1]-.005)
        col[lipz]=col[lipz]*V3(.9,.5,.5) if kind!='male' else col[lipz]*V3(.9,.65,.6)
        s.skinidx=idx;s.add('body',r,fc,M['skin'],b.W[idx],col,sub=1)
        # brows as thin strips
        for sg in(1,-1):
            t=np.linspace(0,1,9);bx=sg*(abs(eL[0])-.018*k+t*.043*k);bz=eL[2]+.018*k+.006*k*np.sin(t*2.4);
            fr=b.rest[idx];d2=lambda x_,z_:fr[np.argmin((fr[:,0]-x_)**2+(fr[:,2]-z_)**2+(fr[:,1]>hd[1])*9)]
            by=np.array([min(d2(x_,z_)[1],eL[1]-.004) for x_,z_ in zip(bx,bz)])-.0025
            by=np.convolve(np.pad(by,1,'edge'),[.25,.5,.25],'valid');wd=.0042*k*(1-t**2*.8)
            v=np.r_[np.c_[bx,by,bz+wd],np.c_[bx,by,bz-wd]]
            s.rigid('brow',v,[(i,i+1,i+10,i+9) for i in range(8)],M['hair'],'head')
        for S in'lr':
            i2,f2=b.sub([f'helper-{S}-eye']);e=b.rest[i2];ce=(e.max(0)+e.min(0))/2;d=nrm(e-ce);co=np.where((d[:,1:2]<-.90),V3(.02,.01,.005),V3(.62,.58,.54))
            s.rigid('eye',e,f2,M['eye'],'head',col=co,sub=1)
        T=['helper-tights'];zw=H['spine04'][2]+.02*k;s.zw=zw # waist
        s.zc=H['upperleg01.L'][2]-.06*k
        def limb(P,a,b_): # param & axis point along bone chain
            a,b_=H[a],H[b_];ab=b_-a;t=((P-a)@ab)/(ab@ab);return t,a+np.clip(t,0,1.1)[:,None]*ab
        rad=lambda P:(P[:,0],P[:,1])
        def armpar(P):
            S=np.where(P[:,0]>0,'L','R');t=np.zeros(len(P));ax=np.zeros_like(P)
            for q in'LR':
                m=S==q;t1,a1=limb(P,'upperarm01.'+q,'lowerarm01.'+q);t2,a2=limb(P,'lowerarm01.'+q,'wrist.'+q)
                tt=np.where(t2>0,1+t2,t1);aa=np.where((t2>0)[:,None],a2,a1);t[m]=tt[m];ax[m]=aa[m]
            return t,ax
        isarm=lambda P:np.abs(P[:,0])>H['upperarm01.L'][0]+.01
        def upper(name,mat,off,flare=0,open_=0,sleeve=2.0,low=None,colr=None,solid=.003,sl_open=0):
            lowz=low or zw-.06*k
            i,f=b.sub(T,lambda p:p[2]>lowz and not(abs(p[0])<open_*(1+(p[2]-zw)*1.2) and p[1]<H['spine03'][1]-.02) and (abs(p[0])<H['upperarm01.L'][0]+.02 or armpar(p[None])[0][0]<sleeve) and p[2]<H['neck01'][2]+.03*k)
            R=b.rest[i].copy();n=vnormals(R,f);R+=n*off;m=isarm(R)&(R[:,2]>zw-.2);t,ax=armpar(R)
            u=np.clip((t-.0)/2,0,1);d=R-ax
            fold=1+.0*t+.05*np.sin(t*23+3*np.arctan2(d[:,1],d[:,2]))*np.clip(t,0,1)
            fl=1+flare*u**2; R[m]=ax[m]+d[m]*(fl*fold)[m,None]+np.outer((flare*.035*u**3)[m],V3(0,0,-1))
            # soft wrinkles near waist
            R+=n*(.004*np.sin(R[:,2:3]*90+noise1(np.arctan2(R[:,1],R[:,0])*2,seed)[:,None]*4))
            R=smooth(R,f,26 if name=='jacket' else 8);B=b.rest[i];nb=vnormals(B,f);R=R+nb*np.maximum(0,off*(.68 if name=='jacket' else .8)-((R-B)*nb).sum(1))[:,None]
            s.add(name,R,f,mat,b.W[i],colr,sub=1,solid=solid)
        # waist radius profile for sash and skirt
        def ringr(zz,th):
            tt=b.rest[np.unique(np.concatenate([f for f,g in zip(b.f,b.g) if g=='body']))];sl=tt[(np.abs(tt[:,2]-zz)<.03*k)&(np.abs(tt[:,0])<.2*k)];cy=(sl[:,1].max()+sl[:,1].min())/2
            q=sl[:,:2]-[0,cy];return cy,np.array([(q@[cos(a),sin(a)]).max() for a in th])
        def sash(z0,z1,off,mat,wr,colr=None):
            c_=96;r_=26;th=np.linspace(0,2*pi,c_,False);V=[]
            for i in range(r_):
                t=i/(r_-1);cy,rr=ringr(z0+(z1-z0)*t,th);prof=off*(1-(2*t-1)**6*.75);
                ph=t*wr*2*pi+.9*np.sin(th+seed)+.5*np.sin(2*th+1)
                rr=rr+prof+.0055*np.sin(ph)*(1-(2*t-1)**4)+.003*np.sin(2.3*ph+3*th)
                V.append(np.c_[rr*np.cos(th),cy+rr*np.sin(th),np.full(c_,z0+(z1-z0)*t)+.006*np.sin(th+t*3)])
            V=np.concatenate(V);W=np.zeros((len(V),len(b.names)));W[:,b.names.index('spine05')]=.6;W[:,b.names.index('spine04')]=.4
            s.add('sash',V,gridfaces(r_,c_,True),mat,W,None,sub=1)
        if kind!='female':
            # trousers (sal): baggy, gathered at ankle
            i,f=b.sub(T,lambda p:p[2]<zw+.03*k and p[2]>H['foot.L'][2]+.015*k and abs(p[0])<H['foot.L'][0]+.12*k)
            R=b.rest[i].copy();n=vnormals(R,f);z_=R[:,2];S=np.sign(R[:,0]);
            hx=np.interp(z_,[H['foot.L'][2],H['lowerleg01.L'][2],H['upperleg01.L'][2]],[H['foot.L'][0],H['lowerleg01.L'][0],H['upperleg01.L'][0]])*S
            hy=np.interp(z_,[H['foot.L'][2],H['lowerleg01.L'][2],H['upperleg01.L'][2]],[H['foot.L'][1],H['lowerleg01.L'][1],H['upperleg01.L'][1]])
            u=np.clip((z_-H['foot.L'][2])/(H['upperleg01.L'][2]-H['foot.L'][2]),0,1.3);bag=np.interp(u,[0,.1,.25,.55,.85,1,1.3],[.006,.03,.055,.065,.06,.04,.012])*k
            d=nrm(np.c_[R[:,0]-hx,R[:,1]-hy,0*z_]);th=np.arctan2(d[:,1],d[:,0]*S)
            wr=.007*np.sin(th*4+noise1(z_*3,seed)*2)*np.minimum(1,u*3)+.006*np.sin(z_*75+2.2*np.sin(th+seed))*np.exp(-((u-.13)/.13)**2)+.004*np.sin(z_*50+3*np.sin(th))*np.exp(-((u-.5)/.12)**2)
            inner=np.clip(np.abs(R[:,0])/(.05*k),0,1)
            R+=(d*(bag*np.where(d[:,0]*S<-.3,.55,1)*(.3+.7*inner)+wr)[:,None])
            R=smooth(R,f,3)
            s.add('trousers',R,f,M[c.get('suit','suit')],b.W[i],sub=1)
            upper('shirt',M['shirt'],.008,open_=0,sleeve=1.93)
            upper('jacket',M[c.get('suit','suit')],.025,flare=.28,open_=.035*k,sleeve=1.80,low=zw-.02*k,solid=.004)
            sash(zw-.075*k,zw+.095*k,.034,M[c.get('sash','sash')],5)
            # knot tail
            if who!='boy': s.turban(M[c.get('turban','turban')],hd,eL,k,rng)
            else: s.cap(M['cap'],hd,eL,k,.062,1.07)
        else:
            upper('dress',M['dress'],.007,flare=1.5,sleeve=1.92)
            upper('vest',M['vest'],.016,open_=.05*k,sleeve=.12,low=zw-.02*k,solid=.004)
            sash(zw-.03*k,zw+.035*k,.034,M['gold'],2)
            # skirt cloth
            C=128;Rn=46;th=np.linspace(0,2*pi,C,False);zz=zw+.0;cy,rr=ringr(zz,th);hem=.42*k
            pl=.008*np.sin(th*22)+.004*np.sin(th*9+1);X=np.zeros((Rn,C,3));Rs=np.zeros((Rn,C,3))
            for i_ in range(Rn):
                t=i_/(Rn-1);r_=(rr+.012+pl*(1+3*t))*(1-t)+t*(hem+pl*6);X[i_]=np.c_[r_*np.cos(th),cy+r_*np.sin(th),np.full(C,zz-(zz-.02)*t)]
                rr_=(rr+.03)*(1-t)+t*hem*1.3;rr_=rr_*(1+.0*t);Rs[i_]=np.c_[rr_*np.cos(th),cy+rr_*np.sin(th),np.full(C,zz-(zz-.05)*t)]
            pin=np.zeros((Rn,C),bool);pin[:2]=True;W=np.zeros((C*2,len(b.names)));W[:,b.names.index('spine05')]=.5;W[:,b.names.index('spine04')]=.5
            s.skirt=Cloth(X,pin,True,rest=Rs,bend=.12);s.skp=(X[:2].reshape(-1,3),W)
            s.o['skirt']=mesh('skirt',X.reshape(-1,3),gridfaces(Rn,C,True),M['dress'],sub=1,solid=.002,rest=np.c_[np.tile(th*.4,Rn),np.repeat(np.linspace(0,1,Rn),C),np.ones(Rn*C)])
            s.o['skirt'].data.materials.append(M['gold']);
            p=s.o['skirt'].data.polygons;p.foreach_set('material_index',[1 if (q//C) in(Rn-4,Rn-3) else 0 for q in range(len(p))])
            # braids
            for sg in(1,-1):
                t=np.linspace(0,1,70);pth=np.array([V3(sg*.075*k,hd[1]+.01*k,eL[2]-.02*k),V3(sg*.085*k,hd[1]-.0*k,eL[2]-.12*k),V3(sg*.095*k,H['spine01'][1]-.105*k,H['spine01'][2]+.05*k),V3(sg*.085*k,H['spine02'][1]-.185*k,H['spine02'][2]+.02*k),V3(sg*.08*k,H['spine03'][1]-.165*k,zw+.05*k)])
                c0=np.stack([np.interp(t,np.linspace(0,1,5),pth[:,j]) for j in range(3)],1)
                for _ in range(8): c0[1:-1]=(c0[:-2]+2*c0[1:-1]+c0[2:])/4
                for q in range(3):
                    ph=t*2*pi*7+q*2*pi/3;cc=c0+np.c_[np.sin(ph)*.009,np.sin(2*ph)*.005,0*t]*k;s.tube('braid',cc,.0085*k*(1-.45*t),M['hair'],lambda P:[('head',1-np.clip((eL[2]-.10*k-P[:,2])/.1,0,1)),('spine02',np.clip((eL[2]-.10*k-P[:,2])/.1,0,1))])
            if scarf: s.mkscarf(M['scarf'],hd,eL,k)
            # forehead coins
            for a in np.linspace(-1.05,1.05,15):
                pr=hd+V3(.082*k*sin(a),-.022*k-.098*k*cos(a),0);pr[2]=eL[2]+.050*k
                u=np.linspace(0,2*pi,10,False);v=np.c_[pr[0]+.0075*k*np.cos(u)*cos(a),pr[1]+.0075*k*np.cos(u)*sin(a),pr[2]-.004+.0075*k*np.sin(u)]
                s.rigid('coin',v,[tuple(range(10))],M['gold'],'head',solid=.0015)
        # klash shoes: white crocheted upper, dark sole
        if who!='khej' or c.get('shoes',True):
            for S in 'LR': s.shoe(M['klash'],S)
    def shoe(s,mat,S,free=False):
        b=s.b;k=s.kk;h=b.head['foot.'+S];ang=(.10 if S=='L' else -.10);n=22;c=28;th=np.linspace(0,2*pi,c,False);V=[];cr=rot((0,0,1),ang)
        for i in range(n):
            t=i/(n-1);y=.075-.275*t;w=np.interp(t,[0,.06,.25,.45,.68,.88,.97,1],[.006,.024,.034,.037,.046,.032,.012,.003]);top=np.interp(t,[0,.05,.25,.42,.6,.8,.95,1],[.03,.06,.078,.075,.056,.036,.026,.022]);lo=.022*max(0,t-.8)**1.2*4
            a=np.cos(th);q=np.sin(th);V.append(np.c_[w*np.sign(a)*abs(a)**.75,np.full(c,y),np.where(q>0,lo+.012+(top-lo-.012)*abs(q)**.8,lo+.012-.012*abs(q)**.4)])
        V=np.concatenate(V)*k;co=np.where((V[:,2:3]<.0125*k+.022*k*np.maximum(0,(-(V[:,1:2]/k-.075)/.275)-.8)**1.2*4),V3(.02,.03,.09),V3(.76,.72,.64))
        f=gridfaces(n,c,True)+[tuple(range(c)),tuple(range((n-1)*c,n*c))]
        if free: return mesh('shoe',V,f,mat,co,sub=1)
        s.rigid('klash',V@cr.T+[h[0],h[1],0],f,mat,'foot.'+S,co,sub=1)
    # ---- helpers
    def add(s,name,R,f,mat,W,col=None,sub=0,solid=0):
        o=mesh(name,R,f,mat,col,sub=sub,solid=solid,rest=R);s.parts.append((o,R,W.astype(np.float32)));return o
    def rigid(s,name,v,f,mat,bone,col=None,sub=0,solid=0):
        W=np.zeros((len(v),len(s.b.names)));W[:,s.b.names.index(bone)]=1;return s.add(name,v,f,mat,W,col,sub,solid)
    def tube(s,name,c,r,mat,wf,n=8,closed=False):
        c=np.asarray(c);r=np.broadcast_to(r,(len(c),));t=nrm(np.gradient(c,axis=0)) if not closed else nrm(np.roll(c,-1,0)-np.roll(c,1,0))
        up=V3(0,0,1) if abs(t[:,2]).mean()<.8 else V3(0,1,0);a=nrm(np.cross(t,up));b_=np.cross(t,a);th=np.linspace(0,2*pi,n,False)
        V=(c[:,None]+r[:,None,None]*(a[:,None]*np.cos(th)[None,:,None]+b_[:,None]*np.sin(th)[None,:,None])).reshape(-1,3)
        f=gridfaces(len(c),n,True)
        if closed: f+=[((len(c)-1)*n+j,j,(j+1)%n,(len(c)-1)*n+(j+1)%n) for j in range(n)]
        W=np.zeros((len(V),len(s.b.names)))
        for bn,w in(wf(V) if callable(wf) else [(wf,1)]): W[:,s.b.names.index(bn)]=w
        return s.add(name,V,f,mat,W,sub=1)
    def turban(s,mat,hd,eL,k,rng):
        c=V3(0,hd[1]-.005*k,eL[2]+.062*k);th=np.linspace(0,2*pi,72,False)
        s.cap(mat,hd,eL,k,.02)
        for i in range(9): # wrapped cloth coils
            t=i/8;tl=rng.uniform(-.22,.22);a0=rng.rand()*6.28;rr=(.098-.022*t*t+.012*sin(t*pi))*k;zz=(-.012+.075*t)*k
            p=np.c_[rr*.88*np.cos(th),rr*1.06*np.sin(th),zz+tl*.085*np.cos(th+a0)*k+.004*np.sin(3*th+a0)]+c
            q=s.tube('turban',p,(.0185+.004*np.sin(2*th+a0)+.0022*np.sin(17*th+a0))*k,mat,'head',n=10,closed=True)
        t=np.linspace(0,1,20)[:,None];tail=V3(-.05*k,hd[1]+.10*k,eL[2]+.05*k)*(1-t)+V3(-.075*k,hd[1]+.125*k,eL[2]-.16*k)*t
        w=np.linspace(-.5,.5,9);V=np.concatenate([tail+np.array([.055*k*(.6+.6*t[:,0])*u,.010*np.cos(u*14)+0*t[:,0],0*t[:,0]]).T for u in w]);s.rigid('tail',V,gridfaces(9,20,False),mat,'head',solid=.003,sub=1)
    def cap(s,mat,hd,eL,k,z0=.045,q=1.):
        c=V3(0,hd[1]-.002*k,eL[2]+.03*k);th=np.linspace(0,2*pi,40,False);V=[]
        for i in range(12):
            a=i/11*pi/2;V.append(np.c_[.089*q*k*cos(a)**.6*np.cos(th),.108*q*k*cos(a)**.6*np.sin(th),np.full(40,z0*k-.015+.092*q*k*sin(a))]+c)
        s.rigid('cap',np.concatenate(V),gridfaces(12,40,True),mat,'head',sub=1)
    def mkscarf(s,mat,hd,eL,k):
        C=64;Rn=60;u=np.linspace(-1,1,C);X=np.zeros((Rn,C,3));Rs=np.zeros((Rn,C,3));c=V3(0,hd[1]-.005*k,eL[2]-.005*k)
        for i in range(Rn):
            L=i/(Rn-1)*.95*k # length back
            a=u*1.75 # arc from ear over the head to the ear
            fa=L/(.108*k)-.62; # angle going backwards over the skull
            if fa<1.5: y=.112*k*sin(fa);rs=cos(min(fa,1.2)) if fa<1.2 else cos(1.2);
            y=.121*k*sin(min(fa,1.35));ex=max(0,fa-1.35)*.108*k
            R_=.114*k*max(cos(min(max(fa,-.62),1.35))**.45,.62)
            X[i]=c+np.c_[R_*np.sin(a)*(1+.0*ex),np.full(C,y+ex*.35),R_*np.cos(a)*1.12-ex*.95+.01]
            Rs[i]=np.c_[u*1.75*.112*k*(1+min(1,L/.5)*.9),np.full(C,L),np.zeros(C)]
        pin=np.zeros((Rn,C),bool);pin[:9,6:-6]=True
        s.sc=Cloth(X,pin,False,rest=Rs,bend=.06);s.scr=X[pin].copy();s.scp=pin
        U,Vv=np.meshgrid(u,np.linspace(0,1,Rn));s.o['scarf']=mesh('scarf',X.reshape(-1,3),gridfaces(Rn,C,False),mat,sub=1,solid=.0018,rest=np.c_[U.ravel(),Vv.ravel()*1.5,0*U.ravel()])
    def place(s,p,loc=V3(0,0,0),yaw=0.):
        R=rot((0,0,1),yaw);off,r0=p.get('root',(V3(0,0,0),np.eye(3)));h=s.b.head['root']
        q=dict(p)
        for k_ in('armL','armR','legL','legR'):
            if k_ in p: q[k_]=(R@p[k_][0]+loc,R@p[k_][1])
        for k_ in('handL','handR'):
            if k_ in p: q[k_]=R@p[k_]@R.T
        q['root']=(R@(h+off)+loc-h,R@r0);s.b.pose(q)
        s.lp=[]
        for o,r,W in s.parts: setv(o,s.b.skin(r,W))
    def cloth(s,dt=1/30,n=1,wind=lambda t:V3(0,0,0),floor=0.,t0=0,extra=[]):
        cp=s.b.caps()+extra
        for i in range(n):
            if hasattr(s,'skirt'): s.skirt.step(s.b.skin(*s.skp),cp,dt,wind(t0+i*dt),it=16,floor=floor)
            if hasattr(s,'sc'):
                R,P=s.b.R['head'],s.b.P['head'];s.sc.step(P+(s.scr-s.b.head['head'])@R.T,[(a,b,r+.017) for a,b,r in cp],dt,wind(t0+i*dt)*1.4,it=12,floor=floor)
        for a,b_ in(('skirt','skirt'),('sc','scarf')):
            if hasattr(s,a): setv(s.o[b_],getattr(s,a).x.reshape(-1,3))
    def settle(s,pose,loc,yaw,n=40,**kw):
        """cloth starts in rest pose at place, then blends into pose"""
        for nm in('skirt','sc'):
            if hasattr(s,nm): c=getattr(s,nm);R=rot((0,0,1),yaw);c.x=c.x@R.T+loc
        for i in range(n):
            t=min(1,i/(n*.5));s.place({k_:v for k_,v in pose.items()} if t>=1 else blend(s.b,pose,t),loc,yaw);s.cloth(n=1,**kw)
    def objs(s): return [p[0] for p in s.parts]+list(s.o.values())
def blend(b,p,t):
    q={}
    for k_,v in p.items():
        if k_[:3] in('arm','leg') and len(k_)==4:
            S=k_[3];r=b.head[('wrist.' if k_[0]=='a' else 'foot.')+S];q[k_]=(r*(1-t)+np.asarray(v[0])*t,v[1])
        elif k_=='root': q[k_]=(v[0]*t,slerp(v[1],t))
        elif isinstance(v,np.ndarray) and v.shape==(3,3): q[k_]=slerp(v,t)
        else: q[k_]=v
    return q
def slerp(R,t):
    a=np.arccos(np.clip((np.trace(R)-1)/2,-1,1))
    if a<1e-6: return np.eye(3)
    return rot(V3(R[2,1]-R[1,2],R[0,2]-R[2,0],R[1,0]-R[0,1]),a*t)
