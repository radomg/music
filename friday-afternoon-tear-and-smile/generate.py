#!/usr/bin/env python3
"""Friday Afternoon - Tear and Smile  (Rado, 2026)

Generates friday_afternoon_tear_and_smile.mid next to this script.
Python 3, standard library only.  Run:  python3 generate.py

Four tracks:
  Guitar 1  acoustic - picked A theme, strummed B, C#7 hooks
  Guitar 2  acoustic, low E-A-D strings - intro strum (8th pickup), riff with anticipations in A,
            driving bass in B
  Guitar 3  solo electric (soft Strat) - hook melody, B solos, coda solo, riff (pitch bends on ch 3)
  Guitar 4  electric (Gilmour) - falling ornamented lines in A1-A4, bass rhythm an octave above
            guitar 2 in B, soft unison double of the solo in the coda (pitch bends on ch 4)
3/4 at 90 BPM with 2/4 hook bars.  See AI_INSTRUCTIONS.md for the rules behind it.
"""
import struct
N={'C':0,'C#':1,'D':2,'D#':3,'E':4,'F':5,'F#':6,'G':7,'G#':8,'A':9,'A#':10,'B':11}
def m(s): return (int(s[-1])+1)*12+N[s[:-1]]
PPQ=480;BAR=1440
ev=[];marks=[]
NOTES=[]
def note(s,e,p,v): NOTES.append([s,e,p,max(1,min(127,int(v)))])

# ---------- picked bar (A rhythm), let ring ----------
ON=[0,240,480,720,1200]
VEL={'plain':[84,70,74,90,72],'acc':[98,58,70,106,66]}
def picked(bar,notes,style='plain',extra=(),scale=1.0):
    t0=bar*BAR; vel=VEL[style]
    items=[(ON[i],m(n),vel[i]) for i,n in enumerate(notes)]
    for n,v in extra: items.append((ON[3]+6,m(n),v))   # double stop with the long note
    items.sort()
    for i,(t,p,v) in enumerate(items):
        e=t0+BAR
        for t2,p2,_ in items[i+1:]:
            if p2==p: e=t0+t2-10;break
        note(t0+t,e,p,v*scale)

A=[["F#3","C#3","F#3","A3","F#3"],["E3","C#3","E3","B3","G#3"]]*2+\
  [["D3","B2","D3","A3","F#3"],["A3","D3","A3","B3","F#4"],
   ["D3","B2","D3","A3","F#3"],["A3","D3","A3","F#4","A4"]]
COUNTER=[[(0,"C#4",1430)],[(0,"E4",1430)],[(0,"F#4",1430)],[(0,"E4",950),(960,"C#4",470)],
         [(0,"D4",1430)],[(0,"E4",950)],[(0,"F#4",1430)],[(0,"D4",1430)]]   # A2: slow counter line
BELL =["C#5","G#4","C#5","G#4","F#4","B4","A4","F#5"]    # A3: high double stop on the long note
HOOK =["C#3","G#2","C#3","B3","F3"]                    # C#7 hook in the A rhythm, E#3 -> F#3

def sectionA(bar0,kind,scale=1.0):
    for b,notes in enumerate(A):
        if kind=='A1':
            if b<2:   picked(bar0+b,notes); counter_soft(bar0+b,b)          # = coda repeat 1
            elif b<4: picked(bar0+b,notes,'acc'); counter(bar0+b,b-2)       # = coda repeat 2
            else:     picked(bar0+b,notes); counter_soft(bar0+b,b)
        if kind=='A2':
            if b<4:   a4_bar(bar0+b,b)                                     # = first half of A4
            else:     picked(bar0+b,notes,'acc'); counter(bar0+b,b)
        if kind=='A3': picked(bar0+b,notes,'acc',[(BELL[b],92)]); counter(bar0+b,b)
def counter(bar,b,scale=1.0):
    for t,n,d in COUNTER[b]: note(bar*BAR+t+4,bar*BAR+t+d,m(n),80*scale)
def counter_soft(bar,b,scale=1.0): counter(bar,b,0.78*scale)
HOOKBARS=[]
def join_hook(bar,to_b,scale=1.0):
    HOOKBARS.append(bar); t0=bar*BAR
    note(t0,t0+225,m("F#3"),98*scale)
    note(t0+120,t0+230,m("C#3"),70*scale)
    note(t0+240,t0+350,m("F#3"),76*scale)
    note(t0+360,t0+705,m("E4"),104*scale)
    note(t0+720,t0+955,m("A#3" if to_b else "A3"),94*scale)   # the one different note
def hook(bar,scale=1.0,strum=False):
    HOOKBARS.append(bar); t0=bar*BAR
    if strum:
        for i,n in enumerate(["C#3","G#3","B3","F4","G#4"]): note(t0+i*12,t0+(225 if i==0 else 350),m(n),(84 if i==0 else 72+i)*scale)
    else: note(t0,t0+225,m("C#3"),98*scale)
    note(t0+120,t0+230,m("G#2"),70*scale)
    note(t0+240,t0+350,m("C#3"),76*scale)
    note(t0+360,t0+705,m("B3"),106*scale)
    note(t0+600,t0+712,m("E3"),96*scale)       # blue note: E (b3) ...
    note(t0+720,t0+955,m("F3"),92*scale)       # ... hammered onto E#3 (3) -> F#3

# ---------- strummed bar (boom-chick + damped strums) ----------
V={'Bm':["B2","F#3","B3","D4","F#4"],
   'Em':["E2","B2","E3","G3","B3","E4"],
   'Em7':["E2","B2","E3","G3","D4","E4"],
   'A7':["A2","E3","G3","C#4","E4"],
   'D': ["D3","A3","D4","F#4"],
   'D7':["D3","A3","C4","F#4"],
   'F#m':["F#2","C#3","F#3","A3","C#4","F#4"],
   'F#7':["F#2","C#3","E3","A#3","C#4","F#4"],
   'G#7':["G#2","D#3","F#3","C4","D#4","G#4"],
   'G#m7b5':["G#2","D3","F#3","B3","D4"],
   'Amaj9':["A2","E3","B3","C#4","G#4"]}
STR=[(480,'D',66),(720,'U',48),(960,'D',62),(1200,'U',46)]
def strummed(bar,c,scale=1.0,dark=False):
    t0=bar*BAR; v=[m(x) for x in V[c]]
    if dark: v=v[:-1]                                  # B2: top string left out - darker strums
    hi=set(v[-3:])
    note(t0,t0+BAR-10,v[0],86*scale); note(t0+240,t0+470,v[1],70*scale)
    for k,(t,d,vv) in enumerate(STR):
        nxt=t0+(STR[k+1][0] if k+1<len(STR) else BAR)-10
        top=v[1:] if d=='D' else v[-3:][::-1]
        for i,p in enumerate(top):
            st=t0+t+i*12; end=min(nxt,st+160) if p in hi else nxt
            note(st,end,p,(vv-i*2 if d=='U' else vv+i)*scale)
def sectionB(bar0,chords,dark=False):
    for b,c in enumerate(chords[:7]): strummed(bar0+b,c,dark=dark)
    hook(bar0+7)

def intro(bar):
    t0=bar*BAR
    items=[(i*14,m(n),72+i,470) for i,n in enumerate(["C#3","G#3","B3","F4","G#4"])]
    items[0]=(0,m("C#3"),84,470)
    items+=[(240,m("G#2"),70,None),(480,m("C#3"),74,None),(720,m("B3"),106,None),(1200,m("F3"),90,None)]
    items.sort()
    for i,(t,p,v,ln) in enumerate(items):
        e=t0+(t+ln if ln else BAR)
        for t2,p2,_,_ in items[i+1:]:
            if p2==p and t0+t2<e: e=t0+t2-10;break
        note(t0+t,min(e,t0+BAR),p,v)
# A4: strum on beat 1, then the arpeggio
SV=[["F#2","C#3","F#3","A3","C#4","F#4"],["A2","E3","B3","C#4","G#4"]]*2+\
   [["G2","F#3","B3","D4"],            # Gmaj7  3x443x   top D4
    ["A2","D3","A3","B3","E4"],        # Asus4/9 x00200 top E4
    ["G2","B2","D3","A3","B3","F#4"],  # Gmaj9  320202   top F#4
    ["A2","D4","F#4","A4"]]            # D/A    x0x775   top A4
def a4_bar(bar,b):
    t0=bar*BAR; notes=A[b]; vel=VEL['acc']
    items=[(i*14,m(n),70+i,470) for i,n in enumerate(SV[b])]          # beat-1 strum, one beat
    items[0]=(0,items[0][1],80,BAR-10)                                  # its bass rings the bar
    items+=[(ON[i],m(n),vel[i],None) for i,n in enumerate(notes) if i>0]
    items.sort()
    for i,(t,p,v,ln) in enumerate(items):
        e=t0+(t+ln if ln else BAR)
        for t2,p2,_,_ in items[i+1:]:
            if p2==p and t0+t2<e: e=t0+t2-10;break
        note(t0+t,min(e,t0+BAR),p,v)
# ---------- arrangement ----------
B1=['Bm','Em','A7','D','Bm','F#m','G#7']
B2=['Bm','Em7','A7','D7','Bm','F#7','G#m7b5']
bar=0
def mark(n): marks.append((bar*BAR,n))
mark('Intro'); hook(bar); bar+=1
mark('A1'); sectionA(bar,'A1'); bar+=8
mark('A2'); sectionA(bar,'A2'); bar+=8
mark('B1'); sectionB(bar,B1+['C#7']); bar+=8
mark('A3'); sectionA(bar,'A3'); bar+=8
mark('A4')                                         # first half: strum-on-1; second half = A2's second half
for b in range(8):
    if b<4: a4_bar(bar+b,b)
    else:   picked(bar+b,A[b],'acc'); counter(bar+b,b)
bar+=8
mark('B2'); sectionB(bar,B2+['C#7'],dark=True); bar+=8
mark('Coda')
ROLL=[["F#3","C#3","F#3","A3","C#4","A3"],["E3","C#3","E3","B3","G#3","B3"]]   # the A figure as rushing 16ths
def roll_bar(bar,j,level,stab=False):
    t0=bar*BAR
    if stab:                                                 # hard strum on beat 1
        for i,n in enumerate(SV[j]): note(t0+i*9,t0+230,m(n),min(120,level+12))
    for k in range(12):
        if stab and k==0: continue
        n=ROLL[j][k%6]; acc=1.0 if k%3==0 else 0.84
        note(t0+k*120,t0+k*120+200,m(n),level*acc)
CODA_PLAN=['dream','dream','strum','strum','roll','roll','roll','roll+stab','roll+stab','roll+stab']   # 10 two-bar steps
CODA_LVL =[0.85,0.92,0.95,1.0,86,92,98,104,110,116]
for r,kind in enumerate(CODA_PLAN):
    for j in range(2):
        if kind=='dream':  picked(bar,A[j],'acc' if r else 'plain',scale=CODA_LVL[r]); counter(bar,j,CODA_LVL[r])
        elif kind=='strum': a4_bar(bar,j)
        elif kind=='roll':  roll_bar(bar,j,CODA_LVL[r])
        else:               roll_bar(bar,j,CODA_LVL[r],stab=True)
        bar+=1
mark('Riff')
for i,n in enumerate(SV[0]): note(bar*BAR+i*12,bar*BAR+BAR-20,m(n),88)          # F#m, one ringing strum
bar+=1
C7V=["C#3","G#3","B3","F4","G#4"]                                                  # C#7 x46464, struck on 1 and 2-and
for i,n in enumerate(C7V): note(bar*BAR+i*12,bar*BAR+700,m(n),92); note(bar*BAR+720+i*12,bar*BAR+BAR-20,m(n),86)
bar+=1
mark('Outro hook'); hook(bar,1.12); bar+=1
mark('End'); t0=bar*BAR
for i,n in enumerate(["C#3","F3","B3","E4"]): note(t0+i*10,t0+2*BAR,m(n),114-i*2)   # C#7#9, hard and left hanging
TOTAL=bar+1

# A -> B transition: last bar of A2 and A4 turns into F#7 on 3& (A#2 + E4 over the ringing F#4)
def a_to_b(bar):
    t0=bar*BAR; t=t0+1200
    for n in NOTES[:]:
        if n[0]==t and n[2]==m("A4"): NOTES.remove(n)
    for n in NOTES:
        if n[0]<t<n[1] and n[2]!=m("F#4"): n[1]=t-10
    note(t,t0+BAR-5,m("A#2"),96); note(t+6,t0+BAR-5,m("E4"),82)
for name,bb in [(x,y) for y,x in marks]: pass
starts={n:t//BAR for t,n in marks}
a_to_b(starts['B1']-1); a_to_b(starts['B2']-1)

# ================= GUITAR 2: Bourrée-style bass line on the E, A, D strings =================
BASS=[]
def bn(bar,t,n,ln,v): BASS.append([bar*BAR+t,bar*BAR+t+ln,m(n),v])
def qline(bar,notes,scale=1.0):
    """notes: list of (beat_tick, name) ; each lasts until the next (legato)"""
    for i,(t,n) in enumerate(notes):
        nxt=notes[i+1][0] if i+1<len(notes) else BAR
        v=(80 if t==0 else 70 if t%480==0 else 64)*scale
        bn(bar,t,n,nxt-t-12,v)
Q=lambda a,b,c:[(0,a),(480,b),(960,c)]                 # three quarters
E=lambda a,b1,b2,c:[(0,a),(480,b1),(720,b2),(960,c)]   # quarter, two eighths, quarter
A_SPARSE=[[(0,x)] for x in ["F#2","A2","F#2","E2","G2","A2","G2","A2"]]
A_WALK=[Q("F#2","A2","C#3"),Q("B2","A2","G#2"),Q("F#2","C#3","A2"),Q("E2","G#2","B2"),
        Q("G2","A2","B2"),Q("A2","B2","D3"),Q("D3","B2","G2"),Q("A2","D3","A2")]
A_FLOW=[E("F#2","A2","C#3","A2"),E("B2","A2","G#2","E2"),E("F#2","A2","C#3","A2"),E("G#2","E2","G#2","B2"),
        E("G2","B2","D3","A2"),E("B2","A2","B2","D3"),E("D3","B2","A2","G2"),E("A2","D3","A2","F#2")]
TO_B=Q("A2","D3","F#2")                                  # F#2 -> B2: V-i in the bass
B1_WALK=[Q("B2","D3","F#3"),Q("E3","B2","G2"),Q("A2","C#3","E3"),Q("D3","A2","F#2"),
         Q("B2","D3","F#3"),Q("F#3","C#3","A2"),Q("G#2","C3","D#3")]
B2_FLOW=[E("B2","D3","F#3","D3"),E("E3","D3","B2","G2"),E("A2","C#3","E3","G3"),E("F#3","D3","C3","A2"),
         E("B2","F#2","B2","D3"),E("F#2","A#2","C#3","E3"),E("D3","B2","G#2","F#2")]
HOOK_B=[(0,"C#3"),(480,"B2"),(960,"G#2"),(1200,"F2")]   # E#2 -> F#2
def bassA(bar0,pat,to_b=False,scale=1.0):
    for b in range(8):
        line=TO_B if (to_b and b==7) else pat[b]
        qline(bar0+b,line,scale)
st=starts
def join_drive(bar,to_b,scale=1.0):
    D=[(0,"F#3",100),(120,"C#3",82),(240,"F#3",90),(360,"E3",94),(480,"C#3",88),(600,"E3",84),(720,"A#2" if to_b else "A2",98)]
    for i,(t,n,v) in enumerate(D):
        bn(bar,t,n,(955-t) if i==len(D)-1 else 85,v*scale*0.85)
# A parts: a singing counterpart riff (original), answering guitar 1 on 2, 2&, 3 and
# pushing into the next bar with an anticipation on 3& that rings over the bar line.
#      2       2&     3      3& (anticipation: belongs to this chord AND the next)
RIFF=[("F#2","A2","C#3","E3"),    # F#m   -> Amaj9
      ("C#3","B2","A2","C#3"),    # Amaj9 -> F#m
      ("F#2","A2","C#3","E3"),    # F#m   -> Amaj9   (motif repeats)
      ("E3","C#3","A2","B2"),     # Amaj9 -> Gmaj9
      ("B2","D3","F#3","A2"),     # Gmaj9 -> A       (motif rises B-D-F#, like F#-A-C#)
      ("D3","B2","A2","D3"),      # A     -> Gmaj9   (falls, like bar 2)
      ("B2","D3","F#3","A2"),     # Gmaj9 -> A
      ("D3","A2","F#2","A2")]     # A     -> F#m
TO_B_RIFF=("F#3","D3","A2","F#2") # A -> F#7 -> Bm
ARC=[0.80,0.86,0.90,0.96,1.04,1.10,0.98,0.88]   # phrase dynamics: build to bar 6, relax
ORN={1:"E3",3:"G#2",5:"B2",7:"D3"}             # A3: sixteenth ornament after beat 3
def riff_bar(bar,row,scale=1.0,first=None,last_ant=None,orn=None):
    n2,n2a,n3,ant=row
    if last_ant: ant=last_ant
    if first: bn(bar,0,first,440,70*scale)
    bn(bar,480,n2,230,64*scale)
    bn(bar,720,n2a,230,68*scale)
    if orn: bn(bar,960,n3,110,74*scale); bn(bar,1080,orn,110,70*scale)
    else:   bn(bar,960,n3,230,74*scale)
    bn(bar,1200,ant,BAR-990,82*scale)            # rings into the next bar
def dreamA(bar0,to_b=False,scale=1.0,fresh=True,ornament=False):
    for b in range(8):
        row=("D3","A2","D3","F#2") if (to_b and b==7) else RIFF[b]
        riff_bar(bar0+b,row,scale*ARC[b],first=("F#2" if (b==0 and fresh) else None),
                 orn=(ORN.get(b) if ornament and not (to_b and b==7) else None))
# B parts: aggressive, driving short eighths (B2 adds sixteenth runs on beat 3)
CT={'Bm':("B2","D3","F#3",None),'Em':("E2","G2","B2",None),'Em7':("E2","G2","B2","D3"),
    'A7':("A2","C#3","E3","G3"),'D':("D3","F#3","A2",None),'D7':("D3","F#3","A2","C3"),
    'F#m':("F#2","A2","C#3",None),'F#7':("F#2","A#2","C#3","E3"),
    'G#7':("G#2","C3","D#3","F#3"),'G#m7b5':("G#2","B2","D3","F#3")}
def driveB(bar,c,fast=False):
    r,t3,f,s7=CT[c]
    if not fast: pat=[(0,r,100),(240,r,78),(480,f,92),(720,r,80),(960,t3,94),(1200,f,82)]
    else: pat=[(0,r,104),(240,r,80),(480,f,94),(720,r,82),(960,t3,96),(1080,f,84),(1200,s7 or r,92),(1320,f,82)]
    for i,(t,n,v) in enumerate(pat):
        nxt=pat[i+1][0] if i+1<len(pat) else BAR
        bn(bar,t,n,int((nxt-t)*0.7),v*0.8)                 # short, punchy (softened)
HOOK_DRIVE=[(0,"C#3",104),(240,"G#2",84),(480,"C#3",92),(720,"B2",96),(960,"G#2",90),(1200,"F2",100)]
def hookB(bar,scale=1.0):
    D=[(0,"C#3",104),(120,"G#2",84),(240,"C#3",92),(360,"B2",96),(480,"G#2",90),(600,"B2",86),(720,"F2",100)]
    for i,(t,n,v) in enumerate(D):
        ln=(955-t) if i==len(D)-1 else 85
        bn(bar,t,n,ln,v*scale*0.85)
st=starts
CODA_ROWS=[RIFF[0],RIFF[1],RIFF[0],("C#3","B2","A2","B2")]
for b in range(4): riff_bar(st['A1']+b,CODA_ROWS[b],0.9 if b%2==0 else 1.0,first=("F#2" if b==0 else None))
for b in range(4,8): riff_bar(st['A1']+b,RIFF[b],ARC[b])
dreamA(st['A2'],to_b=True,fresh=False,scale=1.05)
for b,c in enumerate(B1): driveB(st['B1']+b,c,fast=True)
hookB(st['B1']+7)
dreamA(st['A3'],ornament=True,scale=1.1); dreamA(st['A4'],to_b=True,fresh=False,scale=1.15)
for n in BASS:                                      # A4 second half at A2's level
    if (st['A4']+4)*BAR<=n[0]<(st['A4']+8)*BAR: n[3]=max(1,int(n[3]*1.05/1.15))
for b,c in enumerate(B2): driveB(st['B2']+b,c,fast=True)
hookB(st['B2']+7)
CT['F#m']=("F#2","A2","C#3",None); CT['Amaj9']=("A2","C#3","E3","G#3")
for r in range(10):
    for j in range(2):
        bar_=st['Coda']+2*r+j
        if r<2: riff_bar(bar_,RIFF[j],0.9+0.1*r,first=("F#2" if (r==0 and j==0) else None))
        else:
            lv=[0,0,1.0,1.08,1.16,1.24,1.32,1.4,1.48,1.56][r]
            n0=len(BASS); driveB(bar_,['F#m','Amaj9'][j],fast=(r>=4))
            for nn in BASS[n0:]: nn[3]=min(124,int(nn[3]*lv))
CT['C#7']=("C#3","F3","G#2","B2")
for j,c in enumerate(['F#m','C#7']):
    n0=len(BASS); driveB(st['Riff']+j,c,fast=False)
    for nn in BASS[n0:]: nn[3]=min(124,int(nn[3]*1.3))
hookB(st['Outro hook'],1.1)
assert all(40<=n[2]<=57 for n in BASS), "bass out of E-A-D string range"

# ================= GUITAR 3: gentle solo over the coda (original, in a Tarrega-like spirit) =================
SOLO=[]
#  coda solo: one long arc - starts quietly, grows bar by bar to the climax (bar 11), then fades to a
#  proper final cadence (G# -> E# -> F#) over the outro hook and the last chord.
#  item = (notes, length in 16ths, grace)   notes: one name or a tuple (double stop)
CODA_SOLO=[
 [(("A4",),8,"G#4"),(("C#5",),4,None)],                     # 1  F#m   quiet, grace into a long note
 [(("B4",),4,None),(("C#5",),4,None),(("E5",),4,None)],      # 2  Amaj9 rising
 [(("F#5",),8,"E5"),(("E5",),4,None)],                       # 3  F#m
 [(("C#5",),12,None)],                                       # 4  Amaj9 breath
 [(("C#5",),4,None),(("E5",),4,None),(("F#5",),4,None)],     # 5  F#m   ascending, like Lagrima's opening
 [(("G#5",),8,"E5"),(("E5",),4,None)],                       # 6  Amaj9
 [(("A5",),8,"G#5"),(("F#5",),4,None)],                      # 7  F#m
 [(("B5",),4,None),(("G#5",),4,None),(("E5",),4,None)],      # 8  Amaj9
 [(("C#6","E5"),12,None)],                                   # 9  F#m   held high double stop (cf. bar 9)
 [(("B5","G#5"),4,None),(("G#5","E5"),4,None),(("E5","C#5"),4,None)],   # 10 Amaj9 chords in 3rds/6ths (cf. bar 10)
 [(("C#6","A5"),8,None),(("A5","F#5"),2,None),(("G#5","E5"),2,None)],  # 11 F#m   CLIMAX: held chord + falling pairs (cf. bar 11)
 [(("E5","C#5"),4,None),(("C#5","A4"),4,None),(("B4","G#4"),4,None)],  # 12 Amaj9 cascading down
 [(("A4",),8,"G#4"),(("F#4",),4,None)],                      # 13 F#m   calming
 [(("G#4",),4,None),(("B4",),4,None),(("C#5",),4,None)],     # 14 Amaj9
 [(("C#5",),12,None)],                                       # 15 F#m
 [(("B4",),4,None),(("C#5",),4,None),(("E5",),4,None)]]      # 16 Amaj9 -> final cadence
def bar_level(k):            # smooth arc: 52 -> 108 at bar 11 -> 50 at bar 16
    return 52+56*k/10 if k<=10 else 108-58*(k-10)/5
def solo_part(bar0):
    for k,items in enumerate(CODA_SOLO):
        t=(bar0+k)*BAR; lv=bar_level(k)
        for j,(ns,l,gr) in enumerate(items):
            ln=l*120; v=lv*(1.0 if j==0 else 0.93)
            if gr: SOLO.append([t-70,t-8,m(gr),int(v*0.8)])           # grace note just before the beat
            for i,n in enumerate(ns): SOLO.append([t+i*6,t+ln-12,m(n),int(v*(1.0 if i==0 else 0.85))])
            t+=ln
    # final cadence: G#4 over the C#7 hook, E#4 leading tone, F#4 on the last chord
    th=st['Outro hook']*BAR; te=st['End']*BAR
    SOLO.append([th,th+705,m("G#4"),58]); SOLO.append([th+720,th+950,m("F4"),56])
    SOLO.append([te,te+2*BAR-40,m("F#4"),60])
# soft accents from the earlier gentle solo: first half of A2 and A4 (F#m | Amaj9 | F#m | Amaj9)
SOFT={'question':[[("C#5",3),("E5",1),("F#5",2)],[("G#5",3),("E5",1),("C#5",2)],
                  [("F#5",2),("E5",1),("C#5",1),("A4",2)],[("B4",3),("C#5",3)]],
      'peak':    [[("F#5",2),("A5",2),("C#6",2)],[("B5",3),("G#5",1),("E5",2)],
                  [("G#5",2),("F#5",2),("E5",1),("C#5",1)],[("E5",3),("C#5",3)]]}
def solo_accent(bar0,phrase,level):
    for k,notes in enumerate(SOFT[phrase]):
        t=(bar0+k)*BAR
        for j,(n,l) in enumerate(notes):
            last=(k==3 and j==len(notes)-1)
            ln=l*240
            tail=0                                                  # accents end inside their bar
            SOLO.append([t,t+ln-15+tail,m(n),int(level*(1.0 if j==0 else 0.9))])
            t+=ln
SOFT['answer']=[[("B4",3),("D5",1),("F#5",2)],[("E5",3),("D5",1),("B4",2)],      # A2: Gmaj9 | A | Gmaj9 | A
                [("D5",2),("A4",2),("B4",2)],[("D5",3),("F#4",3)]]
SOFT['answer_hi']=[[("D5",2),("F#5",2),("A5",2)],[("B5",3),("A5",1),("F#5",2)], # A4: same bars, higher
                   [("A5",2),("F#5",2),("D5",1),("B4",1)],[("D5",3),("F#5",3)]]
BENDS=[]                                     # (note, 'up' = whole-tone bend into the target | 'vib' = upward vibrato)
def g3(t,ln,name,v,orn=None):
    p=m(name)-(2 if orn=='bend' else 0)      # a bend is played a whole tone below and pushed up to the target
    n=[t,t+ln,p,int(min(124,v))]; SOLO.append(n)
    if orn: BENDS.append((n,'up' if orn=='bend' else 'vib'))
    return n
# A2: rising figure with colour notes, high falling figure, Gilmour-style bends and vibrato
LAG2=[[("C#5",1,None),("E5",1,None),("G#5",1,None)],  [("G#5",2,'bend'),("E5",1,None)],
      [("C#5",1,None),("E5",1,None),("F#5",1,None)],  [("G#5",2,'vib'),("C#6",1,None)],
      [("B5",1,'bend'),("A5",1,None),("E5",1,None)],  [("B5",1,None),("A5",1,None),("E5",1,None)],
      [("A5",1,None),("F#5",1,None),("C#5",1,None)],  [("D5",2,'vib'),("F#4",1,None)]]
def lag2(bar0,level,ks=range(8)):
    for k,bar in enumerate(LAG2):
        if k not in ks: continue
        t=(bar0+k)*BAR
        for j,(n,beats,orn) in enumerate(bar):
            v=level*(0.86+0.14*min(k*3+j,11)/11) if k<4 else level*(1.0-0.14*(k-4)/3)
            g3(t,beats*480-15,n,v,orn); t+=beats*480
lag2(st['A2'],72)
# ---- the nylon hook melody for A3 and A4: a quick rising run to a peak, then a falling sigh
#      (note, length in 16ths, dynamic factor)
HOOK_MEL=[
 [("C#5",2,.72),("E5",2,.78),("F#5",3,.86),("G#5",1,.90),("A5",4,1.0)],     # F#m    run up to A
 [("G#5",6,.95),("E5",2,.82),("C#5",2,.76),("B4",2,.70)],                   # Amaj9  the sigh down
 [("C#5",2,.74),("E5",2,.80),("F#5",3,.90),("G#5",1,.95),("C#6",4,1.08)],   # F#m    same run, higher peak
 [("B5",6,1.0),("G#5",2,.86),("E5",2,.78),("C#5",2,.72)],                   # Amaj9  longer sigh
 [("B4",2,.76),("D5",2,.82),("F#5",3,.90),("A5",1,.95),("B5",4,1.04)],      # Gmaj9  the hook on G
 [("A5",6,.98),("F#5",2,.86),("E5",2,.80),("D5",2,.74)],                    # A      sigh
 [("B4",2,.78),("D5",2,.84),("F#5",3,.92),("A5",1,.97),("B5",4,1.08)],      # Gmaj9  again, stronger
 [("A5",2,.95),("F#5",2,.86),("D5",4,.80),("F#5",4,.76)]]                   # A      close
DBL={"A5":"F#5","G#5":"E5","C#6":"A5","B5":"G#5","D5":"A4"}                 # 3rd/6th below the long notes (A4 only)
def hook_melody(bar0,base,double=False):
    for k,bar in enumerate(HOOK_MEL):
        t=(bar0+k)*BAR
        for j,(n,l,f) in enumerate(bar):
            ln=l*120; v=int(min(122,base*f))
            SOLO.append([t,t+ln-10,m(n),v])
            if double and l>=4 and not (k==7 and j==3):
                low=DBL.get(n)
                if k in (4,6) and n=="B5": low="F#5"                      # on Gmaj9 the B takes an F# below
                if low: SOLO.append([t+5,t+ln-10,m(low),int(v*0.8)])
            t+=ln
HOOK_A3=[
 [("C#5",2,.72,0),("E5",2,.78,0),("F#5",3,.86,0),("G#5",1,.9,0),("A5",4,1.0,'vib')],
 [("G#5",6,.95,'vib'),("E5",2,.82,0),("C#5",2,.76,0),("B4",2,.7,0)],
 [("C#5",2,.74,0),("E5",2,.8,0),("F#5",3,.9,0),("G#5",1,.95,0),("C#6",4,1.08,'bend')],
 [("B5",6,1.0,'vib'),("G#5",2,.86,0),("F#5",2,.8,0),("E5",2,.74,0)],           # F#: 6th colour
 [("B4",2,.76,0),("D5",2,.82,0),("F#5",3,.9,0),("A5",1,.95,0),("B5",4,1.04,'bend')],
 [("A5",6,.98,'vib'),("F#5",2,.86,0),("E5",2,.8,0),("B4",2,.74,0)],            # B: 9th colour
 [("B4",2,.78,0),("D5",2,.84,0),("F#5",3,.92,0),("A5",1,.97,0),("C#6",4,1.1,'bend')],   # C# on G: lydian peak
 [("A5",2,.95,0),("E5",2,.86,0),("D5",4,.8,0),("F#5",4,.76,'vib')]]
HOOK_A4=[   # variation: faster 16th runs, higher peaks, falling answers, 3rds/6ths on the sighs
 [("C#5",1,.74,0),("E5",1,.8,0),("F#5",1,.86,0),("A5",1,.92,0),("C#6",4,1.08,'bend'),("B5",2,.9,0),("A5",2,.84,0)],
 [("G#5",6,1.0,'dbl'),("B5",2,.9,0),("G#5",2,.84,0),("E5",2,.78,0)],
 [("C#5",1,.76,0),("E5",1,.82,0),("G#5",1,.88,0),("A5",1,.94,0),("C#6",4,1.1,'bend'),("A5",2,.9,0),("F#5",2,.84,0)],
 [("B5",6,1.02,'dbl'),("G#5",2,.88,0),("E5",2,.8,0),("C#5",2,.74,0)],
 [("B4",1,.78,0),("D5",1,.84,0),("F#5",1,.9,0),("A5",1,.95,0),("B5",4,1.06,'bend'),("A5",2,.9,0),("F#5",2,.84,0)],
 [("A5",6,1.0,'dbl'),("F#5",2,.88,0),("E5",2,.8,0),("B4",2,.74,0)],
 [("D5",1,.8,0),("F#5",1,.86,0),("A5",1,.92,0),("B5",1,.97,0),("C#6",4,1.12,'bend'),("A5",2,.92,0),("F#5",2,.86,0)],
 [("A5",2,.95,0),("F#5",2,.88,0),("D5",4,.84,'dbl'),("F#5",4,.8,'vib')]]
DBL2={"G#5":"E5","B5":"G#5","A5":"F#5","D5":"A4"}
def melody(bar0,spec,base):
    for k,bar in enumerate(spec):
        t=(bar0+k)*BAR
        for (n,l,f,orn) in bar:
            ln=l*120; v=base*f
            if orn=='dbl':
                g3(t,ln-10,n,v); low=DBL2[n] if not (k==3) else "G#5"
                SOLO.append([t+5,t+ln-10,m(low),int(min(124,v*0.8))])
            else: g3(t,ln-10,n,v,orn or None)
            t+=ln
melody(st['A3'],HOOK_A3,88)
melody(st['A4'],HOOK_A4[:4],100); lag2(st['A4'],72,range(4,8))   # A4 ends like A2
def g3_hook(bar,scale=1.0):         # the C#7 hook, an octave above guitar 1
    t0=bar*BAR
    for t,ln,n,v in [(0,225,"C#4",96),(120,110,"G#3",72),(240,110,"C#4",78),(360,345,"B4",104),(600,112,"E4",94),(720,235,"F4",90)]:
        SOLO.append([t0+t,t0+t+ln,m(n),int(min(124,v*scale))])
g3_hook(st['Intro'],0.9)
g3_hook(st['B1']+7); g3_hook(st['B2']+7)
# A1: guitar 3 doubles guitar 1's figure an octave up, played a hair ahead and a bit looser (a second player)
import random as _r; _r.seed(1963)
for b in range(8):
    t0=(st['A1']+b)*BAR
    for i,n in enumerate(A[b]):
        push=_r.randint(-22,-4); vv=[76,64,68,84,66][i]+_r.randint(-6,6)
        SOLO.append([max(0,t0+ON[i]+push),t0+ON[i]+push+(470 if i==3 else 230),m(n)+12,vv])
# coda: the hook three times (quiet -> loud), then 8 bars of real solo that climbs into a high hook
LAG56=[[(("C#6","A5"),2),(("E5",),2),(("B5","G#5"),2),(("E5",),2),(("A5","F#5"),2),(("E5",),2)],   # F#m: falling 3rds + inner E
       [(("G#5","E5"),4),(("C#5",),2),(("E5",),2),(("G#5",),2),(("B5",),2)]]                     # Amaj9: held 3rd, then arpeggio up
for k in range(4):
    t=(st['Coda']+k)*BAR; base=66 if k<2 else 74
    for j,(ns,l) in enumerate(LAG56[k%2]):
        if k==3 and ns==("B5",): ns=("C#6",)          # second phrase: its last note goes up (B5 -> C#6)
        if k==3 and j==0: ns=("B5","G#5")             # ... and its held 3rd goes up (G#5/E5 -> B5/G#5)
        v=base*(1.0 if len(ns)==2 else 0.82)
        g3(t,l*120-10,ns[0],v)
        if len(ns)==2: SOLO.append([t+6,t+l*120-10,m(ns[1]),int(v*0.82)])
        t+=l*120
for r in (1,2):
    base=[66,84,102][r]
    for k in range(4):
        t=(st['Coda']+4*r+k)*BAR
        for (n,l,f) in HOOK_MEL[k]:
            ln=l*120; v=base*f
            if r==2 and k==1 and n=="B4": n="E5"         # second sigh: last note goes up instead of down
            if r==1 and k==3 and n=="B5": n="A5"         # long note after the C#6 peak falls a 3rd, not a step
            g3(t,ln-10,n,v,'vib' if (l>=4 and r==1) else None)
            if r==2 and l>=4 and DBL.get(n): SOLO.append([t+5,t+ln-10,m(DBL[n]),int(min(124,v*0.8))])
            t+=ln
SOLO_RUN=[   # (note, 16ths, ornament)
 [("C#5",1,0),("E5",1,0),("F#5",1,0),("A5",1,0),("C#6",4,'bend'),("A5",2,0),("F#5",2,0)],
 [("G#5",3,0),("E5",1,0),("C#5",1,0),("E5",1,0),("G#5",1,0),("B5",1,0),("C#6",4,'vib')],
 [("A5",1,0),("G#5",1,0),("F#5",1,0),("E5",1,0),("F#5",1,0),("A5",1,0),("C#6",1,0),("A5",1,0),("G#5",4,'vib')],
 [("E5",1,0),("G#5",1,0),("B5",1,0),("C#6",1,0),("B5",2,0),("G#5",2,0),("E5",2,0),("C#5",2,0)],
 [("F#5",1,0),("A5",1,0),("C#6",2,0),("B5",1,0),("A5",1,0),("G#5",1,0),("F#5",1,0),("A5",4,'vib')],
 [("B5",1,0),("C#6",1,0),("B5",1,0),("G#5",1,0),("E5",1,0),("G#5",1,0),("B5",1,0),("C#6",1,0),("C#6",4,'bend')],
 [("C#6",1,0),("A5",1,0),("C#6",1,0),("A5",1,0),("C#6",1,0),("A5",1,0),("F#5",1,0),("A5",1,0),("C#6",4,'bend')],
 [("C#6",2,'bend'),("B5",1,0),("G#5",1,0),("E5",1,0),("G#5",1,0),("B5",1,0),("C#6",1,0),("B5",4,'vib')]]
for k,bar in enumerate(SOLO_RUN):
    t=(st['Coda']+12+k)*BAR; base=96+3.5*k
    for j,(n,l,orn) in enumerate(bar):
        acc=1.0 if (j==0 or l>=4) else (0.9 if j%2==0 else 0.84)
        g3(t,l*120-10,n,base*acc,orn or None); t+=l*120
# outro: the hook two octaves above guitar 1, B5 singing with vibrato; then C#6 left hanging
th=st['Outro hook']*BAR
for t,ln,n,v,orn in [(0,225,"C#5",104,None),(120,110,"G#4",84,None),(240,110,"C#5",90,None),(360,236,"B5",116,'vib'),(600,112,"E5",106,None),(720,235,"F5",104,None)]:
    g3(th+t,ln,n,v,orn)
te=st['End']*BAR
g3(te,2*BAR-40,"C#6",112,'vib')# B parts: nylon follows the bass guitar's rhythm an octave or two higher, with different chord notes
HI={'Bm':("B4","D5","F#5",None),'Em':("E5","G5","B4",None),'Em7':("E5","G5","B4","D5"),
    'A7':("A4","C#5","E5","G5"),'D':("D5","F#5","A4",None),'D7':("D5","F#5","A4","C5"),
    'F#m':("F#4","A4","C#5",None),'F#7':("F#4","A#4","C#5","E5"),
    'G#7':("G#4","C5","D#5","F#5"),'G#m7b5':("G#4","B4","D5","F#5")}
BLUE={'A7':"C5",'D':"F5",'D7':"F5",'F#7':"A4",'G#7':"B4"}   # the minor 3rd, bent/hammered up to the major 3rd
def nylonB(bar,c,level):
    r,t3,f,s7=HI[c]
    pat=[(0,f,1.0),(240,f,0.8),(480,r,0.92),(720,f,0.82),(960,t3,0.95),(1080,r,0.85),(1200,s7 or t3,0.9),(1320,r,0.8)]
    if c in BLUE: pat[4]=(960,BLUE[c],1.12); pat[5]=(1080,t3,0.98)
    t0=bar*BAR
    for i,(t,n,a) in enumerate(pat):
        nxt=pat[i+1][0] if i+1<len(pat) else BAR
        SOLO.append([t0+t,t0+t+int((nxt-t)*0.6),m(n),int(level*a)])
B1_SOLO=[
 [("B4",2,0),("D5",2,0),("F#5",4,'bend'),("D5",2,0),("B4",2,0)],          # Bm
 [("E5",4,'vib'),("G5",2,0),("E5",2,0),("B4",4,0)],                       # Em
 [("C5",1,0),("C#5",1,0),("E5",2,0),("G5",4,0),("E5",2,0),("C#5",2,0)],   # A7  (blue C -> C#)
 [("D5",6,'vib'),("F#5",2,0),("A5",4,0)],                                 # D
 [("B5",4,'bend'),("A5",2,0),("F#5",2,0),("D5",4,0)],                     # Bm
 [("C#5",2,0),("E5",2,0),("F#5",4,0),("A5",2,0),("F#5",2,0)],             # F#m
 [("G#5",4,0),("F#5",2,0),("D#5",2,0),("C5",4,0)]]                        # G#7 (B# -> hook)
B2_SOLO=[
 [("B4",1,0),("D5",1,0),("F#5",1,0),("B5",1,0),("A5",4,0),("F#5",2,0),("D5",2,0)],   # Bm
 [("G5",2,0),("E5",2,0),("D5",2,0),("B4",2,0),("D5",4,0)],                       # Em7
 [("C5",1,0),("C#5",1,0),("E5",1,0),("G5",1,0),("A5",4,'ham'),("G5",2,0),("E5",2,0)],   # A7
 [("F#5",2,0),("A5",2,0),("C6",4,0),("A5",2,0),("F#5",2,0)],                     # D7
 [("B5",4,'ham'),("F#5",2,0),("D5",2,0),("B4",4,0)],                                # Bm
 [("A#4",2,0),("C#5",2,0),("E5",2,0),("F#5",2,0),("A#5",4,0)],                   # F#7
 [("G#5",2,0),("F#5",2,0),("D5",2,0),("B4",2,0),("G#4",4,0)]]                        # G#m7b5
def solo_bars(bar0,spec,base,low=0):
    for k,bar in enumerate(spec):
        t=(bar0+k)*BAR
        for j,(n,l,orn) in enumerate(bar):
            if k<low: n=n[:-1]+str(int(n[-1])-1)            # first bars an octave lower (darker), then back up
            acc=1.0 if (j==0 or l>=4) else 0.88; v=(base+2*k)*acc
            if k<low:                                        # low bars: louder, dug in, pushed, chopped short notes
                v*=1.28 if (j==0 or l>=4) else 1.18
                if l==1:
                    g3(t-8,85,n,v); t+=120; continue
            if orn=='ham':                                   # hammer-on from a whole tone below
                SOLO.append([t,t+70,m(n)-2,int(v*0.85)]); g3(t+70,l*120-80,n,v)
            else: g3(t-(8 if k<low else 0),l*120-10,n,v,orn or None)
            t+=l*120
solo_bars(st['B1'],B1_SOLO,86)
solo_bars(st['B2'],B2_SOLO,94,low=4)       # B2: starts dark, an octave down, climbs back in bar 5
# the riff before the outro hook (original, in the spirit of a 60s country-waltz lead)
tr_=st['Riff']*BAR
def riff_note(t,l,n,v,orn):
    if orn=='ham': SOLO.append([t,t+70,m(n)-2,int(v*0.85)]); g3(t+70,l*120-80,n,v)
    else: g3(t,l*120-10,n,v)
for t,l,n,v,orn in [(0,4,"C#5",98,'ham'),(480,2,"A4",88,None),(720,2,"F#4",86,None),(960,2,"A4",90,None),(1200,2,"C#5",94,None)]:
    riff_note(tr_+t,l,n,v,orn)
tr_+=BAR
for t,l,n,v,orn in [(0,2,"G#4",94,None),(240,2,"B4",90,None),(480,4,"C#5",104,'ham'),(960,2,"B4",92,None),(1200,2,"G#4",96,None)]:
    riff_note(tr_+t,l,n,v,orn)
# no two solo notes of the same pitch overlap
SOLO.sort()
for a,b in zip(SOLO,SOLO[1:]):
    if a[1]>b[0]-5 and a[2]==b[2]: a[1]=b[0]-5

# ================= GUITAR 4: low inner voice (D-string range), quarter notes, A2-A4 =================
HARM=[]
# A sections: electric (Gilmour) line, mostly falling; A3 alternates bar by bar, A4 in two-bar sweeps
# (note, quarters, ornament)  ornaments: 'vib' upward vibrato | 'bend' whole-tone bend up into the note
#                             'rel' pre-bent a whole tone, released down to the written note
LINE4={'A1':[[],[],                                         # bars 1-2: guitar 1 alone
             [("C#4",2,'vib'),("A3",1)],                    # F#m
             [("B3",3,'vib')],                              # E6
             [("F#4",2,'vib'),("B3",1)],                    # Gmaj9
             [("D4",2,'rel'),("A3",1)],                     # A     E->D release
             [("B3",2,'vib'),("A3",1)],                     # Gmaj9
             [("A3",3,'vib')]],                             # D     -> A2
       'A2':[[("E4",1),("C#4",1),("A3",1)],                 # F#m   falling
             [("B3",2,'rel'),("G#3",1)],                    # E6    C#->B sigh, falling
             [("C#4",2),("A3",1)],                          # F#m
             [("B3",3,'vib')],                              # E6    phrase end
             [("F#4",1),("D4",1),("B3",1)],                 # Gmaj9 falling
             [("A3",2,'rel'),("F#3",1)],                    # A     B->A sigh
             [("D4",1),("B3",1),("A3",1)],                  # Gmaj9 falling
             [("F#3",3,'vib')]],                            # D -> F#7 (no A after 3&)
       'A3':[[("E4",1.5,'rel'),("C#4",.5),("A3",1)],        # F#m   F#->E release, falling
             [("C#4",1),("B3",1),("G#3",1)],                # E6    falling
             [("F#4",1),("E4",.5),("C#4",.5),("A3",1)],     # F#m   falling
             [("B3",2,'vib'),("E4",1)],                     # E6    lift at the phrase end
             [("F#4",1),("D4",1),("B3",1)],                 # Gmaj9 falling
             [("E4",1,'bend'),("D4",1),("A3",1)],           # A     D->E bend, falling
             [("A3",2,'rel'),("F#3",1)],                    # Gmaj9 B->A release
             [("D4",1),("F#4",2,'vib')]],                   # D     lift into A4
       'A4':[[("C#4",2,'vib'),("A3",1)],                    # F#m   long falling notes under the busy solo
             [("E4",1),("B3",2,'vib')],                     # E6
             [("E4",2,'rel'),("C#4",1)],                    # F#m   F#->E release
             [("B3",1),("G#3",2,'vib')],                    # E6
             [("F#4",1),("D4",1),("B3",1)],                 # = A2 bars 5-8
             [("A3",2,'rel'),("F#3",1)],
             [("D4",1),("B3",1),("A3",1)],
             [("F#3",3,'vib')]]}
LEVEL4={'A1':52,'A2':60,'A3':64,'A4':64}
def g4B(bar,c,level):
    r,t3,f,s7=HI[c]
    pat=[(0,f,1.0),(240,f,0.8),(480,r,0.92),(720,f,0.82),(960,t3,0.95),(1080,r,0.85),(1200,s7 or t3,0.9),(1320,r,0.8)]
    if c in BLUE and c not in ('G#7','F#7'): pat[4]=(960,BLUE[c],1.12); pat[5]=(1080,t3,0.98)   # no blue under the solo's held 3rds
    t0=bar*BAR
    for i,(t,n,a) in enumerate(pat):
        nxt=pat[i+1][0] if i+1<len(pat) else BAR
        blue=(c in BLUE and c not in ('G#7','F#7') and i in (4,5))      # the blue hammer-on stays up (a m2 below would grind on guitar 1's 3rd)
        HARM.append([t0+t,t0+t+int((nxt-t)*0.6),m(n)-(0 if blue else 12),int(level*a)])   # an octave lower: locks with guitar 2's drive
for b,c in enumerate(B1): g4B(st['B1']+b,c,56)          # low octave sits on guitar 1's strum: keep it under
for b,c in enumerate(B2): g4B(st['B2']+b,c,60)
BENDS4=[]
for sec,line in LINE4.items():
    for k,bar in enumerate(line):
        t=(st[sec]+k)*BAR
        for j,it in enumerate(bar):
            n,q=it[0],it[1]; orn=it[2] if len(it)>2 else None
            ln=int(q*480)-12
            p=m(n)-(2 if orn=='bend' else 0)
            v=int((60 if (sec=='A4' and k>=4) else LEVEL4[sec])*(1.08 if j==0 else 0.94)*(1.06 if orn else 1.0))
            nn=[t,t+ln,p,v]; HARM.append(nn)
            if orn: BENDS4.append((nn,{'bend':'up','vib':'vib','rel':'rel'}[orn]))
            t+=int(q*480)
# ---- coda to end: guitar 4 doubles guitar 3's solo ("John and George" on the same line)
#      octave lower for the coda opening and the last note, unison for the build, riff and outro hook;
#      own timing (humanised separately), slightly shorter and softer notes, own vibrato,
#      and where guitar 3 bends, guitar 4 hammers on instead (two bends never quite agree)
KIND3={id(n):k for n,k in BENDS}
c0=st['Coda']*BAR
for n in sorted([x for x in SOLO if x[0]>=c0-40],key=lambda x:x[0]):
    bar=(n[0]+40)//BAR
    sh=-12 if bar>=st['Riff'] else 0
    if bar<st['Riff'] and any(x is not n and abs(x[0]-n[0])<15 and x[2]>n[2] for x in SOLO): continue
    k=KIND3.get(id(n)); ln=n[1]-n[0]
    v=int(n[3]*(0.56 if bar<st['Coda']+12 else 0.50 if bar<st['Riff'] else 0.88)); p=n[2]+sh   # unison: well under guitar 3, so the acoustics stay audible
    if k=='up':                                    # guitar 3 bends: guitar 4 waits and joins on the target once the bend is up
        if ln>320: HARM.append([n[0]+230,n[0]+max(300,int(ln*0.9)),p+2,v])
        continue
    c=[n[0],n[0]+max(60,int(ln*0.9)),p,v]; HARM.append(c)
    if k=='vib' and sh and not any(x is not n and x[0]<n[1] and n[0]<x[1] for x in SOLO):   # no vibrato in unison: two vibratos beat out of tune
        BENDS4.append((c,'vib'))
# ---- last bar of every A section -> 2/4: same events, eighth grid squeezed to sixteenths
A_LAST=[]
PTS=[(0,0),(240,120),(480,240),(720,360),(960,480),(1200,720),(1440,960)]
def fmap(r):
    for (x0,y0),(x1,y1) in zip(PTS,PTS[1:]):
        if r<=x1: return y0+(r-x0)*(y1-y0)/(x1-x0)
    return r
def to24(L,bars):
    for hb in bars:
        bs=hb*BAR; be=bs+BAR
        for n in L:
            if bs<=n[0]<be: n[0]=bs+int(fmap(n[0]-bs))
            if bs<n[1]<=be: n[1]=bs+int(fmap(n[1]-bs))
to24(NOTES,A_LAST); to24(BASS,A_LAST)
HOOKBARS+=A_LAST
# ---- humanise each guitarist separately (timing + dynamics only)
import random
def humanise(L,seed,lag):
    random.seed(seed); GRID=240; gj={}; gs={}
    for n in L:
        g=round(n[0]/GRID)*GRID
        if g not in gj:
            down=(g%480==0)
            gj[g]=int(random.gauss(0,4 if down else 6))+(0 if down else lag)
            gs[g]=random.uniform(0.7,1.5)
        off=n[0]-g; d=n[1]-n[0]
        ns=max(0,g+gj[g]+(int(off*gs[g]) if abs(off)<60 else off))   # only strum spreads are rescaled
        n[0]=ns; n[1]=ns+max(30,d+int(random.gauss(0,6)))
        swell=[0,3,5,1][(n[0]//BAR)%4]
        n[3]=max(1,min(127,int(n[3]+swell+random.gauss(0,5))))
    byp={}
    for n in L: byp.setdefault(n[2],[]).append(n)
    for p,LL in byp.items():
        LL.sort()
        for a,b in zip(LL,LL[1:]):
            if a[1]>b[0]-5: a[1]=max(a[0]+20,b[0]-5)
for n in NOTES:                                   # bar 57: guitar 1's top G#4 -> E4, so the solo's A5 doesn't grind
    if (st['Coda']+7)*BAR<=n[0]<(st['Coda']+7)*BAR+120 and n[2]==m("G#4"): n[2]=m("E4")
humanise(NOTES,1940,5); humanise(BASS,1942,3); humanise(SOLO,1909,7); humanise(HARM,1965,4)
PRE=240                                            # an 8th-note pickup before bar 1
for i,n in enumerate(["G#2","C#3","G#3","B3","C#4","G#4"]):        # C#7 (no 3rd), raked low->high, lands on the hook
    BASS.append([-150+i*24,880,m(n),min(127,int(118+i*1.5))])

def squeeze(L,bars):
    for hb in sorted(bars,reverse=True):
        cut=hb*BAR+960
        for n in L:
            if n[0]>=cut: n[0]-=480; n[1]-=480
            elif n[1]>=hb*BAR+BAR: n[1]-=480          # rings over the bar line: keep it
            elif n[1]>cut: n[1]=cut-5
SQ=sorted(set(HOOKBARS))
squeeze(NOTES,SQ); squeeze(BASS,SQ); squeeze(SOLO,SQ); squeeze(HARM,SQ)
def shifted(t): return t-480*sum(1 for hb in SQ if t>=hb*BAR+960)
marks=[(shifted(t),n) for t,n in marks]
TS=[]
for hb in SQ: TS.append((shifted(hb*BAR),2)); TS.append((shifted(hb*BAR)+960,3))
def bend_events(L=None,BL=None,vib=(650,130,160)):
    L=SOLO if L is None else L; BL=BENDS if BL is None else BL
    ev=[]; starts_=sorted(n[0] for n in L)
    import bisect, math
    depth,per,dl=vib
    for n,kind in BL:
        s0,e0=n[0],n[1]
        i=bisect.bisect_right(starts_,s0+5); nxt=starts_[i] if i<len(starts_) else e0
        end=min(e0,nxt)-3
        if end-s0<80: continue
        if kind=='rel':                        # pre-bent: sounds a whole tone up, falls to the note
            ev.append((s0,16383)); t1=s0+min(260,(end-s0)//2); t2=min(end-20,t1+150)
            for k in range(1,9):
                tt=t1+(t2-t1)*k//8; ev.append((tt,16383-int(8191*k/8)))
            ev.append((end,8192)); continue
        if kind=='up':
            t1=s0+50; t2=min(end-20,t1+170)
            for k in range(9):
                tt=t1+(t2-t1)*k//8; ev.append((tt,8192+int(8191*k/8)))
            ev.append((end,8192))
        else:
            t=s0+dl
            while t<end-10:
                ev.append((t,8192+int(depth*(0.5-0.5*math.cos(2*math.pi*(t-s0-dl)/per))))); t+=20
            ev.append((end,8192))
    return ev
for bn_,_ in BENDS4:                       # guitar 4 is one string at a time under a bend
    for x in HARM:
        if x is not bn_ and x[0]<bn_[0]<x[1]: x[1]=max(x[0]+20,bn_[0]-8)
def vl(n):
    b=[n&0x7f];n>>=7
    while n:b.insert(0,(n&0x7f)|0x80);n>>=7
    return bytes(b)
def track(name,L,ch,meta_head=b'',marks_=(),bends=()):
    evs=[(t+PRE,-3,v,0) for t,v in bends]
    for s_,e_,p_,v_ in L: evs.append((s_+PRE,1,p_,v_)); evs.append((e_+PRE,0,p_,0))
    evs+= [(t+PRE,-1,n,0) for t,n in marks_]
    evs+= [(t+PRE,-2,k,0) for t,k in (TS if marks_ else [])]
    evs.sort(key=lambda x:(x[0],x[1]))
    nm=name.encode(); tr=b'\x00\xff\x03'+bytes([len(nm)])+nm+meta_head+b'\x00'+bytes([0xC0|ch,0x19])
    last=0
    for t,k,p,v in evs:
        if k==-1: txt=p.encode(); tr+=vl(t-last)+b'\xff\x06'+bytes([len(txt)])+txt
        elif k==-2: tr+=vl(t-last)+b'\xff\x58\x04'+bytes([p,2,0x18,8])
        elif k==-3: tr+=vl(t-last)+bytes([0xE0|ch,p&0x7f,p>>7])
        else: tr+=vl(t-last)+bytes([(0x90 if k else 0x80)|ch,p,v])
        last=t
    tr+=b'\x00\xff\x2f\x00'
    return b'MTrk'+struct.pack('>I',len(tr))+tr
meta=b'\x00\xff\x51\x03'+(666666).to_bytes(3,'big')+b'\x00\xff\x58\x04\x01\x03\x0c\x08'   # 1/8 pickup bar
data=b'MThd'+struct.pack('>IHHH',6,1,4,PPQ)+track('Guitar 1',NOTES,0,meta,marks)+track('Guitar 2 (bass strings)',BASS,1)+track('Guitar 3 (solo)',SOLO,2,bends=bend_events())+track('Guitar 4 (electric)',HARM,3,bends=bend_events(HARM,BENDS4,(800,165,200)))
import os
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'friday_afternoon_tear_and_smile.mid')
open(OUT,'wb').write(data)
print("bars:",TOTAL,"g1 notes:",len(NOTES),"g2 notes:",len(BASS))
