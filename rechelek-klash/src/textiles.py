"""Original textile artwork drawn in code: gold embroidery, hem borders, sash print, jamana net, Kurdish kilim."""
import numpy as np, math, os
from PIL import Image, ImageDraw, ImageFilter
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); T=R+'/assets/tex/'
class Pen:
    """tileable supersampled drawing"""
    def __init__(s,w,h,ss=2,mode='L',bg=0): s.w,s.h,s.ss=w*ss,h*ss,ss; s.im=Image.new(mode,(s.w,s.h),bg); s.d=ImageDraw.Draw(s.im)
    def poly(s,P,c):
        P=np.asarray(P)*s.ss
        for dx in(-s.w,0,s.w):
            for dy in(-s.h,0,s.h):
                Q=P+[dx,dy]
                if Q[:,0].max()<0 or Q[:,1].max()<0 or Q[:,0].min()>s.w or Q[:,1].min()>s.h: continue
                s.d.polygon([tuple(q) for q in Q],fill=c)
    def line(s,P,w,c):
        P=np.asarray(P,float); d=np.gradient(P,axis=0); n=np.stack([-d[:,1],d[:,0]],1); n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-9; w=np.broadcast_to(w,(len(P),))[:,None]/2; s.poly(np.vstack([P+n*w,(P-n*w)[::-1]]),c)
    def done(s,blur=0): im=s.im.resize((s.w//s.ss,s.h//s.ss),Image.LANCZOS); return im.filter(ImageFilter.GaussianBlur(blur)) if blur else im
def petal(c,a,r0,r1,w,k=22,tip=.8):
    u=np.linspace(0,1,k); r=r0+(r1-r0)*u; o=w*np.sin(np.pi*u**tip)**.8; e=np.array([math.cos(a),math.sin(a)]); n=np.array([-e[1],e[0]]); return np.vstack([c+e*r[:,None]+n*o[:,None],(c+e*r[:,None]-n*o[:,None])[::-1]])
def rosette(p,c,r,n=8,col=(255,170,235),rot=0.):
    c=np.array(c,float)
    for k in range(n): a=rot+2*np.pi*k/n; p.poly(petal(c,a,r*.22,r,r*.26),col[0]); p.poly(petal(c,a,r*.34,r*.80,r*.10),col[1])
    for k in range(n): a=rot+2*np.pi*(k+.5)/n; p.poly(petal(c,a,r*.5,r*.86,r*.09),col[2])
    t=np.linspace(0,2*np.pi,30); p.poly(c+np.stack([np.cos(t),np.sin(t)],1)*r*.24,col[2]); p.poly(c+np.stack([np.cos(t),np.sin(t)],1)*r*.13,col[1])
def leaf(p,c,a,l,w,col=(225,120)):
    c=np.array(c,float); p.poly(petal(c,a,0,l,w,tip=.7),col[0]); e=np.array([math.cos(a),math.sin(a)]); p.line(np.array([c+e*l*.08,c+e*l*.5,c+e*l*.9]),[w*.3,w*.22,w*.05],col[1])
def scroll(p,c,a,s,turn=1,w=5,col=230,lv=(225,120),leaves=5):
    u=np.linspace(0,1,70); th=a+turn*(u*4.6); r=s*(1-u)**.75; P=np.array(c)+np.cumsum(np.stack([np.cos(th),np.sin(th)],1)*(r/70*3.0)[:,None],0); p.line(P,w*(1-.65*u),col)
    for k in range(leaves): i=int(6+k*56/leaves); leaf(p,P[i],th[i]+turn*(-1.0 if k%2 else 1.15),s*.30*(1-.5*u[i]),s*.075*(1-.4*u[i]),lv)
    return P[-1]
def botteh(p,c,s,flip=1,col=(240,120,200)):
    u=np.linspace(0,2*np.pi,80); x=np.sin(u)*(.42+.16*np.cos(u)); y=-np.cos(u)*.72; x=x+flip*.30*np.clip(-y-.15,0,1)**1.6; P=lambda k:np.array(c)+np.stack([x*k,y*k],1)*s; p.poly(P(1),col[0]); p.poly(P(.80),col[1]); p.poly(P(.66),col[0]); rosette(p,(c[0]-flip*.0,c[1]+.18*s),s*.30,8,(col[2],col[1],col[0]))
def floral(n=2048):
    """all-over gold embroidery field; value = thread density/height"""
    p=Pen(n,n,2); g=n/4
    for i in range(4):
        for j in range(4):
            c=((i+.5*(j%2))*g+g/2,j*g+g/2)
            if (i+j)%2==0: 
                rosette(p,c,g*.23,10)
                for k in range(4): a=k*np.pi/2+np.pi/4; q=(c[0]+math.cos(a)*g*.25,c[1]+math.sin(a)*g*.25); scroll(p,q,a-.7,g*.20,1 if k%2 else -1,7)
            else:
                botteh(p,c,g*.26,1 if j%2 else -1)
                for k in range(2): q=(c[0]+(k*2-1)*g*.20,c[1]+g*.02); scroll(p,q,(0 if k else np.pi)-.5*(k*2-1),g*.17,(k*2-1),6)
    for i in range(16):
        for j in range(16): c=((i+.5)*n/16,(j+.5)*n/16); (rosette(p,c,n*.0135,6,(225,120,235)) if (i*3+j*5)%4<2 and (i%4,j%4) not in((1,1),(1,2),(2,1),(2,2)) else [leaf(p,c,a+i,n*.020,n*.0055) for a in(0,2.1,4.2)])
    p.done().save(T+'floral_gold.png')
def border(w=2048,h=1024):
    """hem / panel border: stacked bands, big flowers, zigzag and coin row (v: 0 bottom hem -> 1 top)"""
    p=Pen(w,h,2); n=8; g=w/n; L=lambda y,t,c:p.poly([(-9,y-t),(w+9,y-t),(w+9,y+t),(-9,y+t)],c)
    for y,t in((h*.965,h*.016),(h*.70,h*.010),(h*.665,h*.006),(h*.30,h*.009),(h*.27,h*.005)): L(y,t,250)
    for i in range(n*4): x=i*g/4; p.poly([(x,h*.935),(x+g/8,h*.885),(x+g/4,h*.935)],235)
    for i in range(n*3): c=(i*g/3+g/6,h*.845); t=np.linspace(0,2*np.pi,24); p.poly(np.array(c)+np.stack([np.cos(t),np.sin(t)],1)*h*.024,250); p.poly(np.array(c)+np.stack([np.cos(t),np.sin(t)],1)*h*.013,120)
    L(h*.80,h*.006,245)
    for i in range(n):
        x=i*g+g/2; rosette(p,(x,h*.485),g*.36,12,rot=.1)
        for sg in(-1,1): scroll(p,(x+sg*g*.36,h*.485),(0 if sg>0 else np.pi)-1.0*sg,g*.30,sg,8); scroll(p,(x+sg*g*.36,h*.485),(0 if sg>0 else np.pi)+1.0*sg,g*.30,-sg,8)
    for i in range(n*2):
        x=i*g/2+g/4; botteh(p,(x,h*.155),h*.105,1 if i%2 else -1)
        for k in range(3): leaf(p,(x+g/4,h*(.235-.0*k)),-np.pi/2+(k-1)*.55,h*.10,h*.020)
    p.done().save(T+'border_gold.png')
def sashprint(n=1024):
    """cream / maroon / gold printed sash cloth"""
    p=Pen(n,n,2,'RGB',(196,168,118)); g=n/4; mar,gold,ink,ol=(112,22,26),(214,158,62),(38,26,30),(74,84,44)
    for i in range(4):
        for j in range(4):
            c=((i+.5*(j%2))*g+g/2,j*g+g/2); (rosette(p,c,g*.40,9,(mar,gold,ink)) if (i+j)%2==0 else botteh(p,c,g*.46,1 if j%2 else -1,(mar,(206,180,132),ink)))
            for k in range(4): a=k*np.pi/2+.4; leaf(p,(c[0]+math.cos(a)*g*.34,c[1]+math.sin(a)*g*.34),a,g*.17,g*.045,(ol,(150,150,90)))
    for j in range(8): y=j*n/8; p.poly([(-5,y-3),(n+5,y-3),(n+5,y+3),(-5,y+3)],mar)
    p.done().save(T+'sash_print.png')
def jamana(n=1024):
    """black-and-white jamana: fishnet lattice with knots, dog-tooth stripe"""
    p=Pen(n,n,2,'L',238); m=16; g=n/m
    for i in range(m):
        for j in range(m):
            x,y=(i+.5*(j%2))*g+g/2,j*g+g/2; k=.50
            for a in range(4): s1,s2=((1,1),(1,-1),(-1,1),(-1,-1))[a]; q=np.array([(x,y),(x+s1*g*k*.5,y+s2*g*k)]); p.line(q,g*.17,18)
            p.poly([(x-g*.30,y),(x,y-g*.34),(x+g*.30,y),(x,y+g*.34)],14)
    a=np.asarray(p.done()).astype(float); yy=np.arange(n); band=(yy%512<74); 
    for y in yy[band]:
        q=(y%512)/74; a[y]=np.where(((np.arange(n)//14+int(q*5))%2)==0,20,236) if q<.8 else 20
    Image.fromarray(a.astype(np.uint8)).save(T+'jamana.png')
def kilim(W=220,H=330):
    """hooked-diamond Kurdish kilim on the knot grid (1 px = 1 weft step)"""
    pal=dict(r=(122,20,22),n=(18,28,62),c=(214,190,146),g=(196,132,44),b=(70,34,22),t=(28,74,78)); a=np.zeros((H,W,3),np.uint8); a[:]=pal['r']; X,Y=np.meshgrid(np.arange(W),np.arange(H)); st=lambda v,k:(v//k)*k
    def dia(cx,cy,w,h,c): m=(np.abs(st(X,2)-cx)/w+np.abs(st(Y,2)-cy)/h)<=1; a[m]=pal[c]
    def hooks(cx,cy,w,h,c,n=7):
        for sx in(-1,1):
            for sy in(-1,1):
                for k in range(n): u=(k+.5)/n; x,y=int(cx+sx*w*u),int(cy+sy*h*(1-u)); xs=sorted((x,x+sx*7)); ys=sorted((y,y+sy*7)); a[max(0,ys[0]):ys[1]+1,max(0,min(W-1,x+sx*6)):x+sx*6+2 if sx>0 else x+sx*6+2]=pal[c]; a[max(0,y):y+2,max(0,xs[0]):xs[1]+1]=pal[c]; yy=y+sy*7; a[max(0,yy):yy+2,max(0,min(x+sx*3,x+sx*7)):max(x+sx*3,x+sx*7)+1]=pal[c]
    cy=[78,165,252]; field=slice(34,H-34)
    for k,y in enumerate(cy):
        c1,c2,c3=[('n','c','g'),('t','g','c'),('n','c','g')][k]; dia(W//2,y,62,42,c2); dia(W//2,y,58,39,c1); hooks(W//2,y,60,41,c2,7); dia(W//2,y,40,27,c3); dia(W//2,y,36,24,'r'); hooks(W//2,y,26,17,'c',4); dia(W//2,y,20,13,'c'); dia(W//2,y,16,10,c1); dia(W//2,y,7,5,'g')
        for sx in(-1,1):
            for q in(-1,1): xx,yy=W//2+sx*74,y+q*43; dia(xx,yy,20,14,'c'); dia(xx,yy,17,12,'n'); dia(xx,yy,9,6,'g'); dia(xx,yy,4,3,'r')
    # borders
    def frame_(o,t,c): a[o:o+t,o:W-o]=pal[c]; a[H-o-t:H-o,o:W-o]=pal[c]; a[o:H-o,o:o+t]=pal[c]; a[o:H-o,W-o-t:W-o]=pal[c]
    frame_(0,5,'b'); frame_(5,3,'c'); frame_(8,20,'n'); frame_(28,3,'c'); frame_(31,2,'g')
    for i in range(18,W-12,20):
        for y in(18,H-19): dia(i,y,9,8,'c'); dia(i,y,7,6,'r'); dia(i,y,3,3,'g')
    for j in range(18,H-12,20):
        for x in(18,W-19): dia(x,j,9,8,'c'); dia(x,j,7,6,'r'); dia(x,j,3,3,'g')
    rng=np.random.default_rng(1); ab=1+.10*np.repeat(rng.normal(0,1,(H//3+1,1,1)),3,0)[:H]+.05*rng.normal(0,1,(H,W,1)); a=np.clip(a*ab,0,255).astype(np.uint8); Image.fromarray(a).resize((W*6,H*6),Image.NEAREST).save(T+'kilim.png')
if __name__=='__main__': floral(); border(); sashprint(); jamana(); kilim()
