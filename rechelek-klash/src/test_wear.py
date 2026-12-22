"""quick rest-pose turntable of a character's clothes (no simulation)"""
import sys; sys.path.insert(0,'src'); from outdoor import *; from chars import *
s=reset(); setup_render(s,1500,1000,60,10); c=CH[sys.argv[1]](); mk=dict(shal=shal_mat('a',(.034,.029,.029),(.066,.057,.055),(.016,.013,.013),.0062),sash=wrap_mat('b',(.20,.17,.045),(.105,.088,.022),.017),turban=wrap_mat('c',(.120,.115,.024),(.016,.015,.022),.078),felt=felt_mat('d'),trim=klash.cloth_layer_mat('e',(.018,.016,.016)),sock=sock_mat('f'),dasmal=sock_mat('g'))
sk=skin_mat('sk','skin_old_caucasian_male.jpg',.8,(.80,.64,.52),0.)
for i,a in enumerate((0,2.2,3.5)):
    R=rz(a)
    for p in c.parts: o=mesh(p.name,p.V@R.T+[i*1.05,0,0],p.F,[mk[p.mat]],uv=np.asarray(p.uv).reshape(-1,2),attrs=getattr(p,'attrs',None)); rest_attr(o,p.V)
    o=c.h.object('b',c.h.P@R.T+[i*1.05,0,0],[sk],np.arange(len(c.h.P))<NB,1)
m,n=mat('g'); n.set(n.b,'Base Color',(.3,.28,.25,1)); mesh('g',[(-9,-9,0),(9,-9,0),(9,9,0),(-9,9,0)],np.array([[0,1,2,3]]),[m]); world_hdri(s,'studio.exr',.9); area(s,(3,-4,4),(1,0,1),1.5,260); cam=camera(s,60,16); cam.data.dof.use_dof=False; cam.data.sensor_height=24; z=len(sys.argv)>2; cam.data.lens=60 if not z else 115; cam.matrix_world=look((1.05,-5.6,1.15 if not z else 1.35),(1.05,0,.92 if not z else 1.28)); s.render.resolution_y=1000 if not z else 560; s.render.resolution_percentage=70; s.render.filepath='/tmp/claude-0/s/672414195334/scratchpad/wear.png'; bpy.ops.render.render(write_still=True)
