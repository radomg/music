import build  # reuses chart (rebuild is deterministic)
from smf import *
from build import TL, Q, BAR, BEAT
tpb,trs=read(build.OUT)
T={[e[3].decode() for e in t if e[1]=='meta' and e[2]==3][0]:notes(t) for t in trs}
def chord_at(t):
    ent=None
    for e in TL:
        if e[0]<=t: ent=e
    beat=(t-ent[0])/BEAT
    c=ent[2][0][1]
    for b,cc in ent[2]:
        if beat>=b: c=cc
    return ent,c
bad=0
for name in ('Rhodes stabs (B and coda)','Bass'):
    for s,e,p,v,c in T[name]:
        ent,(r,q)=chord_at(s+30)
        cur={(r+i)%12 for i in Q[q][0]+Q[q][1]}
        if ent[4]=='bar' and (s-ent[0])>=1190 and ent[2][-1][0]==0 and p%12 not in cur:
            ent,(r,q)=chord_at(ent[0]+BAR+5)
        if ent[4]=='hook': continue
        allowed={(r+x)%12 for x in Q[q][0]+Q[q][1]}
        if p%12 not in allowed:
            bad+=1; print('out-of-chord',name,s,p%12,ent[3],r,q)
print('chord-tone violations:',bad)
mel=T['Lead (melody)']+T['Guitar 4 (electric)']
cl=0
for s,e,p,v,c in T['Rhodes stabs (B and coda)']:
    for ms,me,mp,mv,mc in mel:
        if ms<e and me>s and min(me,e)-max(ms,s)>120 and abs(p-mp) in (1,13):
            ent,(r,q)=chord_at(max(ms,s)+1)
            if ent[4]=='hook': continue
            cl+=1
            if cl<=15: print('clash',s,p,mp,ent[3],r,q)
print('semitone clashes >1/4 beat:',cl)
src=[notes(t) for t in read('src.mid')[1]]
pass #,[ (s-1200,p) for s,e,p,v,c in T['Lead (melody)'] if 1200<=s<1200+1440])
pass #,[ (s-69360,p) for s,e,p,v,c in src[2] if 69360<=s<69360+1440])

# B melody notes must be chord tones
lb=0
for s,e,p,v_,c in T['Lead (melody)']+T['Guitar 4 (electric)']:
    if 24240<=s<34290 or 58320<=s<68370:
        ent,(r,q)=chord_at(s+5)
        if p%12 not in {(r+i)%12 for i in Q[q][0]+Q[q][1]}: lb+=1; print('B lead non-chord',s,p,r,q)
print('B melody non-chord notes:',lb)
