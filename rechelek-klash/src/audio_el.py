"""Final mix: ElevenLabs voice (Bella, Sorani), music and foley, cut to the picture. Missing EL effects fall back to the synthesised stems."""
import audio as A, numpy as np, subprocess, os, json, soundfile as sf
from scipy.signal import butter,sosfiltfilt
from scipy.ndimage import uniform_filter1d
sm=lambda x,sec:uniform_filter1d(np.asarray(x,float),max(1,int(sec*SR)),mode='nearest')
SR,N,R=A.SR,A.N,A.ROOT; E=R+'/audio/el/'
def load(f): return np.frombuffer(subprocess.run(['ffmpeg','-loglevel','error','-i',E+f,'-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32).reshape(-1,2).astype(float)
rms=lambda x:np.sqrt((x**2).mean()+1e-12); dB=lambda g:10**(g/20)
def fade(x,a,b): x=x.copy(); i,j=int(a*SR),int(b*SR); x[:i]*=np.sin(np.linspace(0,np.pi/2,i))[:,None]; x[len(x)-j:]*=np.cos(np.linspace(0,np.pi/2,j))[:,None]; return x
def put(bus,x,t,g=1.): i=int(t*SR); n=min(len(x),len(bus)-i); bus[i:i+n]+=x[:n]*g
def level(x,target,win=1.6,mx=26):
    e=np.sqrt(sm((x**2).mean(1),win)+1e-10); g=np.clip(dB(target)/e,0,dB(mx)); g=sm(g,.5); return x*g[:,None]
# --- music edit
M=load('music.mp3'); lo=sosfiltfilt(butter(4,150/(SR/2),output='sos'),M.mean(1)); h=480; e=np.array([rms(lo[i:i+h]) for i in range(0,len(lo)-h,h)]); th=e.max()*.35; k=np.argmax((e>th)&(np.arange(len(e))>10.2*SR/h)); on=k*h/SR
on=round(on*2)/2      # spectral-flux analysis: the dance is exactly 120 BPM, downbeats on whole seconds = the 15-frame step grid
print('drums enter at %.2fs'%on)
mus=np.zeros((N,2)); intro=level(M[int(.4*SR):int((on-.05)*SR)],-21); put(mus,fade(intro[:int(11.15*SR)],.6,.25),.15 if on>11.2 else 0)
dr=M[int((on-.01)*SR):int((on+6.25)*SR)]
put(mus,fade(dr[:int(6.15*SR)],.005,.22),10.99,dB(-18.5)/rms(dr))
soft=level(M[int(2.2*SR):int((on-.05)*SR)],-22.5); put(mus,fade(soft[:int(9.6*SR)],.5,1.2),17.0); out=level(M[int(26.55*SR):],-23,1.,22); put(mus,fade(out,.25,1.0),26.35)
wet=A.reverb(np.vstack([mus,np.zeros((SR,2))]),2.2,.03,4500,5)[:N]; mus=mus+wet*np.interp(np.arange(N)/SR,[0,11,11.05,17,17.1,30],[.30,.30,.06,.06,.32,.40])[:,None]
# --- voice
V1,V=load('test_ckb.mp3'),load('vo_ckb_2_5.mp3'); cut=lambda x,a,b:fade(x[int(a*SR):int(b*SR)],.02,.10)
lines=[(cut(V1,.20,2.48),1.15),(cut(V,.34,3.10),6.0),(cut(V,3.62,6.50),12.0),(cut(V,6.90,9.60),18.3),(cut(V,9.96,13.68),25.75)]
vo=np.zeros((N,2))
for x,t in lines: x=x*(dB(-17.5)/rms(x[np.abs(x).max(1)>.02])); put(vo,x,t)
s=vo.mean(1); s=s-sosfiltfilt(butter(2,95/(SR/2),output='sos'),s); pres=sosfiltfilt(butter(2,[2500/(SR/2),5200/(SR/2)],'band',output='sos'),s); s=s+pres*.22; g=np.abs(s); ev=sm(g,.02); s=s/(1+np.clip(ev/.14-1,0,None)*.45); vo=np.stack([s,s],1); vo=vo+A.reverb(vo,.9,.012,5200,9)*.10
# --- foley: thread pulls and steps re-timed to the animation
fol=np.zeros((N,2)); W=load('sfx_weave.mp3'); put(fol,fade(W[:int(5.05*SR)],.3,.2),0,dB(-27)/rms(W))
S=load('sfx_steps.mp3'); peaks=[.24,.80,1.38,2.02,2.76,3.42,4.06,4.60,5.24,5.76]; bed=fade(np.tile(S[int(12.2*SR):int(12.6*SR)],(1,1)),.05,.05)
for n in range(12):
    f=36*(n/2+.40)
    if f<180: p=peaks[n%10]; x=fade(S[int((p-.10)*SR):int((p+.40)*SR)],.03,.16); put(fol,x,5+f/30-.10,dB(-23 if f<100 else -25)/rms(x))
fol+=A.fo[:N]*np.interp(np.arange(N)/SR,[0,4.9,5,10.9,11,17,17.1,30],[.16,.16,.16,.16,.45,.45,.5,.5])[:,None]
amb=A.amb.b[:N]*1.5
for nm,t0,t1,lv in(('sfx_wedding.mp3',11.,17.1,-24),('sfx_city.mp3',17.,26.5,-34)):
    if os.path.exists(E+nm): x=load(nm)[int(1.0*SR):int((1.0+t1-t0)*SR)]; amb[int(t0*SR):int(t1*SR)]*=.12; put(amb,fade(x,.15,.25),t0,dB(lv)/rms(x)); print('using',nm)
# --- duck music under the voice
en=sm(np.abs(vo).max(1),.3); du=1-.60*np.clip(en/.035,0,1); du=sm(du,.2)[:,None]
mix=mus*.95*du+vo*1.18+fol*.95*(.45+.55*du)+amb*(.6+.4*du); mix=np.stack([A.hp(mix[:,i],30) for i in(0,1)],1); k=int(.7*SR); mix[-k:]*=np.cos(np.linspace(0,np.pi/2,k))[:,None]; mix/=np.abs(mix).max(); mix=np.tanh(mix*1.35)/np.tanh(1.35)*.85
raw=R+'/audio/final_raw.wav'; fin=R+'/audio/final_mix.wav'; sf.write(raw,mix,SR,subtype='PCM_24')
def ln(x): return subprocess.run(['ffmpeg','-hide_banner','-y','-i',raw,'-af','loudnorm=I=-14:TP=-1.2:LRA=11:'+x+'print_format=json']+(['-ar','48000','-c:a','pcm_s24le',fin] if x else ['-f','null','-']),capture_output=True,text=True).stderr
j=json.loads('{'+ln('').rsplit('{',1)[1].rsplit('}',1)[0]+'}'); ln(f"measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true:")
o=subprocess.run(['ffmpeg','-hide_banner','-i',fin,'-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr; print([l.strip() for l in o[-420:].splitlines() if 'I:' in l or 'Peak:' in l])
L=lambda x,a,b:20*np.log10(rms(x[int(a*SR):int(b*SR)]))
for a,b,nm in((1.15,3.4,'L1'),(6,8.7,'L2'),(12,14.8,'L3'),(18.3,21,'L4'),(25.75,29.4,'L5')): print(nm,'voice %.1f  music(ducked) %.1f  rest %.1f'%(L(vo*1.18,a,b),L(mus*.95*du,a,b),L(fol*.95*(.45+.55*du)+amb*(.6+.4*du),a,b)))
