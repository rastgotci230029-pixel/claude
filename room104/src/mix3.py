# second-cut mix: mix3.py N (spooky-comedy cut). Music blocks and cues come from the episode file
import numpy as np,subprocess,json,sys,soundfile as sf,pyloudnorm as pl
from scipy.signal import butter,sosfilt
n=int(sys.argv[1]);SR=48000;R='audio/raw/';rng=np.random.default_rng(4)
J=json.loads(subprocess.run(['node','-e',f"import('./src/h{n}.mjs').then(m=>console.log(JSON.stringify({{D:m.DUR,L:m.LINES,C:m.CUE,S:m.SEG.map(s=>[s.at,s.src||null,s.mu||null,s.d])}})))"],capture_output=True,text=True).stdout.strip().split('\n')[-1]);D=J['D'];N=int(D*SR);m=pl.Meter(SR)
def rd(f): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f'{R}{f}.mp3','-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32).reshape(-1,2).copy()
def put(t,x,at,g=1.,fi=.004,fo=.02):
    if at<0: x=x[int(-at*SR):];at=0
    x=x*g;a,b=int(fi*SR),int(fo*SR);x[:a]*=np.linspace(0,1,a)[:,None];x[-b:]*=np.linspace(1,0,b)[:,None];i=int(at*SR);e=min(N,i+len(x));t[i:e]+=x[:e-i]
# --- synthesised cues ---
def env(d,a,k): t=np.arange(int(d*SR))/SR;return t,np.minimum(1,t/a)*np.exp(-t*k)
def st(x): return np.stack([x,x],1).astype(np.float32)
def tick(d=1.9):
    o=np.zeros(int(d*SR))
    for i in range(int(d/.5)+1):
        t,e=env(.09,.0004,70);c=(np.sin(6.283*(2600 if i%2 else 3300)*t)+.6*np.sin(6.283*(5200 if i%2 else 6100)*t)+.5*rng.standard_normal(len(t)))*e;s=int(i*.5*SR);q=o[s:s+len(c)];q+=c[:len(q)]
    return st(o)
def heart(d=1.9):
    o=np.zeros(int(d*SR))
    for k in range(2):
        for off,g in((0,1),(.24,.7)):
            t,e=env(.24,.006,17);c=np.sin(6.283*(58*t+14*(1-np.exp(-t*30))/30*3))*e*g;s=int((k*.95+off)*SR);q=o[s:s+len(c)];q+=c[:len(q)]
    return st(np.tanh(o*1.8))
def sting():
    t,e=env(2.6,.004,1.7);b=np.sin(6.283*(46*t+30*(1-np.exp(-t*9))/9))*e*1.2;s=sum(np.sin(6.283*f*t+rng.random()*6)*(1+.25*np.sin(6.283*7*t)) for f in(174.6,185,261.6,277.2,370))*.11*np.minimum(1,t/.05)*np.exp(-t*1.5);h=sosfilt(butter(2,900,'low',fs=SR,output='sos'),rng.standard_normal(len(t)))*np.exp(-t*7)*.7
    return st(b+s+h)
def thunder():
    t=np.arange(int(2.8*SR))/SR;x=sosfilt(butter(2,[40,420],'band',fs=SR,output='sos'),rng.standard_normal(len(t)));return st(x*np.minimum(1,t/.02)*(np.exp(-t*1.5)+.5*np.exp(-((t-.9)/.4)**2)))
def boing(d=.7):
    t=np.arange(int(d*SR))/SR;f=210+190*np.sin(6.283*9*t)*np.exp(-t*4)+260*t;return st(np.sin(6.283*np.cumsum(f)/SR)*np.exp(-t*5.5)*np.minimum(1,t/.004))
def wind(d=3.2):
    t=np.arange(int(d*SR))/SR;x=sosfilt(butter(2,[260,900],'band',fs=SR,output='sos'),rng.standard_normal(len(t)));return st(x*(.5+.5*np.sin(6.283*.6*t))*np.sin(np.pi*t/d))
s={k:rd(k) for k in 'scream creak rain power bell press stamp printer steps whoosh cheer shutter error door typing confetti crickets chime'.split()};s.update(tick=tick(),heart=heart(),sting=sting(),thunder=thunder(),boing=boing(),wind=wind())
dia,mus,sfx=[np.zeros((N,2),np.float32) for _ in range(3)];key=np.zeros(N,np.float32);c={};subs=[]
for l in J['L']:
    f=l['f']
    if f not in c:c[f]=rd(f)
    x=c[f][int(l['a']*SR):int(l['b']*SR)].copy();full=c[f] if len(c[f])>SR else x
    try: lv=m.integrated_loudness(x)
    except Exception: lv=-99
    ref=m.integrated_loudness(full);lv=max(lv,ref-7) if lv>-60 else ref
    put(dia,x,l['at'],10**((-17-lv)/20)*(1 if l['txt'] or l['id']=='tag' else .6));key[int(l['at']*SR):int((l['at']+l['b']-l['a'])*SR)]=1
    if l['txt']: subs.append((l['at'],l['at']+l['b']-l['a']+.25,l['txt']))
old=sf.read(f'audio/stems/ep5_sfx.wav')[0].astype(np.float32)
for at,src,_,_ in J['S']:
    if src and src[2]==1: put(sfx,old[int(src[0]*SR):int(src[1]*SR)].copy(),at,.85,.02,.06)
def fx(k,at,g=1.,cut=None): x=s[k].copy();x=x[:int(cut*SR)] if cut else x;x/=max(1e-6,np.abs(x).max());put(sfx,x,at,g*{'sting':.8,'tick':.33,'heart':.95,'thunder':.9}.get(k,.8))
for q in J['C']: fx(*q)
M={k:rd(k) for k in('music1','music2','music3','mystery','spooky')}
for k in M:M[k]*=10**((-19-m.integrated_loudness(M[k]))/20)
B=[(at,mu) for at,_,mu,_ in J['S'] if mu]
for q,(at,mu) in enumerate(B):
    e=B[q+1][0] if q+1<len(B) else D;x=M[mu[0]];p=int(mu[1]*SR);L=int((e-at+.35)*SR);y=x[p:p+L].copy()
    while len(y)<L:                                   # loop from the same start with a soft join
        z=x[p:p+L-len(y)+int(.4*SR)].copy();f=min(int(.4*SR),len(y),len(z));y[-f:]=y[-f:]*np.linspace(1,0,f)[:,None]+z[:f]*np.linspace(0,1,f)[:,None];y=np.concatenate([y,z[f:]])
        if len(z)<=f:break
    put(mus,y,at,mu[2],.12,.4)
k=key[:N//480*480].reshape(-1,480).max(1);ev=np.zeros_like(k);v=0
for i,q in enumerate(np.maximum.reduce([np.roll(k,-j) for j in range(12)])): v+=(q-v)*(.22 if q>v else .035);ev[i]=v
ev=np.interp(np.arange(N),np.arange(len(ev))*480,ev)[:,None];mus*=10**(-10*ev/20);sfx*=10**(-6*ev/20)
mix=dia+mus+sfx;g=10**((-14-m.integrated_loudness(mix))/20);mix*=g
for nm,x in(('dialogue',dia),('music',mus),('sfx',sfx)):sf.write(f'audio/stems/h{n}_{nm}.wav',np.clip(x*g,-1,1),SR,subtype='PCM_16')
sf.write(f'build/h{n}_pre.wav',mix,SR,subtype='FLOAT')
subprocess.run(['ffmpeg','-v','error','-y','-i',f'build/h{n}_pre.wav','-af','alimiter=limit=0.82:attack=3:release=60:level=false,loudnorm=I=-14:TP=-1.3:LRA=14:linear=true','-ar',str(SR),f'audio/mix/h{n}.wav'])
ts=lambda t:'%02d:%02d:%02d,%03d'%(t//3600,t//60%60,t%60,round(t%1*1000)%1000);subs.sort()
open(f'subs/h{n}.srt','w').write('\n'.join(f'{i+1}\n{ts(p)} --> {ts(q)}\n{t}\n' for i,(p,q,t) in enumerate(subs)))
print('ep',n,D,'overlaps',[(round(subs[i][1]-.25,2),subs[i+1][0],subs[i][2][:18]) for i in range(len(subs)-1) if subs[i][1]-.25>subs[i+1][0]+.01])
