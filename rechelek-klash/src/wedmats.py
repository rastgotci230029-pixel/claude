"""Wedding materials: satin + gold thread embroidery, sheer sequined robe, velvet, gold, hair, eyes, printed sash, jamana."""
from outdoor import *
TX=os.path.join(ROOT,'assets/tex/')
def img(n,path,vec,interp='Cubic',cs=None): 
    t=n.new('ShaderNodeTexImage',i={'Vector':vec}); t.image=bpy.data.images.load(path,check_existing=True); t.interpolation=interp
    if cs: t.image.colorspace_settings.name=cs
    return t
def far(n,d): return n.math('MINIMUM',1.,n.math('DIVIDE',d,n.new('ShaderNodeCameraData').outputs['View Distance']))
GOLD=(.86,.52,.17)
def satin(name,col,gold=GOLD,tile=.42,hem=.98,hemh=.30,dens=.85,seq=.5):
    """satin skirt: field embroidery + tall gold hem border + scattered sequins. UV metres (v from waist down)."""
    m,n=mat(name); M=n.math; uv=n.coord('UV'); sp=n.new('ShaderNodeSeparateXYZ',i={0:uv}); u,v=sp.outputs[0],sp.outputs[1]
    f=img(n,TX+'floral_gold.png',n.map(uv,(1/tile,1/tile,1)),cs='Non-Color').outputs[0]; hv=M('DIVIDE',M('SUBTRACT',hem,v),hemh); hv=n.new('ShaderNodeCombineXYZ',i={0:M('MULTIPLY',u,1/(hemh*2)),1:hv}).outputs[0]; b=img(n,TX+'border_gold.png',hv,cs='Non-Color').outputs[0]; ib=M('GREATER_THAN',v,hem-hemh); g=n.mix(ib,f,b); g=M('MULTIPLY',g,dens)
    vo=n.voro(260,uv,rnd=.8); vc=n.new('ShaderNodeSeparateXYZ',i={0:n.voro(260,uv,out='Color',rnd=.8)}); sq=M('MULTIPLY',n.ramp(vo,[(.20,1),(.28,0)]),M('GREATER_THAN',vc.outputs[0],1-.30*seq)); fold=n.noise(5,uv,3); base=n.mix(fold,tuple(x*.62 for x in col)+(1,),col+(1,)); th=M('SINE',M('MULTIPLY',M('ADD',u,v),5200.)); gk=n.ramp(g,[(.25,0),(.45,1)]); mk=M('MAXIMUM',gk,sq); c=n.mix(gk,base,n.mix(g,tuple(x*.45 for x in gold)+(1,),gold+(1,))); c=n.mix(sq,c,(.95,.80,.52,1))
    geo=n.new('ShaderNodeNewGeometry'); jt=n.new('ShaderNodeVectorMath',operation='SCALE',i={0:n.new('ShaderNodeVectorMath',operation='SUBTRACT',i={0:n.voro(260,uv,out='Color',rnd=.8),1:(.5,.5,.5)}).outputs[0],'Scale':M('MULTIPLY',sq,1.1)}).outputs[0]; bp_=n.bump(M('ADD',M('MULTIPLY',g,1.),M('MULTIPLY',M('MULTIPLY',th,gk),M('MULTIPLY',.12,far(n,1.)))),.8,.0014); nn=n.new('ShaderNodeVectorMath',operation='NORMALIZE',i={0:n.new('ShaderNodeVectorMath',operation='ADD',i={0:bp_,1:jt}).outputs[0]}).outputs[0]
    for k,vv in{'Base Color':c,'Metallic':M('MULTIPLY',mk,.92),'Roughness':n.mix(gk,(.40,.40,.40,1),(.30,.30,.30,1)),'Sheen Weight':.25,'Anisotropic':.4,'Specular IOR Level':.55,'Normal':nn}.items(): n.set(n.b,k,vv)
    return m
def sheer(name,col,gold=GOLD,alpha=.22,hem=.98,hemh=.17,tile=.60,edge=True):
    """tulle: mostly transparent, with gold thread flowers, sequins and a solid gold edging"""
    m,n=mat(name); M=n.math; uv=n.coord('UV'); sp=n.new('ShaderNodeSeparateXYZ',i={0:uv}); u,v=sp.outputs[0],sp.outputs[1]; f=img(n,TX+'floral_gold.png',n.map(uv,(1/tile,1/tile,1),(0,0,.3)),cs='Non-Color').outputs[0]; hv=n.new('ShaderNodeCombineXYZ',i={0:M('MULTIPLY',u,1/(hemh*2)),1:M('DIVIDE',M('SUBTRACT',hem,v),hemh)}).outputs[0]; b=img(n,TX+'border_gold.png',hv,cs='Non-Color').outputs[0]; ib=M('GREATER_THAN',v,hem-hemh) if edge else 0.; g=n.mix(ib,f,b) if edge else f; gk=n.ramp(g,[(.25,0),(.45,1)])
    vo=n.voro(330,uv,rnd=.7); vc=n.new('ShaderNodeSeparateXYZ',i={0:n.voro(330,uv,out='Color',rnd=.7)}); sq=M('MULTIPLY',n.ramp(vo,[(.22,1),(.30,0)]),M('GREATER_THAN',vc.outputs[0],.80)); mk=M('MAXIMUM',gk,sq); lw=n.new('ShaderNodeLayerWeight',i={0:.35}).outputs[1]; a=M('MAXIMUM',M('ADD',alpha,M('MULTIPLY',lw,.32)),M('MULTIPLY',mk,.95),True)
    c=n.mix(gk,col+(1,),gold+(1,)); c=n.mix(sq,c,(1,.88,.62,1)); geo=n.new('ShaderNodeNewGeometry'); jt=n.new('ShaderNodeVectorMath',operation='SCALE',i={0:n.new('ShaderNodeVectorMath',operation='SUBTRACT',i={0:n.voro(330,uv,out='Color',rnd=.7),1:(.5,.5,.5)}).outputs[0],'Scale':M('MULTIPLY',sq,1.2)}).outputs[0]; nn=n.new('ShaderNodeVectorMath',operation='NORMALIZE',i={0:n.new('ShaderNodeVectorMath',operation='ADD',i={0:geo.outputs['Normal'],1:jt}).outputs[0]}).outputs[0]
    for k,vv in{'Base Color':c,'Metallic':M('MULTIPLY',mk,.9),'Roughness':.36,'Sheen Weight':.5,'Normal':nn}.items(): n.set(n.b,k,vv)
    tl=n.new('ShaderNodeBsdfTranslucent',i={0:c}); mx=n.new('ShaderNodeMixShader',i={0:M('MULTIPLY',.55,M('SUBTRACT',1,mk))}); n.l.new(n.b.outputs[0],mx.inputs[1]); n.l.new(tl.outputs[0],mx.inputs[2]); tr=n.new('ShaderNodeBsdfTransparent'); x=n.new('ShaderNodeMixShader',i={0:a}); n.l.new(tr.outputs[0],x.inputs[1]); n.l.new(mx.outputs[0],x.inputs[2]); n.l.new(x.outputs[0],n.out.inputs[0]); return m
def bodice(name,col,sheercol,gold=GOLD):
    """velvet bodice with dense gold work (back panel, waist, neckline); sheer sequined sleeves"""
    m,n=mat(name); M=n.math; uv=n.coord('UV'); r=n.attr('rest','Vector'); arm=n.attr('arm'); sp=n.new('ShaderNodeSeparateXYZ',i={0:r}); x,z=sp.outputs[0],sp.outputs[2]; f=img(n,TX+'floral_gold.png',n.map(uv,(1/.20,1/.20,1)),cs='Non-Color').outputs[0]; pv=n.new('ShaderNodeCombineXYZ',i={0:M('MULTIPLY',z,1/.20),1:M('ADD',.5,M('DIVIDE',x,.115))}).outputs[0]; pan=img(n,TX+'border_gold.png',pv,cs='Non-Color').outputs[0]; ip=M('LESS_THAN',M('ABSOLUTE',x),.056); g=n.mix(ip,M('MULTIPLY',f,.9),pan); g=n.mix(arm,g,img(n,TX+'floral_gold.png',n.map(uv,(1/.30,1/.30,1)),cs='Non-Color').outputs[0]); gk=n.ramp(g,[(.22,0),(.42,1)])
    vo=n.voro(420,uv,rnd=.6); vc=n.new('ShaderNodeSeparateXYZ',i={0:n.voro(420,uv,out='Color',rnd=.6)}); sq=M('MULTIPLY',n.ramp(vo,[(.22,1),(.30,0)]),M('GREATER_THAN',vc.outputs[0],.72)); mk=M('MAXIMUM',gk,sq); c=n.mix(arm,col+(1,),sheercol+(1,)); c=n.mix(gk,c,gold+(1,)); c=n.mix(sq,c,(1,.86,.58,1)); a=n.mix(arm,1.,M('MAXIMUM',.42,mk)); jt=n.new('ShaderNodeVectorMath',operation='SCALE',i={0:n.new('ShaderNodeVectorMath',operation='SUBTRACT',i={0:n.voro(420,uv,out='Color',rnd=.6),1:(.5,.5,.5)}).outputs[0],'Scale':sq}).outputs[0]; nn=n.new('ShaderNodeVectorMath',operation='NORMALIZE',i={0:n.new('ShaderNodeVectorMath',operation='ADD',i={0:n.bump(g,.8,.0012),1:jt}).outputs[0]}).outputs[0]
    for k,vv in{'Base Color':c,'Metallic':M('MULTIPLY',mk,.9),'Roughness':n.mix(gk,(.62,.62,.62,1),(.32,.32,.32,1)),'Sheen Weight':n.mix(mk,(.9,.9,.9,1),(0,0,0,1)),'Sheen Roughness':.3,'Normal':nn,'Alpha':a}.items(): n.set(n.b,k,vv)
    return m
def gold_mat(name='Gold',col=(.95,.60,.20)):
    m,n=mat(name); ob=n.coord('Object'); f=n.noise(420,ob,4,.65); g=n.noise(60,ob,3); c=n.mix(n.math('MULTIPLY',n.ramp(f,[(.5,0),(.75,1)]),.35),col+(1,),(.42,.20,.05,1))
    for k,v in{'Base Color':c,'Metallic':1.,'Roughness':n.ramp(g,[(.3,.17),(.7,.33)]),'Normal':n.bump(f,.30,.0005)}.items(): n.set(n.b,k,v)
    return m
def velvet(name,col):
    m,n=mat(name); [n.set(n.b,k,v) for k,v in{'Base Color':col+(1,),'Roughness':.8,'Sheen Weight':1.,'Sheen Roughness':.3}.items()]; return m
def hair_mat(name='Hair',a=(.012,.007,.005),b=(.050,.024,.012)):
    m,n=mat(name); M=n.math; uv=n.coord('UV'); sp=n.new('ShaderNodeSeparateXYZ',i={0:uv}); c=n.mix(sp.outputs[0],a+(1,),b+(1,)); c=n.mix(M('MULTIPLY',sp.outputs[1],.4),c,(.09,.045,.02,1)); tn=n.new('ShaderNodeTangent'); tn.direction_type='UV_MAP'
    for k,v in{'Base Color':c,'Roughness':.34,'Anisotropic':.85,'Anisotropic Rotation':.25,'Specular IOR Level':.7,'Specular Tint':(1,.80,.6,1),'Coat Weight':.15,'Coat Roughness':.25}.items(): n.set(n.b,k,v)
    t=n.new('ShaderNodeBsdfTranslucent',i={0:(.20,.085,.03,1)}); x=n.new('ShaderNodeMixShader',i={0:.22}); n.l.new(n.b.outputs[0],x.inputs[1]); n.l.new(t.outputs[0],x.inputs[2]); n.l.new(x.outputs[0],n.out.inputs[0]); return m
def alpha_mat(name,tex,tint=(1,1,1),rough=.55):
    m,n=mat(name); t=img(n,A+tex,n.coord('UV')); c=n.mix(1.,t.outputs[0],tint+(1,),'MULTIPLY'); n.set(n.b,'Base Color',c); n.set(n.b,'Alpha',t.outputs[1]); n.set(n.b,'Roughness',rough); return m
def eye_mat():
    m,n=mat('Eyes'); t=img(n,A+'eyes_darkbrown.png',n.coord('UV')); n.set(n.b,'Base Color',t.outputs[0]); n.set(n.b,'Roughness',.12); n.set(n.b,'Coat Weight',.8); n.set(n.b,'Coat Roughness',.03); return m
def sash_tex(name,tint=(1,1,1),scale=.26):
    m,n=mat(name); M=n.math; uv=n.coord('UV'); t=img(n,TX+'sash_print.png',n.map(uv,(1/scale,1/scale,1))); c=n.mix(1.,t.outputs[0],tint+(1,),'MULTIPLY'); fo=n.noise(1.,n.map(uv,(9,95,1)),5,.6); c=n.mix(M('MULTIPLY',n.ramp(fo,[(.32,1),(.55,0)]),.6),c,(.06,.035,.02,1)); 
    for k,v in{'Base Color':c,'Roughness':.82,'Sheen Weight':.3,'Specular IOR Level':.2,'Normal':n.bump(fo,.85,.006)}.items(): n.set(n.b,k,v)
    return m
def jamana_mat(name,scale=.13,dark=(.020,.018,.020),light=(.72,.69,.63)):
    m,n=mat(name); M=n.math; uv=n.coord('UV'); t=img(n,TX+'jamana.png',n.map(uv,(1/scale,1/scale,1),(0,0,.25)),cs='Non-Color'); fo=n.noise(1.,n.map(uv,(12,80,1)),5,.6); c=n.mix(t.outputs[0],dark+(1,),light+(1,)); c=n.mix(M('MULTIPLY',n.ramp(fo,[(.32,1),(.55,0)]),.45),c,(.10,.085,.07,1),'MULTIPLY')
    for k,v in{'Base Color':c,'Roughness':.86,'Sheen Weight':.3,'Specular IOR Level':.2,'Normal':n.bump(fo,.8,.007)}.items(): n.set(n.b,k,v)
    return m
def choxa_mat(name,a,b,c,pitch,zn,zw):
    """shal jacket: open V over a white shirt, piped edge, centre-back and yoke seams (masks in rest space)"""
    m=shal_mat(name,a,b,c,pitch); n=NT(m.node_tree); M=n.math; n.b=[q for q in n.n if q.type=='BSDF_PRINCIPLED'][0]; r=n.attr('rest','Vector'); sp=n.new('ShaderNodeSeparateXYZ',i={0:r}); x,y,z=sp.outputs; ax=M('ABSOLUTE',x); t=M('DIVIDE',M('SUBTRACT',z,zw),zn-zw); w=M('MULTIPLY',M('MAXIMUM',t,0.),.088); fr=M('LESS_THAN',y,-.03); d=M('SUBTRACT',ax,w); V=M('MULTIPLY',M('LESS_THAN',d,0.),fr); pipe=M('MULTIPLY',M('MULTIPLY',M('GREATER_THAN',d,0.),M('LESS_THAN',d,.007)),fr); cb=M('MULTIPLY',M('LESS_THAN',ax,.0016),M('GREATER_THAN',y,.02)); yk=M('LESS_THAN',M('ABSOLUTE',M('SUBTRACT',z,zn-.115)),.0015); sm=M('MAXIMUM',cb,yk); old=n.b.inputs['Base Color'].links[0].from_socket; pl=n.ramp(M('FRACT',M('MULTIPLY',x,60.)),[(0,.72),(.12,1),(.9,1),(1,.72)]); c_=n.mix(M('MULTIPLY',sm,.75),old,(.008,.007,.007,1)); c_=n.mix(pipe,c_,(.012,.010,.010,1)); c_=n.mix(V,c_,n.mix(pl,(.42,.41,.39,1),(.76,.75,.72,1))); n.set(n.b,'Base Color',c_); n.set(n.b,'Alpha',M('SUBTRACT',1.,n.attr('cut'))); return m
def shirt_mat(name='Shirt'):
    m,n=mat(name); [n.set(n.b,k,v) for k,v in{'Base Color':(.78,.77,.74,1),'Roughness':.7,'Sheen Weight':.2}.items()]; return m
PAL={ # satin, sheer robe, velvet, veil
 'burgundy':((.30,.010,.028),(.62,.055,.10),(.13,.006,.016)),'emerald':((.008,.125,.070),(.03,.36,.21),(.004,.055,.034)),'champagne':((.58,.40,.19),(.88,.68,.36),(.20,.070,.020)),'rose':((.60,.155,.19),(.92,.36,.38),(.28,.030,.055)),'royal':((.010,.040,.27),(.05,.16,.62),(.006,.018,.12)),'violet':((.13,.012,.20),(.36,.08,.50),(.055,.006,.095)),'teal':((.006,.13,.16),(.04,.40,.44),(.004,.05,.07)),'orange':((.62,.13,.012),(.95,.33,.06),(.22,.035,.006)),'bride':((.60,.55,.47),(.93,.88,.78),(.42,.012,.022))}
def shared():
    return dict(gold=gold_mat(),hair=hair_mat(),eyes=eye_mat(),brows=alpha_mat('Brows','eyebrows_eyebrow001.png',(.35,.25,.2)),lashes=alpha_mat('Lashes','eyelashes_eyelashes02.png',(.2,.15,.12)),shair=alpha_mat('ShortHair','hair_short02.png',(.35,.27,.22)),stache=hair_mat('Stache',(.010,.007,.006),(.035,.022,.015)),shirt=shirt_mat(),sock=sock_mat('Sock',(.20,.165,.125)),none=None)
def woman(c,sh,veilc=None):
    sat,she,vel=PAL[c]; d=dict(sh); d.update(dress=satin('Satin_'+c,sat),sheer=sheer('Sheer_'+c,she),sheer2=sheer('Faq_'+c,she,hem=.66,hemh=.10,tile=.34),bodice=bodice('Bodice_'+c,vel,she),velvet=velvet('Vel_'+c,vel)); d['veil']=sheer('Veil_'+c,veilc or she,alpha=.26,hem=.76,hemh=.11,tile=.36); return d
MENC=[((.060,.040,.028),(.115,.082,.058),(.030,.020,.014)),((.020,.026,.045),(.055,.066,.10),(.010,.013,.022)),((.045,.043,.042),(.10,.097,.093),(.020,.019,.019)),((.13,.092,.058),(.23,.175,.115),(.065,.046,.030)),((.045,.052,.032),(.095,.105,.070),(.022,.026,.016)),((.075,.030,.022),(.15,.075,.056),(.035,.014,.011))]
def man(i,sh,k=None):
    d=dict(sh); a,b,c=MENC[i%6]; d.update(shal=shal_mat(f'Shal{i}',a,b,c,.0068),choxa=choxa_mat(f'Choxa{i}',a,b,c,.0068,1.47,1.02),sash=sash_tex(f'Sash{i}',[(1,1,1),(.75,.95,.85),(1,.80,.72),(.88,.82,1.),(1,.92,.70),(.70,.80,.95)][i%6]),turban=jamana_mat(f'Jam{i}') if i%3!=2 else wrap_mat(f'Wrap{i}',(.045,.038,.040),(.012,.011,.013),.05),dasmal=sheer('Dasmal',(.85,.05,.05),alpha=.8,hem=.3,hemh=.06,tile=.16)); d['brows']=alpha_mat(f'BrowsM{i}','eyebrows_eyebrow006.png',(.3,.22,.18)) if f'BrowsM{i}' not in bpy.data.materials else bpy.data.materials[f'BrowsM{i}']; return d
