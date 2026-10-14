# Summer in the Autumn - arrangement generator (final version v58)
#
# Pure Python 3, standard library only. Run:   python3 generator/generate.py
# Writes midi/summer-in-the-autumn-v58.mid (480 ticks per beat, 120 BPM).
#
# data/raw8.pkl  - the cleaned transcription of Rado's original guitar take
# data/arr12.pkl - the first full arrangement (rhythm guitar + lead), v12
# Everything else (piano, bass, drums, muted strat, solo, coda) is built here.
# The random seeds are fixed, so the output is the same every time.
import pickle,random,struct,collections,os
HERE=os.path.dirname(os.path.abspath(__file__))
random.seed(11)
R,EV,T0=pickle.load(open(os.path.join(HERE,'data','raw8.pkl'),'rb'))
rh,ld=pickle.load(open(os.path.join(HERE,'data','arr12.pkl'),'rb'))
BAR=1920
def B(k): return (3+(k-2)*4)*480 if k>1 else 0
def barof(t): return 1 if t<1440 else 2+(t-1440)//BAR
chords=("D D D D G G D D A A7 G G7 D A7 D D Bm Bm Em Em A A D F#7 Bm Bm7 Em Em7 A A7 "
        "D D D D G G D D A A7 G G7 D A7 D D "
        "Bm Bm/A G Em A Asus4 D F#7 Bm Bm/A G Em7 Asus4 A7 "
        "D D D D G Em D D/F# A A7 G G7 D A7 D D D D D").split()
assert len(chords)==79
PC={'C':0,'C#':1,'D':2,'D#':3,'E':4,'F':5,'F#':6,'G':7,'G#':8,'A':9,'A#':10,'B':11}
COLOR={'':[0,4,7,2],'7':[0,4,7,10],'m':[0,3,7,10],'m7':[0,3,7,10],'sus4':[0,5,7,2],'maj7':[0,4,7,11]}
def parse(c):
    c,bass=(c.split('/')+[None])[:2]
    root=c[:2] if len(c)>1 and c[1]=='#' else c[:1]; q=c[len(root):]
    r=PC[root]; pcs=[(r+i)%12 for i in COLOR[q]]
    if root=='G' and q=='': pcs=[7,11,2,9]          # Gadd9
    return pcs, PC[bass] if bass else r
def voicings(pcs):
    out=[]
    for lo in range(57,70):
        v=[];cur=lo-1
        # stack chord tones upward from lo, one of each
        order=sorted(pcs,key=lambda p:(p-lo)%12)
        v=[lo+((p-lo)%12) for p in order]
        if v[0]==lo: out.append(sorted(v))
    return out
prev=[62,66,69,76]
def pick(pcs):
    global prev
    best=min(voicings(pcs),key=lambda v:sum(abs(a-b) for a,b in zip(v,prev))+ (4 if max(v)>77 else 0))
    prev=best; return best
def sec(k):
    if k<=16: return 'A'
    if k<=30: return 'B'
    if k<=46: return 'A2'
    if k<=60: return 'B2'
    if k<=64: return 'A3'
    if k<=76: return 'A3'
    return 'end' if k==79 else 'A'
RH={'A':[(0,960),(960,960)],
    'B':[(i*240,220) for i in range(8)],
    'A2':[(0,480),(720,480),(1440,240),(1680,240)],
    'B2':[(i*240,220) for i in range(8)],
    'brk':[(0,1920)],
    'A3':[(0,480),(720,480),(1440,240),(1680,240)]}
LH={'A':[(0,960,'o'),(960,960,'5')],
    'B':[(0,480,'o'),(480,480,'o'),(960,480,'o'),(1440,240,'5'),(1680,240,'ap')],
    'A2':[(0,720,'o'),(720,720,'o'),(1440,240,'5'),(1680,240,'ap')],
    'B2':[(0,480,'o'),(480,480,'o'),(960,480,'o'),(1440,240,'5'),(1680,240,'ap')],
    'brk':[(0,1920,'o')],
    'A3':[(0,720,'o'),(720,720,'o'),(1440,240,'5'),(1680,240,'ap')]}
VEL={'pick':72,'A':74,'B':74,'A2':64,'B2':86,'brk':60,'A3':68,'end':70}
def lowbass(pc): return 35+((pc-35)%12)
ons=collections.defaultdict(dict)
for n in rh:
    kk=1 if n[0]<1440 else 2+(n[0]-1440)//BAR; o=n[0]-B(kk)
    ons[kk][o]=max(ons[kk].get(o,0),n[1]-n[0])
sus_hits={(1 if n[0]<1440 else 2+(n[0]-1440)//BAR, n[0]-B(1 if n[0]<1440 else 2+(n[0]-1440)//BAR)) for n in rh if n[2]==67}
piano=[]
for k in range(1,80):
    pcs,bass=parse(chords[k-1]); V=pick(pcs); st=B(k); S=sec(k)
    lo=lowbass(bass)
    nb=parse(chords[k])[1] if k<79 else bass
    if S=='pick':   # rolled arpeggio up, then held
        for i,p in enumerate(V): piano.append([st+i*240,1440,p,'R',VEL[S]])
        continue
    if S=='end':
        for i,p in enumerate(V+[V[0]+12]): piano.append([st+i*90,st+BAR,p,'R',VEL[S]])
        piano+=[[st,st+BAR,lo,'L',VEL[S]],[st,st+BAR,lo+12,'L',VEL[S]]]
        continue
    if S=='A':   # follow the guitar's strum rhythm
        hits=sorted(ons[k].items()); BL=B(k+1)-st
        for i,(o,l) in enumerate(hits):
            nxt=hits[i+1][0] if i+1<len(hits) else BL
            v=V
            if chords[k-1]=='D' and (k,o) in sus_hits: v=[p+1 if p%12==6 else p for p in V]
            vel=VEL[S]+(8 if o==0 else (0 if o%480==0 else -8))
            piano+=[[st+o,st+nxt-20,p,'R',vel] for p in v]
        offs=[o for o,_ in hits]
        second=720 if 720 in offs else (960 if 960 in offs else None)
        e1=st+(second if second else BL)-20
        piano+=[[st,e1,lo,'L',VEL[S]+6],[st,e1,lo+12,'L',VEL[S]+6]]
        if second: piano+=[[st+second,st+BL-20,lo,'L',VEL[S]+2],[st+second,st+BL-20,lo+12,'L',VEL[S]+2]]
        continue
    for o,l in RH[S]:
        acc=(8 if o==0 else (-4 if S=='A' else 8)) if o in(0,960) else 0
        piano+=[[st+o,st+o+l,p,'R',VEL[S]+acc] for p in V]
    lh=LH[S]
    if S=='A' and nb!=bass:   # slide in only when the chord changes
        lh=[(0,960,'o'),(960,720,'5'),(1680,240,'ap')]
    if k==64:   # walk-up into G
        lh=[(0,960,'o'),(960,480,'w1'),(1440,480,'w2')]
    for o,l,t in lh:
        if t=='o': ps=[lo,lo+12]
        elif t=='5': ps=[lo+7 if lo+7<=47 else lo-5]
        elif t=='ap':
            if nb==bass: ps=[lo+7 if lo+7<=47 else lo-5]
            else: ps=[lowbass(nb)-1]
        elif t=='w1': ps=[lo+2]
        elif t=='w2': ps=[lo+4]
        piano+=[[st+o,st+o+l-10,p,'L',VEL[S]+4] for p in ps]
# split lead: B sections -> own track
for n in ld:
    if n[0]==B(78)+720 and n[2] in (62,54): n[1]=n[0]+1920
for n in ld:
    if B(55)<=n[0]<B(61): n[2]+=12      # last B2 phrase an octave up
for n in ld:
    if n[0]==B(61) and n[2]==69: n[2]=81     # B2 resolves up to A5, like B1's leap
for n in ld:
    if n[0]==B(61) and n[2]==81: n[1]=n[0]+1440            # A5 a bit shorter (3 beats)
for k in (39,69):                                           # last note of the phrase longer
    for n in ld:
        if n[0]==B(k)+960 and n[2] in (69,61): n[1]=n[0]+1440
if not any(n[0]==B(39)+960 and n[2]==61 for n in ld):
    ld.append([B(39)+960,B(39)+960+1440,61,1])              # C#4 double stop under A4
g41=[n for n in ld if n[0]==B(41)+1200 and n[2]==67][0]
ld.append([g41[0],g41[1],59,1])                             # B3 double stop under held G4
for k in (41,71):
    t3=B(k)+960; t35=B(k)+1200
    ld=[n for n in ld if not (n[0]==t3 and n[2] in (67,59) and n[1]-n[0]<=260)]
    for n in ld:
        if n[0]==t35 and n[2] in (67,59): n[0]=t3
inB=lambda t:17<=barof(t)<=30 or 47<=barof(t)<=60
leadA=[n for n in ld if not inB(n[0])]; leadB=[n for n in ld if inB(n[0])]

def vlqb(v):
    b=[v&0x7f];v>>=7
    while v:b.insert(0,(v&0x7f)|0x80);v>>=7
    return bytes(b)
def track(evs):
    evs.sort(key=lambda e:(e[0],e[1]));out=b'';t=0
    for tt,_,data in evs: out+=vlqb(tt-t)+data;t=tt
    return b'MTrk'+struct.pack('>I',len(out)+4)+out+b'\x00\xff\x2f\x00'
def dedupe(notes):
    notes=sorted(notes,key=lambda n:(n[2],n[0])); out=[]
    for n in notes:
        if out and out[-1][2]==n[2] and n[0]<out[-1][1]:
            if n[0]==out[-1][0]: continue
            out[-1][1]=n[0]
        out.append(list(n))
    return [n for n in out if n[1]-n[0]>=30]
def meta_name(s): s=s.encode(); return (0,0,b'\xff\x03'+vlqb(len(s))+s)
def build(name,ch,prog,notes,kind):
    ev=[meta_name(name),(0,0,bytes([0xC0|ch,prog]))]
    g=collections.defaultdict(list)
    for n in dedupe(notes): g[n[0]].append(n)
    for s,grp in g.items():
        pos=(s-1440)%BAR; beat=s%480==0
        for i,n in enumerate(sorted(grp,key=lambda n:n[2])):
            if kind=='band':
                base=n[4]; st=s
            elif kind=='piano':
                base=n[4]
                st=s+(0 if n[3]=='L' else random.randint(0,6))
            else:
                base=n[4] if len(n)>4 else (100 if beat else 92)
                if len(grp)>=2 and n[2]<max(m[2] for m in grp): base-=15
                st=s
            vel=max(40,min(127 if kind=='piano' else 120,base+random.randint(-6,6)))
            ev.append((st,2,bytes([0x90|ch,n[2],vel]))); ev.append((max(st+30,n[1]-2),1,bytes([0x80|ch,n[2],0])))
    return track(ev)

# ================= BASS + DRUMS v2 (soulful, follows the lead) =================
random.seed(5)
def bsec(k):
    if 3<=k<=8: return 'A1L'
    if 9<=k<=16: return 'A1'
    if 17<=k<=30: return 'B1'
    if 31<=k<=46: return 'A2'
    if 47<=k<=60: return 'B2'
    if 61<=k<=76: return 'A3'
DROP=(31,61)
LEADALL=leadA+leadB
BAD=(1,6)
def lead_onsets(t0,t1): return [m for m in LEADALL if t0<=m[0]<t1]
def sounding(t0,t1): return [m for m in LEADALL if m[0]<t1 and t0<m[1]]
def clashes(p,t0,t1): return any((m[2]-p)%12 in BAD for m in sounding(t0,t1))
def scale_for(ch):
    if ch.startswith('G7'): return [7,9,11,0,2,4,5]
    if ch.startswith('F#7'): return [11,1,2,4,6,7,10]
    return [2,4,6,7,9,11,1]
def root_pitch(ch):
    pcs,bp=parse(ch); return 28+((bp-28)%12)
BASSPAT={'B1':[(0,700,'R'),(720,220,'R'),(960,700,'5'),(1680,220,'R')],
         'A2':[(0,700,'R'),(720,700,'R'),(1440,220,'5'),(1680,220,'8')],
         'B2':[(i*240,220,'R' if i not in (4,5) else '5') for i in range(8)],
         'A3':[(0,700,'R'),(720,700,'R'),(1440,220,'5'),(1680,220,'8')],
         'A1L':[(0,1400,'R'),(1440,220,'5')],
         'A1':[(0,700,'R'),(720,220,'R'),(960,700,'5'),(1680,220,'R')]}
BVEL={'A1L':70,'A1':82,'B1':80,'A2':88,'B2':96,'A3':92}
bass=[]; plan={}
def addb(t0,t1,p,v,role):
    if clashes(p,t0,t1):
        return False
    bass.append([t0+4,t1,p,'B',v]); return True
# intro: ascending A-B-C# over the pickup, landing on D
for i,p in enumerate((33,35,37)): bass.append([i*480,i*480+460,p,'B',78+i*4])
bass.append([B(2),B(3)-40,38,'B',90])
skipdown=set()
for k in range(3,77):
    if k in DROP: continue
    S=bsec(k); st=B(k); ch=chords[k-1]; r=root_pitch(ch)
    nxt=k+1; nch=chords[nxt-1]; nr=root_pitch(nch)
    if abs(nr-r)>7: nr+= -12 if nr>r else 12
    if nr<28: nr+=12
    can_lead_on = nxt not in DROP and k!=76
    idle = can_lead_on and not lead_onsets(st+960,st+1920) and S!='A1L'
    pickup = can_lead_on and any(m[0]==st+1680 for m in LEADALL)
    pat=list(BASSPAT[S]); v=BVEL[S]
    if k==64: pat=[(0,940,'R'),(960,460,'w1'),(1440,460,'w2')]; idle=False; pickup=False
    cut = 960 if idle else (1680 if (pickup or nch!=ch) and can_lead_on and plan.get(k-1)!='ant' else 1920)
    for o,l,t in pat:
        if o==0 and k in skipdown: continue
        if o>=cut: continue
        p={'R':r,'5':r+7,'8':r+12,'w1':r+2,'w2':r+4}[t]
        l=min(l,cut-o-20)
        if not addb(st+o,st+o+l,p,v+(6 if o==0 else 0),t):
            addb(st+o,st+o+l,r,v,'R')
    if idle:
        sc=scale_for(ch)
        if nr!=r:   # stepwise walk into the next root
            d=1 if nr>r else -1; seq=[]; p=nr
            while len(seq)<4:
                p-=d
                while p%12 not in sc: p-=d
                seq.insert(0,p)
        else:       # root-5-6-octave soul lick
            six=r+9 if (r+9)%12 in sc else r+8
            seq=[r,r+7,six,r+12]
        if min(seq)<28: seq=[p+12 for p in seq]
        for i,p in enumerate(seq):
            t0=st+960+i*240
            if not addb(t0,t0+220,p,v-4+i*3,'fill'):
                for alt in (r,r+7,r+12):
                    if addb(t0,t0+220,alt,v-6,'fill'): break
        plan[k]='fill'
    elif (pickup or nch!=ch) and can_lead_on and plan.get(k-1)!='ant':
        # anticipate: next root on the & of 4, tied over the barline
        if addb(st+1680,st+1920+460,nr,v+6,'ant'):
            skipdown.add(nxt); plan[k]='ant'
        else:
            addb(st+1680,st+1900,r,v,'R')

KICK,SNARE,STICK,HH,OHH,CRASH,RIDE,T1,T2,T3,PHH=36,38,37,42,46,49,51,48,47,45,44
drums=[]
def hit(t,p,v,jit=0): 
    t=t+(random.randint(-jit,jit) if jit else 0)
    drums.append([max(0,t),max(0,t)+60,p,'D',max(25,min(127,v+random.randint(-5,5)))])
fillcount=0
for k in range(17,77):
    if k in DROP: continue
    S=bsec(k); st=B(k)
    last = k in (46,76)
    first= k in (17,32,47,62,65,73)
    if first: hit(st,CRASH,104)
    stop = 960 if last else (1680 if plan.get(k)=='ant' else (960 if plan.get(k)=='fill' else 1920))
    # cymbals
    step=120 if S=='B2' else 240
    for o in range(0,1920,step):
        if o>=stop and not (plan.get(k)=='fill' and not last): break
        on8=o%240==0; on4=o%480==0
        if S=='A3': p=RIDE; v=84 if on4 else (72 if on8 else 56)
        elif S=='B1': p=HH; v=66 if on4 else 54
        elif S=='A2': p=HH; v=78 if on4 else 64
        else: p=HH; v=(90 if on4 else (74 if on8 else 52))
        hit(st+o,p,v,jit=6 if o else 0)
    # kick locks with the bass + accents the lead's syncopations
    kick_t={0}|{b[0]-4-st for b in bass if st<=b[0]-4<st+1920 and (b[0]-4-st)%240==0 and (b[0]-4-st) in (0,720,960,1680) }
    for m in LEADALL:
        o=m[0]-st
        if 0<o<1920 and o%480==240 and m[1]-m[0]>=480: kick_t.add(o)
    for o in sorted(kick_t):
        if last and o>=960: continue
        hit(st+o,KICK,98 if o==0 else 84)
    # backbeat (slightly laid back) + ghost notes
    for o in (480,1440):
        if last and o>=960: continue
        if plan.get(k)=='fill' and o==1440: 
            hit(st+o+6,SNARE if S!='B1' else STICK,92); continue
        hit(st+o+6, STICK if S=='B1' else SNARE, 80 if S=='B1' else (98 if S!='B2' else 106))
    if S!='B1':
        for o in (360,1080,1320):
            if (last and o>=960) or o>=stop: continue
            if random.random()<0.75: hit(st+o,SNARE,32)
    # punch the anticipations
    if plan.get(k)=='ant':
        hit(st+1680,KICK,96); hit(st+1680,OHH,86)
        if k+1 in (47,65,73): hit(st+1680,CRASH,100)
    # answer the lead when it leaves space
    if plan.get(k)=='fill' and not last:
        fillcount+=1
        if fillcount%2:   # light: ghost-snare pickup + tom
            for o,p,v in ((1560,SNARE,48),(1680,SNARE,62),(1800,T1,76)): hit(st+o,p,v)
        else:
            for o,p,v in ((1440,SNARE,70),(1560,SNARE,58),(1680,T1,80),(1800,T2,84)): hit(st+o,p,v)
    if last:   # section-end fill on beats 3-4
        seq=[SNARE,SNARE,SNARE,SNARE,T1,T1,T2,T3]
        for i,p in enumerate(seq): hit(st+960+i*120,p,72+i*4)
        hit(st+960,KICK,82)
hit(B(77),CRASH,100); hit(B(77),KICK,96)
name=b'Summer in the Autumn'
t0=T0.replace(b'\xff\x03\x00',b'\xff\x03'+bytes([len(name)])+name)
t0=b'MTrk'+struct.pack('>I',len(t0)-8)+t0[8:]


# ================= B REWORK: piano melody + arpeggios, guitar doubles melody =================
def _bar(t): return 2+(t-1440)//BAR if t>=1440 else 1
inBB=lambda t: 17<=_bar(t)<=30 or 47<=_bar(t)<=60
_NOTE={'C':0,'C#':1,'D':2,'D#':3,'E':4,'F':5,'F#':6,'G':7,'G#':8,'A':9,'A#':10,'B':11}
def _mp(nm): return _NOTE[nm[:-1]]+12*(int(nm[-1])+1)
mel=[list(n) for n in leadB]
p51=[n for n in mel if B(51)<=n[0]<B(52)]; p59=[n for n in mel if B(59)<=n[0]<B(60)]
mel=[n for n in mel if not (B(51)<=n[0]<B(52) or B(59)<=n[0]<B(60))]
mel+=[[n[0]-B(59)+B(51),min(n[1]-B(59)+B(51),B(52)+240),n[2],n[3]] for n in p59]
mel+=[[n[0]-B(51)+B(59),min(n[1]-B(51)+B(59),B(60)+240),n[2],n[3]] for n in p51]
mel.sort()
piano=[n for n in piano if not inBB(n[0])]
def triad(name):
    nm=name.split('/')[0]; bass=name.split('/')[1] if '/' in name else None
    r=_NOTE[nm[:2]] if len(nm)>1 and nm[1]=='#' else _NOTE[nm[:1]]
    q=nm[len([c for c in nm[:2] if c in 'ABCDEFG#'])] if False else nm[(2 if len(nm)>1 and nm[1]=='#' else 1):]
    minor=q.startswith('m') and not q.startswith('maj')
    sus=q.startswith('sus4')
    tones=[r,(r+(5 if sus else (3 if minor else 4)))%12,(r+7)%12]
    return tones,(_NOTE[bass] if bass else r)
for k in list(range(17,31))+list(range(47,61)):
    st=B(k); tones,bp=triad(chords[k-1]); sec_=1 if k<=30 else 2
    up=24 if k<=30 else 12
    for n in mel:
        if st<=n[0]<B(k+1):
            v=(100 if sec_==1 else 106)+(6 if (n[0]-st)%480==0 else 0)
            piano.append([n[0],n[1],n[2]+up,'R',v])
            if n[2]+up-12>=57: piano.append([n[0],n[1],n[2]+up-12,'R',v-8])   # melody in octaves
    # --- Bach-style broken chords (Prelude in C figure): bass, tenor held; upper three notes roll twice
    bar_mel={n[2]%12 for n in mel if n[0]<B(k+1) and n[1]>st}
    if tones[0]==9 and 2 in bar_mel: tones=[9,4]          # D in melody over A: leave out C#
    pcs=sorted(set(tones))
    bass_=40+((bp-40)%12)                                  # E2..D#3 (final pitch)
    ten=[bass_+d for d in range(3,10) if (bass_+d)%12 in pcs and (bass_+d)%12!=bp]
    ten=ten[0] if ten else bass_+7
    cands=[]
    for s0 in range(max(55,ten+1),67):
        if s0%12 not in pcs: continue
        st3=[s0]; p=s0
        while len(st3)<3:
            p+=1
            while p%12 not in pcs: p+=1
            st3.append(p)
        if st3[-1]<=74: cands.append(st3)
    if 'BPREV' not in globals(): globals()['BPREV']=None
    up3=min(cands,key=lambda c:(sum(abs(x-y) for x,y in zip(c,BPREV)) if BPREV else abs(c[0]-60)))
    globals()['BPREV']=up3
    base_v=(80 if sec_==1 else 86)
    hold=940 if plan.get(k)=='fill' else 1900
    fig=[(0,bass_,hold,base_v+8),(240,ten,hold-240,base_v)]
    for j,(o,p) in enumerate([(480,up3[0]),(720,up3[1]),(960,up3[2]),(1200,up3[0]),(1440,up3[1]),(1680,up3[2])]):
        fig.append((o,p,220 if j<5 else 220,base_v-2+(4 if o in (960,) else 0)))
    for o,p,l,v in fig:
        piano.append([st+o,st+o+l,p-12,'L',v])            # (-12: the B part is lifted an octave later)
# keep the rolling figure clear of the bass guitar's passing notes
_new=[]
for n in piano:
    if n[3]=='L' and inBB(n[0]):
        k=_bar(n[0]); tns,_=triad(chords[k-1]); pcs=set(tns)
        def _cl(q): return any(b[0]<n[1] and n[0]<b[1] and ((q+12)-b[2])%12 in (1,6) for b in bass)
        if _cl(n[2]):
            alts=sorted([q for q in range(n[2]-5,n[2]+6) if q%12 in pcs and not _cl(q)],key=lambda q:abs(q-n[2]))
            if not alts: continue
            n=[n[0],n[1],alts[0],n[3],n[4]]
    _new.append(n)
piano=_new
BMEL=mel
leadB=[]
# ================= CODA (replaces old outro, from old bar 77) =================
C0=B(77)
def trunc(lst):
    out=[]
    for n in lst:
        if n[0]>=C0: continue
        if n[1]>C0: n=list(n); n[1]=C0
        out.append(n)
    return out
piano,leadA,leadB,bass,drums=trunc(piano),trunc(leadA),trunc(leadB),trunc(bass),trunc(drums)
NC=26
CB=lambda c: C0+(c-1)*BAR          # coda bar c (1-based)
cchords=[['D','D','G','G'][(c-1)%4] for c in range(1,25)]+['D','D']
def stage(c): return 1 if c<=8 else (2 if c<=16 else (3 if c<=24 else 4))
NOTE={'C':0,'C#':1,'D':2,'D#':3,'E':4,'F':5,'F#':6,'G':7,'G#':8,'A':9,'A#':10,'B':11}
def mp(nm): return NOTE[nm[:-1]]+12*(int(nm[-1])+1)
# --- motif (lead guitar A), fading gently
motif=[]
unit=[(0,.5,'G4'),(.5,3,'F#4'),(3.5,.5,'F#4'),(4,.5,'G4'),(4.5,1,'F#4'),(5.5,2,'D4')]
for pair in range(12):
    base=CB(1+pair*2); vel=int(94-20*pair/11)
    for o,d,nm in unit:
        if pair in (8,9,11) and nm=='D4': d=1.5
        motif.append([base+int(o*480),base+int((o+d)*480)-10,mp(nm),1,vel])
e=CB(25)
motif+= [[e,e+240,mp('G4'),1,78],[e+240,e+720,mp('F#4'),1,76],[e+720,CB(27)-40,mp('D4'),1,78],[e+720,CB(27)-40,mp('F#3'),1,60]]
leadA+=motif
# --- solo (second guitar): (bar, beat, beats, note, bend semitones, vibrato)
S=[(1, 3, 5, 'E5', 2, 1),
 (2, 4, 1, 'D5', 0, 0),
 (3, 1, 2, 'B4', 0, 1),
 (3, 3, 1, 'D5', 0, 0),
 (3, 4, 1, 'B4', 0, 0),
 (4, 1, 3, 'A4', 2, 1),
 (5, 2.5, 0.5, 'F#5', 0, 0),
 (5, 3, 0.5, 'E5', 0, 0),
 (5, 3.5, 1, 'D5', 0, 0),
 (5, 4.5, 0.5, 'B4', 0, 0),
 (6, 1, 3, 'A4', 0, 1),
 (7, 1, 1, 'D5', 0, 0),
 (7, 2, 2, 'E5', 2, 1),
 (7, 4, 1, 'D5', 0, 0),
 (8, 1, 3, 'B4', 0, 1),
 (9, 1, 0.5, 'D5', 0, 0),
 (9, 1.5, 0.5, 'E5', 0, 0),
 (9, 2, 1, 'F#5', 0, 0),
 (9, 3, 2, 'A5', 2, 1),
 (10, 1, 2, 'A5', 0, 1),
 (10, 3, 0.5, 'F#5', 0, 0),
 (10, 3.5, 0.5, 'E5', 0, 0),
 (10, 4, 1, 'D5', 0, 0),
 (11, 1, 0.5, 'E5', 0, 0),
 (11, 1.5, 0.5, 'D5', 0, 0),
 (11, 2, 1, 'B4', 0, 0),
 (11, 3, 0.5, 'D5', 0, 0),
 (11, 3.5, 1.5, 'A4', 2, 1),
 (12, 1, 2, 'D5', 0, 1),
 (12, 3, 0.5, 'B4', 0, 0),
 (12, 3.5, 0.5, 'A4', 0, 0),
 (12, 4, 1, 'B4', 0, 0),
 (13, 1, 0.5, 'A5', 0, 0),
 (13, 1.5, 1, 'B5', 0, 0),
 (13, 2.5, 0.5, 'D6', 0, 0),
 (13, 3, 2, 'A5', 0, 1),
 (14, 1, 0.5, 'A5', 0, 0),
 (14, 1.5, 0.5, 'B5', 0, 0),
 (14, 2, 0.5, 'A5', 0, 0),
 (14, 2.5, 0.5, 'F#5', 0, 0),
 (14, 3, 1.5, 'E5', 2, 1),
 (15, 1, 0.5, 'D5', 0, 0),
 (15, 1.5, 0.5, 'E5', 0, 0),
 (15, 2, 0.5, 'B4', 0, 0),
 (15, 2.5, 0.5, 'D5', 0, 0),
 (15, 3, 0.5, 'E5', 0, 0),
 (15, 3.5, 0.5, 'F#5', 0, 0),
 (15, 4, 3, 'A5', 2, 1),
 (16, 3, 0.5, 'A5', 0, 0),
 (16, 3.5, 0.5, 'G5', 0, 0),
 (16, 4, 0.5, 'E5', 0, 0),
 (16, 4.5, 0.5, 'D5', 0, 0),
 (17, 1, 2, 'D5', 0, 1),
 (17, 3, 0.5, 'D5', 0, 0),
 (17, 3.5, 1, 'E5', 0, 0),
 (18, 1, 1, 'F#5', 0, 0),
 (18, 2, 2, 'A5', 0, 1),
 (18, 4, 1, 'C#6', 0, 0),
 (19, 1, 3, 'D6', 0, 1),
 (19, 4.5, 2, 'D6', 0, 1),
 (20, 3.5, 0.5, 'D6', 0, 0),
 (20, 4, 1, 'C#6', 0, 0),
 (21, 1, 0.5, 'B5', 0, 0),
 (21, 1.5, 1.5, 'A5', 0, 1),
 (21, 3, 2, 'A5', 2, 1),
 (22, 1, 0.5, 'D6', 0, 0),
 (22, 1.5, 0.5, 'B5', 0, 0),
 (22, 2, 0.5, 'A5', 0, 0),
 (22, 2.5, 0.5, 'F#5', 0, 0),
 (22, 3, 1, 'A5', 0, 0),
 (22, 4, 1, 'B5', 0, 0),
 (23, 1, 2, 'D6', 2, 1),
 (23, 3, 0.5, 'D6', 0, 0),
 (23, 3.5, 0.5, 'B5', 0, 0),
 (23, 4, 1, 'A5', 0, 0),
 (24, 1, 0.5, 'B5', 0, 0),
 (24, 1.5, 0.5, 'A5', 0, 0),
 (24, 2, 0.5, 'F#5', 0, 0),
 (24, 2.5, 2.5, 'E5', 2, 1),
 (25, 1, 8, 'D5', 0, 1)]
solo=[]   # [start,end,pitch,bend,vib,vel]
for c,bt,d,nm,bd,vb in S:
    st_=CB(c)+int((bt-1)*480); en=st_+int(d*480)-15
    vel={1:86,2:96,3:106,4:98}[stage(c)]
    solo.append([st_,min(en,CB(27)-40),mp(nm),bd,vb,vel])
SOLOCH=4
ons=sorted({n[0] for n in BMEL})
for i,t in enumerate(ons):
    k=_bar(t); nxt=ons[i+1] if i+1<len(ons) else t+960
    end=min(nxt-10,t+1440, B(k+1)+960)
    if (k<=30 and k>=31) : pass
    ch_=chords[k-1]
    base=_mp('G#4') if ch_.startswith('F#7') else _mp('A4')
    first_in_bar = not any(B(k)<=u<t for u in ons)
    if ch_.startswith('F#7'): bd=2                     # G# bent up to A#
    else:
        idx=sum(1 for u in ons if B(k)<=u<t)
        bd=-2 if idx%2==0 else 2                     # down (B->A), then up (A->B)
    solo.append([t,end,base,bd,1 if end-t>=470 else 0,62 if k<=30 else 68])
solo.sort()
for i in range(len(solo)-1):
    if solo[i][1]>solo[i+1][0]-10: solo[i][1]=solo[i+1][0]-10
solo=[x for x in solo if not inBB(x[0])]
LICKS=[ # (bar, beat, beats, note, bend: +2 up / -2 pre-bent release / 0, vibrato)
 (19,2.5,.5,'G4',0,0),(19,3,1.5,'A4',2,1),            # Em: A bent up to B
 (20,1.5,.5,'D5',0,0),(20,2,2.5,'B4',0,1),
 (24,1.5,1,'C#5',0,1),(24,2.5,2,'A#4',0,1),           # F#7: C# released to B, settles on A#
 (27,2.5,.5,'B4',0,0),(27,3,1.5,'D5',2,1),            # Em: echo, higher (D bent up to E)
 (28,1.5,.5,'E5',0,0),(28,2,2.5,'B4',0,1),
 (49,2.5,.5,'B4',0,0),(49,3,1.5,'D5',2,1),            # B2: longer and higher
 (50,1.5,.5,'G5',0,0),(50,2,.5,'F#5',0,0),(50,2.5,2,'E5',0,1),
 (54,1.5,.5,'E5',0,0),(54,2,1,'C#5',0,1),(54,3,1.5,'A#4',0,1),
 (57,2.5,.5,'D5',0,0),(57,3,1.5,'A5',2,1),
 (58,1.5,.5,'A5',0,0),(58,2,.5,'G5',0,0),(58,2.5,2,'E5',0,1)]
for c,bt,d,nm,bd,vb in LICKS:
    t=B(c)+int((bt-1)*480); solo.append([t,t+int(d*480)-15,_mp(nm),bd,vb,84 if c<=30 else 92])
solo.sort()
bends=[]   # (tick, value)
_prebend_starts=set(x[0] for x in solo if x[3]<0)
def solo_pre_flag(t): return t in _prebend_starts
for st_,en,p,bd,vb,vel in solo:
    centre=8192
    if bd<0:
        pre=8192+int(8191*(-bd)/2); bends.append((st_,pre)); t0=st_+90
        for i in range(1,9): bends.append((t0+i*22,int(pre-(pre-8192)*i/8)))
        centre=8192; vstart=t0+200; bd=0
    elif bd:
        target=8192+int(8191*bd/2); t0=st_+60
        for i in range(1,9): bends.append((t0+i*20,int(8192+(target-8192)*i/8)))
        centre=target; vstart=t0+240
    elif 'vstart' not in dir() or True:
        if not (bends and bends[-1][0]>=st_ and centre==8192 and solo_pre_flag(st_)): vstart=st_+240
    if vb:
        amp=800 if bd else 480; t=vstart+(120 if bd else 0); t1=t; ph=0
        import math
        while t<en-30:
            ease=min(1,(t-t1)/240)
            val=int(centre+amp*ease*math.sin(ph)); bends.append((t,max(0,min(16383,val))))
            t+=20; ph+=2*math.pi*20/175
    nxt=[x[0] for x in solo if x[0]>st_]
    rs=min(nxt)-1 if nxt else en+480
    bends.append((max(en+1,min(rs,en+480)),8192))
# --- piano
for c in range(1,NC+1):
    pcs,bp=parse(cchords[c-1])
    if cchords[c-1]=='G': pcs=[7,11,2,6]
    V=pick(pcs); st_=CB(c); lo=35+((bp-35)%12)
    sg=stage(c)
    if sg==4:
        if c==25:
            for i,p in enumerate(V+[V[0]+12]): piano.append([st_+i*90,CB(27)-40,p,'R',70])
            piano+=[[st_,CB(27)-40,lo,'L',76],[st_,CB(27)-40,lo+12,'L',76]]
        continue
    if sg==1:
        ons=[0,480,720,960,1200,1680] if c%2 else [0,240,720,1200,1440,1680]
        rh=[(o,(ons[i+1] if i+1<len(ons) else 1920)-o-20) for i,o in enumerate(ons)]
        lh=[(0,700,0),(720 if 720 in ons else 960,1180,0)]; v=62
    elif sg==2: rh=[(0,460),(720,460),(1440,220),(1680,220)]; lh=[(0,700,0),(720,700,0),(1440,460,7)]; v=72
    else: rh=[(i*240,220) for i in range(8)]; lh=[(i*480,460,0 if i!=3 else 7) for i in range(4)]; v=80
    for o,l in rh: piano+=[[st_+o,st_+o+l,p,'R',v+(8 if o==0 else 0)] for p in V]
    for o,l,iv in lh:
        q=lo+iv if lo+iv<=47 else lo+iv-12
        piano+=[[st_+o,st_+o+l,q,'L',v+6],[st_+o,st_+o+l,q+12,'L',v+6]] if iv==0 else [[st_+o,st_+o+l,q,'L',v+2]]
# --- bass (clash-checked against motif + solo)
CODALEAD=[m for m in motif]+[[n[0],n[1],n[2]] for n in solo]
def cclash(p,t0,t1): return any((m[2]-p)%12 in (1,6) for m in CODALEAD if m[0]<t1 and t0<m[1])
def cb(t0,t1,p,v,alt=None):
    if not cclash(p,t0,t1): bass.append([t0+4,t1,p,'B',v]); return True
    if alt is not None and not cclash(alt,t0,t1): bass.append([t0+4,t1,alt,'B',v]); return True
    return False
skip=set()
for c in range(1,NC+1):
    st_=CB(c); ch=cchords[c-1]; r=28+((PC[ch]-28)%12); sg=stage(c)
    nch=cchords[c] if c<NC else ch; nr=28+((PC[nch]-28)%12)
    if abs(nr-r)>7: nr+=-12 if nr>r else 12
    if sg==4:
        if c==25: cb(st_,CB(27)-40,38,92)
        continue
    change = nch!=ch
    pat={1:[(0,1400,0),(1440,220,7)],2:[(0,700,0),(720,700,0),(1440,220,7),(1680,220,12)],
         3:[(i*240,220,0 if i not in (4,5) else 7) for i in range(8)]}[sg]
    if c==24:   # the intro line returns: A-B-C# -> D
        cb(st_,st_+460,r,96)
        for i,p in enumerate((33,35,37)): cb(st_+480*(i+1),st_+480*(i+1)+440,p,90+i*4)
        continue
    for o,l,iv in pat:
        if o==0 and c in skip: continue
        if change and o>=1680: continue
        cb(st_+o,st_+o+l,r+iv,{1:74,2:84,3:94}[sg]+(6 if o==0 else 0),r)
    if change:
        if cb(st_+1680,st_+1920+460,nr,{1:80,2:90,3:100}[sg]): skip.add(c+1)
# --- drums
def dh(t,p,v): drums.append([t,t+60,p,'D',max(25,min(127,v+random.randint(-5,5)))])
KICK,SNARE,STICK,HH,OHH,CRASH,RIDE,T1,T2,T3=36,38,37,42,46,49,51,48,47,45
for c in range(1,NC+1):
    st_=CB(c); sg=stage(c)
    if c==25: dh(st_,CRASH,108); dh(st_,KICK,100); continue
    if c==26: continue
    if c in (1,9,17,21): dh(st_,CRASH,96 if c>1 else 88)
    endfill = c in (8,16,24)
    lim=1440 if c==24 else (1680 if endfill else 1920)
    if sg==1:
        for o in range(0,lim,480): dh(st_+o,HH,52)
        for o in (480,1440):
            if o<lim: dh(st_+o+6,STICK,62)
        dh(st_,KICK,82); dh(st_+960,KICK,70)
    elif sg==2:
        for o in range(0,lim,240): dh(st_+o,HH,72 if o%480==0 else 58)
        for o in (480,1440):
            if o<lim: dh(st_+o+6,SNARE,94)
        for o in (0,720,960): dh(st_+o,KICK,90 if o==0 else 80)
        for o in (360,1320):
            if o<lim and random.random()<.7: dh(st_+o,SNARE,32)
    else:
        for o in range(0,lim,240): dh(st_+o,RIDE,86 if o%480==0 else 70)
        for o in (480,1440):
            if o<lim: dh(st_+o+6,SNARE,106)
        for o in (0,720,960,1200): dh(st_+o,KICK,96 if o==0 else 84)
        for o in (360,1080,1320):
            if o<lim and random.random()<.75: dh(st_+o,SNARE,34)
        if c%2==0 and not endfill: dh(st_+1680,OHH,84)
    if endfill:
        if c==24:
            for i,p in enumerate([SNARE,SNARE,T1,T1,T2,T2,T3,T3]): dh(st_+1440-480+480+i*60 if False else st_+1440+i*60,p,80+i*4)
        else:
            for i,p in enumerate([SNARE,SNARE,T1,T2]): dh(st_+1680+i*60,p,70+i*6 if sg==1 else 80+i*6)
pianoB=[n for n in piano if inBB(n[0])]
for n in pianoB:
    if n[3]=='L': n[2]+=12      # whole B piano part an octave up (left hand too)
pk=[n for n in leadA if n[0]==B(16)+1680]
for n in pk:
    for o,dv in ((24,0),(12,-8)): pianoB.append([n[0],n[1],n[2]+o,'R',100+dv])
res=[n for n in leadA if n[0]==B(61) and n[2]==81]
leadA=[n for n in leadA if not (n[0]==B(61) and n[2]==81)]
for n in res:
    for o,dv in ((12,0),(0,-8)): pianoB.append([n[0],n[1],n[2]+o,'R',106+dv])
guitarB=[[n[0],n[1],n[2],2,58] for n in pianoB if n[3]=='L']   # clean guitar doubles the Bach figure, softly
for n in pianoB: n[4]=min(127,int(round(n[4]*1.223*1.122)))   # +3.5 dB, then +2 dB
BACH=[n for n in pianoB if n[3]=='L']; pianoB=[n for n in pianoB if n[3]!='L']   # set aside while ornamenting the melody

# ================= v37: right-hand accents + ornaments in the B piano melody =================
NEWB=[]
def _t(k,beat): return B(k)+int(round((beat-1)*480))
def _top(t):
    c=[n for n in pianoB if n[0]<=t<n[1]]
    return max(c,key=lambda n:n[2])
def stab(k,beat,pcs,lo=None,v=112,maxlen=440):
    t=_t(k,beat); T=_top(t); low=T[2]-12 if lo is None else lo
    have={n[2] for n in pianoB if n[0]<=t<n[1]}
    L=min(T[1]-t,maxlen)
    for p in range(low+1,T[2]):
        if p%12 in pcs and p not in have:
            x=[t,t+L,p,'R',v]; pianoB.append(x); NEWB.append(x)
def grace(k,beat,gp,v=100,gl=50):
    t=_t(k,beat); T=max([n for n in pianoB if n[0]==t],key=lambda n:n[2])
    for n in pianoB:
        if n[0]<t-gl<n[1] and abs(n[2]-gp)<=7: n[1]=t-gl
    x=[t-gl,t,gp,'R',v]; pianoB.append(x); NEWB.append(x)
def orn(k,beat,seq,v=108):
    """split the held top note at `beat`, play seq [(pitch,ticks)...], then let the main note ring on"""
    t=_t(k,beat); T=_top(t); end=T[1]; T[1]=t
    for p,d in seq:
        x=[t,t+d-5,p,'R',v]; pianoB.append(x); NEWB.append(x); t+=d
    if end-t>60:
        x=[t,end,T[2],'R',v]; pianoB.append(x); NEWB.append(x)
D6,E6,Cs6,C6,F6,Fs6,Fs5=86,88,85,84,89,90,78
Bm7={11,2,6,9}; Dm={2,6,9}; Bm={11,2,6}; Amaj={9,1,4}; F7={6,10,1,4}; A7={9,1,4,7}
# --- B1 (lighter)
stab(16,4.5,Bm7)                 # first note of B: Bm7 hit, with the bass anticipation
grace(19,1,D6)                   # slide into the long E (before Gilmour's lick)
orn(22,3,[(E6,120),(D6,120),(Cs6,120)])            # turn on the long D
stab(22,4.5,Dm)                  # D chord hit with the bass/kick/open-hat anticipation
grace(23,1,F6)                   # blue note: F (b3) crushed into F#
stab(25,1,Bm)                    # second phrase starts
orn(26,2.5,[(E6,60),(D6,60)],v=104)                # mordent
orn(30,2,[(D6,60),(E6,60)],v=104)                  # mordent
# --- B2 (more colour)
stab(47,1.5,Bm)                  # first note of B2
orn(48,2.25,[(E6,60),(D6,60)],v=104)
grace(49,1,D6)
stab(51,1.5,Amaj,v=106); stab(51,3.5,Amaj,v=110)   # punch the syncopations (with the bass eighths)
orn(52,2.5,[(E6,120),(D6,120)]*2,v=102)            # trill on the sus4 D (16ths, playable)
grace(53,1,F6)                   # blue note into the climax F#
stab(53,1,Dm)                    # D chord hit on the B2 climax
stab(55,1,Bm)
grace(55,2,F6+0,v=98)            # blue note: F (b5 over Bm) into F#
orn(56,2.5,[(E6,60),(D6,60)],v=104)
stab(59,4.5,A7)                  # top of the run: A7 hit with the anticipation
orn(60,3.5,[(C6,80),(Cs6,80)],v=104)             # bluesy C -> C# -> back to D
# v39: in the climbing-run bars, drop the right hand's lower notes where they run into the left hand
def _hit(m): return any(n[0]<m[1] and m[0]<n[1] and n[2]>=m[2] for n in BACH)
_top_at=lambda t: max(n[2] for n in pianoB if n[3]=='R' and n[0]==t)
DROPPED=[m for m in pianoB if m[3]=='R' and _bar(m[0]) in (21,29,51,59) and m[2]<_top_at(m[0]) and _hit(m)]
pianoB=[m for m in pianoB if m not in DROPPED]
pianoB+=BACH
pianoB.sort()
piano=[n for n in piano if not inBB(n[0])]
# ================= v40: B1 becomes Asya's rap verse =================
# piano melody out in B1 bars 17-28 (the rap bars); keep the Bach arpeggios ('L'),
# the two chord hits (22 beat 4.5, 25 beat 1) and the bar 29-30 climb into A2
_keep=set(id(n) for n in NEWB if n[4]==112)
pass   # v44: full B1 piano restored (as in v39)
# rap guide: (syllable, position in 16ths, stressed); one line per bar, bars 17-28
RAP=[   # v41: relaxed flow, mostly 8th notes (about 4-5 syllables a second)
 ([('стра',0,1),('ни',2,0),('ци',3,0),('по',6,0),('пръс',8,1),('ти',10,0),('те',12,0)],14),
 ([('тя',0,1),('е',2,0),('от',4,0),('чев',6,0),('ръс',8,1),('ти',10,0),('те',12,0)],14),
 ([('при',0,0),('глу',2,0),('ше',4,1),('на',6,0),('свет',8,0),('ли',10,0),('на',12,1)],15),
 ([('мис',0,1),('ли',2,0),('спле',4,1),('те',6,0),('ни',8,0),('в смо',10,0),('ла',12,1)],15),
 ([('пог',0,1),('лед',2,0),('впе',4,1),('рен',6,0),('във',8,0),('ек',9,0),('ра',10,1),('на',12,0)],14),
 ([('тър',0,1),('си',2,0),('не',4,1),('я',6,0),('и',8,1),('ма',9,0),('вя',10,1),('ра',12,0)],14),
 ([('ду',0,1),('ми',2,0),('пла',4,1),('ва',6,0),('щи',7,0),('в кар',8,0),('ти',10,1),('на',12,0)],14),
 ([('ис',0,1),('ка',1,0),('точ',2,1),('но',3,0),('не',4,1),('я',6,0),('той',8,1),('да',10,0),('и',12,1),('ма',14,0)],16),
 ([('пя',0,1),('на',2,0),('във',3,0),('ка',4,0),('фе',6,1),('с мля',8,1),('ко',10,0)],12),
 ([('тър',0,1),('си',2,0),('знак',4,1),('във',6,0),('вся',8,1),('ко',10,0)],12),
 ([('дреб',0,1),('но',2,0),('ми',4,1),('ло',6,0),('из',8,0),('ре',9,0),('че',10,1),('ни',12,0),('е',13,0)],15),
 ([('деб',0,1),('не',2,0),('с по',3,0),('ви',4,1),('ше',6,0),('но',8,0),('бде',10,1),('ни',12,0),('е',13,0)],16)]
# notes follow the chord of each bar, like a speaking voice: normal / stressed (higher) / line end (falls)
VOICE={'Bm':(62,66,59),'Bm7':(62,66,57),'Em':(64,67,59),'Em7':(64,67,62),'A':(64,69,61),
       'D':(66,69,62),'F#7':(66,70,58),
       'Bm/A':(62,66,57),'G':(62,67,59),'Asus4':(64,69,62),'A7':(64,69,61)}
rapnotes=[]   # [start,end,pitch,syllable,vel]
for i,(line,endp) in enumerate(RAP):
    st=B(17+i); lo,hi,fall=VOICE[chords[17+i-1]]
    for j,(sy,p,acc) in enumerate(line):
        last=j+1==len(line)
        nxt=line[j+1][1] if not last else endp
        pitch=fall if last else (hi if acc else lo)
        rapnotes.append([st+p*120, st+nxt*120-20, pitch-12, sy, 127 if acc else 95])   # v42: octave down, +9 dB (capped at 127)
# v42: B2 cello variation - same speaking-rhythm idea, new patterns, no words yet (bars 47-58)
_P={1:([(0,1),(2,0),(4,1),(6,0),(7,0),(8,1),(10,0),(12,0)],14),
    2:([(2,0),(4,1),(6,0),(8,1),(10,0),(11,0),(12,1)],15),
    3:([(0,1),(1,0),(2,1),(4,0),(6,1),(8,0),(10,1),(12,0)],14),
    4:([(0,1),(3,0),(4,1),(6,0),(8,1),(12,0)],14)}
for i,pk in enumerate([1,2,1,4, 3,2,3,4, 1,2,3,4]):
    k=47+i; st=B(k); lo,hi,fall=VOICE[chords[k-1]]; pat,endp=_P[pk]
    for j,(p,acc) in enumerate(pat):
        last=j+1==len(pat); nxt=pat[j+1][0] if not last else endp
        pitch=fall if last else (hi if acc else lo)
        rapnotes.append([st+p*120, st+nxt*120-20, pitch-12, None, 127 if acc else 95])
# ================= v49: modern open texture in A1, A2, A3 (each with its own piano + cello variation) =================
SECTIONS={'A1':range(2,17),'A2':range(32,47),'A3':range(62,77)}      # old numbering; drop bars 31 and 61 untouched
def _rub2(p,a,b,lists):
    for L in lists:
        for x in L:
            if x[0]<b and a<x[1]:
                d=abs(p-x[2])
                if d in (1,11,13) or d%12==6: return True
    return False
_PC={'C':0,'C#':1,'D':2,'D#':3,'E':4,'F':5,'F#':6,'G':7,'G#':8,'A':9,'A#':10,'B':11}
def _root(ch): c=ch.split('/')[0]; return _PC[c[:2]] if len(c)>1 and c[1]=='#' else _PC[c[0]]
_allA=set(k for r in SECTIONS.values() for k in r)
ORIG_ON={}
for n in piano:
    k=_bar(n[0])
    if k in _allA: ORIG_ON.setdefault(k,set()).add(((n[0]-B(k))//60)*60)
ORIG_ON={k:sorted(v) for k,v in ORIG_ON.items()}
piano=[n for n in piano if _bar(n[0]) not in _allA]          # the old full piano goes in these bars
# v50: singer-songwriter piano (70s ballad style): flowing 8ths in the right hand with sus4->3 'hammer'
# and 5-6-5 neighbour notes, open fifths/octaves in the left hand (tenor register, above the bass guitar),
# anticipation of the next chord on the last 8th. A1 softer, A2 full, A3 with octave-doubled tops.
def _tri(chname):
    tones,_=triad(chname); r=tones[0]; third=tones[1]; fifth=tones[2]
    return r,third,fifth
_prevv=None
def _close(pcs,lo,hi):
    global _prevv
    cands=[]
    for b0 in range(lo,hi-6):
        if b0%12 not in pcs: continue
        v=[b0]; p=b0
        while len(v)<3:
            p+=1
            while p%12 not in pcs: p+=1
            v.append(p)
        if v[-1]<=hi: cands.append(v)
    best=min(cands,key=lambda v:(sum(abs(a-b) for a,b in zip(v,_prevv)) if _prevv else abs(v[1]-(lo+hi)//2)))
    _prevv=best; return best
def _nearest(pc,ref):
    c=[ref-12+((pc-ref)%12), ref+((pc-ref)%12)]
    return min(c,key=lambda x:abs(x-ref))
RH_RANGE={'A1':(64,81),'A2':(64,81),'A3':(65,83)}
VEL={'A1':-4,'A2':2,'A3':6}
def _add(p,t0,t1,v):
    if _rub2(p,t0,t1,[leadA,bass]): return
    piano.append([t0,t1,p,'R',max(30,min(118,v))])
for sec,bars in SECTIONS.items():
    lo,hi=RH_RANGE[sec]; dv=VEL[sec]; _prevv=None
    for k in bars:
        st=B(k); ch=chords[k-1]; nch=chords[k]
        r,third,fifth=_tri(ch); v=_close({r,third,fifth},lo,hi); top=v[2]
        th=[p for p in v if p%12==third]; th=th[0] if th else None
        sus=(th+(2 if (third-r)%12==3 else 1)) if th is not None else None
        six=top+2 if top%12==fifth else top+(2 if top%12==r else 1)
        ons=ORIG_ON.get(k,[0,720,1440,1680])
        lr=48+(r%12)
        if lr>55: lr-=12
        for idx,t in enumerate(ons):
            end=(ons[idx+1] if idx+1<len(ons) else 1920)-20; end=min(end,t+720)
            T=st+t
            if t<60:                                   # beat 1: full chord, LH open fifth
                for p in v: _add(p,T,st+end,94+dv)
                if sec=='A3' and top+12<=88: _add(top+12,T,st+end,86+dv)
                _add(lr,T,st+min(end+480,1880),86+dv); _add(lr+7,T,st+min(end+480,1880),80+dv)
            elif 660<=t<=780 and sus is not None:      # the '&' of 2: sus4 hammered onto the third
                for p in v:
                    if p==th:
                        _add(sus,T,T+110,84+dv); _add(th,T+120,st+end,82+dv)
                    else: _add(p,T,st+end,80+dv)
            elif 1380<=t<=1500:                        # beat 4: top note lifts to its upper neighbour (5-6)
                for p in v: _add(six if p==top else p,T,st+end,82+dv)
                if sec=='A3' and six+12<=88: _add(six+12,T,st+end,78+dv)
                _add(lr+7 if lr+7<=59 else lr-5,T,st+end,74+dv)
            elif t>=1620 and nch!=ch:                  # last '&': anticipate the next chord
                nr,nt,nf=_tri(nch); save=_prevv; nv=_close({nr,nt,nf},lo,hi); _prevv=save
                for p in nv: _add(p,T,T+460,88+dv)
                nl=48+(nr%12)
                if nl>55: nl-=12
                _add(nl,T,T+460,80+dv)
            else:                                      # any other hit: the chord again
                for p in v: _add(p,T,st+end,78+dv)

# v52: piano anticipates with the guitar melody - where the melody enters on an off-beat and holds,
# the piano hits there too (the next chord if the melody anticipates the bar line); existing hits there get an accent
def _sec_of(k):
    for sname,r in SECTIONS.items():
        if k in r: return sname
_mel_on={}
for n in leadA:
    if _bar(n[0]) in _allA: _mel_on.setdefault(n[0],[]).append(n)
ANT=[]
for t,grp in sorted(_mel_on.items()):
    mn=max(grp,key=lambda n:n[2]); k=_bar(t); pos=t-B(k)
    if pos%480!=240 or mn[1]-mn[0]<360: continue
    near=[n for n in piano if abs(n[0]-t)<=40]
    if near:
        for n in near: n[4]=min(118,n[4]+8)
        ANT.append((k,pos,'accent')); continue
    sec=_sec_of(k); lo,hi=RH_RANGE[sec]
    chn=chords[k] if pos>=1680 else chords[k-1]
    r_,t_,f_=_tri(chn); save=_prevv; v=_close({r_,t_,f_},lo,hi); _prevv=save
    v=[p for p in v if p<mn[2]] or v[:1]
    nxt=min([n[0] for n in piano if t<n[0]<=t+480]+[t+360])
    for p in v: _add(p,t,nxt-20,88+VEL[sec])
    ANT.append((k,pos,chn))

# palm-muted guitar: A1 quarters with an 8th pair on beat 4, A2 straight 8ths, A3 8ths with the octave on beat 3
PALM={'A1':([0,2,4,6,7],[66,56,62,52,58]),'A2':(list(range(8)),[70,50,56,64,58,50,60,54]),'A3':(list(range(8)),[74,52,60,66,64,52,62,56])}
for sec,bars in SECTIONS.items():
    idx,acc=PALM[sec]
    for k in bars:
        st=B(k); r=40+((_root(chords[k-1])-4)%12); nr=40+((_root(chords[k])-4)%12)
        for j,i in enumerate(idx):
            p=r+7 if (sec!='A1' and i==6) else (r+12 if (sec=='A3' and i==4) else r)
            if i==7 and chords[k]!=chords[k-1] and not _rub2(nr,st+i*240,st+i*240+190,[piano,bass,leadA]): p=nr
            if _rub2(p,st+i*240,st+i*240+190,[leadA,bass]): continue
            guitarB.append([st+i*240, st+i*240+190, p, 2, acc[j]])
# v56: the muted Strat follows the melody's anticipations in A: accent where the melody enters off-beat and
# holds (next chord's root when the melody anticipates the bar line), the 8th right after it a little softer
for t,grp in sorted(_mel_on.items()):
    mn=max(grp,key=lambda n:n[2]); k=_bar(t); pos=t-B(k)
    if pos%480!=240 or mn[1]-mn[0]<360: continue
    chn=chords[k] if pos>=1680 else chords[k-1]
    rp=40+((_root(chn)-4)%12)
    hit=[g for g in guitarB if abs(g[0]-t)<=30]
    if hit:
        for g in hit:
            g[4]=min(100,g[4]+16)
            if pos>=1680 and not _rub2(rp,g[0],g[1],[piano,bass,leadA]): g[2]=rp
    elif not _rub2(rp,t,t+190,[piano,bass,leadA]):
        guitarB.append([t,t+190,rp,2,82])
    for g in guitarB:
        if 200<=g[0]-t<=280: g[4]=max(30,g[4]-8)
# v52: no cello in the A sections
# ================= v57: CODA - bright ballad piano; in the last part the pianist joins the solo =================
piano=[n for n in piano if n[0]<C0]                      # the old coda piano (wall of sound) goes
def _cadd(p,t0,t1,v):
    if _rub2(p,t0,t1,[leadA,bass,solo]): return False
    piano.append([t0,t1,p,'R',max(30,min(116,v))]); return True
DSCALE=[2,4,6,7,9,11,1]                                   # D major
def _third_below(p):
    pcs=sorted(DSCALE); pc=p%12
    if pc not in pcs: return None
    i=DSCALE.index(pc); q=DSCALE[(i-2)%7]
    d=(pc-q)%12
    return p-d
_prevv=None
for c in range(1,26):
    st=CB(c); ch=cchords[c-1]; nch=cchords[c] if c<NC else ch; sg=stage(c)
    r,third,fifth=_tri(ch); v=_close({r,third,fifth},64,81); top=v[2]
    th=[p for p in v if p%12==third]; th=th[0] if th else None
    sus=(th+1) if th is not None else None                 # major chords here: 3rd -> 4th is a half step
    six=top+2 if top%12==fifth else top+(2 if top%12==r else 1)
    dv={1:4,2:10,3:8,4:10}[sg]                         # v58: coda piano louder
    lr=48+(r%12)
    if lr>55: lr-=12
    if c==25:                                             # final chord with the solo's last D
        for p in v: _cadd(p,st,CB(27)-60,84)
        _cadd(lr,st,CB(27)-60,86); _cadd(lr+7,st,CB(27)-60,80); _cadd(lr-12 if lr-12>=36 else lr,st,CB(27)-60,80)
        continue
    # left hand: open fifth on 1, fifth+octave on 3
    _cadd(lr,st,st+940,84+dv); _cadd(lr+7,st,st+940,78+dv)
    _cadd(lr+7,st+960,st+1900,74+dv)
    if c<=21:
        # right hand: ballad figure on the A2/A3 rhythm (1, &2, 4, &4)
        for p in v: _cadd(p,st,st+700,92+dv)
        for p in v:
            if p==th and sus: _cadd(sus,st+720,st+830,84+dv); _cadd(th,st+840,st+1420,82+dv)
            else: _cadd(p,st+720,st+1420,80+dv)
        for p in v: _cadd(six if p==top else p,st+1440,st+1660,82+dv)
        if nch!=ch:
            nr,nt,nf=_tri(nch); save=_prevv; nv=_close({nr,nt,nf},64,81); _prevv=save
            for p in nv: _cadd(p,st+1680,st+2140,88+dv)
        else:
            for p in v: _cadd(p,st+1680,st+1900,78+dv)
    else:
        pass                                          # bars 22-24: right hand free for the duet
# v58: the pianist answers the solo, then joins it.
# bars 17-21: short answers in the guitar's long notes (echoes of what the guitar just played)
ANSWERS=[(17,2.0,['A5','F#5','E5','D5'],0.25),      # echo of the bar-16 run, landing on the guitar's D
         (19,2.0,['D5','A5','B5'],0.5),            # climbs toward the guitar's D6
         (20,2.0,['B5','A5','G5','D5'],0.25),      # falls back while the D6 sings
         (21,3.5,['F#5','E5','D5'],0.5)]           # under the A5 bend
DUET=[]
def _duet(p,t0,t1,v):
    if _rub2(p,t0,t1,[leadA,bass,solo]): return
    DUET.append([t0,t1,p,'R',v])
for c,bt,notes,step in ANSWERS:
    t=CB(c)+int((bt-1)*480); d=int(step*480)
    for i,nm in enumerate(notes):
        last=i==len(notes)-1
        _duet(mp(nm),t+i*d,t+i*d+(d*2 if last else d)-15,98 if i==0 else 92)
# bar 22: the piano plays along a third below the solo; bars 23-24: an octave below, with the third under it
for st_,en,p,bd,vb,vel in solo:
    c=1+(st_-C0)//BAR
    if not (22<=c<=24): continue
    tgt=p+bd if bd>0 else p
    if c==22:
        q=_third_below(tgt)
        if q is not None: _duet(q-12 if q>84 else q, st_, en, 94)
    else:
        _duet(tgt-12, st_, en, 100)
        q=_third_below(tgt-12)
        if q is not None and en-st_>=200: _duet(q, st_, en, 88)
_cs=lambda t:1+(t-C0)//BAR
def _over(n,d): return n[0]<d[1] and d[0]<n[1]
keep=[]
for n in piano:
    if n[0]>=C0 and n[2]>=60:
        ds=[d for d in DUET if _over(n,d)]
        if ds:                                           # right-hand chords step aside wherever the piano sings
            first=min(d[0] for d in ds)
            if first-n[0]>=200: n=[n[0],first-10,n[2],n[3],n[4]]   # a chord that started earlier just stops in time
            else: continue
    keep.append(n)
piano=keep+DUET
# muted Strat in the coda: A1 / A2 / A3 patterns in turn, one per 4-bar phrase of the solo (bars 9-24)
for c in range(1,25):
    st=CB(c); ch=cchords[c-1]; nch=cchords[c] if c<NC else ch
    sec=['A1','A2','A3'][(c-1)//8]
    idx,acc=PALM[sec]
    r=40+((_root(ch)-4)%12); nr=40+((_root(nch)-4)%12)
    for j,i in enumerate(idx):
        p=r+7 if (sec!='A1' and i==6) else (r+12 if (sec=='A3' and i==4) else r)
        if i==7 and nch!=ch and not _rub2(nr,st+i*240,st+i*240+190,[piano,bass,leadA,solo]): p=nr
        if _rub2(p,st+i*240,st+i*240+190,[bass,leadA,solo]): continue
        guitarB.append([st+i*240, st+i*240+190, p, 2, min(100,acc[j]+4)])
def rap_track():
    ch=6
    ev=[meta_name('cello'),(0,0,bytes([0xC0|ch,42]))]
    for a,b,p,sy,v in rapnotes:
        t=a+SH; e=b+SH; d=(sy or '').encode()
        if sy: ev.append((t,1,b'\xff\x05'+vlqb(len(d))+d))
        ev.append((t,2,bytes([0x90|ch,p,v]))); ev.append((e,0,bytes([0x80|ch,p,0])))
    return track(ev)
SH=1440
bass=[b for b in bass if b[0]>=B(3)]
for lst in (piano,pianoB,guitarB,leadA,leadB,bass,drums,solo):
    for n in lst: n[0]+=SH; n[1]+=SH
for i,p in enumerate((33,35,37)): bass.append([i*480,i*480+460,p,'B',80+i*5])
bass.append([SH,SH+1440+1920-40,38,'B',92])
bends=[(t+SH,v) for t,v in bends]
# v53: the first piano bar becomes a full 4/4 bar (the bass A-B-C# intro is now its pickup)
PK=SH+1440
for lst in (piano,pianoB,guitarB,leadA,leadB,bass,drums,solo):
    for n in lst:
        if n[0]>=PK: n[0]+=480; n[1]+=480
        elif n[0]>=SH and n[1]>PK: n[1]+=480
bends=[(t+480 if t>=PK else t,v) for t,v in bends]
for r_ in rapnotes:
    if r_[0]+SH>=PK: r_[0]+=480; r_[1]+=480
piano=[n for n in piano if not (SH<=n[0]<PK)]
# v54: the first bar copies the opening bar of A2 (piano alone, the original full strummed Dadd9 chords)
_b31=B(31)+SH+480
for n in [n for n in piano if _b31<=n[0]<_b31+1920]:
    piano.append([SH+(n[0]-_b31), SH+min(n[1]-_b31,1900), n[2], n[3], n[4]])
# v55: no piano intro bar - the bass walk-up A-B-C# leads straight into A1 (everything after moves one bar earlier)
P1=SH; P2=SH+1920
piano=[n for n in piano if not (P1<=n[0]<P2)]
for lst in (piano,pianoB,guitarB,leadA,leadB,bass,drums,solo):
    for n in lst:
        if n[0]>=P2: n[0]-=1920; n[1]-=1920
        elif n[0]>=P1 and n[1]>P2: n[1]-=1920
bends=[(t-1920 if t>=P2 else t,v) for t,v in bends]
for r_ in rapnotes:
    if r_[0]+SH>=P2: r_[0]-=1920; r_[1]-=1920
def solo_track():
    ch=SOLOCH
    ev=[meta_name('solo_guitar'),(0,0,bytes([0xC0|ch,29])),
        (0,0,bytes([0xB0|ch,101,0])),(0,0,bytes([0xB0|ch,100,0])),(0,0,bytes([0xB0|ch,6,2])),(0,0,bytes([0xB0|ch,38,0])),
        (0,0,bytes([0xE0|ch,0,64])),(0,0,bytes([0xB0|ch,7,82]))]
    for st_,en,p,bd,vb,vel in solo:
        v=max(20,min(120,int(round((vel+random.randint(-5,5))*0.75*0.794*0.724))))   # -5 dB, -4 dB, then -5.6 dB (v42)
        ev.append((st_,2,bytes([0x90|ch,p,v]))); ev.append((en,1,bytes([0x80|ch,p,0])))
    for t,val in bends: ev.append((t,0 if val==8192 else 1,bytes([0xE0|ch,val&0x7f,(val>>7)&0x7f])))
    return track(ev)
def _m(d): return d
ev0=[(0,0,b'\xff\x03'+bytes([len(name)])+name),(0,0,b'\xff\x51\x03\x07\xa1\x20'),(0,0,b'\xff\x59\x02\x02\x00'),
     (0,0,b'\xff\x58\x04\x03\x02\x18\x08'),(SH,0,b'\xff\x58\x04\x04\x02\x18\x08')]
t0=track(ev0)
tracks=[t0,build('piano',0,0,piano+pianoB,'piano'),   # v43: A and B piano merged into one track
        build('lead_guitar_A',1,27,[n[:3]+[1]+list(n[4:5]) for n in leadA],'lead'),
        build('muted_strat',2,27,guitarB,'lead'),
        build('bass',3,33,bass,'band'),
        build('drums',9,0,drums,'band'),
        solo_track()]
open(os.path.join(HERE,'..','midi','summer-in-the-autumn-v58.mid'),'wb').write(b'MThd'+struct.pack('>IHHH',6,1,len(tracks),480)+b''.join(tracks))
print("piano notes",len(piano),"leadA",len(leadA),"leadB",len(leadB))
