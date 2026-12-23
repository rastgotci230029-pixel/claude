# second-cut mix: mix2.py N. Reuses the SFX stems of the earlier cut, adds mystery cues, ducks the score
import numpy as np,subprocess,json,sys,soundfile as sf,pyloudnorm as pl
from scipy.signal import butter,sosfilt
n=int(sys.argv[1]);SR=48000;R='audio/raw/';rng=np.random.default_rng(4)
J=json.loads(subprocess.run(['node','-e',f"import('./src/s{n}.mjs').then(m=>console.log(JSON.stringify({{D:m.DUR,L:m.LINES,C:m.CUE,S:m.SEG.map(s=>[s.at,s.src||null])}})))"],capture_output=True,text=True).stdout.strip().split('\n')[-1]);D=J['D'];N=int(D*SR);m=pl.Meter(SR)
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
s={k:rd(k) for k in 'rain power bell press stamp printer steps whoosh cheer shutter error door typing confetti crickets chime'.split()};s.update(tick=tick(),heart=heart(),sting=sting(),thunder=thunder())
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
old=sf.read(f'audio/stems/ep{n}_sfx.wav')[0].astype(np.float32)
for at,src in J['S']:
    if src and src[2]==1: put(sfx,old[int(src[0]*SR):int(src[1]*SR)].copy(),at,.85,.02,.06)
def fx(k,at,g=1.,cut=None): x=s[k].copy();x=x[:int(cut*SR)] if cut else x;x/=max(1e-6,np.abs(x).max());put(sfx,x,at,g*{'sting':.8,'tick':.33,'heart':.95,'thunder':.9}.get(k,.8))
for q in J['C']: fx(*q)
M={k:rd(k) for k in('music1','music2','music3','mystery')}
for k in M:M[k]*=10**((-19-m.integrated_loudness(M[k]))/20)
a='music1';b='music2';d='music3';y='mystery'
P={1:[(y,0,7.6,0,1),(a,0,10,7.5,.95),(a,10,20,17.3,.85),(a,2,12,27.1,.7),(y,25,29.6,42.6,1),(a,0,9,47.7,.62),(a,20,40,57.1,1.1),(a,20,27,76.6,.8),(a,0,5.8,81,.9),(y,29,41.6,86.2,1),(y,44,49.4,98.0,1)],
2:[(y,0,5.6,0,1),(a,0,4.8,5.3,.8),(a,10,14,9.8,.6),(y,25,31.5,14.6,1),(d,0,5.8,20.8,.6),(a,10,22,25.9,.85),(b,0,6,36.8,.9),(y,0,11.5,42.4,.95),(y,8,19.4,53.8,1),(b,8,15.6,64.3,.85),(y,26,37.6,70.8,1),(y,44,49.4,81.5,1)],
3:[(y,0,6,0,1),(a,0,14,5.6,.8),(y,8,14.4,19.2,1),(y,0,4.6,25.2,1),(y,28,35,29.6,1),(b,25,49.5,36.6,1),(b,30,36,60.4,.95),(d,10,18.6,65.9,.95),(y,27,39.4,73.8,1),(y,44,49.4,85.0,1)],
4:[(b,25,31.4,0,.95),(a,0,4.6,6,.8),(d,0,10,10.4,.75),(d,2,9,19.8,.65),(b,25,30.8,26.2,.9),(a,2,14.4,31.4,.6),(b,28,34.6,43.2,1),(b,0,13,49.2,.8),(d,10,19.4,60.8,.95),(y,0,16.4,69,1),(y,34,49.4,84.9,1.05)],
5:[(y,43,51.2,0,1),(a,0,5,7.8,.85),(d,0,5.8,12.6,.8),(b,25,30.6,18,1),(y,5,13.8,23.4,.9),(b,25,42,31.8,1),(a,20,29,48.2,.8),(b,36,46,56.4,1),(d,10,28,65.5,1),(a,0,9.8,82.6,.7),(y,18,32,92,1),(y,44,49.4,105.6,1),(b,42.5,50,109.6,.9)]}[n]
for k,p,q,at,g in P: put(mus,M[k][int(p*SR):int(min(q,D-at+p)*SR)].copy(),at,g,.35,.7)
k=key[:N//480*480].reshape(-1,480).max(1);ev=np.zeros_like(k);v=0
for i,q in enumerate(np.maximum.reduce([np.roll(k,-j) for j in range(12)])): v+=(q-v)*(.22 if q>v else .035);ev[i]=v
ev=np.interp(np.arange(N),np.arange(len(ev))*480,ev)[:,None];mus*=10**(-10*ev/20);sfx*=10**(-6*ev/20)
mix=dia+mus+sfx;g=10**((-14-m.integrated_loudness(mix))/20);mix*=g
for nm,x in(('dialogue',dia),('music',mus),('sfx',sfx)):sf.write(f'audio/stems/s{n}_{nm}.wav',np.clip(x*g,-1,1),SR,subtype='PCM_16')
sf.write(f'build/s{n}_pre.wav',mix,SR,subtype='FLOAT')
subprocess.run(['ffmpeg','-v','error','-y','-i',f'build/s{n}_pre.wav','-af','alimiter=limit=0.82:attack=3:release=60:level=false,loudnorm=I=-14:TP=-1.3:LRA=14:linear=true','-ar',str(SR),f'audio/mix/s{n}.wav'])
ts=lambda t:'%02d:%02d:%02d,%03d'%(t//3600,t//60%60,t%60,round(t%1*1000)%1000);subs.sort()
open(f'subs/s{n}.srt','w').write('\n'.join(f'{i+1}\n{ts(p)} --> {ts(q)}\n{t}\n' for i,(p,q,t) in enumerate(subs)))
print('ep',n,D,'overlaps',[(round(subs[i][1]-.25,2),subs[i+1][0],subs[i][2][:18]) for i in range(len(subs)-1) if subs[i][1]-.25>subs[i+1][0]+.01])
