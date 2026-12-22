"""wrap the baked dance caches onto the circle of the halparke so clasped hands stay together: python src/arc.py names..."""
import sys,os,glob; sys.path.insert(0,'src'); from rig import *
CA=os.path.join(ROOT,'caches'); R_=2.95
def wmap(P,R=None): R=R or R_; a=P[...,0]/R; r=R-P[...,1]; Q=P.copy(); Q[...,0]=r*np.sin(a); Q[...,1]=R-r*np.cos(a); return Q
def unmap(Q,R): a=np.arctan2(Q[...,0],R-Q[...,1]); r=np.hypot(Q[...,0],R-Q[...,1]); P=Q.copy(); P[...,0]=a*R; P[...,1]=R-r; return P
if __name__=='__main__':
    for n in sys.argv[1:]:
        fl=os.path.join(CA,n+'.arc'); old=None
        if os.path.exists(fl):
            t=open(fl).read().strip(); old=4.6 if t=='1' else float(t)
            if abs(old-R_)<1e-6: print(n,'already'); continue
        if glob.glob(os.path.join(CA,'_tmp_'+n+'_*')): print(n,'still baking'); continue
        for f in glob.glob(os.path.join(CA,n+'_*.pc2')): A,st=rpc2(f); A=A.astype(np.float64); A=unmap(A,old) if old else A; pc2(f,wmap(A),st)
        Z=dict(np.load(os.path.join(CA,n+'_shoes.npz')))
        for S in 'RL':
            for i in range(len(Z[S])):
                M=Z[S][i].copy(); p=M[:3,3].copy(); T=M[:3,:3].copy()
                if old: a0=math.atan2(p[0],old-p[1]); p=unmap(p[None],old)[0]; T=rz(-a0)@T
                M[:3,3]=wmap(p[None])[0]; M[:3,:3]=rz(p[0]/R_)@T; Z[S][i]=M
        np.savez(os.path.join(CA,n+'_shoes.npz'),**Z); open(fl,'w').write(str(R_)); print(n,'wrapped',R_,flush=True)
