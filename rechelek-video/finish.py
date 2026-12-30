"""Sound synthesis, Kurdish captions (Pillow + raqm), cross-dissolves and encode."""
import os,subprocess,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
import reel as R
HERE=R.HERE;W,H=1080,1920;SR=48000
TOTAL=sum(R.N)/R.FPS-R.XF*12
def font(sz,wt=800):
    p=HERE+'/assets/fonts/kufi.ttf'
    if not os.path.exists(p):
        from fontTools.ttLib import TTFont;from fontTools.merge import Merger
        q=[]
        for n in('arabic','latin'): f=TTFont(f'{HERE}/assets/fonts/NotoKufiArabic-{n}.woff2');f.flavor=None;f.save(p+n);q.append(p+n);print('font',n,f['OS/2'].usWeightClass,f['head'].unitsPerEm)
        m=Merger().merge(q);m.save(p);[os.remove(x) for x in q];c=m.getBestCmap();assert not [x for x in ''.join(R.CAP) if ord(x) not in c]
    f=ImageFont.truetype(p,sz,layout_engine=ImageFont.Layout.RAQM)
    try: f.set_variation_by_axes([wt])
    except Exception: pass
    return f
KW=dict(direction='rtl',language='ckb')
def lay(lines,cy):
    """lines=[(text,size,weight,colour)] centred at cy"""
    im=Image.new('RGBA',(W,H));m=Image.new('L',(W,H));d=ImageDraw.Draw(im);dm=ImageDraw.Draw(m);hs=[s*1.55 for _,s,_,_ in lines];y=cy-sum(hs)/2;ext=[]
    for (t,s,w,c),h in zip(lines,hs):
        f=font(s,w);L=f.getlength(t,**KW);x=(W-L)/2;ext.append((round(x),round(y),round(L)));assert L<930,(t,L);d.text((x,y+h/2),t,font=f,fill=c,anchor='lm',**KW);dm.text((x,y+h/2),t,font=f,fill=255,anchor='lm',**KW);y+=h
    m=np.asarray(m).astype(np.float32);sh=np.zeros((H,W),np.float32)
    for r,k in((4,.9),(14,1.1),(46,1.5)): sh=1-(1-sh)*(1-np.clip(np.asarray(Image.fromarray(m.astype(np.uint8)).filter(ImageFilter.GaussianBlur(r))).astype(np.float32)/255*k,0,.8)*.62)
    a=np.asarray(im).astype(np.float32);al=a[...,3:]/255;A=al+sh[...,None]*(1-al);rgb=a[...,:3]*al;return rgb.astype(np.float32),(1-A).astype(np.float32),ext   # out = bg*keep + rgb
def caption(i):
    t=R.CAP[i];w=(255,250,240,255)
    if i==0:
        a,b=t.split(' — ');return lay([(a,122,900,w),('— '+b,56,600,(255,214,160,255))],430)
    f=font(74,800);ws=t.split();best=None
    if f.getlength(t,**KW)<880: L=[t]
    else:
        from itertools import combinations
        for n in(2,3,4):
            for c in combinations(range(1,len(ws)),n-1):
                p=[' '.join(ws[a:b]) for a,b in zip((0,)+c,c+(len(ws),))];m=max(f.getlength(x,**KW) for x in p)
                br=sum(-90 for x in p[:-1] if x[-1] in '.؛،')
                if m<880 and (best is None or m+br<best[0]): best=(m+br,p)
            if best: break
        L=best[1]
    return lay([(x,74,800,w) for x in L],420)
def music():
    n=int(TOTAL*SR);t=np.arange(n)/SR;rs=np.random.RandomState(1);out=np.zeros((n,2));S=R.START
    from scipy.signal import lfilter,butter,sosfilt,fftconvolve
    env=lambda pts:np.interp(t,*zip(*pts))
    D=146.83
    # drone: detuned low strings, breathing
    dr=0
    for f,a in((D/2,.30),(D,.20),(D*1.4983,.10),(D*.7492,.12)):
        for dt in(-.25,.18): 
            ph=2*np.pi*(f+dt)*t;dr=dr+a*sum(np.sin(k*ph+rs.rand()*6)/k**1.7 for k in range(1,7))
    dr*=.5*(1+.25*np.sin(2*np.pi*.09*t))*env([(0,0),(1.2,.8),(S[4],.75),(S[4]+1,1.1),(S[5]+1,.6),(S[9],1.15),(S[9]+2.5,.75),(S[10]+1,.45),(S[11],.6),(S[12]+1,.8),(TOTAL-1.8,.6),(TOTAL,0)]);out+=dr[:,None]*.17
    # Bayati on D (E half-flat): scale steps in cents
    sc=[0,150,300,500,700,800,1000,1200,1350,1500,1700];hz=lambda k,o=1:2*D*o*2**(sc[k]/1200)
    def flute(k0,T,d,v=1.,prev=None):
        m=int((d+.25)*SR);q=np.arange(m)/SR;f=np.full(m,hz(k0))
        if prev is not None: f=f*(hz(prev)/hz(k0))**np.exp(-q/.045)
        f=f*(1+.0065*np.sin(2*np.pi*5.1*q)*np.clip((q-.25)/.4,0,1));ph=2*np.pi*np.cumsum(f)/SR;e=np.clip(q/.07,0,1)*np.clip((d+.22-q)/.25,0,1)*(1-.18*np.exp(-q/.3)*0)
        x=np.sin(ph)+.38*np.sin(2*ph+.3)+.16*np.sin(3*ph)+.05*np.sin(4*ph);br=sosfilt(butter(2,[min(f[-1]*1.0,6000),min(f[-1]*3.4,12000)],'band',fs=SR,output='sos'),rs.randn(m))
        y=(x*.5+br*.20)*e*v;i=int(T*SR);j=min(n,i+m)
        if i<n: fl[i:j]+=y[:j-i]
    fl=np.zeros(n)
    def phrase(T,notes,v=1.):
        p=None
        for k,d in notes: flute(k,T,d,v,p);p=k;T+=d
    phrase(S[0]+.5,[(4,.9),(3,.3),(4,.3),(5,.5),(4,1.3)],.9);phrase(S[1]+.5,[(3,.5),(2,.4),(3,.4),(2,.4),(1,.7),(0,1.4)],.8)
    phrase(S[2]+.6,[(4,.45),(6,.45),(5,.3),(4,.8),(3,.3),(4,1.5)],.8);phrase(S[3]+.6,[(7,.8),(6,.3),(5,.3),(6,.6),(4,1.6)],.85)
    phrase(S[5]+.7,[(4,.5),(5,.35),(4,.35),(3,.5),(2,.5),(3,1.6)],.75);phrase(S[6]+.6,[(4,.5),(6,.5),(7,.9),(8,.25),(7,.4),(6,.4),(4,1.5)],.85)
    phrase(S[7]+1.2,[(5,.4),(4,.4),(3,.4),(4,1.4)],.6);phrase(S[8]+.6,[(8,.7),(7,.5),(5,.5),(4,.4),(3,.4),(2,.4),(1,1.2)],.85)
    phrase(S[10]+.9,[(3,.8),(2,.5),(1,.9),(0,.5),(1,.4),(0,1.7)],.7);phrase(S[11]+.5,[(4,.6),(5,.4),(6,.4),(7,1.3),(6,.35),(4,.5),(3,.35),(4,1.3)],.85);phrase(S[12]+.5,[(3,.45),(1,.45),(0,2.1)],.75)
    # tembur plucks (Karplus-Strong)
    pl=np.zeros(n)
    def pluck(f,T,v):
        m=int(1.8*SR);N=int(SR/f);b=np.zeros(m);b[:N]=rs.uniform(-1,1,N);y=lfilter([1],np.r_[1,np.zeros(N-1),-.4975,-.4975],b);i=int(T*SR);j=min(n,i+m)
        if i<n: pl[i:j]+=(y*np.exp(-np.arange(m)/SR*1.6)*v)[:j-i]
    pat=[0,4,3,4,2,3,1,2];beat=.5
    for a,b,v in((S[2],S[4],.5),(S[6],S[7],.55),(S[7],S[8],.45),(S[11],S[12]+2.6,.5)):
        T=a+.4;i=0
        while T<b-.1: pluck(hz(pat[i%8])*.5*(2 if i%8 in(1,3) else 1),T,v*(1 if i%4==0 else .65));T+=beat/(1 if i%3 else 1);i+=1
    # frame drum
    dm=np.zeros(n)
    def drum(T,v,f=62):
        m=int(.7*SR);q=np.arange(m)/SR;y=np.sin(2*np.pi*(f*q+18*(1-np.exp(-q/.03))*.03*30/18))*np.exp(-q/.16)+sosfilt(butter(2,900,'low',fs=SR,output='sos'),rs.randn(m))*np.exp(-q/.025)*.5;i=int(T*SR);j=min(n,i+m)
        if i<n: dm[i:j]+=y[:j-i]*v
    for a,b,st,v in((S[4]+.3,S[5],.75,.8),(S[7]+.4,S[8],.5,.45),(S[8]+2.2,S[9]+.3,.5,.6)):
        T=a;i=0
        while T<b: drum(T,v*(1 if i%2==0 else .5),62 if i%2==0 else 88);T+=st;i+=1
    drum(S[9]+.45,1.5,44)
    # effects
    band=lambda lo,hi,o=2:sosfilt(butter(o,[lo,hi],'band',fs=SR,output='sos'),rs.randn(n))
    g=np.interp(t,np.arange(0,TOTAL+1,.7),rs.rand(int(TOTAL/.7)+3)[:len(np.arange(0,TOTAL+1,.7))])
    wi=(band(180,700)*.6+band(500,1300)*.25*g)*(.35+.9*g)*env([(0,.7),(S[1],.9),(S[2],.35),(S[3],.2),(S[4],.7),(S[5],.6),(S[6],.4),(S[7],.6),(S[8],.9),(S[9],1.5),(S[10],1.3),(S[11],.5),(S[12],.15),(TOTAL,0)])
    wa=(band(700,5200)*(.6+.4*np.abs(band(3,14)*6).clip(0,1.5))*.5+band(300,900)*.4)*env([(0,0),(S[3]-.1,0),(S[3]+.7,1),(S[4],1),(S[4]+.7,0),(TOTAL,0)])
    fi=np.zeros(n)
    for T in np.sort(rs.uniform(S[6]+.2,S[7]+.3,95)): m=int(rs.uniform(.002,.012)*SR);i=int(T*SR);fi[i:i+m]+=rs.randn(m)*np.exp(-np.arange(m)/m*4)*rs.uniform(.1,.8)
    fi=fi+band(90,420)*.35*env([(0,0),(S[6],0),(S[6]+.7,1),(S[7],1),(S[7]+.6,0),(TOTAL,0)])
    # reverb
    m=int(2.6*SR);ir=np.stack([rs.randn(m),rs.randn(m)],1)*np.exp(-np.arange(m)/SR*2.6)[:,None];ir=sosfilt(butter(1,[250,5200],'band',fs=SR,output='sos'),ir,axis=0);ir/=np.sqrt((ir**2).sum(0))
    wet=lambda x,k:np.stack([fftconvolve(x,ir[:,c])[:n] for c in(0,1)],1)*k
    out+=fl[:,None]*.20+wet(fl,.17)+pl[:,None]*[.13,.17]+wet(pl,.10)+dm[:,None]*.36+wet(dm,.10)
    out+=np.stack([wi,np.roll(wi,900)],1)*.16+np.stack([wa,np.roll(wa,700)],1)*.11+fi[:,None]*.13
    out*=env([(0,0),(.25,1),(TOTAL-1.3,1),(TOTAL,0)])[:,None];out=np.tanh(out/np.abs(out).max()*1.25)*.82
    import scipy.io.wavfile as wf;wf.write(HERE+'/frames/audio.wav',SR,(out*32767).astype(np.int16))
def stream(k):
    vf=f"minterpolate=fps={R.OUT}:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1:scd=none,scale={W}:{H}:flags=lanczos,unsharp=5:5:0.45"
    return subprocess.Popen(['ffmpeg','-v','error','-framerate',str(R.FPS),'-i',R.fdir(k)+'/%04d.jpg','-vf',vf,'-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
def run():
    miss=[k for k in range(1,14) if len([f for f in os.listdir(R.fdir(k)) if len(f)==8])<R.N[k-1]];assert not miss,miss
    music();out=HERE+'/out/khej_siyamend_reel.mp4';F=R.OUT;NT=round(TOTAL*F)
    enc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(F),'-i','-','-i',HERE+'/frames/audio.wav','-c:v','libx264','-preset','medium','-crf','18','-maxrate','14M','-bufsize','20M','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vf','scale=out_color_matrix=bt709','-af','loudnorm=I=-15:TP=-1.5:LRA=11','-ar','48000','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',out],stdin=subprocess.PIPE)
    st={};last={};caps={};rs=np.random.RandomState(0);G=[rs.randn(H//2,W//2).repeat(2,0).repeat(2,1)[...,None].astype(np.float32)*2.0 for _ in range(6)]
    def frame(k):
        if k not in st: st[k]=stream(k)
        b=st[k].stdout.read(W*H*3)
        if len(b)==W*H*3: last[k]=np.frombuffer(b,np.uint8).reshape(H,W,3).astype(np.float32)
        return last[k]
    for i in range(NT):
        t=i/F;im=None
        for k in range(1,14):
            a=R.START[k-1];b=a+R.N[k-1]/R.FPS
            if a-1e-6<=t<b:
                f=frame(k)
                if im is None: im=f
                else: q=min(1,(t-a)/R.XF);q=q*q*(3-2*q);im=im*(1-q)+f*q
        im=im+G[i%6]
        for k in range(1,13):
            a=R.START[k-1]+(R.XF*.65 if k>1 else .05);b=R.START[k-1]+R.N[k-1]/R.FPS-R.XF*.65
            if a<=t<b:
                if k not in caps: caps[k]=caption(k-1)
                q=min(1,(t-a)/.35,(b-t)/.35);rgb,keep,_=caps[k];s=slice(180,760);im=im.copy();im[s]=im[s]*(1-(1-keep[s])*q)+rgb[s]*q
        enc.stdin.write(np.clip(im,0,255).astype(np.uint8).tobytes())
    enc.stdin.close();enc.wait();print(out,TOTAL)
