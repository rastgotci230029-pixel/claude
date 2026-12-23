# trailer mix: dialogue/sfx slices from the episode stems + one music bed
import numpy as np,soundfile as sf,subprocess,json,pyloudnorm as pl
SR=48000;D=20.2;N=int(D*SR);S=json.loads(subprocess.run(['node','-e',"import('./src/ep6.mjs').then(m=>console.log(JSON.stringify(m.SEG)))"],capture_output=True,text=True).stdout.strip().split('\n')[-1])
o=np.zeros((N,2));sp=np.zeros((N,2));a=0
def cut(x,t,d,f=.03): y=x[int(t*SR):int((t+d)*SR)].copy();k=int(f*SR);y[:k]*=np.linspace(0,1,k)[:,None];y[-k:]*=np.linspace(1,0,k)[:,None];return y
def put(t,x,at):i=int(at*SR);e=min(N,i+len(x));t[i:e]+=x[:e-i]
for e,t,d in S:
    put(sp,cut(sf.read(f'audio/stems/ep{e}_dialogue.wav')[0],t,d),a);put(o,cut(sf.read(f'audio/stems/ep{e}_sfx.wav')[0],t,d)*.9,a);a+=d
tag=json.loads(subprocess.run(['node','-e',"import('./src/ep5.mjs').then(m=>console.log(JSON.stringify(m.LINES.find(l=>l.id=='tag'))))"],capture_output=True,text=True).stdout.strip().split('\n')[-1])
put(sp,cut(sf.read('audio/stems/ep5_dialogue.wav')[0],tag['at'],tag['b']-tag['a']),a+.35)
rd=lambda n:np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f'audio/raw/{n}.mp3','-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32).reshape(-1,2)
m3=rd('music3');m=pl.Meter(SR);g=10**((-19-m.integrated_loudness(m3))/20);mu=np.zeros((N,2));split=S[0][2]+S[1][2]+S[2][2]+S[3][2]
put(mu,cut(m3,10-min(10,split),min(10,split),.25)*g,0);put(mu,cut(m3,10,min(18,D-split),1.0)*g,split)
k=(np.abs(sp).max(1)>.02).astype(float);w=int(.25*SR);env=np.clip(np.convolve(k,np.ones(w)/w,'same')*3,0,1)[:,None];mu*=10**(-9*env/20)
x=sp+o+mu;x*=10**((-14-m.integrated_loudness(x))/20);sf.write('build/ep6_pre.wav',x,SR,subtype='FLOAT')
subprocess.run(['ffmpeg','-v','error','-y','-i','build/ep6_pre.wav','-af','alimiter=limit=0.82:attack=3:release=60:level=false,loudnorm=I=-14:TP=-1.3:LRA=14:linear=true','-ar',str(SR),'audio/mix/ep6.wav'])
