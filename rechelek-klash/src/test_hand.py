import sys; sys.path.insert(0,'src'); from human import *
who,S=sys.argv[1],sys.argv[2]; s=reset(); setup_render(s,900,900,60,20)
h={'old':OLD,'child':CHILD,'dad':DAD}[who](); print('height',h.P[:NB,2].max(), 'hand',np.linalg.norm(h.head['wrist.R']-h.tail['finger3-3.R']))
f,n,sd=h.palm(S); print(S,'f',f.round(2),'n',n.round(2),h.head['wrist.'+S].round(3))
c=float(sys.argv[3]) if len(sys.argv)>3 else 0
G=h.fk(h.fingers(S,{k:(c,c,c*.6) for k in(2,3,4,5)})); V=h.skin(G); w=h.head['wrist.'+S]; e=h.head['lowerarm01.'+S]
keep=np.linalg.norm(h.P-w,axis=1)<.30
o=h.object('H',V,[skin_mat('sk','skin_old_caucasian_male.jpg' if who=='old' else 'skin_young_caucasian_female.jpg',1. if who=='old' else 0,(.85,.72,.6))],keep)
world_hdri(s,'workshop.exr',.5); ctr=h.head['finger3-1.'+S]
for i,sg in enumerate((1,-1)):
    pass
area(s,ctr+np.array([.3,-.3,.5]),ctr,.2,5,(1,.8,.6)); cam=camera(s,70,16); cam.data.dof.use_dof=False
import itertools
for i,sg in enumerate((1,-1)):
    cam.matrix_world=look(ctr+n*sg*.42-f*.02,ctr); s.render.filepath=f'/tmp/claude-0/s/672414195334/scratchpad/h{i}.png'; bpy.ops.render.render(write_still=True)
