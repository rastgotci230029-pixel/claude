"""re-pose rigid parts without re-simulating: python src/refit.py part[,part] name..."""
import sys; sys.path.insert(0,'src'); from wed import *; from arc import wmap
def refit(parts,n):
    c=CAST[n](); F0,F1=c.frames; Gs=[c.pose_at(f) for f in range(F0,F1+1)]; arc=os.path.exists(os.path.join(CA,n+'.arc'))
    if 'body' in parts:
        X=np.stack([c.h.skin(g[1])[:NB] for g in Gs]).astype(float); A,st=rpc2(c.path('body')); assert A.shape==X.shape; pc2(c.path('body'),wmap(X) if arc else X,F0); print(n,'body refit',flush=True)
    for p in c.parts:
        if p.name in parts:
            X=np.stack([c.skinp(g[1],p.V,p.vid) for g in Gs]).astype(float); A,st=rpc2(c.path(p.name)); assert A.shape[1:]==X.shape[1:],(n,p.name,A.shape,X.shape); pc2(c.path(p.name),wmap(X) if arc else X,F0); print(n,p.name,'refit','arc' if arc else '',flush=True)
if __name__=='__main__': [refit(sys.argv[1].split(','),n) for n in sys.argv[2:]]
