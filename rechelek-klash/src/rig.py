"""Numpy character animation: IK, walk, govend; PC2 caches."""
from human import *; import struct, klash
def fr3(d,p):
    d=d/np.linalg.norm(d); p=p-d*(p@d); p/=np.linalg.norm(p); return np.stack([d,p,np.cross(d,p)],1)
class Rig:
    def __init__(s,h):
        s.h=h; H=h.head
        s.hip={S:H['upperleg01.'+S] for S in 'LR'}; s.knee={S:H['lowerleg01.'+S] for S in 'LR'}; s.ank={S:H['foot.'+S] for S in 'LR'}
        s.sho={S:H['upperarm01.'+S] for S in 'LR'}; s.elb={S:H['lowerarm01.'+S] for S in 'LR'}; s.wri={S:H['wrist.'+S] for S in 'LR'}
        s.footdir={S:(lambda v:v/np.linalg.norm(v))((H['toe3-1.'+S]-H['foot.'+S])*[1,1,0]) for S in 'LR'}
    def solve(s,root,spine,legs,arms,extra=None):
        """root 4x4 (pelvis/world). spine: {bone:R}. legs {S:(ankle_pos, Rfoot_world, knee_pole)}; arms {S:(wrist_pos,pole,Rhand or None)}"""
        h=s.h; pose=dict(spine); pose.update(extra or {}); 
        def world(b,G): return G[b][:3,:3]
        def limb(chain,A0,B0,C0,target,pole0,pole):
            G=h.fk(pose,root); up=h.par[chain[0]]; P=(G[up]@np.r_[A0,1])[:3]; l1=np.linalg.norm(B0-A0); l2=np.linalg.norm(C0-B0); v=target-P; D=min(np.linalg.norm(v),(l1+l2)*.9985); v/=np.linalg.norm(v)
            ca=(l1*l1+D*D-l2*l2)/(2*l1*D); a=math.acos(max(-1,min(1,ca))); p=pole-v*(pole@v); p/=np.linalg.norm(p); d1=v*math.cos(a)+p*math.sin(a); K=P+d1*l1; d2=(P+v*D)-K; d2/=np.linalg.norm(d2)
            R1=fr3(d1,p)@fr3(B0-A0,pole0).T; pose[chain[0]]=world(up,G).T@R1; p2=p if abs(d2@p)<.97 else -v
            R2=fr3(d2,np.cross(np.cross(d1,p),d2))@fr3(C0-B0,np.cross(np.cross(B0-A0,pole0),C0-B0)).T; pose[chain[1]]=R1.T@R2; return R2
        for S,(t,Rf,pole) in legs.items():
            R2=limb(('upperleg01.'+S,'lowerleg01.'+S),s.hip[S],s.knee[S],s.ank[S],t,np.array([0,-1.,0]),pole); pose['foot.'+S]=R2.T@Rf
        for S,(t,pole,Rh) in arms.items():
            e=np.array([0,1.,-.0]); R2=limb(('upperarm01.'+S,'lowerarm01.'+S),s.sho[S],s.elb[S],s.wri[S],t,e,pole)
            if Rh is not None:                     # share the forearm twist between lowerarm02 and the wrist
                W=R2.T@Rh; ax=s.wri[S]-s.elb[S]; ax/=np.linalg.norm(ax); m_=np.array([W[2,1]-W[1,2],W[0,2]-W[2,0],W[1,0]-W[0,1]]); tw=2*math.atan2(m_@ax,1+np.trace(W)); tw=(tw+math.pi)%(2*math.pi)-math.pi; Tw=rot(ax,.62*tw); pose['lowerarm02.'+S]=Tw; pose['wrist.'+S]=Tw.T@W
        return pose,h.fk(pose,root)
    def shoe(s,G,S):
        """4x4 for klash object (built one = right foot; mirror for left)."""
        d=s.footdir[S]; x=np.cross(d,[0,0,1.]); R0=np.stack([x,d,np.array([0,0,1.])],1); a=s.ank[S]; o=a-d*.052; o=np.array([o[0],o[1],a[2]-.094]); M=np.eye(4); M[:3,:3]=R0; M[:3,3]=o; Sx=np.diag([1. if S=='R' else -1.,1,1,1]); return G['foot.'+S]@M@Sx
SOLE=.094          # ankle height above the klash sole
def rz(a): return rot([0,0,1.],a)
def rx(a): return rot([1.,0,0],a)
TURN=np.diag([-1.,-1.,1.])     # rest faces -Y ; characters walk to +Y
def pc2(path,frames,start=0):
    a=np.asarray(frames,np.float32); 
    with open(path,'wb') as f: f.write(b'POINTCACHE2\0'+struct.pack('<iiffi',1,a.shape[1],float(start),1.,a.shape[0])+a.tobytes())
def rpc2(path):
    b=open(path,'rb').read(); _,n,st,sr,k=struct.unpack('<iiffi',b[12:32]); return np.frombuffer(b,np.float32,n*k*3,32).reshape(k,n,3),st
def use_cache(o,path,start=0):
    m=o.modifiers.new('Cache','MESH_CACHE'); m.cache_format='PC2'; m.filepath=bpy.path.relpath(path) if bpy.data.filepath else path; m.frame_start=start; m.interpolation='LINEAR'; m.forward_axis='POS_Y'; m.up_axis='POS_Z'; 
    return m
# ---------------- walk -----------------
CYC=36.; STRIDE=1.02
def ground(x,y):
    """mountain path height (shared by set + feet)"""
    x=np.asarray(x,float); y=np.asarray(y,float); r=.055*y+.02*np.sin(y*1.7)+.012*np.sin(y*4.1+x*3)+.010*np.sin(x*9+y*2.); return r
def footstep(S,k):
    ph=0 if S=='R' else .5; y=(k+ph)*STRIDE; x=(.085 if S=='R' else -.085); return np.array([x,y])
def walk(rig,f):
    """returns pose,G, bends; t in frames (may be <0)."""
    t=f/CYC; v=STRIDE; y=v*t; legs={}; bend={}; SW=.40
    for S in 'RL':
        ph=0 if S=='R' else .5; u=t-ph; k=math.floor(u); u-=k     # u in [0,1): swing first SW then stance, foot k -> k+1
        a=footstep(S,k); b=footstep(S,k+1); a=a-[0,.30*v]; b=b-[0,.30*v]
        ga=ground(*a)+STONE(*a); gb=ground(*b)+STONE(*b)
        if u<SW:
            q=u/SW; e=q*q*(3-2*q); p=a*(1-e)+b*e; z=ga*(1-e)+gb*e+.085*math.sin(math.pi*q)**1.3+.03*math.sin(math.pi*min(1,q*2))*(q<.5); pit=np.interp(q,[0,.18,.55,.85,1],[-46,-52,-8,17,15]); bd=np.interp(q,[0,.15,.4,1],[1.15,.7,0,0])
        else:
            q=(u-SW)/(1-SW); p=b; z=gb; pit=np.interp(q,[0,.12,.55,.75,1],[15,0,0,-10,-46]); bd=np.interp(q,[0,.6,.8,1],[0,0,.45,1.15])
        pit=math.radians(pit); L1=.17; hb=.052
        # pitch about heel when >0, about ball when <0
        if pit>=0: ay=p[1]+0; anc=np.array([p[0],p[1]-hb,z]); rel=np.array([0,hb,SOLE])
        else: anc=np.array([p[0],p[1]+.115,z]); rel=np.array([0,-.115,SOLE])
        R=rx(pit); yaw=rz(-.10 if S=='R' else .10); pos=anc+yaw@(R@rel); legs[S]=(pos,yaw@R@rz(math.atan2(-0,1))@FD(rig,S),yaw@np.array([.06*(1 if S=='R' else -1),1.,0])); bend[S]=float(bd*math.cos(pit)**0)
    w=2*math.pi*t; leg=np.linalg.norm(rig.hip['R']-rig.knee['R'])+np.linalg.norm(rig.knee['R']-rig.ank['R']); hz=ground(0,y)+SOLE+leg*.955+.016*math.cos(2*w-.6); hx=.022*math.sin(w-.4)
    lean=rx(-.10); R=lean@rz(.09*math.sin(w))@rot([0,1,0],.035*math.sin(w))@TURN; hc=(rig.hip['R']+rig.hip['L'])/2; M=np.eye(4); M[:3,:3]=R; M[:3,3]=np.array([hx,y-.02,hz])-R@hc
    sp={'spine04':rz(-.05*math.sin(w))@rx(.05),'spine02':rz(-.07*math.sin(w))@rx(.05),'spine01':rx(.04),'neck01':rx(.10),'head':rx(-.05+.02*math.sin(2*w))}
    G=rig.h.fk(sp,M); arms={}
    for S in 'RL':
        q=1 if S=='R' else -1; sh=(G['shoulder01.'+S]@np.r_[rig.sho[S],1])[:3]; sw=-q*math.sin(w+.2) 
        arms[S]=(sh+np.array([q*.135,.05+.17*sw,-.465+.05*sw*sw]),np.array([q*.35,-1,-.1]),None)
    pose,G=rig.solve(M,sp,legs,arms,extra=WHAND(rig)); return pose,G,bend
def FD(rig,S):
    """rest foot dir -> +Y (upright)."""
    d=rig.footdir[S]; a=math.atan2(d[0],d[1]); return rz(a)
# stepping stones under the footfalls (height, used by set too)
def stones():
    out=[]; rng=np.random.default_rng(8)
    for S in 'RL':
        for k in range(-3,9):
            p=footstep(S,k)-[0,.30*STRIDE]; out.append((p[0]+rng.normal(0,.01),p[1]+.03+rng.normal(0,.01),rng.uniform(.012,.040),rng.uniform(.17,.24),rng.uniform(.10,.135),rng.uniform(-.4,.4)))
    return out
_ST=stones()
def STONE(x,y):
    return max([s[2] for s in _ST if (x-s[0])**2+(y-s[1])**2<.08**2] or [0.])
# ---------------- govend -----------------
BEAT=15.
def govend(rig,f,D=.62,amp=1.,ph=0.,lead=False):
    """6-beat step pattern travelling to +x (dancer's right), facing +Y; loops with drift .30 m / 6 beats"""
    b=(f+ph)/BEAT; n=math.floor(b/6); c=b-6*n; T=.30; X=n*T
    # keys: beat -> (x,y,z,pitch,bend)
    KR=[(0,.085,0,0,0,0),(.12,.085,-.02,.03,-22,.8),(.5,.20,.03,.075,-6,.1),(.92,.085+.22,.0,0,0,0),(1.9,.305,0,0,0,0),(2.05,.305,-.01,.03,-25,.8),(2.5,.345,.05,.09,0,0),(2.92,.385,.0,0,0,0),(4.85,.385,0,0,0,0),(5.05,.385,-.03,.04,-30,.9),(5.5,.375,.24,.20,22,0),(5.8,.38,.17,.13,12,0),(6,.385,0,0,0,0)]
    KL=[(0,-.085,0,0,0,0),(.95,-.085,0,0,0,0),(1.1,-.085,-.02,.03,-25,.8),(1.5,.03,.03,.08,-5,.1),(1.92,.13,.0,0,0,0),(2.85,.13,0,0,0,0),(3.05,.13,-.03,.04,-30,.9),(3.5,.17,.25,.21,24,0),(3.75,.18,.21,.16,16,0),(4.2,.20,.03,.07,-4,.1),(4.5,.215,.0,0,0,0),(6,.215,0,0,0,0)]
    legs={};bend={}
    for S,K in(('R',KR),('L',KL)):
        K=np.array(K,float); e=[np.interp(c,K[:,0],K[:,j]) for j in range(1,6)]
        # smooth by averaging window
        e=np.mean([[np.interp(np.clip(c+d,0,6),K[:,0],K[:,j]) for j in range(1,6)] for d in(-.07,-.035,0,.035,.07)],0); x,yy,z,pit,bd=e; pit=math.radians(pit); base=np.array([X+x,yy*amp,z*amp]); 
        rel=np.array([0,.052,SOLE]) if pit>=0 else np.array([0,-.115,SOLE]); anc=base+(np.array([0,-.052,0]) if pit>=0 else np.array([0,.115,0])); yaw=rz((-.16 if S=='R' else .16)); pos=anc+yaw@(rx(pit)@rel); legs[S]=(pos,yaw@rx(pit)@FD(rig,S),yaw@np.array([0,1.,0])); bend[S]=float(bd)
    leg=np.linalg.norm(rig.hip['R']-rig.knee['R'])+np.linalg.norm(rig.knee['R']-rig.ank['R']); mid=(np.interp(c,[0,.9,1.9,2.9,4.4,6],[0,.11,.20,.26,.30,.30]))
    bo=-.036*abs(math.sin(math.pi*c))**1.4+.014*math.cos(2*math.pi*c); kick=math.exp(-((c-3.5)/.35)**2)+math.exp(-((c-5.5)/.35)**2); hz=SOLE+leg*.962+bo*amp; px=X+mid
    R=rx(-.045+.10*kick)@rz(-.10+.06*math.sin(math.pi*c))@rot([0,1,0],.03*math.sin(math.pi*c))@TURN; hc=(rig.hip['R']+rig.hip['L'])/2; M=np.eye(4); M[:3,:3]=R; M[:3,3]=np.array([px,-.01-.03*kick,hz])-R@hc
    sp={'spine04':rx(.03),'spine02':rx(.03-.03*kick),'neck01':rx(.05),'head':rx(-.04+.05*math.sin(2*math.pi*c+.7))@rz(.10*math.sin(math.pi*c/3))}; G=rig.h.fk(sp,M); arms={}; hb=.028*math.sin(2*math.pi*c-.5)
    cx_=X+T*c/6
    for S in 'RL':
        q=1 if S=='R' else -1; arms[S]=(np.array([cx_+q*(D/2-.022),.13+.05*kick,1.00+1.5*hb+.03*kick+HSH]),np.array([q*.5,-.7,-.8]),clasp(rig,S,q,b))
    if lead:
        w=2*math.pi*c/2.; arms['R']=(np.array([cx_+.36+.10*math.cos(w),.16+.05*math.sin(w),1.74+.09*math.sin(w)]),np.array([.9,-.4,-.5]),None)
    ex=dict(HAND(rig)); ex.update(CLASP(rig)); 
    if lead: ex.update({k:v for k,v in HAND(rig).items() if k.endswith('.R')})
    pose,G=rig.solve(M,sp,legs,arms,extra=ex); return pose,G,bend
HSH=0.
def _grips(rig):
    if not hasattr(rig,'_gr'):
        from human import Grip
        rig._gr={S:Grip(rig.h,S) for S in 'RL'}
    return rig._gr
def clasp(rig,S,q,b):
    """joined hands: palm to palm with the partner, the two hands crossing at about 50 degrees"""
    k=.03*math.sin(2*math.pi*b); return _grips(rig)[S].aim((q*.10,q*.42+k,-.90),(q*1.,-.10,.10))
def CLASP(rig):
    """fingers folded round the partner's hand, thumb across the back"""
    if not hasattr(rig,'_cl'): rig._cl={}; [rig._cl.update(_grips(rig)[S].pose(np.array([50,38,2,54,40,0,56,42,-2,56,44,-5,18,26,22,14,0],float))) for S in 'RL']
    return rig._cl
def HAND(rig):
    if not hasattr(rig,'_hp'):
        rig._hp={}
        for S in 'LR': rig._hp.update(rig.h.fingers(S,{2:(38,48,30),3:(42,52,30),4:(44,52,30),5:(40,48,30)}))
    return rig._hp

def WHAND(rig):
    """relaxed walking hands"""
    if not hasattr(rig,'_wh'):
        rig._wh={}
        for S in 'LR': rig._wh.update(rig.h.fingers(S,{2:(16,24,14),3:(22,28,16),4:(26,30,18),5:(28,30,18)}))
    return rig._wh

# ---------------- musicians and guests -----------------
def _stand(rig,f,bob=.012,sway=.02,wid=.13,yaw=0.,lean=0.,ph=0.):
    c=(f+ph)/BEAT; leg=np.linalg.norm(rig.hip['R']-rig.knee['R'])+np.linalg.norm(rig.knee['R']-rig.ank['R']); hz=SOLE+leg*.975-bob*abs(math.sin(math.pi*c)); hx=sway*math.sin(math.pi*c/2); R=rx(-.03-lean)@rz(.04*math.sin(math.pi*c/2)+yaw)@TURN; hc=(rig.hip['R']+rig.hip['L'])/2; M=np.eye(4); M[:3,:3]=R; M[:3,3]=np.array([hx,0,hz])-R@hc
    legs={S:(np.array([(1 if S=='R' else -1)*wid,.02 if S=='R' else -.03,SOLE]),rz(-.22 if S=='R' else .22)@FD(rig,S),np.array([.25*(1 if S=='R' else -1),1.,0])) for S in 'RL'}; return c,M,legs
def drummer(rig,f):
    """dohol: heavy stick (right) on every beat, thin switch (left) on the off-beats"""
    c,M,legs=_stand(rig,f,.020,.035,.17); u=c%1; hit=math.exp(-((min(u,1-u))/.10)**2); o=(c+.5)%1; tik=max(math.exp(-(min(o,1-o)/.07)**2),.8*math.exp(-(min((c+.25)%1,1-(c+.25)%1)/.06)**2)*(int(c)%2)); sp={'spine04':rx(-.05),'spine02':rz(.05*math.sin(math.pi*c)),'head':rx(.05*math.sin(2*math.pi*c)-.10)@rz(.18*math.sin(math.pi*c/4))}; b=M[:3,3]*0; hx=.035*math.sin(math.pi*c/2)
    arms={'R':(np.array([hx+.40+.16*(1-hit),.30,1.02+.20*(1-hit)]),np.array([.9,-.6,-.2]),None),'L':(np.array([hx-.37-.05*(1-tik),.30,1.06+.05*(1-tik)]),np.array([-.8,-.6,-.4]),None)}; p,G=rig.solve(M,sp,legs,arms,extra=HAND(rig)); return p,G,{'R':0.,'L':0.}
def piper(rig,f):
    """zurna: both hands on the pipe held out from the mouth, body swaying"""
    c,M,legs=_stand(rig,f,.016,.05,.15); sp={'spine04':rx(.06),'spine02':rz(.10*math.sin(math.pi*c/2)),'neck01':rx(-.05),'head':rx(-.12+.05*math.sin(math.pi*c))}; G=rig.h.fk(sp,M); m=(G['head']@np.r_[mouth_pos(rig),1])[:3]; ax=G['head'][:3,:3]@np.array([0,-.86,-.50]); arms={}
    for S,d in(('L',.10),('R',.20)): q=1 if S=='R' else -1; arms[S]=(m+ax*d+np.array([q*.055,-.075,-.035+.006*math.sin(2*math.pi*c*2+q)]),np.array([q*.9,-.2,-.8]),None)
    p,G=rig.solve(M,sp,legs,arms,extra=HAND(rig)); return p,G,{'R':0.,'L':0.}
def mouth_pos(rig):
    P=rig.h.P[:NB]; H=rig.h.head['head']; q=P[(np.abs(P[:,0])<.012)&(P[:,2]>H[2]-.02)&(P[:,2]<H[2]+.09)]; k=np.argmin(q[:,1]); return np.array([0,q[k,1]+.006,q[k,2]-.045])
def clap(rig,f,ph=0.,hz_=1.18):
    c,M,legs=_stand(rig,f,.014,.022,.12,ph=ph); u=c%1; op=.5-.5*math.cos(2*math.pi*u); op=op**.7; sp={'spine02':rx(.03),'neck01':rx(.03),'head':rz(.12*math.sin(math.pi*c/3+ph))@rx(.03*math.sin(2*math.pi*c))}; arms={S:(np.array([(1 if S=='R' else -1)*(.055+.12*op),.30,hz_+(.02 if S=='R' else -.01)]),np.array([(1 if S=='R' else -1)*.9,-.5,-.7]),None) for S in 'RL'}; p,G=rig.solve(M,sp,legs,arms,extra=WHAND(rig)); return p,G,{'R':0.,'L':0.}
def sit(rig,f,ph=0.,seat=.43):
    c=(f+ph)/BEAT; hz=seat+.105; R=rx(.06)@rz(.03*math.sin(math.pi*c/2))@TURN; hc=(rig.hip['R']+rig.hip['L'])/2; M=np.eye(4); M[:3,:3]=R; M[:3,3]=np.array([0,0,hz])-R@hc; legs={S:(np.array([(1 if S=='R' else -1)*.13,.46 if S=='R' else .40,SOLE]),rz(-.15 if S=='R' else .15)@FD(rig,S),np.array([.12*(1 if S=='R' else -1),.6,1.])) for S in 'RL'}; u=c%1; op=(.5-.5*math.cos(2*math.pi*u))**.7; sp={'spine04':rx(-.10),'spine02':rx(-.05),'head':rz(.15*math.sin(math.pi*c/4+ph))}
    arms={S:(np.array([(1 if S=='R' else -1)*(.05+.09*op),.34,hz+.30]),np.array([(1 if S=='R' else -1)*.9,-.4,-.7]),None) for S in 'RL'}; p,G=rig.solve(M,sp,legs,arms,extra=WHAND(rig)); return p,G,{'R':0.,'L':0.}
