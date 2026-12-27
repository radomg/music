import sys, subprocess, numpy as np, cv2, glob
from PIL import Image, ImageOps, ImageFilter
U='/mnt/user-data/uploads/'; W,H=1080,1920; FPS=30; END=150.37; BAR=151200/44100; BEAT=BAR/4
BG=(14,11,10)
grid=ImageOps.exif_transpose(Image.open(U+'17a5d690-image.jpg')).convert('RGB'); t3=grid.size[0]/3; m=7; src={}
for k,n in enumerate(['9A_boy','10A_guitar','11A_girl','12A_bw_guitar','9A_girl','10A_boy','11A_chair','12A_boy_back','10A_bw_girl']):
    r,c=divmod(k,3); src[n]=grid.crop((int(c*t3+m),int(r*t3+m),int((c+1)*t3-m),int((r+1)*t3-m)))
files={'cover_sepia':'dee193da-image.png','cover_80s':'2b0293d1-image.png','cover_bw':'d9f984d4-image.png','cover_official':'0c485cfa-image.png',
 'N11A_port':'5b2a2e5e-image.jpg','N10A_port':'def428e0-image.jpg','N9A_bw_port':'5a6fb4a1-image.jpg','N9A_bw_land':'3648a94d-image.jpg',
 'N11A_box':'f9b612c1-image.jpg','N12A_boy':'75440455-image.jpg','N10A_guitar':'7e2496d5-image.jpg','N9A_girl':'9e1b222e-image.jpg',
 'N12A_back':'03c77f91-image.jpg','N12A_port':'e21b3acc-image.jpg',
 'N11A_boy_port':'2082610c-image.jpg','N9A_girl_port':'1059b5af-image.jpg','N10A_bw_girl_port':'29f0e663-image.jpg'}
for n,f in files.items(): src[n]=ImageOps.exif_transpose(Image.open(U+f)).convert('RGB')
HB=2112; prep={}
def P_(n):
    if n not in prep:
        im=src[n]; w,h=im.size; small=w<800
        im=im.resize((round(w*HB/h),HB),Image.LANCZOS)
        if small: im=im.filter(ImageFilter.UnsharpMask(radius=3,percent=70,threshold=2))
        prep[n]=np.asarray(im)
    return prep[n]
S=[('gem',0),
 ('full',2,'N9A_girl',.05,.40,1.00,1.06),('full',3,'N9A_girl_port',.70,.35,1.06,1.00),
 ('full',4,'9A_boy',.60,.25,1.00,1.06),('full',6,'9A_girl',.30,.65,1.06,1.00),
 ('full',8,'N10A_guitar',.05,.50,1.00,1.06),('full',10,'10A_boy',.70,.35,1.06,1.00),('full',11,'N10A_port',.30,.70,1.00,1.05),('full',12,'10A_guitar',.70,.25,1.06,1.00),
 ('strips',14,[('N11A_box',.3,.6),('11A_girl',.35,.6),('N11A_port',.45,.65)]),
 ('pola',16,'11A_chair',[('N11A_boy_port',.5,.30),('11A_girl',.5,.45),('N11A_box',.25,.5)]),
 ('strips',18,[('11A_chair',.6,.35),('N11A_boy_port',.5,.7),('N11A_port',.15,.35)]),
 ('full',20,'N11A_boy_port',.25,.65,1.00,1.06),
 ('full',22,'N12A_back',.05,.50,1.06,1.00),('full',24,'12A_boy_back',.35,.65,1.00,1.06),('full',26,'N12A_boy',.55,.05,1.06,1.00),
 ('pola',28,'cover_80s',[('N12A_port',.5,.4),('cover_official',.5,.5),('N12A_boy',.3,.5)]),
 ('strips',30,[('cover_80s',.3,.55),('cover_sepia',.55,.3),('N12A_port',.2,.4)]),
 ('pola',32,'cover_sepia',[('N9A_girl_port',.5,.45),('N10A_port',.5,.45),('N11A_boy_port',.5,.45)]),
 ('strips',34,[('N9A_bw_land',.3,.6),('N10A_bw_girl_port',.45,.6),('N9A_bw_port',.3,.5)]),
 ('full',36,'12A_bw_guitar',.25,.70,1.00,1.06),('full',38,'N10A_bw_girl_port',.65,.35,1.06,1.00),
 ('full',39,'10A_bw_girl',.35,.65,1.00,1.05),('full',40,'cover_bw',.65,.30,1.05,1.00),
 ('full',145.5/BAR,'cover_official',.40,.60,1.06,1.00)]
T=[s[1]*BAR for s in S]+[END]; X=0.4
def ease(u): return u*u*(3-2*u)
def eout(u): u=min(max(u,0),1); return 1-(1-u)**3
gem=sorted(glob.glob('gem/orig/*.jpg'))
def gemf(t):
    i=min(int(t*(len(gem)/T[1]+0.0)),len(gem)-1)
    return cv2.resize(cv2.cvtColor(cv2.imread(gem[i]),cv2.COLOR_BGR2RGB),(W,H),interpolation=cv2.INTER_CUBIC)
def full(sc,u):
    _,_,n,p0,p1,z0,z1=sc; A=P_(n); Hs,Ws=A.shape[:2]; u=ease(u)
    s=(H/HB)*(z0+(z1-z0)*u); hw=W/2/s; cx=hw+(Ws-2*hw)*(p0+(p1-p0)*u)
    M=np.float32([[s,0,W/2-s*cx],[0,s,H/2-s*Hs/2]])
    return cv2.warpAffine(A,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
SH,GAP=610,22; R=W/SH
def strips(sc,t,a):
    out=np.empty((H,W,3),np.uint8); out[:]=BG; u=ease((t-a)/(BAR*2+X))
    for k,(n,f0,f1) in enumerate(sc[2]):
        A=P_(n); Hs,Ws=A.shape[:2]; ww=Ws*(0.92-0.05*u); wh=ww/R; s=W/ww
        cx=Ws/2; cy=wh/2+(Hs-wh)*(f0+(f1-f0)*u)
        d=-1 if k%2==0 else 1; dx=d*W*(1-eout((t-(a+X/2+k*BEAT))/0.35))
        M=np.float32([[s,0,W/2-s*cx+dx],[0,s,SH/2-s*cy]])
        y=GAP+k*(SH+GAP)
        out[y:y+SH]=cv2.warpAffine(A,M,(W,SH),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT,borderValue=BG)
    return out
cache={}
POS=[(330,560,-7),(750,1000,6),(400,1420,-3)]
def pola_setup(i):
    if i in cache: return cache[i]
    sc=S[i]; A=P_(sc[2]); Hs,Ws=A.shape[:2]
    cw=round(H*Ws/Hs); M=np.float32([[H/Hs,0,(W-cw)/2],[0,H/Hs,0]])
    b=cv2.warpAffine(A,M,(W,H),borderMode=cv2.BORDER_REFLECT)
    sm=cv2.GaussianBlur(cv2.resize(b,(W//4,H//4),interpolation=cv2.INTER_AREA),(0,0),9)
    bg=(cv2.resize(sm,(W,H),interpolation=cv2.INTER_LINEAR)*0.5).astype(np.uint8)
    cards=[]
    for k,(n,fx,fy) in enumerate(sc[3]):
        im=src[n]; w,h=im.size; side=min(w,h)
        x0=int((w-side)*fx); y0=int((h-side)*fy)
        ph=im.crop((x0,y0,x0+side,y0+side)).resize((600,600),Image.LANCZOS)
        if w<800: ph=ph.filter(ImageFilter.UnsharpMask(radius=2,percent=60,threshold=2))
        cw_,ch_=600+44,600+22+90; pad=60
        can=Image.new('RGBA',(cw_+2*pad,ch_+2*pad),(0,0,0,0))
        sh=Image.new('RGBA',can.size,(0,0,0,0)); sh.paste((0,0,0,150),(pad+12,pad+18,pad+12+cw_,pad+18+ch_))
        sh=sh.filter(ImageFilter.GaussianBlur(16)); can=Image.alpha_composite(can,sh)
        can.paste((236,228,212,255),(pad,pad,pad+cw_,pad+ch_)); can.paste(ph,(pad+22,pad+22))
        can=can.rotate(POS[k][2],resample=Image.BICUBIC,expand=True)
        cards.append(np.asarray(can))
    cache[i]=(bg,cards); return cache[i]
def pola(i,t,a):
    bg,cards=pola_setup(i); out=bg.copy(); u=(t-a)/(BAR*2+X)
    z=1+0.04*u; M=np.float32([[z,0,W/2*(1-z)],[0,z,H/2*(1-z)]]); out=cv2.warpAffine(out,M,(W,H),borderMode=cv2.BORDER_REFLECT)
    for k,c in enumerate(cards):
        v=(t-(a+X/2+k*2*BEAT))/0.4
        if v<=0: continue
        e=eout(v); sc=1.35-0.35*e
        if abs(sc-1)>1e-3: c=cv2.resize(c,None,fx=sc,fy=sc,interpolation=cv2.INTER_LINEAR)
        h,w=c.shape[:2]; cx,cy,_=POS[k]; cy-=40*u
        x0,y0=int(cx-w/2),int(cy-h/2); xa,ya=max(x0,0),max(y0,0); xb,yb=min(x0+w,W),min(y0+h,H)
        cc=c[ya-y0:yb-y0,xa-x0:xb-x0]; al=(cc[...,3:4].astype(np.uint16)*int(255*e))//255
        roi=out[ya:yb,xa:xb]
        out[ya:yb,xa:xb]=((cc[...,:3]*al+roi*(255-al))//255).astype(np.uint8)
    return out
def scene(i,t):
    sc=S[i]; a=T[i]-X/2; b=T[i+1]+X/2; u=min(max((t-a)/(b-a),0),1)
    if sc[0]=='gem': return gemf(t)
    if sc[0]=='full': return full(sc,u)
    if sc[0]=='strips': return strips(sc,t,a)
    return pola(i,t,a)
K=[(0,(1.04,1.00,.93),(4,2,0)),(48,(1.03,1.00,.96),(3,2,0)),(50,(1.02,.98,1.02),(3,0,5)),(74,(1.02,.98,1.02),(3,0,5)),
   (76,(.98,.99,1.04),(0,2,6)),(102,(.98,.99,1.04),(0,2,6)),(104,(1.04,1.00,.94),(5,3,0)),(115,(1.04,1.00,.94),(5,3,0)),
   (117,(.97,1.00,1.04),(1,3,6)),(144,(.97,1.00,1.04),(1,3,6)),(146,(1.04,1.00,.95),(4,2,0)),(151,(1.04,1.00,.95),(4,2,0))]
x=np.arange(256,dtype=np.float32)
def grade(im,t):
    for (a,ga,la),(b,gb,lb) in zip(K,K[1:]):
        if a<=t<=b: u=(t-a)/(b-a); u=u*u*(3-2*u); break
    g=[ga[i]+(gb[i]-ga[i])*u for i in range(3)]; l=[la[i]+(lb[i]-la[i])*u for i in range(3)]
    return cv2.merge([cv2.LUT(im[...,c],np.clip(l[c]+x*g[c]*(1-l[c]/255),0,255).astype(np.uint8)) for c in range(3)])
def at(t):
    k=max(j for j in range(len(S)) if T[j]<=t); f=scene(k,t)
    if k+1<len(S) and t>T[k+1]-X/2:
        w=(t-(T[k+1]-X/2))/X; f=cv2.addWeighted(f,1-w,scene(k+1,t),w,0)
    elif k>0 and t<T[k]+X/2:
        w=(t-(T[k]-X/2))/X; f=cv2.addWeighted(scene(k-1,t),1-w,f,w,0)
    return grade(f,t)
if sys.argv[1]=='stills':
    for t in map(float,sys.argv[2:]): Image.fromarray(at(t)).save(f'gem/s3_{t}.jpg',quality=88)
    sys.exit()
cmd=['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-',
 '-i','/home/claude/Old Class (12A) with sax.flac',
 '-vf',f'fade=t=in:st=0:d=0.5,fade=t=out:st={END-2.2:.2f}:d=2.2,ass=caps_v_en.ass,format=yuv420p',
 '-af',f'afade=t=out:st={END-1.5:.2f}:d=1.5','-t',str(END),'-c:v','libx264','-preset','veryfast','-crf','19',
 '-c:a','aac','-b:a','256k','-movflags','+faststart','v3_tmp.mp4']
p=subprocess.Popen(cmd,stdin=subprocess.PIPE)
for k in range(int(round(END*FPS))): p.stdin.write(at(k/FPS).tobytes())
p.stdin.close(); print('exit',p.wait())
