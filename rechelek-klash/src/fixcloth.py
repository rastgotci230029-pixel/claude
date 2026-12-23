"""repair cloth that burst through the body: vertices that ever stray too far from the fitted garment follow the fitted garment instead
python src/fixcloth.py part lo hi name..."""
import sys,shutil; sys.path.insert(0,'src'); from wed import *; from arc import wmap
from scipy.sparse import csr_matrix
import rig as _rig; _rig.clasp=lambda *a:None        # sleeves follow the untwisted forearm
def fix(n,part,lo,hi,apply=True):
    c=CAST[n](); F0,F1=c.frames; Gs=[c.pose_at(f) for f in range(F0,F1+1)]; arc=os.path.exists(os.path.join(CA,n+'.arc')); p=[q for q in c.parts if q.name==part][0]; bk=os.path.join(ROOT,'work/sim_backup',f'{n}_{part}.pc2')
    if not os.path.exists(bk): shutil.copy(c.path(part),bk)
    A,st=rpc2(bk); X=np.stack([c.skinp(g[1],p.V,p.vid) for g in Gs]).astype(float); X=wmap(X) if arc else X; d=np.linalg.norm(A-X,axis=2).max(0); w=smooth(d,lo,hi); N_=len(d); e=np.vstack([p.F[:,[a,b]] for a,b in((0,1),(1,2),(2,3),(3,0))]); e=e[e[:,0]!=e[:,1]]; W=csr_matrix((np.ones(2*len(e)),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),(N_,N_)); W.data[:]=1.; deg=np.asarray(W.sum(1)).ravel()+1e-9; D=W.tocsr()
    for _ in range(5): w=np.maximum(w,np.asarray(D.multiply(w[None]).max(1).todense()).ravel())      # grow, then feather
    for _ in range(14): w=.5*w+.5*(D@w)/deg
    print(n,part,'max stray %.0f mm, burst verts %d of %d, blended %d'%(d.max()*1000,(d>hi).sum(),N_,(w>.05).sum()),flush=True)
    if apply: pc2(c.path(part),A*(1-w)[None,:,None]+X*w[None,:,None],F0)
if __name__=='__main__': part,lo,hi=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]); [fix(n,part,lo,hi) for n in sys.argv[4:]]
