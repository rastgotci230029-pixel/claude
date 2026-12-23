# Episode 1 mix: dialogue on top, music ducked under speech, SFX, -14 LUFS / -1 dBTP; exports stems and SRT
import numpy as np,subprocess,re,soundfile as sf,pyloudnorm as pl
SR=48000;D=80.2;N=int(D*SR);R='audio/raw/'
def rd(n): 
    b=subprocess.run(['ffmpeg','-v','error','-i',f'{R}{n}.mp3','-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout; return np.frombuffer(b,np.float32).reshape(-1,2).copy()
def put(t,x,at,g=1.0,fi=.004,fo=.02):
    x=x*g; a,b=int(fi*SR),int(fo*SR); x[:a]*=np.linspace(0,1,a)[:,None]; x[-b:]*=np.linspace(1,0,b)[:,None]; i=int(at*SR); e=min(N,i+len(x)); t[i:e]+=x[:e-i]
src=open('src/ep1.mjs').read(); L=re.findall(r"^L\('(\w+)','(\w+)','(\w+)',([\d.]+),([\d.]+),([\d.]+),(null|'[^']*')",src,re.M); print(len(L),'lines')
dia,mus,sfx=[np.zeros((N,2),np.float32) for _ in range(3)]; c={}; key=np.zeros(N,np.float32); subs=[]
m=pl.Meter(SR)
for i,w,f,a,b,at,txt in L:
    a,b,at=map(float,(a,b,at)); c.setdefault(f,rd(f)); x=c[f][int(a*SR):int(b*SR)].copy(); g=10**((-17-m.integrated_loudness(c[f]))/20)*(.62 if i[0]=='u' else 1); put(dia,x,at,g); key[int(at*SR):int((at+b-a)*SR)]=1
    if txt!='null': subs.append((at,at+b-a+.25,txt.strip("'")))
M=rd('music1'); M*=10**((-19-m.integrated_loudness(M))/20)
def seg(a,b,at,g=1,fi=.3,fo=.6): put(mus,M[int(a*SR):int(b*SR)].copy(),at,g,fi,fo)
seg(0,10,0,1.0); seg(10,20,4.6,1.0,.4,.8); seg(10,20,14.4,.8,.6,.8); seg(2,10,24.2,.75,.8,.5)           # to the power cut at 32.1
seg(0,9,38.0,.62,1.5,1.0); seg(20,40,47.4,1.15,.1,.4); seg(20,27,66.9,.8,.5,1.6); seg(0,8.6,71.6,1.0,.8,2.4)
s={n:rd(n) for n in 'rain power bell press stamp printer steps whoosh bleat'.split()}
def fx(n,at,g=1.0,cut=None): x=s[n].copy(); x=x[:int(cut*SR)] if cut else x; x/=max(1e-6,np.abs(x).max()); put(sfx,x,at,g)
def bed(a,b,g):
    t=a
    while t<b: x=s['rain'].copy(); x/=np.abs(x).max(); x=x[:int(min(5,b-t)*SR)]; put(sfx,x,t,g,.15,.15); t+=4.85
bed(4.7,9.8,.40); bed(9.8,31.4,.07); bed(32.1,47.4,.16); bed(47.4,57.7,.06); bed(57.6,60.5,.38); bed(60.5,64.6,.06)
fx('printer',.15,.45); fx('bleat',7.35-4.0,.22); fx('steps',4.8,.5); fx('bell',10.0,.5); fx('stamp',17.0,.35)
for q in(12.5,12.72,12.94): fx('stamp',q,.22)
fx('printer',19.0,.14); fx('power',32.05,.95); fx('bleat',32.6,.42); fx('whoosh',37.75,.75); fx('press',37.7,.35,1.0); fx('bleat',38.0-.1,.0)
for q in(49.6,50.6,56.0): fx('press',q,.55)
fx('press',54.9,.9); fx('stamp',56.55,.3)
for q in range(8): fx('whoosh',56.1+q*.12,.10)
for w in(4.7,57.7,64.6): fx('whoosh',w-.32,.7)
fx('steps',57.8,.55)
for q in(.35,.65,.95,1.25,1.55): fx('stamp',60.4+q,.75)
fx('bleat',62.0-.9,.0); fx('whoosh',65.0,.25); fx('bleat',69.0,.16); fx('whoosh',70.55,.3); fx('stamp',71.35,.7); fx('whoosh',76.6,.4); fx('bell',77.4,.22)
# ducking: smooth envelope of speech -> -10 dB on music, -4 dB on sfx
k=np.convolve(key,np.ones(int(.05*SR))/int(.05*SR),'same'); from numpy.lib.stride_tricks import sliding_window_view
H=480; kd=key[:N//H*H].reshape(-1,H).max(1); env=np.zeros_like(kd); v=0
for i,q in enumerate(np.maximum.reduce([np.roll(kd,-j) for j in range(12)])): v+= (q-v)*(.22 if q>v else .035); env[i]=v
env=np.interp(np.arange(N),np.arange(len(env))*H,env)[:,None]; mus*=10**(-10*env/20); sfx*=10**(-4*env/20)
mix=dia+mus+sfx; g=10**((-14-m.integrated_loudness(mix))/20); dia,mus,sfx,mix=[x*g for x in(dia,mus,sfx,mix)]
for n,x in(('dialogue',dia),('music',mus),('sfx',sfx)): sf.write(f'audio/stems/ep1_{n}.wav',np.clip(x,-1,1),SR,subtype='PCM_16')
sf.write('build/ep1_pre.wav',mix,SR,subtype='FLOAT')
subprocess.run(['ffmpeg','-v','error','-y','-i','build/ep1_pre.wav','-af','alimiter=limit=0.82:attack=3:release=60:level=false,loudnorm=I=-14:TP=-1.3:LRA=14:linear=true','-ar',str(SR),'audio/mix/ep1.wav'])
ts=lambda t:'%02d:%02d:%02d,%03d'%(t//3600,t//60%60,t%60,round(t%1*1000)%1000)
open('subs/ep1.srt','w').write('\n'.join(f'{i+1}\n{ts(a)} --> {ts(b)}\n{t}\n' for i,(a,b,t) in enumerate(subs)))
