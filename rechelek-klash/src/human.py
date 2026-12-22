"""CC0 MakeHuman body: morph targets, numpy FK + skinning (z-up, metres, facing -Y)."""
from lib import *
import mhpack, functools
A=os.path.join(ROOT,'assets/mh/')
@functools.lru_cache(None)
def data():
    m,a=mhpack.load(A+'base.pack'); tm,t=mhpack.load(A+'targets.pack'); return m,a,tm,t
def target(name):
    _,_,tm,t=data(); s,n,sc=tm['targets'][name]; idx=np.cumsum(t['idx'][s:s+n].astype(np.int64))&0xffff
    d=[np.cumsum((t[k+'lo'][s:s+n].astype(np.int64)|(t[k+'hi'][s:s+n].astype(np.int64)<<8)))&0xffff for k in 'xyz']
    d=np.stack([np.where(q>32767,q-65536,q) for q in d],1)*sc; return idx,d
def rot(axis,a):
    axis=np.asarray(axis,float); axis=axis/np.linalg.norm(axis); K=np.array([[0,-axis[2],axis[1]],[axis[2],0,-axis[0]],[-axis[1],axis[0],0]]); return np.eye(3)+math.sin(a)*K+(1-math.cos(a))*K@K
NB=13380
class Human:
    def __init__(s,targets):
        m,a,tm,t=data(); P=a['positions'].reshape(-1,3).astype(float).copy()
        for k,w in targets.items():
            i,d=target(k); P[i]+=d*w
        s.P=np.stack([P[:,0],-P[:,2],P[:,1]],1)*.1; s.P[:,2]-=s.P[:NB,2].min()
        J={k:s.P[v].mean(0) for k,v in m['joints'].items()}
        s.bones=[b['name'] for b in m['bones']]; s.par={b['name']:b['parent'] for b in m['bones']}; s.head={b['name']:J[b['head']] for b in m['bones']}; s.tail={b['name']:J[b['tail']] for b in m['bones']}
        off=np.r_[a['wOff']].astype(int); s.wO=off; s.wB=a['wBone']; s.wV=a['wVal']; s.wi=np.repeat(np.arange(len(P)),np.diff(off))
        F=a['faceVerts'].reshape(-1,4).astype(int); U=a['uvs'].reshape(-1,2)[a['faceUVs'].astype(int)].reshape(-1,4,2); ok=F.max(1)<NB; s.F=F[ok]; s.U=U[ok].copy(); s.Fall=F
        s.order=[]; 
        def go(b):
            s.order.append(b); [go(c) for c in s.bones if s.par[c]==b]
        [go(b) for b in s.bones if s.par[b] is None]
        s.ix={b:i for i,b in enumerate(s.bones)}
    def fk(s,pose,root=None):
        """pose: bone -> 3x3 rotation expressed in rest-world axes (applied after parent). root: 4x4."""
        G={}
        for b in s.order:
            p=s.par[b]; M=np.eye(4) if p is None else G[p]
            if p is None and root is not None: M=np.asarray(root,float)
            if b in pose:
                R=np.eye(4); R[:3,:3]=pose[b]; h=s.head[b]; R[:3,3]=h-pose[b]@h; M=M@R
            G[b]=M
        return G
    def skin(s,G,P=None,sel=None):
        P=s.P if P is None else P; M=np.stack([G[b] for b in s.bones]); H=np.c_[P,np.ones(len(P))]
        v=np.einsum('nij,nj->ni',M[s.wB][:,:3],H[s.wi])*s.wV[:,None]; o=np.zeros((len(P),3)); np.add.at(o,s.wi,v)
        w=np.zeros(len(P)); np.add.at(w,s.wi,s.wV); o[w>0]/=w[w>0,None]; return o
    # finger helpers -------------------------------------------------
    def palm(s,S='R'):
        w=s.head['wrist.'+S]; i=s.head['finger2-1.'+S]; p=s.head['finger5-1.'+S]; m=s.head['finger3-1.'+S]; f=m-w; f/=np.linalg.norm(f); n=np.cross(i-w,p-w); n/=np.linalg.norm(n); 
        if S=='L': n=-n
        return f,n,np.cross(n,f)      # forward, back-of-hand?, side
    def fingers(s,S,curl,spread=None,thumb=None):
        """curl: {finger(2..5):(mcp,pip,dip)} degrees; thumb: list of (axis,angle)"""
        pose={}; f,n,_=s.palm(S)
        for k,c in curl.items():
            d=s.head[f'finger{k}-2.{S}']-s.head[f'finger{k}-1.{S}']; ax=np.cross(d,n); ax/=np.linalg.norm(ax)
            for j,a in enumerate(c): pose[f'finger{k}-{j+1}.{S}']=rot(ax,math.radians(a))
            if spread and k in spread: pose[f'finger{k}-1.{S}']=rot(n,math.radians(spread[k]))@pose[f'finger{k}-1.{S}']
        return pose
    def object(s,name,V,mats,keep=None,sub=2,uv=True):
        F=s.F; U=s.U
        if keep is not None: q=keep[F].all(1); F=F[q]; U=U[q]
        used=np.unique(F); re=np.full(len(s.P),-1); re[used]=np.arange(len(used)); o=mesh(name,V[used],re[F],mats,uv=U.reshape(-1,2)); o['used']=0; s.used=used
        me=o.data; at=me.attributes.new('rest','FLOAT_VECTOR','POINT'); at.data.foreach_set('vector',s.P[used].astype(np.float32).ravel())
        kn=np.zeros(len(s.P)); al=np.zeros(len(s.P)); bk=np.zeros(len(s.P))
        for S in 'LR':
            f,n,_=s.palm(S); w=s.head['wrist.'+S]; near=np.linalg.norm(s.P-w,axis=1)<.26; ct=w+f*.05; 
            for k in range(1,6):
                for j in(1,2,3):
                    a=s.head[f'finger{k}-{j}.{S}']; b=s.tail[f'finger{k}-{j}.{S}']; d=(b-a)/np.linalg.norm(b-a); q=s.P-a; u=q@d; r=np.linalg.norm(q-u[:,None]*d,axis=1); m=(r<.016)&(np.abs(u)<.02)&near
                    g=np.exp(-(u/.0075)**2)*(r<.018)*near*(1. if j>1 else .5); al=np.where(g>kn,u,al); kn=np.maximum(kn,g)
            bk=np.where(near,np.clip(-(s.P-ct)@n/.012+.2,0,1),bk)
        for k_,v_ in(('knk',kn),('along',al),('back',bk)):
            at=me.attributes.new(k_,'FLOAT','POINT'); at.data.foreach_set('value',v_[used].astype(np.float32))
        if sub: m=o.modifiers.new('S','SUBSURF'); m.levels=m.render_levels=sub
        return o
def macro(g,age,muscle='averagemuscle',weight='averageweight',w=1.,race='caucasian'):
    return {f'macrodetails/{race}-{g}-{age}':w,f'macrodetails/universal-{g}-{age}-{muscle}-{weight}':w}
def add(*ds):
    o={}
    for d in ds:
        for k,v in d.items(): o[k]=o.get(k,0)+v
    return o
def skin_mat(name,tex,old=0.,tint=(1,1,1),sss=.12):
    m,n=mat(name); uv=n.coord('UV'); ob=n.attr('rest','Vector'); im=n.new('ShaderNodeTexImage',i={'Vector':uv}); im.image=bpy.data.images.load(A+tex)
    kn,al,bk=n.attr('knk'),n.attr('along'),n.attr('back'); M=n.math
    c=n.mix(1.,im.outputs[0],(*tint,1),'MULTIPLY'); mot=n.noise(60,ob,6,.7); c=n.mix(M('MULTIPLY',n.ramp(mot,[(.42,0),(.72,1)]),.45*old+.10),c,(.50,.24,.15,1),'MULTIPLY')
    spots=n.ramp(n.voro(170,ob),[(.12,1),(.26,0)]); c=n.mix(M('MULTIPLY',M('MULTIPLY',spots,n.ramp(n.noise(22,ob,2),[(.5,0),(.6,1)])),.6*old),c,(.17,.075,.04,1))
    bw=n.new('ShaderNodeRGBToBW',i={0:im.outputs[0]}).outputs[0]
    # cross-hatched fine skin lines: two anisotropic noises
    a=n.noise(900,n.map(ob,(1,.35,.6),(.5,.3,.8)),3,.6,.6); b=n.noise(900,n.map(ob,(.4,1,.7),(-.6,.5,-.4)),3,.6,.6); lines=M('MINIMUM',a,b)
    wr=n.noise(120,n.map(ob,(1,.4,.4),(.3,.2,.9)),6,.7,1.6)            # loose old-skin folds
    wv=M('SINE',M('ADD',M('MULTIPLY',al,2600.),M('MULTIPLY',n.noise(160,ob,4,.6),13.))); kk=M('MULTIPLY',wv,kn)     # knuckle creases
    ve=n.ramp(n.voro(30,n.map(n.new('ShaderNodeVectorMath',operation='ADD',i={0:ob,1:n.new('ShaderNodeVectorMath',operation='SCALE',i={0:n.new('ShaderNodeTexNoise',i={'Vector':ob,'Scale':40.}).outputs[1],'Scale':.012}).outputs[0]}).outputs[0],(1,.45,.45)),'DISTANCE_TO_EDGE'),[(0,1),(.10,.35),(.2,0)],'EASE'); vein=M('MULTIPLY',ve,bk)
    c=n.mix(M('MULTIPLY',vein,.22*old),c,(.30,.26,.25,1)); c=n.mix(M('MULTIPLY',M('MULTIPLY',kn,n.ramp(M('ADD',M('MULTIPLY',wv,.5),.5),[(0,1),(.4,0)])),.12+.40*old),c,(.20,.08,.05,1))
    c=n.mix(M('MULTIPLY',n.ramp(lines,[(.30,1),(.45,0)]),.12+.2*old),c,(.25,.12,.07,1),'MULTIPLY')
    h=M('ADD',M('MULTIPLY',bw,1.5+2*old),M('ADD',M('MULTIPLY',lines,.9+.8*old),M('ADD',M('MULTIPLY',wr,.3+2.6*old),M('ADD',M('MULTIPLY',kk,.10+.42*old),M('MULTIPLY',vein,1.9*old)))))
    for k,vv in{'Base Color':c,'Roughness':n.ramp(n.noise(300,ob,3),[(.3,.42),(.7,.60)]),'Subsurface Weight':sss,'Subsurface Radius':(1.,.25,.12),'Subsurface Scale':.0035,'Normal':n.bump(h,.6,.0006+.0007*old),'Specular IOR Level':.42}.items(): n.set(n.b,k,vv)
    return m
OLD=lambda:Human(add(macro('male','old','averagemuscle','minweight',.55),macro('male','old','averagemuscle','averageweight',.45),{'armslegs/r-hand-fingers-diameter-incr':.35,'armslegs/l-hand-fingers-diameter-incr':.35}))
DAD=lambda:Human(add(macro('male','young'),))
MAN2=lambda:Human(add(macro('male','young','maxmuscle','averageweight',.6),macro('male','old','averagemuscle','averageweight',.4)))
WOMAN=lambda:Human(add(macro('female','young')))
CHILD=lambda:Human(add(macro('female','child')))

from scipy.optimize import least_squares
def rv(v):
    a=np.linalg.norm(v); return np.eye(3) if a<1e-9 else rot(v,a)
class Grip:
    """Solve wrist placement + finger angles so that fingertips reach targets."""
    def __init__(s,h,S): s.h=h; s.S=S; s.w=h.head['wrist.'+S]; s.f,s.n,s.sd=h.palm(S)
    def pose(s,q):
        S=s.S; P=s.h.fingers(S,{k:(q[3*i],q[3*i+1],q[3*i+1]*.62) for i,k in enumerate((2,3,4,5))},{k:q[3*i+2] for i,k in enumerate((2,3,4,5))})
        d=s.h.head['finger1-2.'+S]-s.h.head['finger1-1.'+S]; d/=np.linalg.norm(d); ax=np.cross(d,s.n); ax/=np.linalg.norm(ax); t=q[12:17]
        # flex axis of thumb lies closer to palm normal
        fx=np.cross(d,s.h.head['finger3-1.'+S]-s.h.head['finger1-1.'+S]); fx/=np.linalg.norm(fx)
        P['finger1-1.'+S]=rot(ax,math.radians(t[0]))@rot(fx,math.radians(t[1])); P['finger1-2.'+S]=rot(fx,math.radians(t[2])); P['finger1-3.'+S]=rot(fx,math.radians(t[3])); return P
    def root(s,p,R):
        M=np.eye(4); M[:3,:3]=R; M[:3,3]=p-R@s.w; return M
    def aim(s,f,n):
        f=np.asarray(f,float); f/=np.linalg.norm(f); n=np.asarray(n,float); n-=f*(n@f); n/=np.linalg.norm(n)
        n0=s.n-s.f*(s.n@s.f); n0/=np.linalg.norm(n0); return np.stack([f,n,np.cross(f,n)],1)@np.stack([s.f,n0,np.cross(s.f,n0)],1).T
    def tips(s,G): return {k:(G[f'finger{k}-3.{s.S}']@np.r_[s.h.tail[f'finger{k}-3.{s.S}'],1])[:3] for k in range(1,6)}
    def pts(s,G,k): return [(G[f'finger{k}-{j}.{s.S}']@np.r_[s.h.head[f'finger{k}-{j}.{s.S}'],1])[:3] for j in(1,2,3)]+[(G[f'finger{k}-3.{s.S}']@np.r_[s.h.tail[f'finger{k}-3.{s.S}'],1])[:3]]
    def solve(s,targets,R0,p0,rest,extra=None,wrist_w=.004,free=True,reg=.25):
        """targets {finger:(xyz,weight)}; rest: 17 resting angles deg; extra(G)->list of residuals (m)"""
        rest=np.asarray(rest,float); lim_lo=np.array([-10,2,-14]*4+[-50,-40,-20,-20,0],float); lim_hi=np.array([88,100,14]*4+[60,50,55,60,1],float)
        def unpack(x): return s.root(p0+x[:3]*.1,rv(x[3:6])@R0),x[6:]*30
        def res(x):
            M,q=unpack(x); G=s.h.fk(s.pose(q),M); T=s.tips(G); r=[]
            for k,(p,w) in targets.items(): r+=list((T[k]-p)*w*100)
            r+=list((q-rest)/60*reg); r+=list(x[:3]*wrist_w*100); r+=list(x[3:6]*.5)
            if extra: r+=[e*100 for e in extra(G)]
            return np.array(r)
        x0=np.r_[np.zeros(6),np.clip(rest,lim_lo+.1,lim_hi-.1)/30]; lo=np.r_[-np.ones(3)*(1.2 if free else .01),-np.ones(3)*.9,lim_lo/30]; hi=np.r_[np.ones(3)*(1.2 if free else .01),np.ones(3)*.9,lim_hi/30]
        o=least_squares(res,x0,bounds=(lo,hi),max_nfev=60); M,q=unpack(o.x); G=s.h.fk(s.pose(q),M); T=s.tips(G)
        print('grip',s.S,'err mm',{k:round(float(np.linalg.norm(T[k]-p)*1000),1) for k,(p,w) in targets.items()},'q',q.round()); return M,q
