"""Original soundtrack: synthesised shimshal, dohol, daf, foley and ambience, locked to the animation frames."""
import numpy as np, soundfile as sf, os, subprocess, json
from scipy.signal import butter,sosfilt,fftconvolve
SR=48000; T=30.; N=int(SR*T); rng=np.random.default_rng(7); ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def bp(x,a,b,o=2): return sosfilt(butter(o,[a/(SR/2),min(b,SR/2*.98)/(SR/2)],'band',output='sos'),x)
def lp(x,f,o=2): return sosfilt(butter(o,f/(SR/2),output='sos'),x)
def hp(x,f,o=2): return sosfilt(butter(o,f/(SR/2),'high',output='sos'),x)
def noise(n): return rng.normal(0,1,n)
def pink(n): X=np.fft.rfft(noise(n)); f=np.maximum(np.fft.rfftfreq(n,1/SR),20); y=np.fft.irfft(X/np.sqrt(f),n); return y/y.std()
class Bus:
    def __init__(s): s.b=np.zeros((N+SR*6,2))
    def add(s,x,t,g=1.,pan=0.):
        i=int(t*SR); 
        if i<0: x=x[-i:]; i=0
        n=min(len(x),len(s.b)-i); a=(pan+1)*np.pi/4; s.b[i:i+n,0]+=x[:n]*g*np.cos(a)*1.414; s.b[i:i+n,1]+=x[:n]*g*np.sin(a)*1.414
def reverb(x,rt,pre=.02,bright=5000,seed=1):
    r=np.random.default_rng(seed); n=int(rt*1.3*SR); t=np.arange(n)/SR; out=[]
    for c in(0,1): ir=r.normal(0,1,n)*np.exp(-6.9*t/rt); ir=lp(ir,bright); ir*=np.minimum(1,t/.012); ir/=np.sqrt((ir**2).sum()); out.append(np.r_[np.zeros(int(pre*SR)),fftconvolve(x[:,c],ir)[:len(x)]][:len(x)])
    return np.stack(out,1)
# ---- shimshal: overblown rim flute = harmonics + pitch-tracking breath
def flute(notes,vib=.0045,breath=.30,seed=3):
    """notes: (start,dur,midi,vel,glide_from or None,orn)"""
    r=np.random.default_rng(seed); t1=max(a+b for a,b,*_ in notes)+1.; n=int(t1*SR); f=np.zeros(n); a=np.zeros(n); t=np.arange(n)/SR; last=None
    for st,du,m,v,gl,orn in notes:
        i,j=int(st*SR),int((st+du)*SR); k=j-i; u=np.arange(k)/SR; F=np.full(k,440*2**((m-69)/12.)); 
        src=gl if gl is not None else m-.35; g=np.exp(-u/.045); F*=2**(((src-m)*g)/12.)
        if orn: 
            for o_ in(.0,.13): z=(u>o_+.05)&(u<o_+.105); F[z]*=2**(orn/12.)
        vb=np.clip((u-.35)/.6,0,1)*np.sin(2*np.pi*(4.9+.25*np.sin(u*.9))*u)*vib; F*=1+vb; e=np.minimum(1,u/.07)**1.3*np.minimum(1,(k/SR-u)/.12).clip(0)**.8; e*=.82+.18*np.sin(np.pi*np.clip(u/(du+1e-6),0,1))+.10*vb/vib
        f[i:j]=F; a[i:j]=np.maximum(a[i:j],e*v)
    f[f==0]=300.; f=np.convolve(f,np.ones(500)/500,'same'); a=np.convolve(a,np.ones(300)/300,'same'); ph=2*np.pi*np.cumsum(f)/SR; drift=1+.05*lp(r.normal(0,1,n),6)*20
    y=np.sin(ph)+a*.55*np.sin(2*ph+.6)+(.10+.22*a**2)*np.sin(3*ph+1.1)+.10*a**2*np.sin(4*ph+.3)+.05*a**3*np.sin(5*ph); w=r.normal(0,1,n); br=bp(w,500,5200); 
    # breath coloured by the bore: ring-modulated narrow noise around partials
    nb=lp(r.normal(0,1,n),130,2); nb/=nb.std(); nb2=lp(r.normal(0,1,n),220,2); nb2/=nb2.std(); col=nb*np.sin(ph)*.55+nb2*np.sin(2*ph)*.42; y=y*a*np.clip(drift,.7,1.3)+a**.7*breath*(col*.55+br*.34/br.std()*.5); return y*.3
def dohol(low=True,v=1.):
    n=int(.7*SR); t=np.arange(n)/SR
    if low: f=54+46*np.exp(-t/.022); y=np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t/.17)+.35*np.sin(2*np.pi*np.cumsum(f*1.62)/SR)*np.exp(-t/.07)+.30*lp(noise(n),900)*np.exp(-t/.012)*3
    else: y=.5*np.sin(2*np.pi*235*t)*np.exp(-t/.035)+bp(noise(n),900,4200)*np.exp(-t/.018)*1.1
    return np.tanh(y*1.3)*v
def daf(k='dum',v=1.):
    n=int(.6*SR); t=np.arange(n)/SR; r=sum(np.sin(2*np.pi*f*t+rng.random()*6)*np.exp(-t/d)*np.exp(-((t-.006)/.004).clip(None,0)**2) for f,d in((5200,.09),(6700,.12),(7900,.10),(9300,.08),(10600,.06)))*.06; r+=hp(noise(n),6000)*np.exp(-t/.05)*.10
    if k=='dum': y=np.sin(2*np.pi*(96+18*np.exp(-t/.03))*t)*np.exp(-t/.15)+.25*bp(noise(n),200,1200)*np.exp(-t/.02)
    else: y=.4*np.sin(2*np.pi*330*t)*np.exp(-t/.04)+bp(noise(n),1200,6000)*np.exp(-t/.02)*.6
    return (y+r*1.3)*v
def swish(d,f0,f1,v=1.):
    n=int(d*SR); w=noise(n); u=np.arange(n)/n; out=np.zeros(n); B=12
    for k in range(B): c=f0*(f1/f0)**(k/(B-1)); out+=bp(w,c*.8,c*1.25)*np.exp(-((u-(k+.5)/B)/.11)**2)
    gr=1+.7*(lp(noise(n),70)>0); return out*np.sin(np.pi*u)**.7*gr*v
def step(v=1.,hard=.6):
    n=int(.42*SR); t=np.arange(n)/SR; y=np.sin(2*np.pi*(78-20*t)*t)*np.exp(-t/.035)*.9; g=np.zeros(n)
    for i in range(46): p=int(abs(rng.normal(.035,.05))*SR); k=int(rng.uniform(.002,.010)*SR); c=rng.uniform(1100,5200); 
    for i in range(60):
        p=int(rng.gamma(1.6,.035)*SR); k=int(rng.uniform(.003,.012)*SR)
        if p+k<n: g[p:p+k]+=noise(k)*np.hanning(k)*rng.uniform(.2,1.)
    g=bp(g,900,6500); tap=bp(noise(n),300,1800)*np.exp(-t/.010); return (y*.7+tap*hard*.9+g*.55)*v
music=Bus(); perc=Bus(); fol=Bus(); amb=Bus()
# mode: Kurd / Bayat on D (D Eb F G A Bb C)
D4,Eb,F4,G4,A4,Bb,C5,D5=62,63,65,67,69,70,72,74; C4=60
slow=[(.55,1.5,A4,.62,G4,0),(2.05,.42,Bb,.55,None,0),(2.47,.40,A4,.55,None,0),(2.87,.38,G4,.52,None,0),(3.25,1.75,A4,.64,None,1),
 (5.25,1.15,D5,.70,A4,0),(6.40,.40,C5,.60,None,0),(6.80,.40,Bb,.58,None,0),(7.20,1.10,A4,.62,None,1),(8.35,.36,G4,.54,None,0),(8.71,.36,A4,.55,None,0),(9.07,.40,F4,.52,None,0),(9.47,1.35,G4,.58,None,2)]
b=.5; t0=11.; mel=[(0,1,A4),(1,.5,Bb),(1.5,.5,A4),(2,1,G4),(3,1,A4),(4,.5,G4),(4.5,.5,F4),(5,1,G4),(6,1,A4),(7,.5,C5),(7.5,.5,Bb),(8,1,A4),(9,.5,G4),(9.5,.5,F4),(10,.5,Eb),(10.5,.5,F4),(11,1,D4)]
dance=[(t0+p*b,d*b*.93,m,.72 if p%3==0 else .62,None,1 if d>=1 and i%2==0 else 0) for i,(p,d,m) in enumerate(mel)]
end=[(17.6,1.5,D5,.42,A4,0),(19.1,.5,C5,.40,None,0),(19.6,.5,Bb,.40,None,0),(20.1,2.0,A4,.46,None,1),(22.4,.5,G4,.42,None,0),(22.9,1.75,A4,.50,None,0),(24.75,.5,Bb,.48,None,0),(25.25,.55,G4,.46,None,0),(26.75,.5,F4,.42,None,0),(27.25,.45,Eb,.42,None,0),(27.7,1.9,D4,.52,Eb,0)]
fl=flute(slow+dance+end); music.add(fl,0,.95,-.08)
# warm drone (tanbur-like bowed fifth, very soft)
t=np.arange(N)/SR; dr=sum(np.sin(2*np.pi*f*(1+.0008*np.sin(t*.7+i))*t+i)*g for i,(f,g) in enumerate(((73.42,1.),(110.,.55),(146.8,.42),(220.,.16),(293.7,.07)))); env=np.interp(t,[0,1.5,10.6,11.2,16.8,17.6,25,26.4,27,29,30],[0,.8,.9,.45,.45,.75,.85,.5,.8,.6,0]); music.add(lp(dr,700)*env*.055,0,1)
# tanbur plucks marking the logo
def pluck(m,v):
    f=440*2**((m-69)/12); n=int(3.2*SR); p=int(SR/f); buf=lp(noise(p),6500); buf/=np.abs(buf).max(); y=np.zeros(n); 
    d=buf.copy(); 
    for i in range(0,n,p): k=min(p,n-i); y[i:i+k]=d[:k]; d=.996*(.5*d+.5*np.roll(d,1))
    return y*v
for tt,m,v in((26.62,50,.42),(26.66,57,.30),(27.72,50,.30),(27.76,62,.22)): music.add(pluck(m,v),tt,.5,.1)
# wedding percussion, on the animation's beat grid (15 frames)
for k in range(12):
    tb=t0+k*b; perc.add(dohol(True,1. if k%3==0 else .78),tb,.95,.05); perc.add(daf('dum',.55),tb,.6,-.35); perc.add(dohol(False,.42),tb+b*.5,.6,.12); perc.add(daf('tek',.6),tb+b*.5,.55,-.35); 
    if k%3!=1: perc.add(daf('tek',.35),tb+b*.75,.5,-.35); perc.add(dohol(False,.28),tb+b*.75,.5,.12)
    if k%6==5: [perc.add(daf('tek',.3+.08*q),tb+b*(.5+q*.125),.5,-.3) for q in range(4)]
    fol.add(step(.55,.3),tb,.55,rng.uniform(-.4,.4)); fol.add(step(.4,.3),tb+rng.uniform(.01,.03),.5,rng.uniform(-.6,.6))
    cl=bp(noise(int(.12*SR)),900,3200)*np.exp(-np.arange(int(.12*SR))/SR/.018); 
    for q in range(5): perc.add(cl,tb+rng.normal(.0,.010),.10,rng.uniform(-.8,.8))
mur=bp(pink(int(6*SR)),250,1400)*(1+.6*lp(noise(int(6*SR)),3)*40).clip(.3,2); amb.add(mur*np.hanning(len(mur))**.25,11,.016)
# shot 1 foley: hook enters / thread is drawn (72-frame stitch cycle, offset 16)
fl_=lambda n,u:(72*n-16+72*u)/30.
for n in range(0,3):
    for u,kind in((.17,'in'),(.30,'tw'),(.44,'pull'),(.86,'set')):
        tt=fl_(n,u)
        if not 0.05<tt<4.8: continue
        if kind=='in': x=bp(noise(int(.05*SR)),1500,5200)*np.exp(-np.arange(int(.05*SR))/SR/.010); fol.add(x,tt,.10,-.1); fol.add(swish(.16,900,2200),tt,.35,-.1)
        if kind=='tw': fol.add(swish(.14,1400,2600),tt,.22,-.1)
        if kind=='pull': fol.add(swish(.72,900,4600),tt,1.0,-.12)
        if kind=='set': fol.add(swish(.22,2400,900),tt,.38,.05)
n=int(5*SR); cr=np.zeros(n)
for i in range(26): p=rng.integers(0,n-600); k=rng.integers(60,320); cr[p:p+k]+=noise(k)*np.exp(-np.arange(k)/(k/5))*rng.uniform(.1,.5)
amb.add(bp(cr,1500,7000)*.05+lp(pink(n),500)*.010,0,1,.3)
# shot 2: footfalls when the foot lands (swing ends at 0.40 of a 36-frame cycle)
for k in range(0,12):
    f=36*(k/2+.40)
    if f<180: v=1. if f<100 else .8; fol.add(step(v*rng.uniform(.85,1.1)),5+f/30.,.85,(.10 if k%2==0 else -.10)); fol.add(swish(.20,700,1900)*.5,5+f/30.-.30,.30,.0)
n=int(6*SR); g=lp(noise(n),.5,1); g=(g-g.min())/(g.max()-g.min()); w=bp(pink(n),160,900)*(.35+g)+bp(pink(n),1500,5000)*.35*g**2; w*=np.minimum(1,np.minimum(np.arange(n)/(.25*SR),(n-np.arange(n))/(.12*SR))); amb.add(w,5,.045,.15)
def chirp(d,f0,f1): n=int(d*SR); u=np.arange(n)/n; return np.sin(2*np.pi*np.cumsum(f0+(f1-f0)*u+220*np.sin(u*40))/SR)*np.sin(np.pi*u)**1.5
for tt,base,pn in((5.7,3900,.6),(7.6,4300,-.5),(9.6,3700,.45)):
    for q in range(4): amb.add(chirp(.09,base+q*120,base*1.18),tt+q*.13,.028,pn)
def bell(f): n=int(1.3*SR); t=np.arange(n)/SR; return sum(np.sin(2*np.pi*f*r*t)*np.exp(-t/d)*a for r,d,a in((1,.45,1),(2.71,.22,.5),(4.2,.12,.3)))
for tt in(6.3,6.75,8.9,9.25): amb.add(bell(1180),tt,.014,-.7)
# shot 4+5: city through glass, then nothing
n=int(9.5*SR); c=lp(pink(n),240)*1.1+bp(pink(n),300,900)*.16
for tt,d,pn in((.6,2.6,-.4),(3.6,3.,.3),(6.3,2.6,-.2)):
    k=int(d*SR); x=bp(pink(k),180,1100)*np.hanning(k)**1.5; amb.add(x,17+tt,.040,pn)
def horn(f,d): k=int(d*SR); t=np.arange(k)/SR; return lp(sum(np.sin(2*np.pi*f*r*t)*g for r,g in((1,1),(1.26,.8),(2,.4))),800)*np.minimum(1,np.minimum(t/.03,(d-t)/.12))
amb.add(horn(370,.45),19.2,.010,-.5); amb.add(horn(330,.3),21.6,.007,-.6)
c*=np.interp(np.arange(n)/SR,[0,.4,6,9.3,9.5],[0,1,.9,.55,0]); amb.add(c,17,.034,-.1)
TOUCH=23+52/30.; fol.add(swish(.30,500,1300),TOUCH-1.15,.40,-.1); x=lp(noise(int(.10*SR)),420)*np.exp(-np.arange(int(.10*SR))/SR/.022); fol.add(x,TOUCH-.02,.9,0); fol.add(swish(.9,1500,2700),TOUCH+.18,.42,0); 
n=int(1.6*SR); tt=np.arange(n)/SR; fol.add(np.sin(2*np.pi*(46-6*tt)*tt)*np.exp(-tt/.5)*np.minimum(1,tt/.004),26.5,.30)
# ---- mix
L=N+SR*6; tm=np.arange(L)/SR
wet=reverb(music.b,2.6,.035,4200,1); m=music.b*.80+wet*np.interp(tm,[0,11,11.2,17,17.2,26,30],[.55,.6,.28,.28,.5,.7,.8])[:,None]
p=perc.b+reverb(perc.b,.9,.015,5000,2)*.22; fo=fol.b+reverb(fol.b,.5,.008,5000,3)*.16
duck=np.interp(tm,[0,10.9,11.05,16.9,17.1,30],[1,1,.95,.95,1,1])[:,None]
mix=m*.62*duck+p*.40+fo*.50+amb.b*1.55; mix=mix[:N]
fade=np.ones(N); k=int(.05*SR); fade[:k]=np.linspace(0,1,k); k=int(.9*SR); fade[-k:]=np.cos(np.linspace(0,np.pi/2,k)); mix*=fade[:,None]; mix=np.stack([hp(mix[:,i],32) for i in(0,1)],1)
mix/=np.abs(mix).max(); mix=np.tanh(mix*1.5)/np.tanh(1.5); mix*=.8
os.makedirs(ROOT+'/audio',exist_ok=True); sf.write(ROOT+'/audio/mix_raw.wav',mix,SR,subtype='PCM_24')
for nm,bb in(('music',m[:N]*.62),('percussion',p[:N]*.40),('foley',fo[:N]*.5),('ambience',amb.b[:N]*1.55)): sf.write(ROOT+f'/audio/stem_{nm}.wav',bb/ max(1,np.abs(bb).max()),SR,subtype='PCM_16')
def ln(extra): return subprocess.run(['ffmpeg','-hide_banner','-y','-i',ROOT+'/audio/mix_raw.wav','-af','loudnorm=I=-14:TP=-1.2:LRA=11:'+extra+'print_format=json']+(['-ar','48000','-c:a','pcm_s24le',ROOT+'/audio/mix_-14LUFS.wav'] if extra else ['-f','null','-']),capture_output=True,text=True).stderr
j=json.loads('{'+ln('').rsplit('{',1)[1].rsplit('}',1)[0]+'}'); o=ln(f"measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true:")
print(subprocess.run(['ffmpeg','-hide_banner','-i',ROOT+'/audio/mix_-14LUFS.wav','-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr[-420:])
for a,bb in((0,5),(5,11),(11,17),(17,23),(23,26.5),(26.5,30)): 
    q=lambda x:20*np.log10(np.sqrt((x[int(a*SR):int(bb*SR)]**2).mean())+1e-9); print(a,bb,'mix %.1f music %.1f perc %.1f fol %.1f amb %.1f'%(q(mix),q(m[:N]*.62),q(p[:N]*.4),q(fo[:N]*.5),q(amb.b[:N]*1.55)))
