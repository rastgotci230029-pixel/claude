"""wrap the baked dance caches onto the circle of the halparke so clasped hands stay together: python src/arc.py names..."""
import sys,os,glob; sys.path.insert(0,'src'); from rig import *
CA=os.path.join(ROOT,'caches'); R_=4.6
def wmap(P): a=P[...,0]/R_; r=R_-P[...,1]; Q=P.copy(); Q[...,0]=r*np.sin(a); Q[...,1]=R_-r*np.cos(a); return Q
if __name__=='__main__':
    for n in sys.argv[1:]:
        fl=os.path.join(CA,n+'.arc')
        if os.path.exists(fl): print(n,'already'); continue
        for f in glob.glob(os.path.join(CA,n+'_*.pc2')): A,st=rpc2(f); pc2(f,wmap(A.astype(np.float64)),st)
        Z=dict(np.load(os.path.join(CA,n+'_shoes.npz')))
        for S in 'RL':
            for i in range(len(Z[S])): M=Z[S][i].copy(); p=M[:3,3].copy(); a=p[0]/R_; M[:3,3]=wmap(p[None])[0]; M[:3,:3]=rz(a)@M[:3,:3]; Z[S][i]=M
        np.savez(os.path.join(CA,n+'_shoes.npz'),**Z); open(fl,'w').write('1'); print(n,'wrapped',flush=True)
