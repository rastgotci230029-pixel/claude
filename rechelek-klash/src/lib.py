"""Shared helpers: scene setup, node materials, mesh building."""
import bpy, math, os, sys, numpy as np
from mathutils import Matrix, Vector
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FPS=30

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene; s.render.fps=FPS
    return s

def setup_render(s,w=1080,h=1920,pct=100,spp=32,vol=False,look='AgX - Medium High Contrast',exposure=0.,bounces=3):
    r=s.render; r.engine='CYCLES'; r.resolution_x=w; r.resolution_y=h; r.resolution_percentage=pct
    c=s.cycles; c.device='CPU'; c.samples=spp; c.use_adaptive_sampling=True; c.adaptive_threshold=0.02; c.adaptive_min_samples=max(5,spp//2)
    c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.denoising_input_passes='RGB_ALBEDO_NORMAL'; c.denoising_prefilter='ACCURATE'
    c.max_bounces=bounces; c.diffuse_bounces=1; c.glossy_bounces=1; c.transmission_bounces=bounces; c.transparent_max_bounces=32; c.volume_bounces=0
    c.caustics_reflective=False; c.caustics_refractive=False; c.sample_clamp_indirect=3.; c.sample_clamp_direct=0
    c.use_light_tree=False
    r.use_persistent_data=True; r.threads_mode='AUTO'
    s.view_settings.view_transform='AgX'
    try: s.view_settings.look=look
    except Exception as e: print('look',e)
    s.view_settings.exposure=exposure
    r.image_settings.file_format='PNG'; r.image_settings.color_mode='RGB'; r.image_settings.compression=30
    r.dither_intensity=1.

# ---------- node helper ----------
class NT:
    def __init__(s,tree): s.t=tree; s.n=tree.nodes; s.l=tree.links
    def new(s,ty,**kw):
        n=s.n.new(ty)
        ins=kw.pop('i',{})
        for k,v in kw.items(): setattr(n,k,v)
        for k,v in ins.items(): s.set(n,k,v)
        return n
    def set(s,n,k,v):
        sock=n.inputs[k]
        if isinstance(v,bpy.types.NodeSocket): s.l.new(v,sock)
        elif isinstance(v,bpy.types.Node): s.l.new(v.outputs[0],sock)
        else:
            if hasattr(sock,'default_value'):
                try: sock.default_value=v
                except TypeError: sock.default_value=(*v,1.) if hasattr(v,'__len__') else v
                except ValueError: sock.default_value=(*v,1.)
    def math(s,op,a,b=0.,clamp=False):
        n=s.n.new('ShaderNodeMath'); n.operation=op; n.use_clamp=clamp; s.set(n,0,a); s.set(n,1,b); return n.outputs[0]
    def ramp(s,f,stops,interp='LINEAR'):
        n=s.n.new('ShaderNodeValToRGB'); e=n.color_ramp.elements; n.color_ramp.interpolation=interp
        while len(e)<len(stops): e.new(.5)
        for el,(p,c) in zip(e,stops):
            el.position=p; el.color=(c,c,c,1) if not hasattr(c,'__len__') else (*c[:3],1)
        s.set(n,0,f); return n.outputs[0]
    def mix(s,f,a,b,mode='MIX'):
        n=s.n.new('ShaderNodeMix'); n.data_type='RGBA'; n.blend_type=mode; n.clamp_factor=True
        g=lambda q:(q,q,q,1.) if isinstance(q,(int,float)) else q; s.set(n,0,f); s.set(n,6,g(a)); s.set(n,7,g(b)); return n.outputs[2]
    def noise(s,scale,vec=None,detail=4,rough=.55,dist=0.,ty='FBM'):
        n=s.n.new('ShaderNodeTexNoise'); 
        s.set(n,'Scale',scale); s.set(n,'Detail',detail); s.set(n,'Roughness',rough); s.set(n,'Distortion',dist)
        if vec is not None: s.set(n,'Vector',vec)
        return n.outputs[0]
    def voro(s,scale,vec=None,feature='F1',out='Distance',rnd=1.):
        n=s.n.new('ShaderNodeTexVoronoi'); n.feature=feature; s.set(n,'Scale',scale); s.set(n,'Randomness',rnd)
        if vec is not None: s.set(n,'Vector',vec)
        return n.outputs[out]
    def map(s,vec,scale=(1,1,1),rot=(0,0,0),loc=(0,0,0)):
        n=s.n.new('ShaderNodeMapping'); s.set(n,'Vector',vec); s.set(n,'Scale',scale); s.set(n,'Rotation',rot); s.set(n,'Location',loc); return n.outputs[0]
    def coord(s,o='Object'): return s.n.new('ShaderNodeTexCoord').outputs[o]
    def attr(s,name,o='Fac'):
        n=s.n.new('ShaderNodeAttribute'); n.attribute_name=name; return n.outputs[o]
    def bump(s,h,strength=.5,dist=.001,normal=None):
        n=s.n.new('ShaderNodeBump'); s.set(n,'Height',h); s.set(n,'Strength',strength); s.set(n,'Distance',dist)
        if normal is not None: s.set(n,'Normal',normal)
        return n.outputs[0]

def mat(name):
    m=bpy.data.materials.new(name); 
    try: m.use_nodes=True
    except Exception: pass
    nt=NT(m.node_tree); nt.n.clear()
    out=nt.new('ShaderNodeOutputMaterial'); b=nt.new('ShaderNodeBsdfPrincipled'); nt.l.new(b.outputs[0],out.inputs[0])
    nt.b=b; nt.out=out; return m,nt

def emis(name,color,strength):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=NT(m.node_tree); nt.n.clear()
    o=nt.new('ShaderNodeOutputMaterial'); e=nt.new('ShaderNodeEmission',i={'Color':color,'Strength':strength}); nt.l.new(e.outputs[0],o.inputs[0]); return m

# ---------- mesh ----------
def mesh(name,V,F,mats=(),mi=None,uv=None,attrs=None,smooth=True,col=None):
    """V (n,3); F (m,4) or (m,3) or list of arrays; uv per loop (k,2)."""
    V=np.asarray(V,np.float32); me=bpy.data.meshes.new(name)
    if isinstance(F,np.ndarray): sizes=np.full(len(F),F.shape[1],np.int32); idx=F.astype(np.int32).ravel()
    else: sizes=np.array([len(f) for f in F],np.int32); idx=np.concatenate([np.asarray(f,np.int32) for f in F])
    me.vertices.add(len(V)); me.vertices.foreach_set('co',V.ravel())
    me.loops.add(len(idx)); me.loops.foreach_set('vertex_index',idx)
    st=np.zeros(len(sizes),np.int32); st[1:]=np.cumsum(sizes)[:-1]
    me.polygons.add(len(sizes)); me.polygons.foreach_set('loop_start',st)
    for m in mats: me.materials.append(m)
    if mi is not None: me.polygons.foreach_set('material_index',np.asarray(mi,np.int32))
    if uv is not None:
        l=me.uv_layers.new(name='UVMap'); l.data.foreach_set('uv',np.asarray(uv,np.float32).ravel())
    for k,v in (attrs or {}).items():
        a=me.attributes.new(k,'FLOAT','POINT'); a.data.foreach_set('value',np.asarray(v,np.float32))
    me.polygons.foreach_set('use_smooth',np.full(len(sizes),smooth))
    me.update(calc_edges=True); me.validate()
    o=bpy.data.objects.new(name,me); (col or bpy.context.scene.collection).objects.link(o); return o

class Geo:
    """Accumulate quads with material index, uv, attributes."""
    def __init__(s): s.V=[];s.F=[];s.M=[];s.U=[];s.A=[];s.n=0
    def add(s,V,F,m=0,uv=None,a=0.):
        V=np.asarray(V,float); F=np.asarray(F,int)
        s.V.append(V); s.F.append(F+s.n); s.M.append(np.full(len(F),m)); s.n+=len(V)
        s.U.append(np.zeros((len(F)*4,2)) if uv is None else np.asarray(uv).reshape(-1,2)); s.A.append(np.broadcast_to(a,(len(V),)))
    def build(s,name,mats,attrs=None,**k):
        return mesh(name,np.vstack(s.V),np.vstack(s.F),mats,np.concatenate(s.M),np.vstack(s.U),{'rnd':np.concatenate(s.A),**(attrs or {})},**k)

def tube(P,r,nside=8,closed=False,up=None):
    """Sweep circle along polyline(s). P (k,3); r scalar or (k,). returns V,F,UV(per loop)."""
    P=np.asarray(P,float); k=len(P); r=np.broadcast_to(r,(k,))
    T=np.gradient(P,axis=0) if not closed else np.roll(P,-1,0)-np.roll(P,1,0)
    T/=np.linalg.norm(T,axis=1,keepdims=True)+1e-12
    N=np.zeros_like(T); u=np.array(up if up is not None else (0.,0,1.)); 
    if abs(T[0]@u)>.95: u=np.array((1.,0,0))
    n=u-T[0]*(u@T[0]); n/=np.linalg.norm(n); N[0]=n
    for i in range(1,k):
        n=N[i-1]-T[i]*(N[i-1]@T[i]); N[i]=n/(np.linalg.norm(n)+1e-12)
    if closed:   # distribute twist
        a=math.atan2(np.dot(np.cross(N[-1],N[0]),T[0]),N[-1]@N[0]); th=np.linspace(0,a,k)[:,None]; B=np.cross(T,N); N=N*np.cos(th)+B*np.sin(th)
    B=np.cross(T,N); a=np.linspace(0,2*np.pi,nside,endpoint=False)
    V=(P[:,None]+r[:,None,None]*(np.cos(a)[None,:,None]*N[:,None]+np.sin(a)[None,:,None]*B[:,None])).reshape(-1,3)
    s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]
    F=[];U=[]; K=k if closed else k-1; seg=s[1] if closed and k>1 else 0
    i=np.arange(K)[:,None]; j=np.arange(nside)[None]; i2=(i+1)%k; j2=(j+1)%nside
    F=np.stack([i*nside+j,i*nside+j2,i2*nside+j2,i2*nside+j],-1).reshape(-1,4)
    s2=np.r_[s,s[-1]+seg]; su=np.broadcast_to(s2[i],(K,nside)); su2=np.broadcast_to(s2[i+1],(K,nside)); jv=np.broadcast_to(j/nside,(K,nside)); jv2=jv+1/nside
    U=np.stack([np.stack([su,jv],-1),np.stack([su,jv2],-1),np.stack([su2,jv2],-1),np.stack([su2,jv],-1)],-2).reshape(-1,2)
    return V,F,U

def grid(P,closed_u=False):
    """P (a,b,3) -> V,F,uv"""
    a,b,_=P.shape; A=a if closed_u else a-1; i=np.arange(A)[:,None]; j=np.arange(b-1)[None]; i2=(i+1)%a
    F=np.stack([i*b+j,i2*b+j,i2*b+j+1,i*b+j+1],-1).reshape(-1,4)
    U=np.stack([np.stack(np.broadcast_arrays(x/A,y/(b-1)),-1) for x,y in((i,j),(i+1,j),(i+1,j+1),(i,j+1))],-2).reshape(-1,2)
    return P.reshape(-1,3),F,U

def smooth(x,a,b):
    t=np.clip((np.asarray(x,float)-a)/(b-a),0,1); return t*t*(3-2*t)

# ---------- scene bits ----------
def camera(s,lens=50,f=2.8,sensor=36):
    c=bpy.data.cameras.new('Cam'); c.lens=lens; c.sensor_fit='VERTICAL'; c.sensor_height=sensor; c.dof.use_dof=True; c.dof.aperture_fstop=f; c.dof.aperture_blades=7; c.clip_start=.005; c.clip_end=5000
    o=bpy.data.objects.new('Cam',c); s.collection.objects.link(o); s.camera=o; return o

def look(loc,target,roll=0.):
    d=Vector(target)-Vector(loc); q=d.to_track_quat('-Z','Y'); m=q.to_matrix()@Matrix.Rotation(roll,3,'Z'); 
    return Matrix.Translation(loc)@m.to_4x4()

def hand(t,seed=0,amp=1.):
    """smooth handheld noise, t in seconds -> 6 values ~[-1,1]"""
    rng=np.random.default_rng(seed); o=np.zeros(6)
    for f,a in((.35,.6),(.8,.3),(1.9,.13),(3.7,.05)):
        o+=a*np.sin(2*np.pi*f*(1+.13*rng.random(6))*t+rng.random(6)*6.28)
    return o*amp

def key_mat(o,m,f):
    o.rotation_mode='QUATERNION'; l,q,sc=m.decompose()
    p=o.get('_q'); 
    if p is not None and np.dot(p,q)<0: q=-q
    o['_q']=list(q); o.location=l; o.rotation_quaternion=q; o.scale=sc
    for p in('location','rotation_quaternion'): o.keyframe_insert(p,frame=f)

def area(s,loc,target,size,power,color=(1,1,1),size_y=None):
    l=bpy.data.lights.new('Area','AREA'); l.energy=power; l.color=color; l.size=size
    if size_y: l.shape='RECTANGLE'; l.size_y=size_y
    o=bpy.data.objects.new('Area',l); s.collection.objects.link(o); o.matrix_world=look(loc,target); return o

def world_hdri(s,name,strength=1.,rot=0.,tint=(1,1,1)):
    w=bpy.data.worlds.new('W'); s.world=w; w.use_nodes=True; nt=NT(w.node_tree); nt.n.clear()
    im=bpy.data.images.load(os.path.join(ROOT,'assets/hdri',name)); 
    v=nt.map(nt.coord('Generated'),rot=(0,0,rot)); e=nt.new('ShaderNodeTexEnvironment',i={'Vector':v}); e.image=im
    c=nt.mix(1.,e.outputs[0],(*tint,1),'MULTIPLY'); bg=nt.new('ShaderNodeBackground',i={'Color':c,'Strength':strength}); o=nt.new('ShaderNodeOutputWorld'); nt.l.new(bg.outputs[0],o.inputs[0]); return nt

def box(a,b):
    (x0,y0,z0),(x1,y1,z1)=a,b; V=[(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0),(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)]; return np.array(V,float),np.array([[0,3,2,1],[4,5,6,7],[0,1,5,4],[1,2,6,5],[2,3,7,6],[3,0,4,7]])
def rbox(name,a,b,m,r=.004,seg=3):
    V,F=box(a,b); o=mesh(name,V,F,[m],smooth=False); x=o.modifiers.new('B','BEVEL'); x.width=r; x.segments=seg; o.modifiers.new('W','WEIGHTED_NORMAL'); return o
