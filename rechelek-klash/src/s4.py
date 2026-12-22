"""Shot 4: today - the worn klash framed in the family's living room. Slow dolly from the room into the frame."""
from room import *
FR=180
RENDER=dict(spp=14)
def build(s):
    s.frame_start=0; s.frame_end=FR-1; room(s,FR); lights(s); dust(s,(0,-.8,1.5),(1.6,1.4,1.6),200,.00045,FR,4,drift=(.004,.001,-.002)); c=camera(s,28,1.6); c.data.dof.aperture_blades=0
    for f in range(0,FR,3):
        u=smooth(f/FR,-.10,1.10); n=hand(f/FPS,5)*(1-.4*u); L0=np.array([.60,-3.30,1.46])*(1-u)+np.array([.17,-1.12,1.545])*u+n[:3]*.004; T0=np.array([-.06,0,1.24])*(1-u)+np.array([.025,0,1.49])*u+n[3:]*.003; c.data.lens=28*(1-u)+42*u; c.data.keyframe_insert('lens',frame=f); key_mat(c,look(L0,T0,.005*n[1]),f); c.data.dof.focus_distance=float(np.linalg.norm(L0-(C+[0,-.09,0]))); c.data.dof.keyframe_insert('focus_distance',frame=f)
