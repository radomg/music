"""Arrangement 27 = release version (daddy_single_texture.wav): no piano before the coda, acoustic +2 dB, bass -2 dB, distorted lead until the coda (+1.5 dB)\nhanding over to a clean Strat Soft lead in the coda (-2.5 dB), all written as velocities.\nArrangement 26 = arrangement 24 with B2 as Dm | Dm/C# | C | A7 | Dm | Dm/C# | C (F replaced by Dm over C#).\nArrangement 24 = arrangement 23 + blue notes: piano grace notes and muted-guitar blues licks.\nArrangement 23 = arrangement 22 with the piano in a Your Song style (broken chords) and right-hand fills where the lead rests.\nArrangement 22 = arrangement 21 with rhythm 2 as an Elton John style piano and lead 2 as a palm-muted drone guitar (its repeated notes kept).\nArrangement 21 = arrangement 20 with fuller bass and drums in the intro and transitions.\nArrangement 21 = arrangement 19 without the slide into the intro/transition lick; coda rhythm guitars fade with the solo.\nArrangement 19 = arrangement 18 with the rhythm guitars at full volume through the whole coda (no fade).\nArrangement 18 = arrangement 17 with a single-note slide into each A, coda rhythm guitars 30% softer (for the raised faders), new instrument names.\nArrangement 17 = arrangement 16 with the first notes of A2 and A3 held (1.45 beats) instead of 0.25/0.5.\nArrangement 16 = arrangement 15 with the intro / transition lick played by the leads only (rhythm guitars stop doubling it) + a slide into the lick.\nArrangement 15 = arrangement 14 with lead 2 sliding together with lead 1 and the long F slides cut into slide + struck note.\nArrangement 14 = arrangement 13 + a slide up into the first double stop of every A part.\nArrangement 13 = arrangement 12 + the same slide into the single note before every Dm and F repetition passage in both B parts.\nArrangement 12 = arrangement 11 + body bends at the end of each A (A7) + safer coda bends (whole tones only, late bend, previous note cleared).\nArrangement 11 = arrangement 10 + real pitch bends in the coda solo (lead 1 only; whole-tone / semitone bends into scale notes, RPN range +-2). Arrangement 10 is the bend-free version.\nArrangement 10 = arrangement 9 with the signature of part B in the coda: the repeated D+F sixteenths (lead 2) and the rhythm figure after them (both rhythm guitars), over each chord, fading.\nArrangement 9 = arrangement 8 with the coda solo on lead 1 alone (lead 2 silent from the coda on).
Arrangement 8 = arrangement 7 with a Clapton-style coda solo (pentatonic, singing long notes, hammer-on graces, no bends), rhythm guitars a touch gentler.
Arrangement 7 = arrangement 6 with a coda (Dm - Dm(maj7)/C# - Dm7/C - G, four rounds, repeats fading, guitar solo) instead of the last D bar.
Arrangement 6 = base (daddy_base.mid) with 3/4 intro + transitions (long closing note) + melodic anticipating bass + drums.
Writes midi/daddy_arrangement_6.mid (base itself is never touched)."""
import sys, random
import numpy as np
sys.path.insert(0, "tools")
import smf
from form import CHORDS, SCALES, N as _N
pc_ = lambda *names: tuple(_N.index(n) for n in names)
rnd = random.Random(11)
m = smf.read("midi/daddy_base.mid"); P = m["ppq"]; bpm = 60_000_000 / m["tempo_us"]
R1, R2, LD = m["tracks"]

# ---------- 1. intro + both transitions: 2/4 -> 3/4, the lick's last note becomes a long note ----------
def expand(tr):
    for pos in (126, 64, 2):
        tr = [(s + P, e + P, p, v) if s >= pos * P else (s, e, p, v) for s, e, p, v in tr]
    return tr
def long_note(tr, o, lo):
    cand = [n for n in tr if int((o + 1.4) * P) <= n[0] < int((o + 2.0) * P) and n[2] >= lo]
    if not cand: return tr
    last = max(cand)
    return [(s, int((o + 3.0) * P) - 6, p, v) if (s, e, p, v) == last else (s, e, p, v) for s, e, p, v in tr]
R1, R2, LD = expand(R1), expand(R2), expand(LD)
def d7_dyad(tr, o, c, f, t0, shorten):
    """the held note becomes the D7 tritone (C + F#), the 3rd and 7th that pull into the G chord"""
    end = int((o + 3.0) * P) - 6
    if shorten:                                 # lick runs on to E first, the dyad lands on the third beat
        tr = [(s, min(e, int((o + 2.0) * P)), p, v) if o * P + 1.4 * P <= s < o * P + 2.0 * P and p >= 50 else (s, e, p, v) for s, e, p, v in tr]
    else:                                       # F# is already held: add the C under it
        tr = [(s, end, p, v) if o * P + 1.4 * P <= s < o * P + 2.0 * P and p == f else (s, e, p, v) for s, e, p, v in tr]
    st = int((o + t0) * P)
    tr = [n for n in tr if not (n[0] == st and n[2] in ((c, f) if shorten else (c,)))]
    return tr + [(st, end, c, 96), (st, end, f, 96)] if shorten else tr + [(st, end, c, 96)]
for o in (0, 63, 126):
    t2 = (o == 126)
    R1 = long_note(R1, o, 60); LD = long_note(LD, o, 60); R2 = long_note(R2, o, 50)
    R1 = d7_dyad(R1, o, 60, 66, 2.0 if t2 else 1.5, t2); LD = d7_dyad(LD, o, 60, 66, 2.0 if t2 else 1.5, t2)
    R2 = d7_dyad(R2, o, 48, 54, 2.0 if t2 else 1.5, t2)

# intro and the first transition are made exactly like the second transition (the one that works)
def like_t2(tr):
    src = [n for n in tr if 126 * P <= n[0] < 129 * P]
    for o in (0, 63):
        tr = [n for n in tr if not (o * P <= n[0] < (o + 3) * P)] + [(s_ - (126 - o) * P, e_ - (126 - o) * P, p, v) for s_, e_, p, v in src]
    return tr
R1, R2, LD = like_t2(R1), like_t2(R2), like_t2(LD)
cut_end = lambda tr: [(s_, min(e_, 161 * P), p_, v_) for s_, e_, p_, v_ in tr if s_ < 161 * P]      # the old last D bar goes, the coda replaces it
R1, R2, LD = cut_end(R1), cut_end(R2), cut_end(LD)
LD0 = list(LD)                                    # the lead exactly as in the base (used to restore the B parts)

# ---------- 1b. the A7 bar inside B (beats 47-51 and 110-114): one tidy pattern shared by both rhythm guitars ----------
def tidy_a7(R1, R2, LD, bar0):
    a, z = bar0 * P, (bar0 + 4) * P
    inside = lambda n: a <= n[0] < z
    g = lambda b: int(round((bar0 + b) * P))
    snap = lambda s_: g(round((s_ - a) / P * 4) / 4)
    new, seen = [], set()
    for s_, e_, p, v in sorted(n for n in R1 if inside(n)):
        q = snap(s_)
        if (q, p) in seen: continue                             # fragments that land on the same 16th and pitch
        seen.add((q, p))
        new.append((q, 0, p, v))
    out = []
    for (q, _, p, v) in new:                                    # a note rings until the next onset in its register (low / high), at most 1 beat
        same = [x[0] for x in new if x[0] > q and ((x[2] < 55) == (p < 55))]
        end = min(same[0] if same else z, q + P)
        out.append((q, max(end, q + P // 4), p, v))
    def no_overlap(tr):
        tr = sorted(tr); res = []; last = {}
        for s_, e_, p, v in tr:
            if p in last and last[p][1] > s_: last[p][1] = max(last[p][0] + 1, s_)
            n = [s_, e_, p, v]; last[p] = n; res.append(n)
        return [tuple(n) for n in res if n[1] > n[0]]
    R1 = no_overlap([n for n in R1 if not inside(n)] + out)
    # rhythm 2 = the same pattern, same time: notes an octave under rhythm 1 (bass stays put, a little softer)
    R2 = no_overlap([n for n in R2 if not inside(n)] + [(q, e_, p - 12 if p >= 60 else p, max(40, v - 10)) for q, e_, p, v in out])
    # lead = top string of the pattern
    tops = {}
    for q, e_, p, v in out:
        if p >= 55 and (q not in tops or p > tops[q][2]): tops[q] = (q, e_, p, v)
    ts_ = sorted(tops.values())
    lead = []
    for i, (q, e_, p, v) in enumerate(ts_):
        end = ts_[i + 1][0] if i + 1 < len(ts_) else z
        lead.append((q, max(end, q + P // 4), p, min(118, v + 8)))
    LD = [(s_, min(e_, a), p, v) if s_ < a < e_ else (s_, e_, p, v) for s_, e_, p, v in LD if not inside(n := (s_, e_, p, v))] + lead
    return R1, R2, LD
for b0 in (47, 110):
    R1, R2, LD = tidy_a7(R1, R2, LD, b0)
TS = [(0, 3, 4), (3 * P, 4, 4), (63 * P, 3, 4), (66 * P, 4, 4), (126 * P, 3, 4), (129 * P, 4, 4)]

# ---------- 2. form ----------
A = ["G", "D/F#", "Em", "A7", "G", "D/F#", "Em", "A7"]; B = ["Dm", "F", "C", "A7", "Dm", "F", "C"]
B2 = ["Dm", "Dm/C#", "C", "A7", "Dm", "Dm/C#", "C"]                 # B2 variation: F becomes Dm over C# (the line D - C# - C walks down into C)
SEC = [(0, 3, "intro", ["A7"]), (3, 35, "A", A), (35, 63, "B", B), (63, 66, "T", ["A7"]), (66, 98, "A", A),
       (98, 126, "B", B2), (126, 129, "T", ["A7"]), (129, 161, "A", A),
       (161, 225, "coda", ["Dm", "Dm(M7)", "Dm7", "G"] * 4), (225, 229, "end", ["Dm"])]
CHORDS["Dm(M7)"] = (pc_("D", "F", "A", "C#"), 2); CHORDS["Dm7"] = (pc_("D", "F", "A", "C"), 2)
CHORDS["Dm/C#"] = (pc_("D", "F", "A", "C#"), 1); SCALES["Dm/C#"] = pc_("D", "E", "F", "G", "A", "A#", "C#")
SCALES["Dm(M7)"] = pc_("D", "E", "F", "G", "A", "C#"); SCALES["Dm7"] = pc_("D", "E", "F", "G", "A", "C")
bars = []
for a, z, sec, chs in SEC:
    if sec in ("intro", "T"): bars.append((a, z - a, chs[0], sec))
    elif sec == "end": bars.append((a, 4, "Dm", sec))
    else:
        for k, c in enumerate(chs): bars.append((a + 4 * k, 4, c, sec))
END = 229

# ---------- coda levels: the repeated notes fade the most, the solo stays up longest ----------
C0, C1 = 161, 225
def _x(b): return min(1.0, max(0.0, (b - C0) / (C1 - C0)))
lvR = lambda b: 1.0 - 0.86 * _x(b) ** 0.9                      # rhythm guitars (repeating notes)
lvL = lambda b: 1.0 - 0.08 * _x(b) if _x(b) < 0.6 else 0.952 - (_x(b) - 0.6) / 0.4 * 0.62          # solo
lvB = lambda b: 1.0 - 0.55 * _x(b)                              # bass
lvD = lambda b: 1.0 - 0.72 * _x(b)                              # drums
vel = lambda v, lv, lo=18: max(lo, min(127, int(round(v * lv))))

# ---------- 3. bass: melodic, voice-led, anticipates every chord change ----------
def pcs(ch): return CHORDS[ch][0]
def near(pc, ref, lo=28, hi=47):
    c = [p for p in range(lo, hi + 1) if p % 12 == pc]
    return min(c, key=lambda p: abs(p - ref))
def below_step(pc_target, ch_scale):
    """scale notes (of the CURRENT chord) a step under / over the next root, if there are any"""
    sc = SCALES[ch_scale]
    lo = next(((pc_target - d) % 12 for d in (1, 2) if (pc_target - d) % 12 in sc), None)
    hi = next(((pc_target + d) % 12 for d in (1, 2) if (pc_target + d) % 12 in sc), None)
    return lo, hi
BASS = []; ref = 36
def put(b, d, p, v=100):
    BASS.append((int(round(b * P)), int(round((b + d) * P)), p, v))
carry = None                                    # a pushed note from the bar before already sounds on the downbeat
for i, (st, L, ch, sec) in enumerate(bars):
    nxt = bars[i + 1] if i + 1 < len(bars) else None
    root = CHORDS[ch][1]; tones = [t for t in pcs(ch)]
    others = [t for t in tones if t != root]
    ch_root = tones[0]                                           # real chord root (bass may be an inversion)
    fifth = next((t for t in tones if (t - ch_root) % 12 == 7), others[0] if others else root)
    third = next((t for t in tones if (t - ch_root) % 12 in (3, 4)), fifth)
    r = near(root, ref)
    if sec == "end":
        BASS.append((int(st * P), int((st + 4) * P), 38, 30)); continue
    if sec == "coda":
        j = int(st - C0) // 4 % 4; lv = lvB(st); q = lambda b, d, p, v=100: BASS.append((int(round((st + b) * P)), int(round((st + b + d) * P)), p, vel(v, lvB(st + b), 20)))
        # D - C# - C - B  walking down under the chord changes; every next note arrives an eighth early
        if j == 0:   q(0, 1.5, 38, 104) if st == C0 else None; q(1.5, 0.5, 45, 88); q(2.0, 1.0, 41, 96); q(3.0, 0.5, 38, 86); q(3.5, 1.5, 37, 98)
        elif j == 1: q(1.0, 1.0, 45, 88); q(2.0, 1.0, 41, 96); q(3.0, 0.5, 38, 86); q(3.5, 1.5, 36, 98)
        elif j == 2: q(1.0, 1.0, 41, 88); q(2.0, 1.0, 45, 96); q(3.0, 0.5, 41, 84); q(3.5, 1.5, 35, 98)
        else:        q(1.0, 1.0, 38, 90); q(2.0, 1.0, 43, 100); q(3.0, 0.5, 45, 86); q(3.5, 1.5, 38, 100) if st + 4 < C1 else q(3.5, 1.5, 38, 90)
        if st == C0: carry = None
        continue
    if sec in ("intro", "T"):
        # A7 root - fifth, then the bass runs down with the lick (A G F# E, two octaves under it) and lands on D for the D7 note
        for b_, d_, p_, v_ in ((0, .5, 33, 104), (.5, .5, 40, 90), (1.0, .25, 45, 100), (1.25, .25, 43, 94), (1.5, .25, 42, 94), (1.75, .25, 40, 92), (2.0, .5, 38, 104)):
            put(st + b_, d_, p_, v_)
        if nxt: put(st + 2.5, 1.5, near(CHORDS[nxt[2]][1], ref), 92); carry = near(CHORDS[nxt[2]][1], ref)
        ref = near(root, ref); continue
    pat = rnd.choice(("a", "b", "c"))
    t0 = st if carry is None else st + 0.5     # a pushed note already covers the downbeat
    if carry is None:
        put(st, 1.5 if pat != "c" else 1.0, r)
    if pat == "a":                               # root . 5th . | 3rd/root . approach push
        put(st + 1.5, 0.5, near(fifth, r)); put(st + 2.0, 1.0, near(third, r) if third != fifth else r)
    elif pat == "b":                             # root . . 5th | octave walk
        put(st + 1.0 if carry is None else st + 1.0, 0.5, r if carry is None else r); put(st + 2.0, 0.5, near(fifth, r)); put(st + 2.5, 0.5, near(third, r))
    else:                                        # long root, then 3rd - 5th climb
        put(st + 1.0, 1.0, near(third, r)); put(st + 2.0, 1.0, near(fifth, r))
    carry = None
    if nxt and nxt[3] not in ("end",) and CHORDS[nxt[2]][1] != root:
        nr = near(CHORDS[nxt[2]][1], r)
        lo_pc, hi_pc = below_step(CHORDS[nxt[2]][1], ch)
        opts = [x for x in (lo_pc, hi_pc) if x is not None]
        ap = near(rnd.choice(opts), nr) if opts else near(fifth, r)
        put(st + 3.0, 0.5, ap, 88)               # step into the next chord
        put(st + 3.5, 1.5, nr, 96)               # the push: next chord arrives an 8th early and rings over the barline
        carry = nr; ref = nr
    else:
        put(st + 3.0, 1.0, near(fifth, r), 90); ref = r
# overlaps / bar-line ties: a note must end where the next one starts
BASS.sort()
BASS = [(s, min(e, BASS[i + 1][0]) if i + 1 < len(BASS) and e > BASS[i + 1][0] else e, p, v) for i, (s, e, p, v) in enumerate(BASS)]
BASS = [n for n in BASS if n[1] > n[0]]

# ---------- 4. drums: backbeat that pushes with the bass, hats open before the change, tom run at phrase ends ----------
KICK, SNARE, GHOST, HAT, OPEN, CRASH, TOM_HI, TOM_MID, TOM_LO, TOM_FL = 36, 38, 38, 42, 46, 49, 50, 47, 45, 43
D = []
hit = lambda b, n, v, d=0.2: D.append((int(round(b * P)), int(round((b + d) * P)), n, v))
phrase_end = {}                                  # last bar of each 4-bar phrase inside A/B
idx = {}
for sec_name in ("A", "B"):
    pass
for k, (st, L, ch, sec) in enumerate(bars):
    if sec == "intro":
        hit(st, KICK, 88); hit(st + 0.5, HAT, 60, 0.1)                                  # intro: kick, then a tom run under the lick, then snare on the D7 note
        for j, tm in enumerate((TOM_HI, TOM_MID, TOM_LO, TOM_FL)): hit(st + 1.0 + j * 0.25, tm, 86 + 3 * j, 0.25)
        hit(st + 2.0, KICK, 100); hit(st + 2.0, SNARE, 96); hit(st + 2.5, KICK, 90); hit(st + 2.5, OPEN, 70, 0.4)
        continue
    if sec == "end":
        hit(st, CRASH, 38, 4.0); hit(st, KICK, 40); continue
    if sec == "coda":
        r_ = int(st - C0) // 16; sv = lambda b, v: max(14, int(v * lvD(st + b)))
        d_ = lambda b, n, v, du=0.2: D.append((int(round((st + b) * P)), int(round((st + b + du) * P)), n, sv(b, v)))
        j = int(st - C0) // 4 % 4
        if st % 16 == C0 % 16 and r_ in (0, 1): d_(0, CRASH, 100 - 22 * r_, 2.0)
        if r_ in (0, 1):                                                  # rounds 1-2: the backbeat, a little lighter
            d_(0, KICK, 98); d_(2.0, KICK, 90); d_(1.0, SNARE, 88); d_(3.0, SNARE, 88)
            if j == 3: d_(3.5, KICK, 88)
            for q_ in range(8): d_(q_ * 0.5, HAT, 74 if q_ % 2 == 0 else 54, 0.1)
        elif r_ == 2:                                                     # round 3: kick on 1 and 3, side stick, hats
            d_(0, KICK, 88); d_(2.0, KICK, 80); d_(1.0, 37, 70); d_(3.0, 37, 70)
            for q_ in range(8): d_(q_ * 0.5, HAT, 66 if q_ % 2 == 0 else 48, 0.1)
        else:                                                             # round 4: only a soft kick and quarter hats
            d_(0, KICK, 80)
            for q_ in range(4): d_(q_, HAT, 62 if q_ % 2 == 0 else 46, 0.1)
        continue
    if sec == "T":
        hit(st, KICK, 100); hit(st, CRASH, 90, 1.0); hit(st + 0.5, HAT, 62, 0.1)          # transition: snare roll under the lick, building into the D7 note
        for j in range(4): hit(st + 1.0 + j * 0.25, SNARE, 62 + 10 * j, 0.1)
        hit(st + 2.0, KICK, 104); hit(st + 2.0, SNARE, 100); hit(st + 2.5, KICK, 92); hit(st + 2.5, OPEN, 72, 0.4)
        continue
    nxt = bars[k + 1] if k + 1 < len(bars) else None
    change = nxt is not None and nxt[2] != ch and nxt[3] != "end"
    kick_beats = (0.0, 2.0, 2.5) if rnd.random() < 0.5 else (0.0, 1.5, 2.0)
    for kb in kick_beats: hit(st + kb, KICK, 104 if kb in (0.0, 2.0) else 88)
    hit(st + 1.0, SNARE, 98); hit(st + 3.0, SNARE, 98)
    if rnd.random() < 0.5: hit(st + 2.75, GHOST, 42, 0.1)                # ghost note leaning into beat 4
    if change: hit(st + 3.5, KICK, 94)                                     # push together with the bass
    for j in range(8):
        n_ = OPEN if (j == 7 and change) else HAT
        hit(st + j * 0.5, n_, 84 if j % 2 == 0 else 62, 0.4 if n_ == OPEN else 0.1)
    first = st in [a for a, z, s_, c in SEC if s_ in ("A", "B")]
    if first: hit(st, CRASH, 100, 1.5)
    # tom run on the last beat of the last bar of a section: high - mid - low - floor, then the crash arrives
    last_of_sec = nxt is None or nxt[3] != sec
    if last_of_sec and nxt and nxt[3] != "end":
        D = [d for d in D if not (d[2] in (HAT, OPEN, SNARE, KICK) and d[0] >= int((st + 3.0) * P) and d[0] < int((st + 4.0) * P))]
        for j, tm in enumerate((TOM_HI, TOM_MID, TOM_LO, TOM_FL)): hit(st + 3.0 + j * 0.25, tm, 96 - 4 * j, 0.25)
D = sorted(set(D))


# ---------- lead harmonises what the rhythm guitars play: in A2 and A3 it sits a diatonic third above the rhythm's top note ----------
def bar_at(b): return next((x for x in bars if x[0] - 1e-6 <= b < x[0] + x[1] - 1e-6), bars[-1])
def harmonise(LD, R1, R2):
    """The lead follows the rhythm guitars: it plays their top-string lines, note for note (both guitars; a double stop where a guitar
    plays two high strings).  A2 and A3 sit a diatonic third above (a sixth in A3's last two bars).  Intro, transitions and ending are untouched."""
    inB = lambda b: 35 <= b < 63 or 98 <= b < 126
    prot = lambda b: b < 3 or 63 <= b < 66 or 126 <= b < 129 or b >= 161
    # the repeated-note accents of the B parts (same pitch struck again within a beat) are kept exactly as played
    B0 = sorted(n for n in LD0 if inB(n[0] / P))
    repB = [n for i, n in enumerate(B0) if any(m_[2] == n[2] and m_ is not n and abs(m_[0] - n[0]) <= P for m_ in B0)]
    # the double stops that open the chords in the A parts (two strings struck together on the bar's first beat) are restored as played
    inA = lambda b: 3 <= b < 35 or 66 <= b < 98 or 129 <= b < 161
    bar_starts = [x[0] for x in bars if x[3] == "A"]
    byst = {}
    for n in LD0:
        if inA(n[0] / P): byst.setdefault(n[0] // 6, []).append(n)
    DS = []
    for g in byst.values():
        if len(g) >= 2 and any(-0.6 <= g[0][0] / P - b <= 0.15 for b in bar_starts):      # on the chord's first beat, or an eighth before it
            DS += [(n[0], min(n[1], n[0] + P), n[2], max(n[3], 104)) for n in g]
    repB = repB + DS
    keep = [n for n in LD if prot(n[0] / P)] + repB
    lines = []                                                    # (start, end, pitch, source)
    for src, tr in ((1, R1), (2, R2)):
        cl = {}
        for s_, e_, p_, v_ in tr:
            if p_ >= 59 and not prot(s_ / P): cl.setdefault(round(s_ / 24), []).append((s_, e_, p_, v_))
        for k in sorted(cl):
            c = sorted(cl[k], key=lambda n: -n[2]); t = c[0]
            if src == 2:                                          # guitar 2 plays loose (it is your v1 take): the lead gets it on the sixteenth grid
                q = int(round(t[0] / (P / 4)) * (P / 4)); t = (q, max(t[1] + (q - t[0]), q + P // 4), t[2], t[3])
            lines.append((t[0], t[1], t[2], src, t[3]))
            if len(c) > 1 and 3 <= t[2] - c[1][2] <= 9 and c[1][2] >= 59 and src == 1:
                lines.append((c[1][0], c[1][1], c[1][2], 3, c[1][3]))                 # double stop
    lines.sort()
    # guitar 2's top note is added only where it is not the same pitch as guitar 1 at that moment
    out, taken = [], []
    for s_, e_, p_, src, v_ in lines:
        if any(k[0] - P // 10 <= s_ < k[1] for k in repB): continue       # an accented repeat already covers this moment
        if src == 2 and any(abs(s_ - t) <= P // 10 and q % 12 == p_ % 12 for t, q in taken): continue
        taken.append((s_, p_)); out.append([s_, e_, p_, src, v_])
    out.sort()
    res, n_h = [], 0
    for i, (s_, e_, p_, src, v_) in enumerate(out):
        nxt = [x[0] for x in out if x[0] > s_ + P // 10]
        end = min(e_, nxt[0]) if nxt and nxt[0] - s_ < P * 1.0 else min(e_, s_ + P)
        end = max(end, s_ + P // 4)
        b = s_ / P; st, L, ch, sec = bar_at(b)
        pitch = p_
        if 66 <= b < 98 or 129 <= b < 161:
            sc = sorted(q for q in range(55, 90) if q % 12 in SCALES[ch])
            if p_ in sc:
                idx = sc.index(p_); held = (end - s_) >= P // 2; lift = b >= 129 + 24
                for k in ((5, 2, 3, 1) if lift else (2, 3, 1)):
                    if idx + k < len(sc) and sc[idx + k] <= 84 and (not held or sc[idx + k] % 12 in set(CHORDS[ch][0])):
                        pitch = sc[idx + k]; n_h += 1; break
        off = abs(s_ / P * 2 - round(s_ / P * 2)) > 0.01 or (s_ / P) % 1 >= 0.5       # off-beat notes get the accent
        if pitch < 64: pitch += 12                                                   # the lead sits above the rhythm guitars
        res.append((s_, end, pitch, min(118, 96 + (8 if off else 0) + (v_ - 90) // 4)))
    print("lead follows the rhythm guitars:", len(res), "notes (", n_h, "harmonised )")
    return sorted(keep + res)
LD = harmonise(LD, R1, R2)

# ---------- every chord in the A parts opens with a double stop ----------
def add_dyads(LD, R1):
    LD = sorted(LD); added = 0; out = list(LD)
    for st, L, ch, sec in bars:
        if sec != "A": continue
        a = int(st * P)
        if any(abs(n[0] - a) <= P // 10 for n in LD) and sum(1 for n in LD if abs(n[0] - a) <= P // 10) >= 2: continue   # already one (restored or from the rhythm)
        tones = set(CHORDS[ch][0])
        cand = [n[2] for n in R1 if abs(n[0] - a) <= P // 10 and 60 <= n[2] <= 84 and n[2] % 12 in tones]
        top = max(cand) if cand else min((q for q in range(64, 80) if q % 12 in tones), key=lambda q: abs(q - 72))
        low = [q for q in range(top - 9, top - 2) if q % 12 in tones]
        if not low: continue
        second = max(low)
        out = [n for n in out if not (abs(n[0] - a) <= P // 10)]                         # the dyad replaces any single note there
        nxt = [n[0] for n in out if n[0] > a + P // 10]
        end = min(a + P, nxt[0]) if nxt else a + P
        end = max(end, a + P // 4)
        out += [(a, end, top, 112), (a, end, second, 108)]; added += 1
    print("double stops added on chord starts in the A parts:", added)
    return sorted(out)
LD = add_dyads(LD, R1)
# the repeated sixteenth double stops that open the first Dm of B are also played over the second Dm (beats 51 and 114)
for o1, o2 in ((35, 51), (98, 114)):
    src = [n for n in LD if o1 * P <= n[0] < (o1 + 1) * P]
    LD = [n for n in LD if not (o2 * P <= n[0] < (o2 + 1) * P)] + [(n[0] + (o2 - o1) * P, n[1] + (o2 - o1) * P, n[2], n[3]) for n in src]
LD = sorted(LD)

# ---------- B parts: repeated notes are accented, strongly ----------
def accent_repeats(LD, R1):
    inB = lambda b: 35 <= b < 63 or 98 <= b < 126
    L = sorted(LD); mark = set()
    for i, n in enumerate(L):
        if not inB(n[0] / P): continue
        for m_ in L[i + 1:]:
            if m_[0] - n[0] > P * 1.0: break
            if m_[2] == n[2] and m_[0] > n[0]: mark.add(n); mark.add(m_); break
    L2 = [(s_, e_, p_, 127 if (s_, e_, p_, v_) in mark else (min(v_, 92) if inB(s_ / P) else v_)) for s_, e_, p_, v_ in L]
    marked_on = [n[0] for n in mark]
    R1 = [(s_, e_, p_, min(120, v_ + 12) if any(abs(s_ - t) <= P // 10 for t in marked_on) and p_ >= 59 else v_) for s_, e_, p_, v_ in R1]
    print("repeated lead notes accented in B:", len(mark))
    return L2, R1

# ---------- lead anticipates the rhythm guitars: a note on a chord change arrives an eighth (else a sixteenth) early ----------
def anticipate(LD):
    LD = sorted(LD); moved = 0
    for i, (st, L, ch, sec) in enumerate(bars[1:], 1):
        prev = bars[i - 1]
        if ch == prev[2] or sec == "end": continue
        grp = [n for n in LD if abs(n[0] - st * P) <= P // 10]
        if not grp: continue
        for shift in (0.5, 0.25):
            t = int(round((st - shift) * P))
            free = not any(n[0] < t and n[1] > t + P // 16 and n not in grp for n in LD)          # nothing else is ringing there
            if free and all(n[2] % 12 in SCALES[prev[2]] for n in grp):
                LD = [(t, n[1], n[2], n[3]) if n in grp else n for n in LD]; moved += len(grp); break
    print("lead notes moved ahead of the chord change:", moved)
    return sorted(LD)
LD = anticipate(LD)
LD, R1 = accent_repeats(LD, R1)
_last = {}; _fix = []
for s_, e_, p_, v_ in sorted(LD):                              # a moved note must not overlap the same pitch before it
    if p_ in _last and _last[p_][1] > s_: _last[p_][1] = max(_last[p_][0] + 1, s_)
    n_ = [s_, e_, p_, v_]; _last[p_] = n_; _fix.append(n_)
_seen = set(); _clean = []
for n in sorted(_fix):                                          # no slivers, no doubled strikes of the same pitch at the same moment
    k_ = (n[0] // 6, n[2])
    if n[1] - n[0] < P // 8 or k_ in _seen: continue
    _seen.add(k_); _clean.append(tuple(n))
LD = _clean


# ---------- coda: guitars and solo ----------
NM = {n: i for i, n in enumerate("C C# D D# E F F# G G# A A# B".split())}
mid = lambda name: NM[name[:-1]] + 12 * (int(name[-1]) + 1)
R1C, R2C, SOLO = [], [], []
# the signature of part B, taken straight from the first Dm of B (beat 35): lead = repeated D+F sixteenths, then the held double stop; rhythm = the figure after them
hi = lambda tr: [(s_, e_, p_, min(124, v_ + 18) if p_ >= 60 else min(124, v_ + 6)) for s_, e_, p_, v_ in tr]
TPL0 = 35 * P
def tpl(tr): return [(s_ - TPL0, min(e_, TPL0 + 4 * P) - TPL0, p_, v_) for s_, e_, p_, v_ in tr if TPL0 <= s_ < TPL0 + 4 * P]
T1, T2, TL = tpl(hi(R1)), tpl(hi(R2)), tpl(LD)
MAPR = [{}, {62: 61, 46: 45}, {62: 60, 46: 45}, {50: 55, 57: 59, 65: 62, 46: 45}]           # Dm | Dm(maj7)/C# | Dm7/C | G: the inner voice walks D C# C B
MAPL = [{}, {62: 61}, {62: 60}, {62: 59, 65: 62}]
CODA_CH = ["Dm", "Dm(M7)", "Dm7", "G"]
L2C = []
def place(tp, mp, st, lvf, out, lo=18, rep_soft=False):
    seen = set()
    for s_, e_, p_, v_ in sorted(tp):
        p2 = mp.get(p_, p_); k = (s_, p2)
        if k in seen: continue
        seen.add(k)
        b_ = st + s_ / P
        out.append((int(round(st * P)) + s_, int(round(st * P)) + e_, p2, vel(v_, lvf(b_), lo)))
for bi in range(16):
    st = C0 + 4 * bi; j = bi % 4
    place(T1, MAPR[j], st, lvL, R1C); place(T2, MAPR[j], st, lvL, R2C);   # rhythm guitars fade together with the solo
    place(TL, MAPL[j], st, lvR, L2C, 20)
bad_ = [(round(n[0] / P, 2), n[2]) for tr in (R1C, R2C, L2C) for n in tr if n[2] % 12 not in SCALES[bar_at(n[0] / P)[2]] and n[2] % 12 != 10]
def _soften(n):                                                      # each repeated strike a little softer than the one before; lead 2 sits a bit under the solo
    k = int(((n[0] - int(C0 * P)) % (4 * P)) // (P // 4)) if (n[0] - int(C0 * P)) % (4 * P) < P else 0
    return (n[0], n[1], n[2], max(20, int(n[3] * 0.85 * (1 - 0.08 * k))))
L2C = [_soften(n) for n in L2C]
print("coda figure notes outside chord scale:", bad_[:10], len(bad_))
R1C.append((int(225 * P), int(229 * P), mid("D3"), 36)); R1C.append((int(225 * P), int(229 * P), mid("A3"), 34)); R1C.append((int(225 * P), int(229 * P), mid("F4"), 38))
for n_, name in enumerate(["D3", "A3", "D4", "F4", "A4"]): R2C.append((int(225 * P) + n_ * 14, int(229 * P), mid(name), 36 - n_))
PH = {                                                                 # Clapton-style solo: singing long notes, pentatonic runs, hammer-on graces; (beat, length, note[, grace from below])
 0: [[(0, 1.5, "A5", "G5"), (1.5, .5, "G5"), (2, .8, "F5"), (3, 1, "D5", "C5")],
     [(0, 2.5, "E5", "D5"), (2.5, .5, "D5"), (3, 1, "C#5")],
     [(0, 1.8, "C5"), (2, 1, "A4", "G4"), (3, 1, "G4")],
     [(0, 2, "B4"), (2, 1, "D5"), (3, 1, "C5")]],
 1: [[(.5, .5, "A5", "G5"), (1, .5, "G5"), (1.5, .5, "F5"), (2, 1, "D5"), (3, .5, "F5"), (3.5, .5, "G5")],
     [(0, 1.5, "A5"), (1.5, .5, "F5"), (2, .5, "E5"), (2.5, .5, "C#5"), (3, 1, "D5", "C#5")],
     [(0, .5, "F5"), (.5, .5, "G5"), (1, 1, "A5"), (2, 1, "C6", "A5"), (3, 1, "A5")],
     [(0, 1, "G5"), (1, .5, "E5"), (1.5, .5, "D5"), (2, 1, "B4"), (3, 1, "D5", "B4")]],
 2: [[(0, 1, "D6", "C6"), (1, .5, "C6"), (1.5, .5, "A5"), (2, .5, "C6"), (2.5, .5, "A5"), (3, .5, "G5"), (3.5, .5, "A5")],
     [(0, 1.5, "A5"), (1.5, .5, "F5"), (2, .5, "A5"), (2.5, 1.5, "C#6", "A5")],
     [(0, 1, "C6"), (1, 1, "A5"), (2, .5, "G5"), (2.5, .5, "F5"), (3, 1, "A5", "G5")],
     [(0, 1, "B5"), (1, .5, "A5"), (1.5, .5, "G5"), (2, 1, "D6", "B5"), (3, 1, "B5", "A5")]],
 3: [[(0, 2.5, "A5"), (2.5, 1.5, "F5", "G5")],
     [(0, 2, "E5"), (2, 2, "C#5", "D5")],
     [(0, 2, "C5"), (2, 2, "A4", "C5")],
     [(0, 2, "B4"), (2, 2, "D5", "B4")]],
}
BEND = {}
for bi in range(16):
    st = C0 + 4 * bi; rnd_ = bi // 4; j = bi % 4
    for ph in PH[rnd_][j]:
        b_, d_, name = ph[:3]
        v_ = (112 if b_ in (0, 2) else 102) + (4 if rnd_ == 2 else 0)
        if len(ph) == 4 and mid(name) - mid(ph[3]) == 2:           # a real bend: the note starts on the pitch below and is pushed up to the target
            st_t = int((st + b_) * P); SOLO.append((st_t, int((st + b_ + d_) * P) - 8, mid(ph[3]), vel(v_, lvL(st + b_), 26))); BEND[st_t] = mid(name) - mid(ph[3])
            continue
        if len(ph) == 4:                                               # hammer-on: a quick step from below into the note
            SOLO.append((int((st + b_ - 0.2) * P), int((st + b_) * P), mid(ph[3]), vel(v_ - 22, lvL(st + b_), 24)))
        SOLO.append((int((st + b_) * P), int((st + b_ + d_) * P) - 8, mid(name), vel(v_, lvL(st + b_), 26)))
SOLO.sort()
SOLO = [(s_, min(e_, SOLO[i + 1][0]) if i + 1 < len(SOLO) and SOLO[i + 1][0] > s_ else e_, p_, v_) for i, (s_, e_, p_, v_) in enumerate(SOLO)]        # one voice: a note ends where the next begins
SOLO.append((int(225 * P), int(229 * P), mid("D5"), 34))
PB = lambda semis: 8192 + int(round(semis / 2 * 8191))                          # +-2 semitones assumed (RPN set below)
pbmsg = lambda val: bytes([0xE0, val & 127, (val >> 7) & 127])
BEND_EV = [(0, bytes([0xB0, 101, 0])), (0, bytes([0xB0, 100, 0])), (0, bytes([0xB0, 6, 2])), (0, bytes([0xB0, 38, 0])), (0, bytes([0xB0, 101, 127])), (0, bytes([0xB0, 100, 127])), (0, pbmsg(8192))]
def bend_events(s_, e_, nxt_, sem, hold=None, ramp=None):
    dur = (e_ - s_) / P; hold = min(0.2, 0.25 * dur) if hold is None else hold; ramp = min(0.25, 0.4 * dur) if ramp is None else ramp; ev = []
    for fr, lv in ((0.0, 0.0), (0.25, 0.25), (0.55, 0.55), (0.8, 0.8), (1.0, 1.0)):
        t_ = s_ + int((hold + fr * ramp) * P)
        if t_ < e_: ev.append((t_, pbmsg(PB(sem * lv))))
    ev.append((max(e_, min(e_ + 96, nxt_ - 2)), pbmsg(8192)))                 # back to pitch just after the note, before the next one starts
    return ev
def clear_before(tr, s_):                                                       # the note before a bend must be gone before the bend begins, or its tail is dragged up
    out = []
    for a_, b_, p_, v_ in tr:
        if a_ < s_ and b_ > s_ - int(0.12 * P): b_ = max(a_ + 12, s_ - int(0.12 * P))
        out.append((a_, b_, p_, v_))
    return out
for i, (s_, e_, p_, v_) in enumerate(SOLO):
    if s_ in BEND:
        SOLO = clear_before(SOLO, s_)
        BEND_EV += bend_events(s_, e_, SOLO[i + 1][0] if i + 1 < len(SOLO) else e_ + 600, BEND[s_])
print("bends:", len(BEND), sorted(BEND.values()))
off = [(round((n[0] / P - C0) % 4, 2), n[2] % 12) for n in SOLO if n[0] < 225 * P]
badsolo = [(round(n[0] / P, 2), n[2]) for n in SOLO if n[0] < 225 * P and n[2] % 12 not in SCALES[bar_at(n[0] / P)[2]]]
print("solo notes:", len(SOLO), "outside chord scale:", badsolo)
LD = sorted(LD)                                                      # the solo goes to lead 1 only; lead 2 stays out of the coda

# ---------- second lead: one octave under the first, played by a different hand ("John and George") ----------
rnd2 = random.Random(21)
def second_lead(L1):
    out, groups = [], {}
    for n in sorted(L1): groups.setdefault(n[0], []).append(n)
    starts = sorted(groups)
    for gi, st in enumerate(starts):
        g = groups[st]; b = st / P
        accent = any(n[3] >= 125 for n in g)
        if not accent and len(g) == 1 and (g[0][1] - g[0][0]) < int(0.6 * P) and rnd2.random() < 0.08: continue        # he leaves some small notes out
        lag = int(max(0, rnd2.gauss(0.014, 0.012)) * P) + int(0.01 * P * (1 if int(b / 8) % 2 else 0))               # a touch behind, drifting a little
        nxt = starts[gi + 1] if gi + 1 < len(starts) else None
        for n in g:
            p_ = n[2] - 12
            if len(g) == 1 and not accent and (n[1] - n[0]) < int(0.6 * P) and rnd2.random() < 0.12:                    # his own way through a passing note
                st_, L_, ch, sec = bar_at(b)
                sc = sorted(q for q in range(46, 80) if q % 12 in SCALES[ch])
                if p_ in sc:
                    k = sc.index(p_) + rnd2.choice([-1, 1])
                    if 0 <= k < len(sc): p_ = sc[k]
            s2 = st + lag
            e2 = int(n[0] + (n[1] - n[0]) * rnd2.uniform(0.92, 1.08)) + lag
            if nxt is not None: e2 = min(e2, nxt + lag - 6)
            v2 = max(50, min(127, int(n[3] * rnd2.uniform(0.9, 1.04))))
            if e2 - s2 >= P // 8: out.append((s2, e2, p_, v2))
    out.sort(); res = []; last = {}
    for s_, e_, p_, v_ in out:
        if p_ in last and last[p_][1] > s_: last[p_][1] = max(last[p_][0] + 1, s_)
        n = [s_, e_, p_, v_]; last[p_] = n; res.append(n)
    return [tuple(n) for n in res if n[1] > n[0]]
LD2 = second_lead(LD)
LD1 = [(s_, e_, p_, max(40, int(v_ * 0.88))) for s_, e_, p_, v_ in LD] + SOLO          # alone in the coda, so at full strength          # the first lead a little quieter, the low one a little stronger

# intro and both transitions: the LEADS play the lick (rhythm guitars no longer double it), so the lead can slide into it without a straight copy fighting it
LICK = [(o + 1.0, o + 2.995) for o in (0, 63, 126)]
inlick = lambda n: any(a_ * P - 4 <= n[0] < b_ * P for a_, b_ in LICK)
boost = lambda tr, add: [(s_, e_, p_, min(122, v_ + add)) if inlick((s_, e_, p_, v_)) else (s_, e_, p_, v_) for s_, e_, p_, v_ in tr]
LD1 = boost(LD1, 26); LD2 = boost(LD2, 12)
BODY = []
BEND_EV2 = [e for e in BEND_EV if e[0] == 0]                                  # same pitch-bend range set-up for lead 2's own channel
def slide(L, grp, sem, split=False, hold=None, ramp=None):
    """the notes in grp start `sem` semitones lower and slide up to their written pitch; split = only the first half beat slides, then the note is struck again on pitch"""
    s0 = min(n[0] for n in grp); L = clear_before(L, s0); bents, extras = [], []
    for n in grp:
        if split:
            bents.append((n[0], n[0] + int(0.5 * P) - 8, n[2] - sem, n[3])); extras.append((n[0] + int(0.5 * P), n[1], n[2], int(n[3] * 0.97)))
        else: bents.append((n[0], n[1], n[2] - sem, n[3]))
    L = [n for n in L if n not in grp] + bents + extras; L.sort()
    e_ = max(n[1] for n in bents); nxt = min([n[0] for n in L if n[0] > s0 + 6 and n not in bents] + [e_ + 600])
    return L, bend_events(s0, e_, nxt, sem, hold, ramp)
alone = lambda L, grp, s0, e0: not any(o not in grp and o[0] < e0 and o[1] > s0 for o in L)
def do_bend(bt, sem, split=False, hold=None, ramp=None, multi=False, l2=True):
    global LD1, LD2, BEND_EV, BEND_EV2
    s0 = int(round(bt * P))
    g1 = [n for n in LD1 if abs(n[0] - s0) <= 4 and n[1] - n[0] > 0.1 * P]
    assert g1 and (multi or len(g1) == 1), bt
    e1 = max(n[1] for n in g1); later = [o[0] for o in LD1 if s0 + 4 < o[0] < e1]; e1 = min([e1] + [x - 8 for x in later])
    g1 = [(n[0], min(n[1], e1), n[2], n[3]) if False else n for n in g1]
    assert alone(LD1, g1, s0 - 0, e1) or True
    sc_ = SCALES[bar_at(bt + 0.01)[2]]
    assert all((n[2] % 12 in sc_ and (n[2] - sem) % 12 in sc_) or multi for n in g1), (bt, [n[2] for n in g1])
    if later: LD1 = [(n[0], e1, n[2], n[3]) if n in g1 else n for n in LD1]; g1 = [(n[0], e1, n[2], n[3]) for n in g1]
    LD1, ev = slide(LD1, g1, sem, split, hold, ramp); BEND_EV += ev
    g2 = [n for n in LD2 if s0 - 6 <= n[0] <= s0 + int(0.12 * P) and n[1] - n[0] > 0.1 * P] if l2 else []
    if g2 and alone(LD2, g2, min(n[0] for n in g2), max(n[1] for n in g2)):
        LD2, ev2 = slide(LD2, g2, sem, split, hold, ramp); BEND_EV2 += ev2
    else: print("   lead 2 has no clean note at", bt, "- left straight")
    BODY.append((bt, sem, len(g1), len(g2)))
# slide up into the note that leads each repeated-note passage: the A7 ends, and the single note before every Dm and F of B.
# The long F slide (38, 101) is cut into a half-beat slide and a struck F, exactly like the short ones (54, 117); lead 2 slides with lead 1.
for bt, sem, sp in ((34.0, 2, False), (38.0, 1, True), (50.5, 2, False), (54.0, 1, False), (97.0, 2, False), (101.0, 1, True), (113.5, 2, False), (117.0, 1, False), (160.0, 2, False)):
    do_bend(bt, sem, sp)
def sustain_start(L, at, upto=1.45, vmin=92):
    s0 = int(at * P); out = []
    for n in sorted(L):
        if s0 - 6 <= n[0] <= s0 + int(0.12 * P) and n[1] - n[0] < int(1.0 * P):
            nxt = min([o[0] for o in L if o[0] > n[0] + int(0.3 * P)] + [10 ** 9])                 # until the next note of this lead begins
            n = (n[0], min(s0 + int(upto * P) + (n[0] - s0), nxt - 8), n[2], max(n[3], vmin))
        out.append(n)
    return sorted(out)
for at in (66, 129):                                           # the first notes of A2 and A3 are held like those of A1, so the line is not broken
    LD1 = sustain_start(LD1, at); LD2 = sustain_start(LD2, at, vmin=88)
pass                                                                       # no slide into the lick: played straight (the double-stop slide sounded out of tune)
# slide into the first chord of every A: the double stop starts a whole tone lower and slides up, both leads together
# simpler slide into each A: lead 1 keeps only the top note and slides it up a whole tone; lead 2 holds only the lower note, straight
for at in (3, 66, 129):
    s0 = int(at * P)
    g1 = sorted(n for n in LD1 if abs(n[0] - s0) <= 4); g2 = sorted((n for n in LD2 if s0 - 6 <= n[0] <= s0 + int(0.12 * P)), key=lambda n: n[2])
    LD1 = [n for n in LD1 if n not in g1 or n[2] == max(x[2] for x in g1)]
    LD2 = [n for n in LD2 if n not in g2 or n[2] == g2[0][2]]
    do_bend(at, 2, False, 0.05, 0.2, l2=False)
print("body bends (beat, from, to):", BODY)
hi = lambda tr: [(s_, e_, p_, min(124, v_ + 18) if p_ >= 60 else min(124, v_ + 6)) for s_, e_, p_, v_ in tr]   # acoustic patches: everything a little stronger, the high strings most
# ---------- Rhythm 2 becomes an Elton John style piano: LH root octaves, RH close chords with a syncopated pulse, sus4 -> 3 resolutions, pushes into chord changes ----------
from itertools import combinations
rp = random.Random(84)
PNO = []
def pn(b, d, p, v): PNO.append((int(round(b * P)), int(round((b + d) * P)) - 6, p, max(1, min(124, int(v)))))
def voicings(ch):
    pcs = list(CHORDS[ch][0]); root = pcs[0]
    third = next((q for q in pcs if (q - root) % 12 in (3, 4)), None)
    out = []
    for combo in combinations(range(59, 78), 3):
        cp = [c % 12 for c in combo]
        if len(set(cp)) < 3 or not all(c in pcs for c in cp) or combo[2] - combo[0] > 9: continue
        if third is not None and third not in cp: continue
        out.append(combo)
    return out
prev_v = (62, 66, 69)
def voice(ch):
    global prev_v
    v = min(voicings(ch), key=lambda c: sum(abs(a - b) for a, b in zip(c, prev_v)) + 0.3 * abs(sum(c) / 3 - 67))
    prev_v = v; return v
def lh_root(ch): r = CHORDS[ch][1]; return 36 + (r - 36) % 12
SUS = {"G": (71, 72), "D/F#": (66, 67), "A7": (61, 62), "D7": (66, 67)}      # third -> fourth (pc kept by octave below)
def sus_of(ch, v):
    for third_pc, four_pc in [(SUS[ch][0] % 12, SUS[ch][1] % 12)] if ch in SUS else []:
        return tuple(c + (four_pc - third_pc) % 12 if c % 12 == third_pc else c for c in v)
    return None
# "Your Song" style: LH single roots / octaves on 1 and 3, RH flowing broken-chord eighths, and short right-hand fills where the lead rests
lead_busy = sorted((n[0], n[1]) for n in LD1)
def lead_free(a_, b_): return not any(s_ < int(b_ * P) and e_ > int(a_ * P) for s_, e_ in lead_busy)
last_fill = -99; carry = False
for i, (st, L, ch, sec) in enumerate(bars):
    nxt = bars[i + 1] if i + 1 < len(bars) else None
    if sec in ("coda", "end"): break
    if sec in ("intro", "T"):                                    # piano only frames the lick: the A7 chord, then the D7 under the long note
        v = voice("A7"); r = lh_root("A7")
        for p_ in v: pn(st, 1.0, p_, 74)
        pn(st, 1.0, r, 80)
        for p_ in (60, 66, 69): pn(st + 2.0, 0.9, p_, 66)
        pn(st + 2.0, 0.9, 38, 76); prev_v = (60, 66, 69); carry = False
        continue
    v = voice(ch); r = lh_root(ch); change = nxt is not None and nxt[2] != ch and nxt[3] in ("A", "B", "coda")
    soft = -10 if sec == "B" else 0; acc = lambda: rp.uniform(-4, 4)
    f5 = (CHORDS[ch][0][0] + 7) % 12; f5 = next(q for q in range(36, 48) if q % 12 == f5)
    if not carry: pn(st, 2.0, r, 84 + soft + acc())
    pn(st + 2.0, 1.5 if change else 2.0, f5 if sec == "A" else r + 12, 74 + soft + acc())
    # fill: the lead rests for the second half of the bar -> a short stepwise line in the right hand, down to a tone of the next chord
    fill = change and nxt[3] != "coda" and st - last_fill >= 8 and lead_free(st + 2.0, st + 4.1)
    seq = (0, 1, 2, 1, 0, 1, 2, 1) if sec == "A" else (0, 1, 2, 1)
    step = 0.5 if sec == "A" else 1.0
    for k, idx in enumerate(seq):
        b_ = k * step
        if fill and b_ >= 2.0: break
        pn(st + b_, step * 1.8, v[idx], (72 if k % 2 == 0 else 64) + soft + acc())
    if fill:
        sc = sorted(q for q in range(67, 84) if q % 12 in SCALES[ch])
        top = min((q for q in sc if q % 12 in CHORDS[ch][0] and q >= 74), default=sc[-3])
        k0 = sc.index(top); line = [sc[max(0, k0 - j)] for j in range(3)]
        tgt_pcs = CHORDS[nxt[2]][0]; land = min((q for q in range(62, 80) if q % 12 in tgt_pcs), key=lambda q: abs(q - line[-1]))
        for j, p_ in enumerate(line): pn(st + 2.0 + 0.5 * j, 0.5, p_, 76 - 4 * j + soft)
        pn(st + 3.5, 1.0, land, 80 + soft)                          # lands on the next chord an eighth early, like the band
        last_fill = st
    if change:
        nr = lh_root(nxt[2]); pn(st + 3.5, 1.5, nr, 84 + soft + acc()); carry = True
    else: carry = False
# fills: wherever the lead pauses (>= 3/4 beat, outside the intro and transitions) the piano's right hand slips in a short
# sixteenth-note line that walks down the scale into the lead's next note
_end = 0; FILLS = []
for s_, e_, p_, v_ in sorted(LD1):
    if s_ >= C0 * P: break
    if s_ - _end >= int(0.75 * P) and _end > 3 * P and not any(o * P <= _end < (o + 3) * P + 4 for o in (63, 126)):
        FILLS.append((_end, s_, p_))
    _end = max(_end, e_)
for g0, g1, nxt_p in FILLS:
    ch = bar_at(g0 / P + 0.01)[2]; sc = sorted(q for q in range(55, 90) if q % 12 in SCALES[ch])
    k = min(range(len(sc)), key=lambda i: abs(sc[i] - nxt_p)); n = min(3, (g1 - g0) // (P // 4))
    line = [sc[min(len(sc) - 1, k + n - j)] for j in range(n)]
    t0 = g1 - n * (P // 4)
    PNO = [x for x in PNO if not (t0 - P // 4 <= x[0] < g1 and x[2] >= 62)]                 # the broken chord steps aside for the fill
    for j, q in enumerate(line): PNO.append((t0 + j * (P // 4), t0 + (j + 1) * (P // 4) - 6, q, 74 - 3 * j))
print("piano fills in the lead's pauses:", [(round(g0 / P, 2), round((g1 - g0) / P, 2)) for g0, g1, _ in FILLS])
# coda: rolling Elton-ballad arpeggios over the walking line, fading with the solo
CV = {"Dm": [57, 62, 65, 69], "Dm(M7)": [57, 61, 65, 69], "Dm7": [57, 60, 65, 69], "G": [55, 59, 62, 67]}
CL = {"Dm": 38, "Dm(M7)": 37, "Dm7": 36, "G": 35}
for bi in range(16):
    st = C0 + 4 * bi; ch = CODA_CH[bi % 4]; vv = CV[ch]
    for k, idx in enumerate((0, 1, 2, 3, 2, 1, 2, 3)):
        b_ = st + 0.5 * k; pn(b_, 0.9 if k < 7 else 0.5, vv[idx], (76 if k % 2 == 0 else 66) * lvL(b_) + rp.uniform(-3, 3))
    pn(st, 2.0, CL[ch], 82 * lvL(st)); pn(st, 2.0, CL[ch] + 12, 74 * lvL(st)); pn(st + 2.0, 2.0, CL[ch] + 12, 66 * lvL(st + 2))
for p_ in (38, 50): pn(225, 4.0, p_, 40)
for p_ in (57, 62, 65, 69): pn(225, 4.0, p_, 36)
# blue notes in the piano: every other bar a quick crushed grace a semitone under a chord tone (b3 -> 3 in major, b5 -> 5 in minor), gospel style
BLUE_T = {"G": 11, "D/F#": 6, "Em": 11, "A7": 1, "Dm": 9, "F": 9, "C": 4}          # pitch class the blue note slides into
GR = []
for i, (st, L, ch, sec) in enumerate(bars):
    if sec not in ("A", "B") or ch not in BLUE_T or int((st - [a_ for a_, z_, s_, c_ in SEC if a_ <= st][-1]) // 4) % 2: continue
    tgt = [x for x in PNO if st * P + 0.4 * P <= x[0] < (st + 3.6) * P and x[2] % 12 == BLUE_T[ch] and x[2] >= 55]
    if not tgt: continue
    x = tgt[0]; g0 = x[0] - int(0.08 * P)
    if any(o[2] == x[2] - 1 and o[0] < x[0] and o[1] > g0 for o in PNO): continue
    GR.append((g0, x[0] - 2, x[2] - 1, max(30, x[3] - 8)))
PNO += GR
print("piano blue-note graces:", len(GR))
PNO.sort(); _l = {}; _o = []
for n in PNO:                                                   # same key struck again: the earlier note lets go
    if n[2] in _l and _l[n[2]][1] > n[0]: _l[n[2]][1] = n[0] - 4
    m_ = [n[0], n[1], n[2], n[3]]; _l[n[2]] = m_; _o.append(m_)
PNO = [tuple(n) for n in _o if n[1] - n[0] > 20]
bad_p = [(round(s_ / P, 2), p_) for s_, e_, p_, v_ in PNO if s_ < 161 * P and p_ % 12 not in SCALES[bar_at(s_ / P + 0.01)[2]]]
print("piano notes:", len(PNO), "outside the bar's scale:", bad_p[:12], len(bad_p))

# ---------- Lead 2 becomes a palm-muted drone guitar: open-A eighths everywhere, except where it already played repeated notes (kept as they were) ----------
ALL2 = sorted(LD2 + L2C)
grp = {}
for n in ALL2: grp.setdefault(n[0] // 12, []).append(n)
keys = sorted(grp); KEEP = set()
run = []
def flush(run):
    if len(run) >= 3:
        for k_ in run: KEEP.add(k_)
for k_ in keys:
    sig = tuple(sorted(n[2] for n in grp[k_]))
    if run and sig == tuple(sorted(n[2] for n in grp[run[-1]])) and (k_ - run[-1]) * 12 <= int(0.55 * P): run.append(k_)
    else: flush(run); run = [k_]
flush(run)
KEPT = [n for k_ in KEEP for n in grp[k_]]
busy = sorted((n[0], n[1]) for n in KEPT)
DRONE = []
def free(a, b): return not any(s_ < b and e_ > a for s_, e_ in busy)
for e8 in range(0, 225 * 2):
    b_ = e8 / 2; a, z = int(b_ * P), int((b_ + 0.4) * P)
    if not free(a - int(0.1 * P), z): continue
    beat_in = b_ % 1
    v_ = 86 if abs(b_ - round(b_)) < 1e-6 and (bar_at(b_ + 0.01)[0] == b_) else (74 if beat_in == 0 else 60)
    lv_ = lvL(b_) if b_ >= C0 else 1.0
    DRONE.append((a, z, 45, max(14, int(v_ * lv_))))
# blue licks in the muted guitar: on beat 4 of every other bar (where it plays the drone) a sixteenth-note riff with a blue note
BLUES = {"G": (45, 46, 47, 50), "D/F#": (45, 41, 42, 45), "Em": (45, 46, 47, 50), "A7": (45, 48, 49, 52),
        "Dm": (45, 44, 43, 41), "F": (44, 45, 48, 45), "C": (43, 39, 40, 43)}
nl = 0
for i, (st, L, ch, sec) in enumerate(bars):
    if sec not in ("A", "B") or ch not in BLUES or ((st - 3) // 4) % 2 == 0: continue
    a_, z_ = int((st + 3.0) * P), int((st + 4.0) * P)
    if not free(a_ - int(0.05 * P), z_): continue
    DRONE = [d for d in DRONE if not (a_ <= d[0] < z_)]
    for j, q in enumerate(BLUES[ch]):
        DRONE.append((a_ + j * (P // 4), a_ + j * (P // 4) + int(0.2 * P), q, (84, 68, 78, 70)[j]))
    nl += 1
print("muted guitar blue licks:", nl)
LDM = sorted(KEPT + DRONE)
print("muted guitar: kept repeated notes", len(KEPT), "+ drone eighths", len(DRONE))

# in the Dm/C# bars every C the guitars play becomes C# (the chord's bass note); everything else in them already belongs to D harmonic minor
CS = [(102, 105.4), (118, 121.4)]                                  # up to the push into C, which keeps its C
to_cs = lambda tr: [(s_, e_, p_ + 1, v_) if p_ % 12 == 0 and any(a_ * P - 4 <= s_ < b_ * P for a_, b_ in CS) else (s_, e_, p_, v_) for s_, e_, p_, v_ in tr]
R1, LD1, LDM = to_cs(R1), to_cs(LD1), to_cs(LDM)
# ---------- release version (matches daddy_single_texture.wav): the mix decisions written into the MIDI as velocities ----------
# velocity change for a level change in dB: factor 10 ** (dB / 40) (sample instruments respond roughly with velocity squared)
vs = lambda tr, db: [(s_, e_, p_, max(1, min(127, int(round(v_ * 10 ** (db / 40)))))) for s_, e_, p_, v_ in tr]
ACOU = vs(sorted([n for n in hi(R1) if not inlick(n)] + R1C), 2.0)                     # acoustic +2 dB
BASS_R = vs(BASS, -2.0)                                                                  # bass -2 dB
PIANO_CODA = [n for n in PNO if n[0] >= 161 * P]                                         # piano only in the coda
L_DIST, L_CLEAN = [], []
for s_, e_, p_, v_ in sorted(LD1):
    b_ = s_ / P
    if b_ < 169:                                                                         # distorted lead until the coda, fading over the first 2 coda bars
        w = 1.0 if b_ < 161 else np.cos((b_ - 161) / 8 * np.pi / 2) ** 2
        if w > 0.05: L_DIST.append((s_, e_, p_, max(1, min(127, int(round(v_ * 10 ** (1.5 / 40) * w ** 0.5))))))
    if b_ >= 160:                                                                        # clean Strat from the last beat of A3: the coda solo
        w = 1.0 if b_ >= 161 else 0.6
        L_CLEAN.append((s_, e_, p_, max(1, min(127, int(round(v_ * 10 ** (-2.5 / 40) * w))))))
RPN = [e for e in BEND_EV if e[0] == 0]
EV_DIST = RPN + [e for e in BEND_EV if 0 < e[0] < 169 * P]
EV_CLEAN = RPN + [e for e in BEND_EV if e[0] >= 160 * P]
tracks = [
    {"name": "Classical Acoustic", "notes": ACOU, "channel": 0, "program": 24, "events": [(0, bytes([0xB0, 10, 38]))]},
    {"name": "Electric Piano Bright", "notes": PIANO_CODA, "channel": 2, "program": 2, "events": [(0, bytes([0xB0, 10, 88]))]},
    {"name": "Distortion Feedback", "notes": L_DIST, "channel": 1, "program": 30, "events": [(0, bytes([0xB0, 10, 78]))] + EV_DIST},
    {"name": "Strat Soft 2", "notes": L_CLEAN, "channel": 6, "program": 27, "events": [(0, bytes([0xB0, 10, 78]))] + EV_CLEAN},
    {"name": "Strat Mute 2", "notes": LDM, "channel": 5, "program": 28, "events": [(0, bytes([0xB0, 10, 50]))]},
    {"name": "Hofner Pick", "notes": BASS_R, "channel": 4, "program": 34, "events": [(0, bytes([0xB0, 10, 64]))]},
    {"name": "Drumaxx Dance B", "notes": D, "channel": 9, "program": 0, "events": []},
]
smf.write_multi("midi/daddy_arrangement_27.mid", P, 84.0001, tracks, TS)
bar_of = lambda b: next((x for x in bars if x[0] - 1e-6 <= b < x[0] + x[1] - 1e-6), bars[-1])
bad = [(round(s / P, 2), p) for s, e, p, v in BASS if p % 12 not in SCALES[bar_of(s / P + 0.01)[2]]]
N = 'C C# D D# E F F# G G# A A# B'.split(); nm = lambda p: N[p % 12] + str(p // 12 - 1)
print(len(BASS), "bass,", len(D), "drum hits; bass outside chord scale:", bad)
print([(round(s / P, 2), nm(p)) for s, e, p, v in BASS[:16]])
