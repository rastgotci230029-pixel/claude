"""Outdoor kit: smooth analytic sky, aerial-perspective mist, rocks, grass, mountains."""
from rig import *; from mats import *
def noise2(x,y,seed=0):
    """vectorised value-gradient noise in 2D"""
    r=np.random.default_rng(seed); g=r.random((256,256))*2*np.pi; xi=np.floor(x).astype(int); yi=np.floor(y).astype(int); u=x-xi; v=y-yi; f=lambda t:t*t*t*(t*(t*6-15)+10); d=lambda i,j:(lambda a:np.cos(a)*(u-i)+np.sin(a)*(v-j))(g[(xi+i)&255,(yi+j)&255]); a=d(0,0)*(1-f(u))+d(1,0)*f(u); b=d(0,1)*(1-f(u))+d(1,1)*f(u); return (a*(1-f(v))+b*f(v))*1.5
def fbm(x,y,o=6,seed=0,lac=2.03,gain=.5,ridged=False):
    a=1.;t=0.;w=1.
    for k in range(o):
        n=noise2(x,y,seed+k)
        if ridged: n=(1-np.abs(n)*1.6)**2*w; w=np.clip(n*1.4,0,1)
        t=t+a*n; a*=gain; x=x*lac+17.3; y=y*lac-9.1
    return t
def sky(s,sun,cols,cloud=.5,strength=1.,glow=1.2,seed=0.):
    """smooth full-resolution sky: vertical gradient + sun glow + soft streaky cloud. cols: horizon, mid, zenith, glow, cloudlit"""
    w=bpy.data.worlds.new('Sky'); s.world=w; w.use_nodes=True; n=NT(w.node_tree); n.n.clear(); M=n.math; g=n.coord('Generated'); sp=n.new('ShaderNodeSeparateXYZ',i={0:g}); z=sp.outputs[2]
    zz=M('MAXIMUM',z,0.); c=n.ramp(M('POWER',zz,.62),[(0,cols[0]),(.20,tuple(.55*a+.45*b for a,b in zip(cols[0],cols[1]))),(.42,cols[1]),(1,cols[2])],'B_SPLINE')
    d=n.new('ShaderNodeVectorMath',operation='DOT_PRODUCT',i={0:g,1:tuple(sun)}).outputs['Value']; d=M('MAXIMUM',d,0.)
    # clouds: project direction on a high plane, two octaves stretched
    den=M('ADD',zz,.10); u=M('DIVIDE',sp.outputs[0],den); v=M('DIVIDE',sp.outputs[1],den); cv=n.new('ShaderNodeCombineXYZ',i={0:M('MULTIPLY',u,.34),1:v,2:seed}).outputs[0]
    cl=n.noise(.55,cv,7,.52,.5); cl=n.ramp(cl,[(.46,0),(.78,1)],'EASE'); cl=M('MULTIPLY',cl,n.ramp(zz,[(.015,0),(.13,1),(.75,.75)],'EASE')); lit=M('ADD',M('MULTIPLY',M('POWER',d,5.),1.),.25,True); cc=n.mix(lit,tuple(x*.55 for x in cols[4]),cols[4]); c=n.mix(M('MULTIPLY',cl,cloud),c,cc)
    g1=M('MULTIPLY',M('POWER',d,14.),.55*glow); g2=M('MULTIPLY',M('POWER',d,120.),1.5*glow); g3=M('MULTIPLY',M('POWER',d,2600.),14.*glow); gg=M('ADD',M('ADD',g1,g2),g3); add=n.new('ShaderNodeVectorMath',operation='SCALE',i={0:cols[3],'Scale':gg}).outputs[0]; c=n.new('ShaderNodeVectorMath',operation='ADD',i={0:c,1:add}).outputs[0]
    b=n.new('ShaderNodeBackground',i={0:c,1:strength}); o=n.new('ShaderNodeOutputWorld'); n.l.new(b.outputs[0],o.inputs[0]); w.cycles.sampling_method='MANUAL'; w.cycles.sample_map_resolution=512
def sunlamp(s,sun,power,color,ang=1.2):
    l=bpy.data.lights.new('Sun','SUN'); l.energy=power; l.color=color; l.angle=math.radians(ang); o=bpy.data.objects.new('Sun',l); s.collection.objects.link(o); o.matrix_world=look(np.array(sun)*50,(0,0,0)); return o
def fogify(sun,cool,warm,density,z0=0.,H=60.,maxf=.985,near=0.,skip=(),haze=.00016):
    """aerial perspective evaluated analytically at the first hit (noise-free volumetric look)"""
    g=bpy.data.node_groups.new('Fog','ShaderNodeTree'); 
    for nm,io,ty in(('S','INPUT','NodeSocketShader'),('S','OUTPUT','NodeSocketShader')): g.interface.new_socket(nm,in_out=io,socket_type=ty)
    n=NT(g); M=n.math; gi=n.new('NodeGroupInput'); go=n.new('NodeGroupOutput'); cd=n.new('ShaderNodeCameraData'); ge=n.new('ShaderNodeNewGeometry'); z=n.new('ShaderNodeSeparateXYZ',i={0:ge.outputs['Position']}).outputs[2]; dist=M('MAXIMUM',M('SUBTRACT',cd.outputs['View Distance'],near),0.)
    hf=M('EXPONENT',M('MULTIPLY',M('MAXIMUM',M('SUBTRACT',z,z0),-3*H),-1/H)); hf=M('MINIMUM',hf,9.); wisp=n.ramp(n.noise(.006,n.map(ge.outputs['Position'],(1,.6,2.2)),4,.55),[(.3,.45),(.7,1.5)],'EASE'); f=M('SUBTRACT',1.,M('EXPONENT',M('SUBTRACT',M('MULTIPLY',M('MULTIPLY',M('MULTIPLY',dist,hf),-density),wisp),M('MULTIPLY',dist,haze)))); f=M('MINIMUM',f,maxf); lp=n.new('ShaderNodeLightPath'); f=M('MULTIPLY',f,lp.outputs[0])
    d=n.new('ShaderNodeVectorMath',operation='DOT_PRODUCT',i={0:ge.outputs['Incoming'],1:tuple(-np.array(sun))}).outputs['Value']; d=M('MAXIMUM',d,0.); w=M('ADD',M('MULTIPLY',M('POWER',d,5.),.55),M('MULTIPLY',M('POWER',d,60.),.9)); c=n.mix(M('MINIMUM',w,1.),cool,warm); st=M('ADD',1.,M('MULTIPLY',M('POWER',d,60.),1.2)); e=n.new('ShaderNodeEmission',i={0:c,1:st}); x=n.new('ShaderNodeMixShader',i={0:f}); n.l.new(gi.outputs[0],x.inputs[1]); n.l.new(e.outputs[0],x.inputs[2]); n.l.new(x.outputs[0],go.inputs[0])
    for m in bpy.data.materials:
        if not m.node_tree or m.name in skip or m.name.startswith('Haze'): continue
        for o in [q for q in m.node_tree.nodes if q.type=='OUTPUT_MATERIAL']:
            if not o.inputs[0].links: continue
            src=o.inputs[0].links[0].from_socket; gn=m.node_tree.nodes.new('ShaderNodeGroup'); gn.node_tree=g; m.node_tree.links.new(src,gn.inputs[0]); m.node_tree.links.new(gn.outputs[0],o.inputs[0]); m.cycles.emission_sampling='NONE'
def rock_mat(name,a=(.20,.18,.155),b=(.42,.385,.33),lichen=.35,scale=1.):
    m,n=mat(name); M=n.math; ob=n.coord('Object'); oi=n.new('ShaderNodeObjectInfo'); v=n.new('ShaderNodeVectorMath',operation='ADD',i={0:ob,1:n.new('ShaderNodeVectorMath',operation='SCALE',i={0:(17.,31.,7.),'Scale':oi.outputs['Random']}).outputs[0]}).outputs[0]
    big=n.noise(3.2*scale,v,8,.62); med=n.noise(17*scale,v,6,.68); fine=n.noise(130*scale,v,4,.7); cr=n.ramp(n.voro(4.5*scale,n.new('ShaderNodeVectorMath',operation='ADD',i={0:v,1:n.new('ShaderNodeVectorMath',operation='SCALE',i={0:n.new('ShaderNodeTexNoise',i={'Vector':v,'Scale':5.*scale}).outputs[1],'Scale':.35/scale}).outputs[0]}).outputs[0],'DISTANCE_TO_EDGE'),[(0,0),(.035,1)]); pit=n.ramp(n.voro(70*scale,v),[(.05,0),(.35,1)])
    c=n.mix(n.ramp(big,[(.3,0),(.7,1)]),a,b); c=n.mix(M('MULTIPLY',n.ramp(med,[(.35,0),(.7,1)]),.45),c,tuple(x*.55 for x in a)); c=n.mix(M('MULTIPLY',M('SUBTRACT',1,cr),.7),c,(.05,.042,.034)); L_=n.ramp(n.noise(9*scale,v,6,.75),[(.60,0),(.66,1)]); c=n.mix(M('MULTIPLY',L_,lichen),c,n.mix(n.noise(3*scale,v,2),(.34,.27,.09,1),(.40,.41,.36,1))); c=n.mix(M('MULTIPLY',fine,.25),c,(.09,.08,.07))
    h=M('ADD',M('MULTIPLY',big,1.),M('ADD',M('MULTIPLY',med,.55),M('ADD',M('MULTIPLY',fine,.13),M('ADD',M('MULTIPLY',cr,.30),M('MULTIPLY',pit,.10)))))
    for k,vv in{'Base Color':c,'Roughness':.88,'Specular IOR Level':.25,'Normal':n.bump(h,.75,.022/scale)}.items(): n.set(n.b,k,vv)
    return m
def soil_mat(name,a=(.105,.072,.045),b=(.25,.185,.125),gravel=1.):
    m,n=mat(name); M=n.math; ob=n.coord('Object'); big=n.noise(1.6,ob,7,.62); peb=n.voro(48,ob); pc=n.voro(48,ob,out='Color'); peb2=n.voro(150,ob); fine=n.noise(260,ob,4,.7); pm=n.ramp(peb,[(.25,1),(.42,0)]); c=n.mix(n.ramp(big,[(.3,0),(.7,1)]),a,b); sp=n.new('ShaderNodeSeparateXYZ',i={0:pc}); sel=n.ramp(sp.outputs[0],[(.62,0),(.72,1)]); c=n.mix(M('MULTIPLY',M('MULTIPLY',pm,sel),gravel),c,n.mix(sp.outputs[1],(.095,.075,.055,1),(.235,.19,.145,1))); c=n.mix(M('MULTIPLY',fine,.4),c,tuple(x*.45 for x in a)); h=M('ADD',M('MULTIPLY',M('MULTIPLY',pm,sel),.9*gravel),M('ADD',M('MULTIPLY',n.ramp(peb2,[(.1,1),(.5,0)]),.35),M('MULTIPLY',fine,.35)))
    for k,vv in{'Base Color':c,'Roughness':.95,'Specular IOR Level':.15,'Normal':n.bump(h,.9,.007)}.items(): n.set(n.b,k,vv)
    return m
def grass_mat(name,a=(.27,.205,.100),b=(.50,.42,.25)):
    m,n=mat(name); r=n.attr('rnd'); c=n.mix(r,a+(1,),b+(1,)); t=n.new('ShaderNodeBsdfTranslucent',i={0:n.mix(.0,c,c)}); x=n.new('ShaderNodeMixShader',i={0:.45}); n.set(n.b,'Base Color',c); n.set(n.b,'Roughness',.6); n.l.new(n.b.outputs[0],x.inputs[1]); n.l.new(t.outputs[0],x.inputs[2]); n.l.new(x.outputs[0],n.out.inputs[0]); return m
def rock(name,seed,m,sub=4,flat=.6):
    import bmesh; rng=np.random.default_rng(seed); bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=sub,radius=1.); V=np.array([v.co[:] for v in bm.verts]); F=np.array([[v.index for v in f.verts] for f in bm.faces]); bm.free()
    for _ in range(13): d=rng.normal(size=3); d/=np.linalg.norm(d); c=rng.uniform(.55,.88); q=V@d-c; V-=np.where(q>0,q*.92,0)[:,None]*d
    n3=lambda p,s_:noise2(p[:,0]*s_+p[:,2]*1.7*s_,p[:,1]*s_-p[:,2]*1.3*s_,seed)
    N=V/np.linalg.norm(V,axis=1,keepdims=True); V=V+N*(.10*n3(V,1.6)+.05*n3(V,4.)+.025*n3(V,9.)+.012*n3(V,21.))[:,None]; V*=[rng.uniform(.8,1.25),rng.uniform(.8,1.2),flat]; o=mesh(name,V,F,[m]); 
    return o
def tuft(name,seed,m,blades=55,hgt=.24):
    rng=np.random.default_rng(seed); g=Geo()
    for i in range(blades):
        a=rng.uniform(0,6.28); r=abs(rng.normal(0,.030)); p=np.array([r*math.cos(a),r*math.sin(a),-.01]); h=hgt*rng.lognormal(-.15,.35); l=rng.uniform(.10,.75)*h; b=a+rng.normal(0,.6); u=np.linspace(0,1,6); C=p+np.stack([math.cos(b)*l*u**2,math.sin(b)*l*u**2,h*(u-.28*u**2.5*(l/h))],1); w=.0021*rng.uniform(.6,1.3)*(1-u**1.6)+.00015; sd=np.array([-math.sin(b),math.cos(b),0]); P=np.stack([C-sd*w[:,None],C+sd*w[:,None]],1); V,F,U=grid(P); g.add(V,F,0,U,np.repeat(np.clip(rng.random()*.7+.3*u,0,1),2))
        if rng.random()<.22: # seed head
            q=C[-1]; T=C[-1]-C[-2]; T/=np.linalg.norm(T); V,F,U=tube(np.array([q+T*t for t in np.linspace(0,.03,5)]),[.0006,.0024,.0028,.0018,.0003],5); g.add(V,F,0,U,.9)
    return g.build(name,[m],smooth=True)
def inst(s,src,loc,rot_,sc,name='i'):
    o=bpy.data.objects.new(name,src.data); s.collection.objects.link(o); o.location=loc; o.rotation_euler=rot_; o.scale=sc if hasattr(sc,'__len__') else (sc,)*3; return o
def mountains(s,m,az0,az1,seed,peak=900.,valley=-260.,near=45.,far=16000.,na=900,nr=420,az_c=0.):
    """receding folded ranges: broad smooth massifs with eroded flanks"""
    a=np.linspace(math.radians(az0),math.radians(az1),na); r=np.geomspace(near,far,nr); R,A_=np.meshgrid(r,a,indexing='ij'); X=R*np.sin(A_); Y=R*np.cos(A_)
    wx=X+420*fbm(X/2600,Y/2600,3,seed+5); wy=Y+420*fbm(X/2600+9,Y/2600,3,seed+6); br=fbm(wx/3600+3.1,wy/2400+1.7,3,seed)*.5+.5; er=fbm(wx/1500,wy/1100,7,seed+11,ridged=True,gain=.46); env=smooth(R,500,3600); grow=.55+.75*smooth(R,2500,12000)
    Z=valley*smooth(R,-130,420)*(1-.55*smooth(R,900,3500))+env*peak*grow*(.75*np.clip(br,0,1.3)**1.3+.26*er)+fbm(X/160,Y/160,6,seed+50)*11*smooth(R,60,400); return mesh('Mountains',*grid(np.stack([X,Y,Z],-1))[:2],[m])
def mount_mat(name,rockc=(.16,.13,.105),grass=(.20,.155,.075)):
    m,n=mat(name); M=n.math; ob=n.coord('Object'); g=n.new('ShaderNodeNewGeometry'); nz=n.new('ShaderNodeSeparateXYZ',i={0:g.outputs['Normal']}).outputs[2]; f=n.noise(.012,ob,8,.68); c=n.mix(n.ramp(M('ADD',nz,M('MULTIPLY',f,.35)),[(.80,0),(1.12,1)]),rockc+(1,),grass+(1,)); tr=n.ramp(n.voro(.055,ob),[(.16,1),(.34,0)]); tm=n.ramp(n.noise(.004,ob,3),[(.45,0),(.6,1)]); c=n.mix(M('MULTIPLY',M('MULTIPLY',tr,tm),.8),c,(.025,.030,.014,1))
    for k,vv in{'Base Color':c,'Roughness':1.,'Specular IOR Level':0.,'Normal':n.bump(n.noise(.03,ob,8,.7),1.,18.)}.items(): n.set(n.b,k,vv)
    return m
def sash_mat(name,base=(.20,.035,.03),fl=((.55,.38,.16),(.10,.16,.12),(.60,.50,.36))):
    m,n=mat(name); M=n.math; uv=n.coord('UV'); v1=n.voro(26,uv); v2=n.voro(26,uv,out='Color'); v3=n.voro(75,uv); sp=n.new('ShaderNodeSeparateXYZ',i={0:v2}); fc=n.ramp(sp.outputs[0],[(0,fl[0]),(.4,fl[1]),(.7,fl[2])],'CONSTANT'); pet=n.ramp(v1,[(.24,1),(.30,0)],'CONSTANT'); cen=n.ramp(v1,[(.08,1),(.11,0)]); c=n.mix(M('MULTIPLY',n.ramp(v3,[(.15,1),(.2,0)]),.5),base+(1,),fl[0]+(1,)); c=n.mix(pet,c,fc); c=n.mix(cen,c,base+(1,)); w=M('MULTIPLY',M('SINE',M('MULTIPLY',n.new('ShaderNodeSeparateXYZ',i={0:uv}).outputs[0],5200.)),M('SINE',M('MULTIPLY',n.new('ShaderNodeSeparateXYZ',i={0:uv}).outputs[1],5200.)))
    for k,vv in{'Base Color':c,'Roughness':.85,'Sheen Weight':.35,'Specular IOR Level':.2,'Normal':n.bump(M('ADD',w,M('MULTIPLY',n.noise(45,n.map(uv,(.3,2.2,1)),5,.6),5.)),.6,.0018)}.items(): n.set(n.b,k,vv)
    return m
def turban_mat(name,a=(.030,.028,.030),b=(.62,.59,.53),p=.011):
    m,n=mat(name); M=n.math; uv=n.coord('UV'); sp=n.new('ShaderNodeSeparateXYZ',i={0:uv}); u,v=sp.outputs[0],sp.outputs[1]; tri=lambda q:M('ABSOLUTE',M('SUBTRACT',M('FRACT',M('DIVIDE',q,p)),.5)); d=M('ADD',tri(u),tri(v)); f=n.ramp(d,[(0,0),(.36,0),(.42,1),(.58,1),(.64,0)]); c=n.mix(f,a+(1,),b+(1,)); fo=n.noise(30,n.map(uv,(.4,2.5,1)),5,.6)
    for k,vv in{'Base Color':c,'Roughness':.88,'Sheen Weight':.35,'Normal':n.bump(fo,.6,.005)}.items(): n.set(n.b,k,vv)
    return m
def sock_mat(name,col=(.50,.46,.40)):
    m,n=mat(name); M=n.math; r=n.attr('rest','Vector'); w=M('SINE',M('MULTIPLY',n.new('ShaderNodeSeparateXYZ',i={0:r}).outputs[2],2100.)); f=n.noise(700,r,3,.7); c=n.mix(M('MULTIPLY',M('ADD',M('MULTIPLY',w,.5),.5),.5),col+(1,),tuple(x*.5 for x in col)+(1,)); 
    for k,vv in{'Base Color':c,'Roughness':.95,'Sheen Weight':.4,'Normal':n.bump(M('ADD',w,f),.7,.0012)}.items(): n.set(n.b,k,vv)
    return m
def sunpos(s,cam,sun,frames,path):
    """store the sun's screen position per frame for the light-ray pass in the grade"""
    import json; from bpy_extras.object_utils import world_to_camera_view as wc; out={}
    for f in frames: s.frame_set(f); p=wc(s,cam,Vector(np.array(cam.matrix_world.translation)+np.array(sun)*1000)); out[f]=[p.x,p.y,p.z]
    json.dump(out,open(path,'w'))

def felt_mat(name,cols=((.030,.017,.010),(.098,.052,.027),(.185,.104,.055),(.37,.255,.155)),bindc=(.012,.011,.012)):
    """hand-pressed goat/sheep wool: heathered fibres, black bound edges with a stitched seam, black lining"""
    m,n=mat(name); M=n.math; r=n.attr('rest','Vector'); e=n.attr('edge'); inn=n.attr('inner'); hn=n.attr('horn'); N=n.noise
    wrp=n.new('ShaderNodeVectorMath',operation='ADD',i={0:r,1:n.new('ShaderNodeVectorMath',operation='SCALE',i={0:n.new('ShaderNodeTexNoise',i={'Vector':r,'Scale':55.}).outputs[1],'Scale':.030}).outputs[0]}).outputs[0]
    f1=N(1.,n.map(wrp,(1500,230,420),(.3,.5,.2)),4,.72,.8); f2=N(1.,n.map(wrp,(260,1400,500),(-.5,.2,.9)),4,.72,.8); f3=N(1.,n.map(wrp,(420,380,1500),(.7,-.4,.1)),4,.72,.8); fib=M('MAXIMUM',M('MAXIMUM',f1,f2),f3); fine=N(300,wrp,4,.82); cl=N(34,r,6,.68); big=N(6,r,4,.55)
    mixf=M('ADD',M('MULTIPLY',fine,.80),M('ADD',M('MULTIPLY',cl,.10),M('MULTIPLY',big,.13))); c=n.ramp(mixf,[(.40,cols[0]),(.485,cols[1]),(.555,cols[2]),(.66,cols[3])]); c=n.mix(n.ramp(fib,[(.60,0),(.74,.62)]),c,cols[3]+(1,)); c=n.mix(n.ramp(N(480,wrp,2,.6),[(.30,.75),(.42,0)]),c,cols[0]+(1,)); c=n.mix(M('MULTIPLY',n.ramp(big,[(.35,1),(.6,0)]),.30),c,(.55,.45,.38,1),'MULTIPLY')
    wv=M('MULTIPLY',M('ADD',M('SINE',M('MULTIPLY',n.new('ShaderNodeSeparateXYZ',i={0:r}).outputs[2],1900.)),M('SINE',M('MULTIPLY',n.new('ShaderNodeSeparateXYZ',i={0:r}).outputs[0],1900.))),.25)
    b=n.ramp(e,[(.0082/.2,1),(.0092/.2,0)]); b=M('MAXIMUM',n.ramp(M('DIVIDE',M('MAXIMUM',e,0.),.2),[(.0085/.2,1),(.0097/.2,0)]),n.ramp(hn,[(.965,0),(.98,1)])); bl=M('MAXIMUM',b,inn); c=n.mix(bl,c,n.mix(fine,bindc+(1,),tuple(x*3.2 for x in bindc)+(1,))); seam=n.ramp(M('DIVIDE',M('MAXIMUM',e,0.),.2),[(.0098/.2,0),(.0118/.2,1),(.0135/.2,1),(.0155/.2,0)]); st=M('MULTIPLY',seam,1.); c=n.mix(M('MULTIPLY',st,.45),c,cols[0]+(1,))
    sx_=n.new('ShaderNodeSeparateXYZ',i={0:r}); xx=M('ABSOLUTE',M('ADD',sx_.outputs[0],M('MULTIPLY',M('SUBTRACT',N(9,r,2),.5),.006))); bkm=n.ramp(sx_.outputs[1],[(.02,0),(.05,1)]); cs=M('MULTIPLY',n.ramp(xx,[(0,1),(.0022,.9),(.0045,0)]),bkm); tk=M('MULTIPLY',M('MULTIPLY',n.ramp(xx,[(.0028,0),(.0036,1),(.0062,1),(.0070,0)]),bkm),n.ramp(M('FRACT',M('MULTIPLY',sx_.outputs[2],95.)),[(.5,1),(.56,0)])); c=n.mix(M('MULTIPLY',M('MAXIMUM',cs,tk),M('SUBTRACT',.62,M('MULTIPLY',bl,.6))),c,cols[0]+(1,)); st=M('ADD',st,cs); lump=n.ramp(n.voro(120,wrp,'SMOOTH_F1'),[(.1,1),(.7,0)])
    att=M('MINIMUM',1.,M('DIVIDE',.8,n.new('ShaderNodeCameraData').outputs['View Distance'])); h=M('ADD',M('MULTIPLY',M('ADD',M('MULTIPLY',fib,1.1),M('MULTIPLY',fine,.7)),att),M('ADD',M('ADD',M('MULTIPLY',cl,.9),M('MULTIPLY',lump,.55)),M('ADD',M('MULTIPLY',st,-.9),M('MULTIPLY',M('MULTIPLY',wv,bl),att))))
    for k,vv in{'Base Color':c,'Roughness':.97,'Sheen Weight':n.mix(bl,(.30,.30,.30,1),(.08,.08,.08,1)),'Sheen Roughness':.55,'Sheen Tint':(.9,.62,.40,1),'Specular IOR Level':.04,'Normal':n.bump(h,.85,.0024)}.items(): n.set(n.b,k,vv)
    return m
def wrap_mat(name,a=(.115,.105,.022),b=(.020,.022,.014),p=.021):
    """olive cotton with dark woven bands (sash / turban)"""
    m,n=mat(name); M=n.math; uv=n.coord('UV'); sp=n.new('ShaderNodeSeparateXYZ',i={0:uv}); v=M('ADD',sp.outputs[1],M('MULTIPLY',n.noise(18,uv,3),.004)); t=M('FRACT',M('DIVIDE',v,p)); c=n.mix(n.ramp(t,[(.44,0),(.50,1),(.90,1),(.96,0)]),a+(1,),b+(1,)); cr=M('GREATER_THAN',sp.outputs[0],5.); cu=n.new('ShaderNodeVectorMath',operation='SUBTRACT',i={0:uv,1:(10.,10.,0)}).outputs[0]; rr=n.new('ShaderNodeVectorMath',operation='LENGTH',i={0:cu}).outputs['Value']; vv_=n.voro(150,cu,rnd=.25); em=M('MULTIPLY',n.ramp(vv_,[(.24,1),(.34,0)]),n.ramp(M('FRACT',M('MULTIPLY',rr,85.)),[(.45,1),(.55,.15)])); c=n.mix(cr,c,n.mix(em,(.014,.013,.015,1),(.62,.58,.48,1))); fo=n.noise(30,n.map(uv,(.35,3.,1)),6,.6); c=n.mix(M('MULTIPLY',n.ramp(fo,[(.35,1),(.6,0)]),.5),c,tuple(x*.4 for x in b))
    for k,vv in{'Base Color':c,'Roughness':.8,'Sheen Weight':.35,'Specular IOR Level':.2,'Normal':n.bump(fo,.7,.006)}.items(): n.set(n.b,k,vv)
    return m
