"""Grade + light rays + bloom + grain + Sorani text -> MP4.  python src/post.py --res 1080x1920 --src renders --out final/x.mp4"""
import numpy as np, json, os, sys, argparse, subprocess
from PIL import Image,ImageDraw,ImageFont
from scipy.ndimage import gaussian_filter,zoom
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SH=[('1',150),('2',180),('3',180),('4',180),('5',105),('6',105)]
G={ # lift(rgb) gamma gain(rgb) sat bloom vignette rays
'1':dict(gain=(1.10,1.0,.90),gam=.93,sat=1.04,bloom=.30,vig=.34,con=1.10),
'2':dict(gain=(1.05,1.0,.95),gam=.95,sat=1.10,bloom=.24,vig=.24,con=1.13,ray=.25,rs=26,rc=(1.,.74,.48)),
'3':dict(gain=(1.025,.985,.925),gam=.93,sat=1.02,bloom=.24,vig=.28,con=1.13,ray=.13,rs=20,rc=(1.,.68,.38)),
'4':dict(gain=(1.05,1.0,.95),gam=.94,sat=1.05,bloom=.26,vig=.30,con=1.10),
'5':dict(gain=(1.06,1.0,.95),gam=.92,sat=1.05,bloom=.20,vig=.28,con=1.10),
'6':dict(gain=(1,1,1),gam=1.,sat=1.,bloom=.16,vig=.0,con=1.)}
def ds(a,k): h,w=a.shape[:2]; h2,w2=h//k*k,w//k*k; return a[:h2,:w2].reshape(h2//k,k,w2//k,k,-1).mean((1,3))
def up(a,h,w): return np.stack([np.asarray(Image.fromarray(a[...,c].astype(np.float32)).resize((w,h),Image.BICUBIC)) for c in range(a.shape[2])],-1)
def rays(b,sx,sy,n=36,ln=.85):
    """radial blur of the bright sky towards the sun (screen-space crepuscular rays)"""
    h,w=b.shape[:2]; yy,xx=np.mgrid[0:h,0:w].astype(np.float32); out=np.zeros_like(b); wt=1.;tw=0
    for i in range(n):
        t=1-ln*i/n; X=np.clip(sx+(xx-sx)*t,0,w-1); Y=np.clip(sy+(yy-sy)*t,0,h-1); x0=X.astype(int);y0=Y.astype(int); x1=np.minimum(x0+1,w-1);y1=np.minimum(y0+1,h-1);fx=(X-x0)[...,None];fy=(Y-y0)[...,None]; out+=wt*((b[y0,x0]*(1-fx)+b[y0,x1]*fx)*(1-fy)+(b[y1,x0]*(1-fx)+b[y1,x1]*fx)*fy); tw+=wt; wt*=.965
    return out/tw
def grade(im,sh,f,H,W,rng,sun=None):
    g=G[sh]; x=im.astype(np.float32)/255.; s=H/1920.; k=4 if H>1000 else 2
    lin=x**2.2; lo=ds(lin,k)
    if 'ray' in g and sun is not None and sun[2]>0:
        sx,sy=sun[0]*lo.shape[1],(1-sun[1])*lo.shape[0]; lum=lo.max(-1,keepdims=True); br=np.clip(lum-.42,0,None)/.58; r=rays(br*np.array(g['rc'],np.float32),sx,sy); w_=g.get('rs',1.5)*lo.shape[0]/480; r=.30*gaussian_filter(r,(1.5,1.5,0))+.70*gaussian_filter(r,(w_,w_,0)); lo_r=r*g['ray']
    else: lo_r=0
    br=np.clip(lo-.55,0,None); q=s*4/k; B=.55*gaussian_filter(br,(5*q,5*q,0))+.30*gaussian_filter(br,(16*q,16*q,0))+.25*gaussian_filter(br,(46*q,46*q,0))*np.array([1.25,.95,.65]); lin=lin+up(B*g['bloom']*2.2+lo_r,H,W)
    x=np.clip(lin,0,None)**(1/2.2); mx=x.max(-1,keepdims=True); mc=np.where(mx>.80,.80+.195*np.tanh((mx-.80)/.30),mx); x=x*(mc/np.maximum(mx,1e-4)); x=x+(mc-x)*np.clip((mx-1.05)*.55,0,.45)   # hue-preserving highlight roll-off
    x=x*np.array(g['gain'],np.float32); x=np.clip(x,0,1)**g['gam']; x=np.clip((x-.42)*g['con']+.42,0,1); x=x*(1-.06*0)+0
    l=(x@np.array([.2126,.7152,.0722],np.float32))[...,None]; x=l+(x-l)*g['sat']; x=x+(np.array([-.006,.002,.014])*(1-l)**3 if sh!='6' else 0)
    yy,xx=np.mgrid[0:H,0:W].astype(np.float32); d=np.sqrt(((xx/W-.5)*1.05)**2+((yy/H-.5)*1.15)**2); x=x*(1-g['vig']*np.clip((d-.28)/.45,0,1)[...,None]**1.6)
    n=rng.normal(0,1,(H,W)).astype(np.float32); n=gaussian_filter(n,.62*max(s,.6)); n/=n.std(); c=gaussian_filter(rng.normal(0,1,(H,W,3)).astype(np.float32),(.8,.8,0)); amp=(.016 if sh!='6' else .008)*(.35+1.3*np.clip(l[...,0],0,1)*(1-np.clip(l[...,0],0,1))*2); x=x+(n*amp)[...,None]+c*amp[...,None]*.35
    return np.clip(x,0,1)
def textlayer(t,H,W,y=1490):
    s=H/1920.; F=ImageFont.truetype(R+'/assets/fonts/Rabar_038.ttf',int(70*s),layout_engine=ImageFont.Layout.RAQM); a=Image.new('L',(W,H),0); ImageDraw.Draw(a).text((W/2,y*s),t,font=F,fill=255,anchor='mm',direction='rtl',language='ku'); a=np.asarray(a,np.float32)/255.; sh=np.clip(gaussian_filter(a,9*s)*1.5+gaussian_filter(a,26*s)*1.5,0,1); return a,sh
def main():
    p=argparse.ArgumentParser(); p.add_argument('--res',default='1080x1920'); p.add_argument('--src',default='renders'); p.add_argument('--out',required=True); p.add_argument('--crf',default='15'); p.add_argument('--still',nargs=2); p.add_argument('--shots',default='123456'); p.add_argument('--step',type=int,default=1); p.add_argument('--clean',action='store_true'); p.add_argument('--range',type=int,nargs=2); a=p.parse_args(); W,H=map(int,a.res.split('x')); L=json.load(open(R+'/docs/lines.json')); sun={k:json.load(open(R+f'/work/sun_s{k}.json')) for k in '23' if os.path.exists(R+f'/work/sun_s{k}.json')}
    def frame(sh,f,n):
        i=f//a.step*a.step; im=Image.open(f'{R}/{a.src}/s{sh}/{i:04d}.png').convert('RGB'); 
        if im.size!=(W,H): im=im.resize((W,H),Image.LANCZOS)
        x=grade(np.asarray(im),sh,f,H,W,np.random.default_rng(1000*int(sh)+f),sun.get(sh,{}).get(str(f)))
        if 's'+sh in L and sh in '1234' and not a.clean:
            if sh not in TL: TL[sh]=textlayer(L['s'+sh],H,W,1610 if sh=='1' else 1490)
            t,sd=TL[sh]; e=lambda z:z*z*(3-2*z); al=e(np.clip((f-14)/16,0,1))*e(np.clip((n-8-f)/14,0,1)); x=x*(1-(.55 if sh in '14' else .42)*sd*al)[...,None]; x=x*(1-t*al)[...,None]+np.array([.975,.94,.86],np.float32)*(t*al)[...,None]
        fd=1.
        if sh=='1': fd=min(1,(f+1)/14)
        if sh=='4': fd=min(1,(f+2)/9)
        if sh=='3': fd=min(1,(n-f)/7)
        return (np.clip(x*fd,0,1)*255+.5).astype(np.uint8)
    TL={}
    if a.still: Image.fromarray(frame(a.still[0],int(a.still[1]),dict(SH)[a.still[0]])).save(a.out); return
    if a.range is None: r0,r1=0,10**9
    else: r0,r1=a.range
    cmd=['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx264','-preset','slow' if H>1000 else 'fast','-crf',a.crf,'-pix_fmt','yuv420p','-vf','scale=out_color_matrix=bt709:out_range=tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv','-movflags','+faststart',a.out]; P=subprocess.Popen(cmd,stdin=subprocess.PIPE); g=0
    for sh,n in SH:
        for f in range(n):
            if sh in a.shots and r0<=g<r1: P.stdin.write(frame(sh,f,n).tobytes())
            g+=1
    P.stdin.close(); P.wait()
if __name__=='__main__': main()
