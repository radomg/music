import numpy as np, wave, sys
from scipy.signal import lfilter, butter, sosfiltfilt, sosfilt
src,dst=sys.argv[1],sys.argv[2]
w=wave.open(src); sr=w.getframerate()
x=np.frombuffer(w.readframes(w.getnframes()),dtype=np.int16).reshape(-1,2).astype(np.float64)/32768
def peq(f0,gain,q):          # RBJ peaking EQ
    A=10**(gain/40); w0=2*np.pi*f0/sr; al=np.sin(w0)/(2*q)
    b=[1+al*A,-2*np.cos(w0),1-al*A]; a=[1+al/A,-2*np.cos(w0),1-al/A]
    return np.array(b)/a[0],np.array(a)/a[0]
def shelf(f0,gain,high=True,S=1.0):
    A=10**(gain/40); w0=2*np.pi*f0/sr; al=np.sin(w0)/2*np.sqrt((A+1/A)*(1/S-1)+2); c=np.cos(w0); sA=2*np.sqrt(A)*al
    if high:
        b=[A*((A+1)+(A-1)*c+sA),-2*A*((A-1)+(A+1)*c),A*((A+1)+(A-1)*c-sA)]
        a=[(A+1)-(A-1)*c+sA,2*((A-1)-(A+1)*c),(A+1)-(A-1)*c-sA]
    return np.array(b)/a[0],np.array(a)/a[0]
# stereo: re-centre the image (mix leans left) and open it up a little (side +2 dB)
bal=float(sys.argv[3]) if len(sys.argv)>3 else 0.0      # dB to move towards the right
x[:,0]*=10**(-bal/40); x[:,1]*=10**(bal/40)
Mx=(x[:,0]+x[:,1])/2; Sx=(x[:,0]-x[:,1])/2*10**(2.0/20)
x=np.c_[Mx+Sx,Mx-Sx]
y=sosfilt(butter(2,55,'high',fs=sr,output='sos'),x,axis=0)          # clear sub rumble
for b,a in [peq(300,-3.5,0.9),     # take out the boxy low-mids
            peq(3500,3.0,0.8),     # presence: pick attack, string definition
            shelf(9000,3.0)]:      # air / sparkle of the nylon
    y=lfilter(b,a,y,axis=0)
# very gentle bus glue (1.4:1 above -20 dB, slow) - keeps the dynamics
M=np.sqrt((y**2).mean(1))
att,rel=np.exp(-1/(0.02*sr)),np.exp(-1/(0.25*sr))
env=np.empty_like(M); e=0.0
for i,v in enumerate(M):
    c=att if v>e else rel; e=c*e+(1-c)*v; env[i]=e
lev=20*np.log10(np.maximum(env,1e-9)); over=np.maximum(lev+20,0); gr=-over*(1-1/1.4)
y*=10**(gr/20)[:,None]
# makeup to target, then lookahead peak limiter at -1 dBFS
rms=np.sqrt((y**2).mean()); y*=10**((-16.0-20*np.log10(rms))/20)
ceil=10**(-1.0/20); la=int(0.003*sr)
pk=np.abs(y).max(1); need=np.minimum(1.0,ceil/np.maximum(pk,1e-9))
from scipy.ndimage import minimum_filter1d
need=minimum_filter1d(need,size=2*la+1)
g=np.empty_like(need); cur=1.0; relc=np.exp(-1/(0.08*sr))
for i,v in enumerate(need):
    cur=v if v<cur else relc*cur+(1-relc)*v; g[i]=cur
y*=g[:,None]; y=np.clip(y,-ceil,ceil)
# 16-bit with TPDF dither
d=(np.random.rand(*y.shape)-np.random.rand(*y.shape))/32768
out=np.clip(np.round((y+d)*32767),-32768,32767).astype(np.int16)
o=wave.open(dst,'wb'); o.setnchannels(2); o.setsampwidth(2); o.setframerate(sr); o.writeframes(out.tobytes()); o.close()
print("done; limiter max reduction dB:",round(20*np.log10(g.min()),2))
