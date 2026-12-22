"""the film's own scenes become the family photographs on the sideboard: python src/photos.py shot2.png shot3.png"""
import sys,os,numpy as np; from PIL import Image; from scipy.ndimage import gaussian_filter
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def aged(src,box,out,sepia,seed):
    im=Image.open(src).convert('RGB').crop(box); im=im.resize((725,1000),Image.LANCZOS); x=np.asarray(im,np.float32)/255.; r=np.random.default_rng(seed); l=(x@[.2126,.7152,.0722])[...,None]; l=np.clip((l-.08)*1.35,0,1)
    tone=np.array([1.,.90,.74])*l**.92+np.array([.075,.05,.03]); y=x*(1-sepia)*np.array([1.10,1.0,.86])+tone*sepia; y=y*.90+.055; h,w=y.shape[:2]; yy,xx=np.mgrid[0:h,0:w]; d=np.hypot((xx/w-.5)*1.1,yy/h-.5); y*=(1-.35*np.clip((d-.32)/.4,0,1)**1.5)[...,None]
    blot=gaussian_filter(r.normal(0,1,(h,w)),60); y+=(blot/blot.std()*.012)[...,None]*np.array([1,.8,.5]); y+=gaussian_filter(r.normal(0,.045,(h,w)),.7)[...,None]; b=22; f=np.ones((h,w),bool); f[b:-b,b:-b]=False; y[f]=np.array([.86,.80,.68])*(.97+.03*r.random((f.sum(),1))); Image.fromarray((np.clip(y,0,1)*255).astype(np.uint8)).save(out)
W,H=Image.open(sys.argv[1]).size; k=W/1080; bx=lambda *a:tuple(int(q*k) for q in a)
aged(sys.argv[1],bx(90,250,960,1450),R+'/assets/photo_grandfather.png',.88,1)
if len(sys.argv)>2: W2=Image.open(sys.argv[2]).size[0]; k=W2/1080; aged(sys.argv[2],bx(90,250,960,1450),R+'/assets/photo_wedding.png',.25,2)
