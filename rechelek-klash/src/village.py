"""Hawraman-style terrace set: flagstones, dry-stone walls, stepped stone village, trees, flowers, festoon lights, lanterns, instruments."""
from outdoor import *
from scipy.spatial import Voronoi
def flagstones(name,x0,x1,y0,y1,step,m,seed=0,gap=.016,h=.030,dz=.0035):
    rng=np.random.default_rng(seed); gx,gy=np.meshgrid(np.arange(x0-step,x1+step,step),np.arange(y0-step,y1+step,step*.88)); gx=gx+(np.arange(gx.shape[0])%2)[:,None]*step*.5; P=np.stack([gx.ravel(),gy.ravel()],1)+rng.normal(0,step*.17,(gx.size,2)); vo=Voronoi(P); g=Geo()
    for i,p in enumerate(P):
        if not(x0<p[0]<x1 and y0<p[1]<y1): continue
        r=vo.regions[vo.point_region[i]]
        if -1 in r or len(r)<3: continue
        C=vo.vertices[r]; c=C.mean(0); C=C[np.argsort(np.arctan2(C[:,1]-c[1],C[:,0]-c[0]))]; d=np.linalg.norm(C-c,axis=1).mean(); C=c+(C-c)*(1-gap/d); k=28; Q=np.vstack([C,C[:1]]); a=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Q,axis=0),axis=1))]; s=np.linspace(0,a[-1],k,endpoint=False); E=np.stack([np.interp(s,a,Q[:,j]) for j in(0,1)],1)
        for _ in range(2): E=(np.roll(E,1,0)+3*E+np.roll(E,-1,0))/5
        E+=(E-c)/d*rng.normal(0,.006,(k,1))*step*2.; tl=rng.normal(0,.004,2); z=rng.normal(0,dz); H=lambda q:z+(q-c)@tl*2; rings=[np.c_[c+(E-c)*f,H(c+(E-c)*f)+o] for f,o in((1.,-h),(1.,-.009),(.985,-.003),(.955,.0),(.70,.0008+.0012*rng.normal()),(.35,.001*rng.normal()),(.02,.0))]; V,F,U=grid(np.stack(rings,1),True); g.add(V,F,0,U,rng.random())
    return g.build(name,[m])
def flag_mat(name,a=(.20,.17,.135),b=(.40,.35,.285)):
    m=rock_mat(name,a,b,.16,2.4); n=NT(m.node_tree); n.b=[q for q in n.n if q.type=='BSDF_PRINCIPLED'][0]; r=n.attr('rnd'); old=n.b.inputs['Base Color'].links[0].from_socket; t=n.ramp(r,[(0,(.62,.60,.60)),(.35,(.95,.86,.76)),(.7,(1.12,1.0,.86)),(1,(.80,.84,.86))]); c=n.mix(1.,old,t,'MULTIPLY'); ob=n.coord('Object'); d=n.ramp(n.noise(1.1,ob,6,.6),[(.38,0),(.66,1)]); c=n.mix(n.math('MULTIPLY',d,.55),c,(.23,.165,.105,1)); n.set(n.b,'Base Color',c); return m
def drystone_mat(name,a=(.17,.145,.115),b=(.38,.325,.255)):
    """weshka-chin: stacked stone without mortar"""
    m,n=mat(name); M=n.math; ob=n.coord('Object'); wr=n.new('ShaderNodeVectorMath',operation='ADD',i={0:n.map(ob,(1.,1.,2.35)),1:n.new('ShaderNodeVectorMath',operation='SCALE',i={0:n.new('ShaderNodeTexNoise',i={'Vector':ob,'Scale':3.}).outputs[1],'Scale':.10}).outputs[0]}).outputs[0]; e=n.voro(4.4,wr,'DISTANCE_TO_EDGE',rnd=.85); col=n.new('ShaderNodeSeparateXYZ',i={0:n.voro(4.4,wr,out='Color',rnd=.85)}); j=n.ramp(e,[(.0,0),(.045,1)]); dome=n.ramp(e,[(0,0),(.30,1)],'EASE'); big=n.noise(9,ob,7,.68); fine=n.noise(60,ob,4,.7); c=n.mix(col.outputs[0],a+(1,),b+(1,)); c=n.mix(M('MULTIPLY',col.outputs[1],.4),c,(.30,.215,.14,1)); c=n.mix(M('MULTIPLY',big,.5),c,tuple(x*.5 for x in a)+(1,)); c=n.mix(j,(.018,.014,.011,1),c); h=M('ADD',M('MULTIPLY',dome,1.4),M('ADD',M('MULTIPLY',big,.35),M('MULTIPLY',fine,.10)))
    for k,v in{'Base Color':c,'Roughness':.92,'Specular IOR Level':.2,'Normal':n.bump(h,1.,.055)}.items(): n.set(n.b,k,v)
    return m
def stonewall(s,rocks,p,q,h,rng,th=.42,course=.125):
    """real stacked stones along a line"""
    p,q=np.array(p,float),np.array(q,float); L_=np.linalg.norm(q-p); e=(q-p)/L_; nrm=np.array([-e[1],e[0],0]); a=math.atan2(e[1],e[0])
    for k in range(int(h/course)):
        x=rng.uniform(-.1,.0)
        while x<L_:
            w=rng.uniform(.17,.42); 
            for side in(-1,1): inst(s,rocks[rng.integers(len(rocks))],p+e*(x+w/2)+nrm*side*th*.27+np.array([0,0,k*course+course*.45]),(rng.normal(0,.07),rng.normal(0,.07),a+rng.normal(0,.06)+(math.pi if rng.random()<.5 else 0)),(w*.60,th*.36,course*1.22),'ws')
            x+=w*.94
def leaves(name,centers,radii,count,m,seed=0,size=.055,flat=.5):
    rng=np.random.default_rng(seed); k=rng.integers(0,len(centers),count); d=rng.normal(size=(count,3)); d/=np.linalg.norm(d,axis=1,keepdims=True); P=np.asarray(centers)[k]+d*np.asarray(radii)[k][:,None]*rng.random((count,1))**.4*[1,1,.85]; n=d+rng.normal(0,.7,(count,3))+[0,0,.4]; n/=np.linalg.norm(n,axis=1,keepdims=True); u=np.cross(n,rng.normal(size=(count,3))); u/=np.linalg.norm(u,axis=1,keepdims=True); v=np.cross(n,u); s=size*rng.uniform(.6,1.3,(count,1)); V=np.stack([P-u*s,P-v*s*.42+n*s*.10,P+u*s,P+v*s*.42+n*s*.10],1).reshape(-1,3); F=np.arange(4*count).reshape(-1,4); return mesh(name,V,F,[m],attrs={'rnd':np.repeat(rng.random(count),4)},smooth=False)
def leaf_mat(name,a=(.055,.085,.018),b=(.20,.20,.045),t=.5):
    m,n=mat(name); r=n.attr('rnd'); c=n.mix(r,a+(1,),b+(1,)); n.set(n.b,'Base Color',c); n.set(n.b,'Roughness',.5); tl=n.new('ShaderNodeBsdfTranslucent',i={0:n.mix(.35,c,(.55,.50,.08,1))}); x=n.new('ShaderNodeMixShader',i={0:t}); n.l.new(n.b.outputs[0],x.inputs[1]); n.l.new(tl.outputs[0],x.inputs[2]); n.l.new(x.outputs[0],n.out.inputs[0]); return m
def tree(name,loc,h,spread,m_bark,m_leaf,seed,count=9000,fruit=None,size=.05):
    """branching trunk with leaf clouds; optional pomegranates"""
    rng=np.random.default_rng(seed); g=Geo(); tips=[]
    def br(p,d,l,r,lev):
        k=7; u=np.linspace(0,1,k)[:,None]; b=rng.normal(0,.22,3); P=p+d*l*u+b*l*.35*u**2; V,F,U=tube(P,r*np.linspace(1,.62,k),9 if lev<2 else 6); g.add(V,F,0,U); e=P[-1]; 
        if lev>=3 or r<.008: tips.append(e); return
        if lev>=2: tips.append(P[4])
        for _ in range(rng.integers(2,4)+(lev==0)): a=d+rng.normal(0,.55,3)*spread+[0,0,.10]; a/=np.linalg.norm(a); br(e if rng.random()<.7 else P[5],a,l*rng.uniform(.62,.85),r*.60,lev+1)
    br(np.zeros(3),np.array([.05,0,1.]),h*.36,h*.034,0); o=g.build(name+'_wood',[m_bark]); o.location=loc; T=np.array(tips); l=leaves(name+'_leaf',T,np.full(len(T),h*.115),count,m_leaf,seed,size); l.location=loc
    if fruit:
        gf=Geo()
        for i in range(fruit[1]): c=T[rng.integers(len(T))]+rng.normal(0,h*.06,3)-[0,0,h*.05]; r=.043*rng.uniform(.8,1.15); a=np.linspace(0,np.pi,14); t=np.linspace(0,2*np.pi,20,endpoint=False); X=np.stack([np.stack([c[0]+r*np.sin(a)*np.cos(q)*(1+.03*np.cos(6*q)),c[1]+r*np.sin(a)*np.sin(q)*(1+.03*np.cos(6*q)),c[2]+r*.95*np.cos(a)],1) for q in t]); V,F,U=grid(X,True); gf.add(V,F,0,U,rng.random()); X=np.stack([np.array([[.012*np.cos(q),.012*np.sin(q),-r*.92],[(.013+.006*(j%2))*np.cos(q),(.013+.006*(j%2))*np.sin(q),-r-.016]])+c for j,q in enumerate(np.linspace(0,2*np.pi,12,endpoint=False))]); V,F,U=grid(X,True); gf.add(V,F,0,U,.2)
        f=gf.build(name+'_fruit',[fruit[0]]); f.location=loc; return o,l,f
    return o,l
def pom_mat():
    m,n=mat('Pomegranate'); ob=n.coord('Object'); r=n.attr('rnd'); a=n.noise(22,ob,6,.65); c=n.mix(r,(.27,.006,.012,1),(.40,.022,.018,1)); c=n.mix(n.math('MULTIPLY',n.ramp(a,[(.50,0),(.75,1)]),.45),c,(.55,.20,.06,1)); [n.set(n.b,k,v) for k,v in{'Base Color':c,'Roughness':.34,'Coat Weight':.3,'Coat Roughness':.2,'Normal':n.bump(n.noise(260,ob,3),.2,.0008)}.items()]; return m
def flower(name,seed,mp,mc,ms,petals=6,r=.020,h=.26):
    rng=np.random.default_rng(seed); g=Geo()
    for q in range(5):
        b=rng.normal(0,.05,2); hh=h*rng.uniform(.6,1.15); L_=rng.normal(0,.04,2); u=np.linspace(0,1,6); X=np.stack([b[0]+L_[0]*u**2,b[1]+L_[1]*u**2,hh*u],1); V,F,U=tube(X,.0013,4); g.add(V,F,2,U,rng.random()*.5); c=X[-1]; tl=rng.normal(0,.35,2)
        for k in range(petals): a=2*np.pi*k/petals+q; e=np.array([math.cos(a),math.sin(a),.25+tl[0]*math.cos(a)+tl[1]*math.sin(a)]); s_=np.array([-math.sin(a),math.cos(a),0]); uu=np.linspace(0,1,5); w=r*.42*np.sin(np.pi*np.clip(uu,.08,.94))**.7; P=c+e*r*uu[:,None]+np.array([0,0,1])*(.25*r*uu**2)[:,None]; V,F,U=grid(np.stack([P-s_*w[:,None],P+s_*w[:,None]],1)); g.add(V,F,0,U,rng.random())
        t=np.linspace(0,2*np.pi,8,endpoint=False); V,F,U=grid(np.stack([c+np.stack([r*.22*np.cos(t)*f,r*.22*np.sin(t)*f,np.full(8,r*z)],1) for f,z in((1,.05),(.8,.22),(.05,.28))],1),True); g.add(V,F,1,U)
        for k in range(4): a=rng.uniform(0,6.28); z=hh*rng.uniform(.1,.6); P=np.array([b[0],b[1],z])+np.stack([np.cos(a)*.05*uu,np.sin(a)*.05*uu,.03*uu-.03*uu**2],1); s_=np.array([-math.sin(a),math.cos(a),0]); w=.004*np.sin(np.pi*np.clip(uu,.05,.97)); V,F,U=grid(np.stack([P-s_*w[:,None],P+s_*w[:,None]],1)); g.add(V,F,2,U,rng.random())
    return g.build(name,[mp,mc,ms])
def petal_mat(name,col):
    m,n=mat(name); r=n.attr('rnd'); c=n.mix(r,col+(1,),tuple(x*.65 for x in col)+(1,)); n.set(n.b,'Base Color',c); n.set(n.b,'Roughness',.6); tl=n.new('ShaderNodeBsdfTranslucent',i={0:c}); x=n.new('ShaderNodeMixShader',i={0:.5}); n.l.new(n.b.outputs[0],x.inputs[1]); n.l.new(tl.outputs[0],x.inputs[2]); n.l.new(x.outputs[0],n.out.inputs[0]); return m
def house(s,p,w,d,h,rot_,M_,rng,lit=.7):
    """flat-roofed stone house: the roof is the yard of the one above"""
    wall,roof,wood,blue,win,dark=M_; root=bpy.data.objects.new('H',None); s.collection.objects.link(root); root.location=p; root.rotation_euler=(0,0,rot_); P=[rbox('HB',(-w/2,-d/2,-2.5),(w/2,d/2,h),wall,.05,2),rbox('HR',(-w/2-.16,-d/2-.20,h),(w/2+.16,d/2+.1,h+.20),roof,.06,2)]
    for i in range(int(w/.45)): x=-w/2+.22+i*.45; V,F,U=tube(np.array([[x,-d/2-.32,h-.06],[x,-d/2+.3,h-.06]]),.055+rng.normal(0,.007),8); P.append(mesh('Beam',V,F,[wood]))
    n=max(1,int(w/1.7)); door=rng.integers(0,n)
    for i in range(n):
        x=-w/2+(i+.5)*w/n; 
        if i==door: P+=[rbox('DF',(x-.50,-d/2-.05,0),(x+.50,-d/2+.1,1.98),blue,.02,2),rbox('Door',(x-.42,-d/2-.07,.02),(x+.42,-d/2-.03,1.88),wood,.01,2)]; continue
        on=rng.random()<lit; P+=[rbox('WF',(x-.46,-d/2-.06,.80),(x+.46,-d/2+.1,1.86),blue,.02,2),rbox('Glass',(x-.38,-d/2-.075,.88),(x+.38,-d/2-.055,1.78),win if on else dark,.003,1),rbox('B1',(x-.016,-d/2-.09,.88),(x+.016,-d/2-.06,1.78),blue,.003,1),rbox('B2',(x-.38,-d/2-.09,1.38),(x+.38,-d/2-.06,1.41),blue,.003,1)]
    for q in P: q.parent=root
    return root
def dohol(m_skin,m_wood,m_rope,m_dec):
    """big wedding drum, axis along x, centred at origin"""
    g=Geo(); R_,W_=.285,.165; t=np.linspace(0,2*np.pi,72,endpoint=False); c=lambda x,r:np.stack([np.full(72,x),r*np.cos(t),r*np.sin(t)],1); V,F,U=grid(np.stack([c(x,r) for x,r in((-W_,R_*.985),(-W_*.5,R_*1.01),(0,R_*1.02),(W_*.5,R_*1.01),(W_,R_*.985))],1),True); g.add(V,F,1,U)
    for s_ in(-1,1):
        V,F,U=grid(np.stack([c(s_*(W_+o),R_*f) for f,o in((1.005,.0),(1.0,.008),(.97,.010),(.6,.007),(.2,.006),(.01,.006))],1),True); g.add(V,F,0,U*[1,1]); V,F,U=tube(c(s_*(W_-.022),R_*1.035),.014,10,True); g.add(V,F,1,U)
    n=20
    for i in range(n):
        a,b,cc=2*np.pi*i/n,2*np.pi*(i+.5)/n,2*np.pi*(i+1)/n; q=lambda x,a_:np.array([x,R_*1.045*math.cos(a_),R_*1.045*math.sin(a_)]); 
        for p1,p2 in((q(-W_+.02,a),q(W_-.02,b)),(q(W_-.02,b),q(-W_+.02,cc))): V,F,U=tube(np.linspace(p1,p2,5),.0042,6); g.add(V,F,2,U)
    for i in range(24): a=2*np.pi*i/24; p=np.array([0,R_*1.05*math.cos(a),R_*1.05*math.sin(a)]); V,F,U=tube(np.array([p,p*1.02+[0,0,-.02],p*1.02+[0,0,-.055]]),[.004,.009,.006],6); g.add(V,F,3,U,(i%4)/4)
    return g.build('Dohol',[m_skin,m_wood,m_rope,m_dec])
def stick(m,L_=.42,r=.012,bend_=.05):
    u=np.linspace(0,1,12); V,F,U=tube(np.stack([u*0,bend_*np.sin(np.pi*u),-.08+L_*u],1),r*np.interp(u,[0,.1,.85,1],[.9,1,1.1,1.7 if r>.01 else .5]),10); return mesh('Stick',V,F,[m],uv=U)
def zurna(m,mb,p,ax):
    """conical shawm from the mouth, in head rest space"""
    ax=ax/np.linalg.norm(ax); q=Vector(ax).to_track_quat('Z','Y').to_matrix(); u=np.array([0,.02,.022,.05,.30,.36,.385,.39]); r=np.array([.0035,.004,.011,.0095,.0125,.024,.036,.034]); V,F,U=tube(np.stack([u*0,u*0,u],1),r,18); g=Geo(); g.add(V,F,0,U)
    for k in range(7): t=np.linspace(0,2*np.pi,10,endpoint=False); z=.09+k*.026; V,F,U=tube(np.stack([.0035*np.cos(t),np.full(10,-.0108-.0004*k),z+.0035*np.sin(t)],1),.0012,5,True); g.add(V,F,1,U)
    for z in(.022,.055,.30): t=np.linspace(0,2*np.pi,20,endpoint=False); V,F,U=tube(np.stack([.0125*np.cos(t),.0125*np.sin(t),np.full(20,z)],1),.0022,6,True); g.add(V,F,1,U)
    o=g.build('Zurna',[m,mb]); V=np.array([v.co[:] for v in o.data.vertices]); V=V@np.array(q).T+p; o.data.vertices.foreach_set('co',V.astype(np.float32).ravel()); return o
def follow(o,mats_,F0=0):
    """keyframe an object with a list of 4x4 matrices"""
    o.rotation_mode='QUATERNION'; pq=None
    for i,M in enumerate(mats_):
        l,q,_=Matrix(M).decompose(); q=-q if pq is not None and pq.dot(q)<0 else q; pq=q; o.location=l; o.rotation_quaternion=q; o.keyframe_insert('location',frame=F0+i); o.keyframe_insert('rotation_quaternion',frame=F0+i)
def kilim_obj(name,w,l,loc,rot_,m,seed=0,amp=.006):
    rng=np.random.default_rng(seed); X,Y=np.meshgrid(np.linspace(-w/2,w/2,60),np.linspace(-l/2,l/2,90),indexing='ij'); Z=.012+amp*fbm(X*2.2+seed,Y*2.2,3,seed); V,F,_=grid(np.stack([X,Y,Z],-1)); U=np.stack([V[F][...,0]/w+.5,V[F][...,1]/l+.5],-1); o=mesh(name,V,F,[m],uv=U.reshape(-1,2)); sd=o.modifiers.new('T','SOLIDIFY'); sd.thickness=.007; o.location=loc; o.rotation_euler=(0,0,rot_); g=Geo()
    for e in(-1,1):
        for x in np.linspace(-w/2,w/2,int(w/.018)): u=np.linspace(0,1,4); V,F,U=tube(np.stack([x+rng.normal(0,.006)*u,e*(l/2+.075*u),.010-.006*u+.002*rng.normal()*u],1),.0022,4); g.add(V,F,0,U,rng.random())
    f=g.build(name+'_fr',[bpy.data.materials.get('Fringe') or fringe_mat()]); f.parent=o; return o
def fringe_mat(): m,n=mat('Fringe'); n.set(n.b,'Base Color',(.62,.54,.40,1)); n.set(n.b,'Roughness',.9); return m
def kilim_tex(name='KilimTex'):
    m,n=mat(name); M=n.math; uv=n.coord('UV'); t=n.new('ShaderNodeTexImage',i={'Vector':uv}); t.image=bpy.data.images.load(os.path.join(ROOT,'assets/tex/kilim.png'),check_existing=True); t.interpolation='Linear'; ob=n.coord('Object'); sp=n.new('ShaderNodeSeparateXYZ',i={0:ob}); w=M('MULTIPLY',M('SINE',M('MULTIPLY',sp.outputs[0],1500.)),M('SINE',M('MULTIPLY',sp.outputs[1],2400.))); f=n.noise(420,ob,4,.75); at=M('MINIMUM',1.,M('DIVIDE',1.1,n.new('ShaderNodeCameraData').outputs['View Distance'])); c=n.mix(M('MULTIPLY',f,.35),t.outputs[0],(.05,.035,.025,1)); c=n.mix(M('MULTIPLY',n.ramp(n.noise(5,ob,5),[(.4,0),(.7,1)]),.22),c,(.32,.26,.20,1))
    for k,v in{'Base Color':c,'Roughness':.95,'Sheen Weight':.06,'Specular IOR Level':.06,'Normal':n.bump(M('MULTIPLY',M('ADD',w,f),at),.8,.0016)}.items(): n.set(n.b,k,v)
    return m
def lantern(s,loc,mm,gl,fl,sc=1.):
    prof=[(0,0),(.055,0),(.060,.012),(.040,.026),(.044,.034)]; a=np.linspace(0,2*np.pi,8,endpoint=False); g=Geo(); L_=lambda pts:grid(np.stack([np.stack([np.array(pts)[:,0]*math.cos(t),np.array(pts)[:,0]*math.sin(t),np.array(pts)[:,1]],1) for t in a]),True); V,F,U=L_(prof); g.add(V,F,0,U); V,F,U=L_([(.050,.175),(.058,.185),(.030,.215),(.010,.232),(.012,.245),(0,.25)]); g.add(V,F,0,U); V,F,U=L_([(.043,.034),(.050,.10),(.048,.176)]); g.add(V,F,1,U); V,F,U=L_([(0,.04),(.007,.052),(.010,.068),(.004,.095),(0,.108)]); g.add(V,F,2,U)
    for t in a[::2]: V,F,U=tube(np.array([[.047*math.cos(t),.047*math.sin(t),.03],[.054*math.cos(t),.054*math.sin(t),.10],[.050*math.cos(t),.050*math.sin(t),.18]]),.0030,5); g.add(V,F,0,U)
    t=np.linspace(0,np.pi,14); V,F,U=tube(np.stack([.05*np.cos(t),t*0,.235+.075*np.sin(t)],1),.0026,5); g.add(V,F,0,U); o=g.build('Lantern',[mm,gl,fl]); o.location=loc; o.scale=(sc,)*3; return o

def slope_village(s,rng,sx,X0,X1,Y0,Y1,zb,rise,rows,y_row,dy,x_in,x_out,face,tag,lit,win,roofs=.33,ntree=120,trees=None,spread=2.2):
    """a hillside across the valley (mirrored by sx) with stepped stone houses whose roofs are the yards above"""
    x=np.linspace(X0,X1,150); y=np.linspace(Y0,Y1,130); X,Y=np.meshgrid(x,y,indexing='ij'); W_=X1-X0; env=lambda X:.35+.65*smooth(X,X0,X0+W_*.25)*(1-.55*smooth(X,X1-W_*.33,X1)); zf=lambda X,Y:zb+(Y-Y0)*rise*env(X)+2.2*fbm(X*.05,Y*.05,5,51); G_=np.stack([sx*X,Y,zf(X,Y)+.25*fbm(X*.6,Y*.6,4,9)],-1); V,F,_=grid(G_); mesh('Slope'+tag,V,F if sx>0 else F[:,::-1],[soil_mat('SlopeM'+tag,(.115,.095,.055),(.25,.205,.125),.4)])
    M_=(drystone_mat('DryS'+tag),plaster_mat('Roof'+tag,(.33,.255,.175),1.2,.7),wood_mat('Beam'+tag,(.05,.03,.018),(.16,.10,.06),1,1.2,.75),wood_mat('Blue'+tag,(.012,.060,.105),(.045,.16,.24),2,1.5,.6),emis('Win'+tag,(1,.50,.18,1),win),metal_mat('Dark'+tag,(.05,.06,.08),.15,.1)); M_[4].cycles.emission_sampling='NONE'
    for row in range(rows):
        yr=y_row+row*dy; m=(rows-1)/2; xx=x_in+rng.uniform(0,3)+abs(row-m)*spread
        while xx<x_out-abs(row-m)*spread*1.3:
            w=rng.uniform(4.2,7.0)
            if rng.random()<.90: house(s,(sx*(xx+w/2),yr+rng.uniform(-.5,.5),float(zf(np.array(xx+w/2),np.array(yr)))+.1),w,rng.uniform(3.6,4.6),rng.uniform(2.4,2.75),face+rng.normal(0,.07),M_,rng,lit)
            xx+=w+rng.uniform(.1,1.3)
    for i in range(ntree): xx,yy=rng.uniform(X0+4,X1-5),rng.uniform(Y0+4,Y1-5); inst(s,trees[rng.integers(len(trees))],(sx*xx,yy,float(zf(np.array(xx),np.array(yy)))-.4),(0,0,rng.uniform(0,6)),rng.uniform(.6,1.1),'vt')
