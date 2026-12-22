"""rest-pose wardrobe check: python src/test_wed.py womx burgundy | dadx 0"""
import sys; sys.path.insert(0,'src'); from wed import *; from wedmats import *
nm,cl=sys.argv[1],sys.argv[2]; z=len(sys.argv)>3; s=reset(); setup_render(s,1500,1000,70,12); c=CAST[nm](); sh=shared(); mt=woman(cl,sh) if c.kind[0]=='f' else man(int(cl),sh)
sk=skin_mat('sk','skin_young_caucasian_female.jpg' if c.kind[0]=='f' else 'skin_middleage_caucasian_male.jpg',0. if c.kind[0]=='f' else .3,(.86,.68,.54),.08)
for i,a in enumerate((0,2.5,3.6)):
    R=rz(a)
    for p in c.parts:
        if getattr(p,'hidden',0): continue
        o=mesh(p.name,p.V@R.T+[i*1.15,0,0],p.F,[mt[p.mat]],uv=np.asarray(p.uv).reshape(-1,2),attrs=getattr(p,'attrs',None)); rest_attr(o,p.V)
    c.h.object('b',c.h.P@R.T+[i*1.15,0,0],[sk],np.arange(len(c.h.P))<NB,1)
m,n=mat('g'); n.set(n.b,'Base Color',(.3,.28,.25,1)); mesh('g',[(-9,-9,0),(9,-9,0),(9,9,0),(-9,9,0)],np.array([[0,1,2,3]]),[m]); world_hdri(s,'studio.exr',.8); area(s,(3,-4,4),(1,0,1),1.2,280); area(s,(-2,5,3),(1,0,1),1.,200,(1,.7,.4)); cam=camera(s,60 if not z else 125,16); cam.data.dof.use_dof=False; cam.data.sensor_height=24; T_=(1.15,0,.86 if not z else 1.38); cam.matrix_world=look((1.15,-6,1.2 if not z else 1.45),T_); s.render.resolution_y=1000 if not z else 600; s.render.filepath=f'/tmp/claude-0/s/672414195334/scratchpad/w_{nm}{"z" if z else ""}.png'; bpy.ops.render.render(write_still=True)
