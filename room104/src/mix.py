# Episodes 2-5 mix. usage: mix.py N  (dialogue from ep file, ducked music, SFX, -14 LUFS / -1 dBTP, stems + SRT)
import numpy as np,subprocess,json,sys,soundfile as sf,pyloudnorm as pl
n=int(sys.argv[1]); SR=48000;R='audio/raw/'
J=json.loads(subprocess.run(['node','-e',f"import('./src/ep{n}.mjs').then(m=>console.log(JSON.stringify({{D:m.DUR,L:m.LINES}})))"],capture_output=True,text=True).stdout.strip().split('\n')[-1]); D=J['D'];N=int(D*SR);m=pl.Meter(SR)
def rd(f): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f'{R}{f}.mp3','-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32).reshape(-1,2).copy()
def put(t,x,at,g=1.,fi=.004,fo=.02):
    x=x*g;a,b=int(fi*SR),int(fo*SR);x[:a]*=np.linspace(0,1,a)[:,None];x[-b:]*=np.linspace(1,0,b)[:,None];i=int(at*SR);e=min(N,i+len(x));t[i:e]+=x[:e-i]
dia,mus,sfx=[np.zeros((N,2),np.float32) for _ in range(3)];key=np.zeros(N,np.float32);c={};subs=[]
for l in J['L']:
    f=l['f']
    if f not in c: c[f]=rd(f)
    x=c[f][int(l['a']*SR):int(l['b']*SR)].copy(); full=c[f] if len(c[f])>SR else x
    try: lv=m.integrated_loudness(x)
    except Exception: lv=-99
    ref=m.integrated_loudness(full); lv=max(lv,ref-6) if lv>-60 else ref
    put(dia,x,l['at'],10**((-17-lv)/20)*(1 if l['txt'] else .6)); key[int(l['at']*SR):int((l['at']+l['b']-l['a'])*SR)]=1
    if l['txt']: subs.append((l['at'],l['at']+l['b']-l['a']+.25,l['txt']))
M={k:rd(k) for k in('music1','music2','music3')}
for k in M: M[k]*=10**((-19-m.integrated_loudness(M[k]))/20)
def mu(k,a,b,at,g=1,fi=.5,fo=.8): put(mus,M[k][int(a*SR):int(b*SR)].copy(),at,g,fi,fo)
s={k:rd(k) for k in 'rain power bell press stamp printer steps whoosh cheer shutter error door typing confetti crickets chime'.split()}
def fx(k,at,g=1.,cut=None): x=s[k].copy();x=x[:int(cut*SR)] if cut else x;x/=max(1e-6,np.abs(x).max());put(sfx,x,at,g)
def bed(k,a,b,g):
    t=a;x0=s[k]/np.abs(s[k]).max();d=len(x0)/SR
    while t<b-.4: x=x0[:int(min(d,b-t)*SR)].copy();put(sfx,x,t,g,.15,.15);t+=d-.15
w=lambda *a:[fx('whoosh',t-.32,.7) for t in a]
if n==2:
    mu('music1',0,9,0,.8);mu('music3',0,10,8.4,.7);mu('music1',10,22,17.6,.85,.5,1.2);mu('music2',0,8.6,29.2,1.0,.8);mu('music2',4,20.6,37.0,.9,1);mu('music2',8,20,52.4,1.0,1);mu('music1',20,27,63.9,.75);mu('music2',38,50,69.6,1,.8,1.5)
    fx('printer',.15,.45);fx('error',6.0,.9);fx('typing',21.4,.5);fx('typing',26.2,.35,3.5)
    for t in(21.6,23.4,25.5,27.8):fx('stamp',t,.18)
    fx('confetti',30.6,.35);bed('crickets',37.2,49.8,.22);fx('steps',37.3,.45);fx('shutter',46.3,.9);fx('chime',44.5,.35);fx('printer',55.2,.4);fx('chime',57,.4);fx('stamp',59.95,.85);w(21.2,65.0);bed('cheer',69.2,70.4,.2);fx('whoosh',70.4,.35);fx('stamp',71,.5);fx('bell',76.2,.25)
if n==3:
    mu('music1',0,14,0,.8,.3,1.2);mu('music2',25,31,13.6,1.05,.8);mu('music1',2,16,19.0,.6,.5,1);mu('music2',12,24,32.6,.75,1);mu('music2',30,49.5,43.0,1.05,1,1.2);mu('music3',10,20.5,62.9,.95,.5,1.2);mu('music2',40,50,71.0,1,.8,1.5)
    fx('printer',.15,.45);fx('steps',4.6,.2);fx('bell',4.6,.3)
    for t in(5.3,6.3,7.3):fx('stamp',t,.14)
    bed('crickets',13.6,19.1,.2);fx('chime',27.6,.7);fx('whoosh',30.0,.3)
    for i in range(4):fx('stamp',43.7+i*.28,.4)
    fx('whoosh',45.5,.3);fx('whoosh',49.5,.3);fx('stamp',66.2,.4);fx('confetti',64.5,.6);fx('cheer',64.4,.35);w(13.6,63.6);fx('whoosh',71.2,.35);fx('stamp',71.8,.5);fx('bell',77,.25)
if n==4:
    mu('music1',0,4.6,0,.8);mu('music3',0,10,4.2,.8);mu('music3',2,10,13.4,.7,.5,1);mu('music2',25,32,20.4,.9);mu('music1',2,14,27.0,.6);mu('music2',28,41,38.4,1,1,1.2);mu('music2',0,13,49.6,.8,1);mu('music3',10,22,61.6,1.0,.4,1.3);mu('music2',40,50,71.6,1,.8,1.5)
    fx('printer',.15,.45);fx('door',17.95,1.0);fx('steps',16.6,.4);fx('stamp',14.3,.35);fx('typing',20.3,.35)
    for t in(20.2,22.5,24.8):fx('stamp',t,.55)
    fx('stamp',35.4,.3);fx('stamp',35.6,.3);fx('chime',42.95,.9);fx('stamp',42.95,.5);fx('printer',45.0,.45);fx('printer',46.8,.35);fx('whoosh',50.3,.4);fx('stamp',51,.5);fx('stamp',59.8,.6);fx('confetti',66.4,.7);fx('cheer',66.2,.55);w(27.2,49.4);fx('whoosh',71.8,.35);fx('stamp',72.4,.5);fx('bell',77.6,.25)
if n==5:
    mu('music1',0,10,0,.8);mu('music1',20,31,12.6,.75,.6);mu('music2',25,49.5,22.4,1.05,1.2,1.4);mu('music3',10,28,41.4,1.05,.4,1.2);mu('music1',0,9.6,59.0,.7,.6);mu('music2',30,50,66.4,1.05,1.2,2)
    fx('printer',.15,.45)
    for i in range(5):fx('stamp',18.1+i*.4,.35)
    fx('chime',19.6,.4);fx('whoosh',22.1,.3);fx('whoosh',24.4,.45);fx('chime',24.7,.7);bed('cheer',42.2,50.4,.33);fx('cheer',52,.6);fx('confetti',52.1,.8);fx('whoosh',52.2,.5);bed('rain',59.1,72.8,.10);bed('rain',72.8,78.6,.22);fx('bell',59.6,.5);w(42.0,59.2);fx('whoosh',75.6,.35);fx('bell',79.2,.25)
k=key[:N//480*480].reshape(-1,480).max(1);env=np.zeros_like(k);v=0
for i,q in enumerate(np.maximum.reduce([np.roll(k,-j) for j in range(12)])): v+=(q-v)*(.22 if q>v else .035);env[i]=v
env=np.interp(np.arange(N),np.arange(len(env))*480,env)[:,None];mus*=10**(-10*env/20);sfx*=10**(-5*env/20)
mix=dia+mus+sfx;g=10**((-14-m.integrated_loudness(mix))/20);dia,mus,sfx,mix=[x*g for x in(dia,mus,sfx,mix)]
for a,x in(('dialogue',dia),('music',mus),('sfx',sfx)):sf.write(f'audio/stems/ep{n}_{a}.wav',np.clip(x,-1,1),SR,subtype='PCM_16')
sf.write(f'build/ep{n}_pre.wav',mix,SR,subtype='FLOAT')
subprocess.run(['ffmpeg','-v','error','-y','-i',f'build/ep{n}_pre.wav','-af','alimiter=limit=0.82:attack=3:release=60:level=false,loudnorm=I=-14:TP=-1.3:LRA=14:linear=true','-ar',str(SR),f'audio/mix/ep{n}.wav'])
ts=lambda t:'%02d:%02d:%02d,%03d'%(t//3600,t//60%60,t%60,round(t%1*1000)%1000); subs.sort()
open(f'subs/ep{n}.srt','w').write('\n'.join(f'{i+1}\n{ts(a)} --> {ts(b)}\n{t}\n' for i,(a,b,t) in enumerate(subs)))
q=[(a,b) for a,b,_ in subs]; print('ep',n,D,'overlaps',[(round(q[i][1]-.25,2),q[i+1][0]) for i in range(len(q)-1) if q[i][1]-.25>q[i+1][0]+.01])
