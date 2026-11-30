import numpy as np, wave, sys
from scipy.signal import resample_poly, butter, sosfilt, lfilter, fftconvolve
from scipy.ndimage import minimum_filter1d
src,dst=sys.argv[1],sys.argv[2]
w=wave.open(src); sr=w.getframerate()
x=np.frombuffer(w.readframes(w.getnframes()),dtype=np.int16).reshape(-1,2).astype(np.float64)/32768
rng=np.random.default_rng(1964)
# 1) varispeed, like slowing the tape: one semitone down (F#m -> Fm), 90 -> ~85 BPM, no artifacts
y=resample_poly(x,89,84,axis=0)
# 2) tape wow & flutter (very subtle)
n=len(y); t=np.arange(n)/sr
dly=(0.00045*np.sin(2*np.pi*0.55*t)+0.00006*np.sin(2*np.pi*6.3*t))*sr+40
idx=np.arange(n)-dly; i0=np.clip(np.floor(idx).astype(int),0,n-2); fr=(idx-np.floor(idx))[:,None]
y=y[i0]*(1-fr)+y[i0+1]*fr
# 3) darker 60s console/tape tone
def peq(f0,g,q):
    A=10**(g/40); w0=2*np.pi*f0/sr; al=np.sin(w0)/(2*q)
    b=[1+al*A,-2*np.cos(w0),1-al*A]; a=[1+al/A,-2*np.cos(w0),1-al/A]; return np.array(b)/a[0],np.array(a)/a[0]
y=sosfilt(butter(2,70,'high',fs=sr,output='sos'),y,axis=0)
for b,a in [peq(220,1.5,0.8),peq(1200,1.5,0.9),peq(3800,-3.0,0.7)]: y=lfilter(b,a,y,axis=0)
y=sosfilt(butter(2,6500,'low',fs=sr,output='sos'),y,axis=0)            # rolled-off top, like tape/valve desk
# 4) tape saturation
pk=np.abs(y).max(); y=y/pk*0.7; drive=1.8; y=np.tanh(drive*y)/np.tanh(drive)
# 5) narrower, 60s-style stereo (mid-heavy)
M=(y[:,0]+y[:,1])/2; S=(y[:,0]-y[:,1])/2*0.55; y=np.c_[M+S,M-S]
# 6) EMI-style echo chamber: dark, ~1.7 s, 30 ms pre-delay, plus a faint tape slapback
L=int(1.9*sr); tt=np.arange(L)/sr
ir=[]
for ch in range(2):
    nz=rng.standard_normal(L)*np.exp(-tt*6.9/1.7)
    nz=sosfilt(butter(2,[250,4200],'band',fs=sr,output='sos'),nz)
    nz[:int(0.030*sr)]=0; ir.append(nz/np.sqrt((nz**2).sum()))
wet=np.c_[fftconvolve(y[:,0],ir[0])[:n],fftconvolve(y[:,1],ir[1])[:n]]
wet*=np.sqrt((y**2).mean())/np.sqrt((wet**2).mean())
slap=np.zeros_like(y); d=int(0.105*sr); slap[d:]=y[:-d]
slap=sosfilt(butter(2,3000,'low',fs=sr,output='sos'),slap,axis=0)
y=y+0.30*wet+0.12*slap
# 7) a whisper of tape hiss
h=rng.standard_normal(y.shape); h=sosfilt(butter(1,[1500,9000],'band',fs=sr,output='sos'),h,axis=0)
y+=h/np.sqrt((h**2).mean())*np.sqrt((y**2).mean())*10**(-52/20)
# 8) gentle valve-compressor glue, level, limiter
Me=np.sqrt((y**2).mean(1)); att,rel=np.exp(-1/(0.03*sr)),np.exp(-1/(0.4*sr)); env=np.empty_like(Me); e=0.0
for i,v in enumerate(Me):
    c=att if v>e else rel; e=c*e+(1-c)*v; env[i]=e
lev=20*np.log10(np.maximum(env,1e-9)); rms=np.sqrt((y**2).mean()); lev-=20*np.log10(rms)
gr=-np.maximum(lev+2,0)*(1-1/1.6); y*=10**(gr/20)[:,None]
y*=10**((-16.5-20*np.log10(np.sqrt((y**2).mean())))/20)
ceil=10**(-1/20); la=int(0.003*sr); need=np.minimum(1.0,ceil/np.maximum(np.abs(y).max(1),1e-9))
need=minimum_filter1d(need,size=2*la+1); g=np.empty_like(need); cur=1.0; rc=np.exp(-1/(0.08*sr))
for i,v in enumerate(need):
    cur=v if v<cur else rc*cur+(1-rc)*v; g[i]=cur
y*=g[:,None]; y=np.clip(y,-ceil,ceil)
dth=(rng.random(y.shape)-rng.random(y.shape))/32768
out=np.clip(np.round((y+dth)*32767),-32768,32767).astype(np.int16)
o=wave.open(dst,'wb'); o.setnchannels(2); o.setsampwidth(2); o.setframerate(sr); o.writeframes(out.tobytes()); o.close()
print("length s:",round(len(out)/sr,2),"limiter max dB:",round(20*np.log10(g.min()),2))
