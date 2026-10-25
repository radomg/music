"""Arrangement 2 (daddy_arrangement_5.mid): intro | A1 | B | intro | A2 | B2 | intro | A3 | end
 tracks: rhythm 1 (as cleaned), rhythm 2 (a second guitarist doubling it, with his own timing/voicing habits),
         lead (main melody kept, gaps filled with phrases in the chord scale)."""
import sys, json, random
sys.path.insert(0, "tools")
import smf
from form import CHORDS, SCALES
m = smf.read("midi/daddy_final.mid"); P = m["ppq"]; bpm = 60_000_000 / m["tempo_us"]
RH, LD = m["tracks"]
BARS = json.load(open("midi/daddy_final_log.json"))["bars"]
rnd = random.Random(7)
N = 'C C# D D# E F F# G G# A A# B'.split()

def cut(tr, a, b, at):
    sh = at - a
    return [(int(round((s / P + sh) * P)), int(round((min(e / P, b) + sh) * P)), p, v)
            for s, e, p, v in tr if a <= s / P < b and min(e / P, b) > s / P]

def trans(tr, o, lead):
    """B->A transition: the intro bar (rhythm 0-4); lead = the trill pickup + intro lead."""
    if not lead: return cut(RH, 0, 4, o)
    t = cut(LD, 64.5, 65.0, o + 0.5)                        # trill (source beats 64.5-65)
    t = [(s, e, p, v) for s, e, p, v in t]
    if t:                                                    # let the last trill note ring into the intro lead
        s, e, p, v = t[-1]; t[-1] = (s, int((o + 2.0) * P) - 10, p, v)
    return t + cut(LD, 2, 4, o + 2)

R, Ld = [], []
R += cut(RH, 0, 4, 0) + cut(RH, 70, 102, 4) + cut(RH, 36, 64, 36) + trans(RH, 64, False)
R += cut(RH, 70, 102, 68) + cut(RH, 36, 64, 100) + trans(RH, 128, False) + cut(RH, 70, 102, 132)
Ld += cut(LD, 0, 4, 0) + cut(LD, 4, 36, 4) + cut(LD, 36, 64, 36) + trans(LD, 64, True)
Ld += cut(LD, 70, 102, 68) + cut(LD, 36, 64, 100) + trans(LD, 128, True) + cut(LD, 70, 102, 132)
# the trill source pickup (63.5-64) is already inside the B window; the old transition's own trill sits at 64.5 -> shift
CH_SEG = [(0, 4, 0), (4, 36, 4), (36, 64, 36), (64, 68, 0), (68, 100, 70), (100, 128, 36), (128, 132, 0), (132, 164, 70)]
def chord_at(b):
    if b >= 164: return "D"
    for a, z, s in CH_SEG:
        if a <= b < z:
            sb = s + (b - a)
            return next(c for st, L, c, sec in BARS if st <= sb < st + L)
    return "A7"
scale_at = lambda b: set(SCALES[chord_at(b)])
tone_at = lambda b: set(CHORDS[chord_at(b)][0])

# ---- ending: one bar of D, rhythm rings out, lead settles on F#
END = 164
for k, p in enumerate((38, 45, 50, 54, 57, 62)):
    R.append((int((END + 0.06 * k) * P), int((END + 4) * P), p, 96 - 4 * k))
Ld = [n for n in Ld if n[1] <= END * P or n[0] < END * P]
Ld = [(s, min(e, int(END * P)), p, v) for s, e, p, v in Ld if s < END * P]
Ld.append((int((END + 0.0) * P), int((END + 4) * P), 66, 100))
# make the last A7 note of A3 end cleanly at the barline
R = [(s, min(e, int(END * P)), p, v) if s < END * P else (s, e, p, v) for s, e, p, v in R]


# ---- v1 (Rado's single-guitar take, Mirelo transcript) = the second guitarist --------------------
v1 = smf.read("mirelo/v1.mid"); P1 = v1["ppq"]
V_CLEAN = [[s / P1, e / P1, p, vv] for s, e, p, vv in v1["tracks"][1]]
V_DIST = [[s / P1, e / P1, p, vv] for s, e, p, vv in v1["tracks"][2]]
import numpy as np
def drift_fix(notes):
    res = np.array([(n[0], n[0] - round(n[0] * 4) / 4) for n in notes])
    for n in notes:
        sel = res[np.abs(res[:, 0] - n[0]) <= 2.0, 1]
        d = float(np.median(sel)) if len(sel) >= 4 else 0.0
        n[0] -= d; n[1] -= d
    return notes
V_CLEAN, V_DIST = drift_fix(V_CLEAN), drift_fix(V_DIST)
# (v1 source start, source end, destination start)
V_SEGS = [(0, 4, 0), (70, 102, 4), (36, 64, 36), (66, 70, 64), (70, 102, 68), (36, 64, 100), (66, 70, 128), (70, 102, 132)]
def v1_map(notes, ext=1.0):
    out = []
    for a, b, at in V_SEGS:
        for s_, e_, p, vv in notes:
            if a <= s_ < b:
                end = min(e_, b + ext) if s_ >= b - 0.6 else min(e_, b)      # pick-ups into the next section may ring on
                if end - s_ >= 0.05:
                    out.append((int(round((s_ - a + at) * P)), int(round((end - a + at) * P)), p, vv))
    return out
def v1_src_to_dest(b_dest):
    for a, bnd, at in V_SEGS:
        if at <= b_dest < at + (bnd - a): return a + (b_dest - at)
    return None

# ---- lead: fill empty places with phrases that belong to the chord
def covered(tr):
    ev = sorted((s / P, e / P) for s, e, p, v in tr); cov = 0; gaps = []
    for s, e in ev:
        if s - cov >= 1.25 and cov >= 4 and s < END: gaps.append((cov, s))
        cov = max(cov, e)
    return gaps
LO, HI = 60, 81
def phrase(g0, g1, prev):
    a = round((g0 + 0.25) * 4) / 4; z = g1 - 0.25
    L = z - a
    if L < 0.75: return []
    cells = []
    while sum(cells) < L - 1e-9:
        rem = L - sum(cells)
        c = rnd.choice([0.25, 0.5, 0.5, 0.75, 1.0]) if rem > 1.0 else rem
        cells.append(min(c, rem))
    if len(cells) > 1 and cells[-1] < 0.5: cells[-2] += cells[-1]; cells.pop()
    notes, t, p = [], a, prev
    direction = rnd.choice([1, -1])
    for i, d in enumerate(cells):
        sc = sorted(q for q in range(LO, HI + 1) if q % 12 in scale_at(t))
        idx = min(range(len(sc)), key=lambda j: abs(sc[j] - p))
        if i == len(cells) - 1:                           # land on a chord tone of the chord where the phrase ends
            tones = sorted(q for q in range(LO, HI + 1) if q % 12 in tone_at(z - 1e-6))
            q = min(tones, key=lambda q: abs(q - p))
        else:
            step = rnd.choice([1, 1, 2, -1]) * direction
            if i >= len(cells) // 2: direction = -direction
            q = sc[max(0, min(len(sc) - 1, idx + step))]
        notes.append((int(round(t * P)), int(round((t + d) * P)), q, 100)); p = q; t += d
    return notes
fills = []; from_v1 = 0
prev_pitch = lambda b: next((p for s, e, p, v in sorted(Ld, key=lambda n: n[0], reverse=True) if s / P <= b), 69)
def v1_melody(g0, g1):
    """top note of each onset in v1 inside this dest gap (same bars of the song), in lead range & chord scale"""
    cand = []
    for a, bnd, at in V_SEGS:
        for s_, e_, p, vv in V_CLEAN:
            d = s_ - a + at
            if a <= s_ < bnd and g0 <= d < g1 - 0.2 and 62 <= p <= 81 and p % 12 in scale_at(d):
                cand.append([d, e_ - a + at, p, vv])
    cand.sort(); top = []
    for c in cand:
        if top and abs(c[0] - top[-1][0]) < 0.12:
            if c[2] > top[-1][2]: top[-1] = c
        else: top.append(c)
    return top
GAPS = covered(Ld)
for g0, g1 in GAPS:
    mel = v1_melody(g0, g1)
    if len(mel) >= 2:
        if mel[0][0] - g0 >= 1.25: fills += phrase(g0, mel[0][0], prev_pitch(g0))     # lead-in before v1's notes
        for i, (d, e_, p, vv) in enumerate(mel):
            end = mel[i + 1][0] if i + 1 < len(mel) else min(g1 - 0.1, max(e_, d + 0.5))
            fills.append((int(round(d * P)), int(round(end * P)), p, 100))
        from_v1 += 1
    else:
        fills += phrase(g0, g1, prev_pitch(g0))
Ld = sorted(Ld + fills)
Ld = [(s, e, p, min(127, v + 8)) for s, e, p, v in Ld]       # lead a little louder
for i, (s, e, p, v) in enumerate(Ld):                         # mono lead: end at next onset
    nxt = [t for t, *_ in Ld if t > s]
    if nxt and e > nxt[0]: Ld[i] = (s, nxt[0], p, v)

# ---- rhythm 2: a second guitarist playing the same part his own way
def rhythm2(tr):
    out, groups = [], {}
    for n in sorted(tr): groups.setdefault(n[0], []).append(n)
    drift = lambda b: 0.018 * (1 if int(b / 8) % 2 else -1) + 0.012 * ((b % 8) / 8 - 0.5)
    for s, ns in sorted(groups.items()):
        b = s / P
        down = rnd.random() < 0.6
        order = sorted(ns, key=lambda n: n[2], reverse=not down)
        base = rnd.gauss(0.012, 0.02) + drift(b)
        for k, (s_, e_, p, v) in enumerate(order):
            ch_tones = tone_at(b) ; sc = scale_at(b)
            if rnd.random() < 0.10 and p > 52 and len(ns) > 2: continue                      # leaves a note out
            q = p
            if rnd.random() < 0.12 and p > 52 and p % 12 in ch_tones:                          # another voicing of the same chord
                cand = [x for x in (p - 12, p + 12, p - 5, p + 5, p - 7, p + 7) if 55 <= x <= 79 and x % 12 in ch_tones]
                if cand: q = rnd.choice(cand)
            elif rnd.random() < 0.10 and p > 52 and len(ns) == 1:                              # single note: neighbouring scale tone
                cand = [x for x in (p - 2, p - 1, p + 1, p + 2) if x % 12 in sc]
                if cand: q = rnd.choice(cand)
            t0 = b + base + 0.025 * k * (1 if down else 1) + rnd.gauss(0, 0.008)
            dur = max(0.15, (e_ - s_) / P * rnd.uniform(0.85, 1.08))
            out.append([max(0.0, t0), t0 + dur, q, int(max(40, min(118, v * 0.9 + rnd.gauss(-3, 6))))])
    out.sort()
    # extra ghost: a passing note now and then on longer single notes
    for n in list(out):
        if n[1] - n[0] >= 1.0 and n[2] > 52 and rnd.random() < 0.2:
            t = n[0] + rnd.choice([0.5, 0.75]); sc = sorted(x for x in range(n[2] - 3, n[2] + 4) if x % 12 in scale_at(t) and x != n[2])
            if sc and t + 0.25 < n[1]: out.append([t, t + 0.25, rnd.choice(sc), 62])
    out.sort()
    res = []                                   # no same-pitch overlaps; note ends where the same pitch is struck again
    last = {}
    for n in out:
        if n[2] in last and last[n[2]][1] > n[0]: last[n[2]][1] = max(last[n[2]][0] + 0.05, n[0] - 0.01)
        last[n[2]] = n; res.append(n)
    return [(int(round(a * P)), int(round(min(b, END) * P)), p, v) for a, b, p, v in res if int(round(b * P)) > int(round(a * P))]
R2 = v1_map(V_CLEAN)
R2 += [(int((END + 0.03 + 0.05 * k) * P), int((END + 3.8) * P), p, 88 - 3 * k) for k, p in enumerate((38, 50, 57, 62, 66, 69))]

# ---- composed intro + two variations for the B->A transitions; both rhythm guitars play it together ----
WIN = [(0, 0), (64, 1), (128, 2)]                  # (start beat, variant)
def clip_before(tr, a):                            # notes that ring across a section start are cut there
    return [(s, min(e, int(a * P)), p, v) if s < a * P < e else (s, e, p, v) for s, e, p, v in tr]
def drop_in(tr, a, b): return [n for n in tr if not (a * P <= n[0] < b * P)]
def bar(o, var):
    r1, r2 = [], []
    add = lambda L, t, d, ps, vel: L.extend((int(round((o + t) * P)), int(round((o + t + d) * P)), p, vel) for p in ps)
    if var == 0:
        add(r1, 0, 1.0, (45,), 100); add(r1, 0, 1.0, (52,), 80)
        add(r2, 0, 1.0, (55, 61), 80)                                   # A7 shell: G + C#
    else:
        add(r1, 0, 0.5, (45,), 100); add(r1, 0.5, 0.5, (52,), 88)         # bass A / E in 8ths
        add(r2, 0, 0.5, (55, 61), 80); add(r2, 0.5, 0.5, (55, 61), 70)
    add(r1, 1.0, 0.25, (61, 69), 96); add(r1, 1.25, 0.25, (67,), 90); add(r1, 1.5, 0.5, (66,), 92)   # the lick: C#/A, G, F#
    add(r2, 1.0, 0.25, (49, 57), 84); add(r2, 1.25, 0.25, (55,), 78); add(r2, 1.5, 0.5, (54,), 80)   # same lick an octave lower, same time
    if var == 2:
        add(r1, 1.75, 0.25, (64,), 84); add(r2, 1.75, 0.25, (52,), 74)                              # lick runs on down to E
    add(r1, 2.0, 0.75, (55, 59, 62), 94); add(r2, 2.0, 0.75, (43, 50), 82)                          # G chord, G bass underneath
    add(r1, 2.75, 0.7, (50, 57, 60, 66), 92); add(r2, 2.75, 0.7, (45, 54), 80)                      # D7
    if var == 2: add(r1, 3.2, 0.25, (69,), 76)                                                        # high A rings before the pick-up
    add(r1, 3.5, 0.25, (42,), 96); add(r1, 3.75, 0.25, (43,), 100)                                   # F# - G bass walk into the G chord
    return r1, r2
for o, var in WIN:
    R = drop_in(R, o, o + 4); R2 = drop_in(R2, o, o + 4); Ld = drop_in(Ld, o, o + 4)
    R = clip_before(R, o); R2 = clip_before(R2, o); Ld = clip_before(Ld, o)
    r1, r2 = bar(o, var); R += r1; R2 += r2
R, R2, Ld = clip_before(R, 4), clip_before(R2, 4), clip_before(Ld, 4)


# ---- lead = the top string(s) of the rhythm guitar, plus the strategic lead notes already there --------------
GEN = {(f[0], f[2]) for f in fills}
MAIN = [n for n in Ld if (n[0], n[2]) not in GEN]                  # the original strategic lead notes (no generated phrases)
# no ornaments: drop very short notes (trills, runs, grace notes) and anything the bar's chord scale doesn't contain
def plain(n): return (n[1] - n[0]) >= 0.2 * P and n[2] % 12 in scale_at(n[0] / P)
REMOVED = [n for n in MAIN if not plain(n)]
MAIN = [n for n in MAIN if plain(n)]
SAFE = [(0, 4), (64, 68), (128, 132)]                                # intro + transitions: play dead on the beat with the rhythm
evs = {}
for s_, e_, p_, v_ in sorted(R):
    if s_ < END * P and p_ >= 59: evs.setdefault(round(s_ / 24), []).append((s_, e_, p_, v_))
clusters = [sorted(v, key=lambda n: -n[2]) for k, v in sorted(evs.items())]
TOP = []
for i, c in enumerate(clusters):
    top = c[0]; b = top[0] / P
    nxt = clusters[i + 1][0][0] if i + 1 < len(clusters) else top[1]
    end = min(top[1], nxt) if nxt - top[0] >= 0.2 * P else top[1]
    end = max(end, top[0] + int(0.25 * P))
    early = 0 if any(a <= b < z for a, z in [(x, x + 4) for x, _ in SAFE]) else 12     # a hair ahead of the rhythm
    notes = [top]
    if len(c) > 1 and 3 <= top[2] - c[1][2] <= 9 and c[1][2] >= 59: notes.append(c[1])    # double stop: top two strings
    for n in notes:
        TOP.append((max(0, n[0] - early), max(n[0] - early + int(0.2 * P), end - early), n[2], min(118, 96 + (n[3] - 90) // 3)))
def sounding(b):
    return any(s / P <= b < e / P - 0.05 for s, e, p, v in MAIN)
LEAD = list(MAIN)
for t in sorted(TOP):
    b = t[0] / P
    if sounding(b + 0.05): continue                                    # the strategic notes keep the floor while they ring
    LEAD.append(t)
LEAD.sort()
for i, (s_, e_, p_, v_) in enumerate(LEAD):                        # mono except double stops (same onset)
    nx = [x[0] for x in LEAD if x[0] > s_ + 6]
    if nx and e_ > nx[0]: LEAD[i] = (s_, nx[0], p_, v_)
Ld = LEAD

# ---- licks for the distorted feedback guitar, only where the lead leaves room ---------------------------
def room(tr, th=1.5):
    ev = sorted((s / P, e / P) for s, e, p, v in tr); cov = 0; g = []
    for s_, e_ in ev:
        if s_ - cov >= th and cov >= 4: g.append((cov, s_))
        cov = max(cov, e_)
    return g
LICKS, SWELL = [], []
def lick(g0, g1, prev):
    a = round((g0 + 0.25) * 4) / 4; z = g1 - 0.1
    burst = min(6, int((z - a - 0.75) * 4)); notes = []; p = prev; t = a
    dir_ = rnd.choice([1, -1])
    for i in range(max(0, burst)):
        sc = sorted(q for q in range(64, 88) if q % 12 in scale_at(t))
        idx = min(range(len(sc)), key=lambda j: abs(sc[j] - p))
        if i == burst // 2: dir_ = -dir_
        q = sc[max(0, min(len(sc) - 1, idx + dir_ * rnd.choice([1, 1, 2])))]
        notes.append((int(round(t * P)), int(round((t + 0.25) * P)), q, 100)); p = q; t += 0.25
    tones = sorted(q for q in range(72, 89) if q % 12 in tone_at(z - 1e-6))
    q = min(tones, key=lambda x: abs(x - p))
    notes.append((int(round(t * P)), int(round(z * P)), q, 104))        # the held feedback note
    SWELL.append((int(round(t * P)), int(round(z * P))))
    return notes
Ld = [n for n in Ld if n[2] >= 59]
onsets = sorted({n[0] / P for n in Ld})
CHOSEN = ()          # long sustained lead notes that leave room
for a, z in zip(onsets, onsets[1:]):
    if a in CHOSEN and z - a >= 2.9:
        g0 = a + 1.0
        Ld = [(s_, min(e_, int(g0 * P)) if s_ / P < g0 < e_ / P and s_ / P >= a - 0.01 else e_, p_, v_) for s_, e_, p_, v_ in Ld]
        pv = max((p_ for s_, e_, p_, v_ in Ld if abs(s_ / P - a) < 0.01), default=72)
        LICKS += lick(g0, z, max(66, pv))
# the ending: feedback rings over the last D


def tidy(tr):
    tr = sorted(tr); out = []; last = {}
    for s_, e_, p_, v_ in tr:
        if p_ in last and last[p_][1] > s_:
            if s_ - last[p_][0] < 20: continue                   # a doubled hit a few ticks apart: keep the first
            last[p_][1] = s_
        n = [s_, e_, p_, v_]; last[p_] = n; out.append(n)
    return [tuple(n) for n in out if n[1] > n[0]]
R, R2 = tidy(R), tidy(R2)
pan = lambda ch, v: (0, bytes([0xB0, 10, v]))
def cc11(sw, ch):
    ev = [(0, bytes([0xB0, 11, 100]))]
    for a, z in sw:
        for k in range(9): ev.append((a + (z - a) * k // 8, bytes([0xB0, 11, int(20 + 85 * k / 8)])))
        ev.append((z + 1, bytes([0xB0, 11, 100])))
    return ev
tracks = [
    {"name": "Rhythm guitar 1", "notes": sorted(R), "channel": 0, "program": 27, "events": [pan(0, 38)]},
    {"name": "Rhythm guitar 2", "notes": sorted(R2), "channel": 2, "program": 27, "events": [pan(2, 92)]},
    {"name": "Lead guitar", "notes": tidy(Ld + LICKS), "channel": 1, "program": 30, "events": [pan(1, 64)] + cc11(SWELL, 1)},
]
# the second half (beats 3-4) of the intro and of both B->A transitions is cut out: each becomes a 2/4 bar
CUTS = [(130, 132), (66, 68), (2, 4)]
def squeeze(tr):
    for a, b in CUTS:
        A_, B_ = a * P, b * P
        tr = [(s, min(e, A_) if s < A_ < e else e, p, v) for s, e, p, v in tr if not (A_ <= s < B_)]
        tr = [(s - (B_ - A_), e - (B_ - A_), p, v) if s >= B_ else (s, e if e <= A_ or s >= A_ else e, p, v) for s, e, p, v in tr]
        tr = [(s, (e - (B_ - A_)) if s >= A_ and e > B_ else e, p, v) if False else (s, e, p, v) for s, e, p, v in tr]
    return [n for n in tr if n[1] > n[0]]
for t in tracks: t["notes"] = squeeze(t["notes"])
TS = [(0, 2, 4), (2 * P, 4, 4), (62 * P, 2, 4), (64 * P, 4, 4), (124 * P, 2, 4), (126 * P, 4, 4)]
smf.write_multi("midi/daddy_arrangement_5.mid", P, bpm, tracks, TS)
print("removed ornaments:", len(REMOVED), sorted({round(n[0]/P,2) for n in REMOVED})[:40]); print(len(R), len(R2), len(Ld), len(LICKS), "notes (rhythm1, rhythm2, lead, licks); fills:", len(fills), "gaps from v1:", from_v1, "gaps filled:", [(round(a, 2), round(b, 2)) for a, b in covered(sorted(Ld - [] if False else Ld))])
