"""Shot 4: today - the worn klash framed on an apartment wall. Slow push-in."""
from room import *
FR=180
RENDER=dict(spp=12)
def build(s):
    s.frame_start=0; s.frame_end=FR-1; h=room(s,FR); lights(s); dust(s,(0,-.6,1.5),(1.2,1.0,1.4),160,.0005,FR,4,drift=(.004,.001,-.002)); c=camera(s,44,1.5); c.data.dof.aperture_blades=0
    for f in range(0,FR,3):
        u=smooth(f/FR,-.12,1.12); n=hand(f/FPS,5); L0=np.array([.24,-1.95,1.56])*(1-u)+np.array([.13,-1.16,1.52])*u+n[:3]*.004; T0=np.array([-.11,0,1.44])*(1-u)+np.array([.012,0,1.485])*u+n[3:]*.003; key_mat(c,look(L0,T0,.006*n[1]),f); c.data.dof.focus_distance=float(np.linalg.norm(L0-(C+[0,-.09,0]))); c.data.dof.keyframe_insert('focus_distance',frame=f)
