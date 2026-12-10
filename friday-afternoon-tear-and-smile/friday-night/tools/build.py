"""Friday Afternoon - Tear and Smile: neo-soul version.
Keeps Guitar 4 exactly; melody (ex Guitar 3) moves to a keys/lead track;
Guitar 1+2 replaced by Rhodes, bass, pad and drums. Stdlib only."""
import random
from smf import read, notes, write

random.seed(7)
SRC = 'src.mid'
OUT = '../Friday Night - Tear and Smile.mid'
tpb, trs = read(SRC)
BAR, BEAT = 1440, 480

# ---------- restore the approved A1: coda bars 1-4 + A2 bars 5-8 ----------
A1, A2, CODA, B1 = 1200, 12720, 69360, 24240

def bends(evs):
    return [(t, a[0] | (a[1] << 7)) for t, k, ch, a in evs if k == 0xE0]

def restore(ns, bs):
    keep = [n for n in ns if not (A1 <= n[0] < B1)]
    add = [(s - CODA + A1, e - CODA + A1, p, v, c) for s, e, p, v, c in ns if CODA <= s < CODA + 4 * BAR]
    add += [(s - A2 + A1, e - A2 + A1, p, v, c) for s, e, p, v, c in ns if A2 + 4 * BAR <= s < B1]
    bk = [b for b in bs if not (A1 <= b[0] < B1)]
    bk += [(t - CODA + A1, v) for t, v in bs if CODA <= t < CODA + 4 * BAR]
    bk += [(t - A2 + A1, v) for t, v in bs if A2 + 4 * BAR <= t < B1]
    bk += [(A1, 8192), (A1 + 4 * BAR, 8192)]
    # A2 bars 1-4 stay A2's own; the window A1..B1 = A1(new) + A2(unchanged)
    keep_a2 = [n for n in ns if A2 <= n[0] < B1]
    bk += [(t, v) for t, v in bs if A2 <= t < B1]
    return sorted(keep + add + keep_a2), sorted(set(bk))

src_notes = [notes(t) for t in trs]
g1, g2 = src_notes[0], src_notes[1]
g3, g3b = restore(src_notes[2], bends(trs[2]))
g4, g4b = restore(src_notes[3], bends(trs[3]))
g1, _ = restore(g1, []); g2, _ = restore(g2, [])

# ---------- melody: turn guitar bends into real pitches for keys ----------
def debend(ns, bs):
    out = []
    for s, e, p, v, c in ns:
        cur = 8192
        for t, val in bs:
            if t <= s: cur = val
        pts = [(s, cur)] + [(t, val) for t, val in bs if s < t < e]
        segs = []
        for i, (t, val) in enumerate(pts):
            off = round((val - 8192) / 4096)          # bend range +-2
            if segs and segs[-1][1] == off: continue
            segs.append((t, off))
        for i, (t, off) in enumerate(segs):
            t2 = segs[i + 1][0] if i + 1 < len(segs) else e
            if t2 - t >= 25 or len(segs) == 1:
                out.append((t, t2, p + off, v, c))
    # merge too-short leftovers into neighbours
    out.sort()
    return out

lead = debend(g3, g3b)

# ---------- new B melody: built from the A melody and the main riff ----------
# (bar, beat(1-based), length in beats, note name+octave, velocity); one version per B
def nn(n):
    nm, octv = n[:-1], int(n[-1])
    return 12 * (octv + 1) + 'C C# D D# E F F# G G# A A# B'.split().index(nm)
def b_melody(second):
    g7 = ('D5', 'D4', 'B4') if second else ('D#5', 'D#4', 'C5')
    return [
        (1, 2, 1, 'D5', 84), (1, 3, 1, 'F#5', 90),                       # like A: "- E G#"
        (2, 1, .25, 'F#5', 80), (2, 1.25, 1.75, 'G5', 94), (2, 3, 1, 'E5', 84),   # slide up, fall back
        (3, 1, 1, 'C#5', 86), (3, 2, 1, 'E5', 86), (3, 3, 1, 'G5', 90),  # rising quarters like A bar 3
        (4, 1, 2, 'F#5', 96), (4, 3, 1, 'A5', 90),                       # long note + leap like A bar 4
        (5, 1, .25, 'A5', 82), (5, 1.25, .75, 'B5', 94), (5, 2, 1, 'A5', 86), (5, 3, 1, 'F#5', 84),
        (6, 1, 1, 'C#5', 88), (6, 2, 1, 'E5', 92), (6, 3, 1, 'G#5', 98), # the A melody's opening, early
        (7, 1, 1, g7[0], 92),                                            # main riff shape, on G#
        (7, 2, .25, 'G#4', 88), (7, 2.25, .25, g7[1], 74), (7, 2.5, .25, 'G#4', 82),
        (7, 2.75, .75, 'F#5', 96), (7, 3.5, .5, g7[2], 86),
    ]
for bstart, second, shift in ((24240, False, 0), (58320, True, -12)):
    hook_at = bstart + 7 * BAR
    lead = [n for n in lead if not (bstart <= n[0] < hook_at - 30)]
    for bar, beat, ln, name, vel in b_melody(second):
        s = bstart + (bar - 1) * BAR + int((beat - 1) * BEAT)
        lead.append((s, s + int(ln * BEAT) - 12, nn(name) + shift, vel, 0))
lead.sort()
# whole lead one octave lower (B2 was already an octave down, so it now matches B1)
lead = [(s, e, p - (0 if 58320 <= s < 68370 else 12), v, c) for s, e, p, v, c in lead]

# ---------- B parts: call (lead) and response (Guitar 4) ----------
def cr(second):
    g7 = ('D4', 'D3', 'B3') if second else ('D#4', 'D#3', 'C4')
    last = 'F#9' if second else 'F#m9'
    call = [  # lead: short-short-long, low register
        (1, 1, .5, 'F#4', 88), (1, 1.5, .5, 'A4', 84), (1, 2, 2, 'B4', 96),
        (3, 1, .5, 'E4', 88), (3, 1.5, .5, 'G4', 84), (3, 2, 2, 'A4', 96),
        (5, 1, .5, 'F#4', 90), (5, 1.5, .5, 'A4', 86), (5, 2, 2, 'D5', 100),
        (7, 1, 1, g7[0], 92), (7, 2, .25, 'G#3', 88), (7, 2.25, .25, g7[1], 76),
        (7, 2.5, .25, 'G#3', 84), (7, 2.75, .75, 'F#4', 96), (7, 3.5, .5, g7[2], 88)]
    answer = [  # Guitar 4: same rhythm turned around, an octave up, off the beat
        (2, 1.5, .5, 'B5', 86), (2, 2, .5, 'G5', 80), (2, 2.5, 1.45, 'E5', 92),
        (4, 1.5, .5, 'A5', 86), (4, 2, .5, 'F#5', 80), (4, 2.5, 1.45, 'D5', 92),
        (6, 2, 1, 'E5', 90), (6, 3, .95, 'G#5', 98),            # the A melody's opening, early
        (7, 1, 1, g7[0][:-1] + str(int(g7[0][-1]) + 1), 80),  # bar 7: doubles the riff an octave up
        (7, 2, .25, 'G#4', 78), (7, 2.25, .25, g7[1][:-1] + str(int(g7[1][-1]) + 1), 70),
        (7, 2.5, .25, 'G#4', 76), (7, 2.75, .75, 'F#5', 86), (7, 3.5, .5, g7[2][:-1] + str(int(g7[2][-1]) + 1), 80)]
    return call, answer
for bstart, second in ((24240, False), (58320, True)):
    hook_at = bstart + 7 * BAR
    lead = [n for n in lead if not (bstart <= n[0] < hook_at - 30)]
    g4 = [n for n in g4 if not (bstart <= n[0] < hook_at - 30)]
    g4b = [b for b in g4b if not (bstart <= b[0] < hook_at - 30)] + [(bstart, 8192)]
    call, answer = cr(second)
    for lst, part in ((lead, call), (g4, answer)):
        for bar, beat, ln, name, vel in part:
            st = bstart + (bar - 1) * BAR + int((beat - 1) * BEAT)
            lst.append((st, st + int(ln * BEAT) - 12, nn(name), vel, 0))
lead.sort(); g4.sort(); g4b.sort()

# ---------- chord chart ----------
PC = {n: i for i, n in enumerate('C C# D D# E F F# G G# A A# B'.split())}
Q = {  # (core intervals, optional extensions)
    'm9': ([0, 3, 7, 10], [14]), 'maj9': ([0, 4, 7], [11, 14]),
    '69': ([0, 4, 7, 9], [14]), 'm7': ([0, 3, 7, 10], []),
    '9': ([0, 4, 7, 10], [14]), '7#9': ([0, 4, 10, 15], [7]),
    'm7b5': ([0, 3, 6, 10], []), '7': ([0, 4, 7, 10], []),
    '7alt': ([0, 4, 10, 15, 20], []),
}
def ch(root, q): return (PC[root], q)

def a_section(start):
    b8_alt = any(p % 12 == PC['A#'] for s, e, p, v, c in g1 + g2 if start + 7 * BAR + 2 * BEAT - 20 <= s < start + 8 * BAR)
    bars = [[(0, ch('F#', 'm9'))], [(0, ch('A', 'maj9'))], [(0, ch('F#', 'm9'))], [(0, ch('A', 'maj9'))],
            [(0, ch('B', 'm9'))], [(0, ch('D', '69'))], [(0, ch('B', 'm9'))],
            [(0, ch('D', '69'))] + ([(2, ch('F#', '7alt'))] if b8_alt else [])]
    return bars

def b_section(second):
    return [[(0, ch('B', 'm9'))], [(0, ch('E', 'm9'))], [(0, ch('A', '9'))],
            [(0, ch('D', '9' if second else '69'))], [(0, ch('B', 'm9'))],
            [(0, ch('F#', '9' if second else 'm9'))],
            [(0, ch('G#', 'm7b5' if second else '7'))]]

HOOK = ch('C#', '7#9')
# timeline: list of (start_tick, beats_in_bar, [(beat, chord)], section, kind)
TL = []
def add(start, bars, sec, kind='bar'):
    for i, b in enumerate(bars):
        TL.append((start + i * BAR, 3, b, sec, kind))
TL.append((0, 0.5, [(0, HOOK)], 'Intro', 'hook'))
TL.append((240, 2, [(0, HOOK)], 'Intro', 'hook'))
add(1200, a_section(1200), 'A1'); add(12720, a_section(12720), 'A2')
add(24240, b_section(False), 'B1'); TL.append((34320, 2, [(0, HOOK)], 'B1', 'hook'))
add(35280, a_section(35280), 'A3'); add(46800, a_section(46800), 'A4')
add(58320, b_section(True), 'B2'); TL.append((68400, 2, [(0, HOOK)], 'B2', 'hook'))
add(69360, [[(0, ch('F#', 'm9'))] if i % 2 == 0 else [(0, ch('A', 'maj9'))] for i in range(20)], 'Coda')
add(98160, [[(0, ch('F#', 'm9'))], [(0, HOOK)]], 'Riff', 'riff')
TL.append((101040, 2, [(0, HOOK)], 'Outro', 'hook'))
TL.append((102000, 6, [(0, HOOK)], 'End', 'end'))
TL.sort()

def coda_bar(t): return (t - CODA) // BAR + 1

# melody pitch classes sounding in a window (lead + G4)
mel = lead + g4
def mel_pcs(a, b): return {p % 12 for s, e, p, v, c in mel if s < b and e > a}

def tones(chord, a, b):
    root, q = chord
    core, ext = Q[q]
    m = mel_pcs(a, b)
    ivs = list(core)
    for x in ext:
        pc = (root + x) % 12
        if not any((pc - k) % 12 in (1, 11) for k in m):
            ivs.append(x)
    return root, sorted({(root + x) % 12 for x in ivs}), ivs

# ---------- voicing ----------
prev = [57, 61, 64, 68]
def voice(root, pcs, lo=50, hi=71, a=None, b=None):
    global prev
    mp = [p for s, e, p, v, c in mel if a is not None and s < b and e > a]
    body = [p for p in pcs if p != root] if len(pcs) >= 4 else pcs
    best = None
    for base in range(lo, lo + 12):
        if base % 12 not in body: continue
        v = [base]
        for pc in sorted(body, key=lambda k: (k - base) % 12)[1:]:
            v.append(base + (pc - base) % 12)
        if v[-1] > hi: continue
        cost = sum(abs(x - y) for x, y in zip(v, prev)) + abs(len(v) - len(prev)) * 3
        cost += sum(80 if abs(x - y) == 1 else 25 for x in v for y in mp if abs(x - y) in (1, 13))
        if best is None or cost < best[0]: best = (cost, v)
    prev = best[1]
    return best[1]

def hv(v, spread=8): return max(1, min(127, int(v + random.uniform(-spread, spread))))

rhodes, bass, pad, drums = [], [], [], []
def N(lst, s, e, p, v, chn): lst.append((int(s), int(e), p, hv(v, 0) if False else v, chn))

def chord_at(entry, beat):
    cur = entry[2][0][1]
    for b, c in entry[2]:
        if beat >= b: cur = c
    return cur

def section_level(sec, t):
    """returns dict of which parts play and intensity"""
    full = dict(rh=True, bass=True, drums=True, pad=False, hats=True, snare='side')
    if sec == 'A1':
        bar = (t - 1200) // BAR
        return dict(rh=True, bass=bar >= 4, drums=False, pad=False, hats=bar >= 4, snare=None)
    if sec in ('B1', 'B2'):
        return dict(full, pad=True, snare='snare')
    if sec == 'Coda':
        cb = coda_bar(t)
        if cb <= 8: return dict(full, snare='snare')
        if cb <= 16: return dict(full, pad=True, snare='snare')
        return dict(rh=True, bass=True, drums=False, pad=True, hats=False, snare=None)
    if sec == 'Riff':
        return dict(rh=True, bass=True, drums=False, pad=True, hats=False, snare=None)
    return full

# ---------- hook figure (taken from Guitar 1 itself) ----------
def hook_notes(a, b):
    return [(s, e, p, v) for s, e, p, v, c in g1 if a <= s < b]

anticipated = set()
for idx, ent in enumerate(TL):
    t0, nb, chords, sec, kind = ent
    nxt = TL[idx + 1] if idx + 1 < len(TL) else None
    lvl = section_level(sec, t0)
    if kind == 'hook':
        dur = int(nb * BEAT)
        for s, e, p, v in hook_notes(t0, t0 + dur):
            rhodes.append((s, min(e, t0 + dur + 200), p, max(30, v - 25), 0))
        if sec != 'Intro':
            bass.append((t0, t0 + dur - 30, 37, 88, 1))
        if sec in ('B1', 'B2'):
            r, pcs, _ = tones(HOOK, t0, t0 + dur)
            for p in voice(r, pcs, 56, 74):
                pad.append((t0, t0 + dur, p, 40, 2))
        continue
    if kind == 'end':
        r, pcs, _ = tones(HOOK, t0, t0 + 3 * BAR)
        for i, p in enumerate(voice(r, pcs)):
            rhodes.append((t0 + i * 18, t0 + 2880, p, 62, 0))
        bass.append((t0, t0 + 2880, 37, 80, 1))
        continue
    if kind == 'riff':
        r, pcs, _ = tones(chords[0][1], t0, t0 + BAR)
        v = voice(r, pcs)
        if chords[0][1] == HOOK:   # bar 2: two strums like Guitar 1
            for st in (0, 720):
                for i, p in enumerate(v):
                    rhodes.append((t0 + st + i * 14, t0 + st + 680, p, 70, 0))
            bass.append((t0, t0 + 700, 37, 86, 1)); bass.append((t0 + 720, t0 + 1400, 37, 74, 1))
        else:
            for i, p in enumerate(v):
                rhodes.append((t0 + i * 16, t0 + 1400, p, 72, 0))
            bass.append((t0, t0 + 1380, 30, 88, 1))
        for p in voice(r, pcs, 56, 74):
            pad.append((t0, t0 + BAR, p, 42, 2))
        continue

    # ---- normal 3/4 bar ----
    bar_no = (t0 - 1200) // BAR
    fast = sec in ('B1', 'B2') or (sec == 'Coda' and coda_bar(t0) <= 16)
    c0 = chords[0][1]
    def seventh(c):
        core, ext = Q[c[1]]
        for iv in (10, 9, 11):
            if iv in core: return iv
        return 12
    def fifth(c):
        core = Q[c[1]][0]
        return 7 if 7 in core else (6 if 6 in core else 12)
    def low(pc): return 33 + (pc - 33) % 12          # A1..G#2, leaves room for a 5th below
    nxt_ok = nxt is not None and nxt[4] == 'bar' and len(chords) == 1
    sec_bars = sum(1 for e in TL if e[3] == sec and e[4] == 'bar')
    pos = sum(1 for e in TL if e[3] == sec and e[4] == 'bar' and e[0] < t0)   # 0-based bar in section
    if sec == 'Coda': sec_bars = 16 if pos < 16 else sec_bars
    fill = lvl['drums'] and (pos == sec_bars - 1 or (fast and pos % 8 == 7))
    antic = nxt_ok and bar_no % 2 == 1 and nxt[3] == sec and not fill
    if antic:   # melody still sounding on 3& must fit the arriving chord
        nr, nq = nxt[2][0][1]
        fit = {(nr + x) % 12 for x in Q[nq][0]}
        g1_new = {p % 12 for st, e_, p, v_, c_ in g1 if t0 + 1150 <= st < t0 + 1440}
        if not (mel_pcs(t0 + 1200, t0 + 1440) | g1_new) <= fit:
            antic = False
    slots = []          # (tick, dur, chord, vel)
    if fast:
        # short punchy stabs locked to the bass figure accents (1 and 2&)
        if t0 not in anticipated:
            slots.append((t0, 300, c0, 90))
        slots.append((t0 + 720, 200, chord_at(ent, 1.5), 80))
        if antic:
            slots.append((t0 + 1200, 420, nxt[2][0][1], 94))
            anticipated.add(nxt[0])
    else:
        if t0 not in anticipated:
            slots.append((t0, 560, c0, 80))
        slots.append((t0 + 720, 180, chord_at(ent, 1.5), 62))
        if len(chords) > 1:
            slots.append((t0 + 960, 400, chords[1][1], 74))
        if antic:
            slots.append((t0 + 1200, 760, nxt[2][0][1], 74))
            anticipated.add(nxt[0])
    if lvl['rh']:
        for s, d, c, v in slots:
            r, pcs, _ = tones(c, s, s + d)
            vv = voice(r, pcs, a=s, b=s + d)
            for i, p in enumerate(vv):
                rhodes.append((s + i * 10, s + d, p, hv(v - i * 3, 5), 0))
    # bass
    if lvl['bass']:
        R = low(c0[0])
        if fast:
            # driving figure, the main riff's shape: root, 5th below, root, 7th up, 5th, octave
            fig = [(0, 0, 112), (240, fifth(c0) - 12, 78), (480, 0, 96), (720, seventh(c0), 108),
                   (960, fifth(c0), 90), (1200, 12, 84)]
            if t0 in anticipated:
                fig = fig[1:]                       # ONE already sounded on the previous 3&
            if antic:
                fig = fig[:-1]
                bass.append((t0 + 1200, t0 + 1440 + 200, low(nxt[2][0][1][0]), hv(114, 3), 1))
            for off, iv, v in fig:
                bass.append((t0 + off, t0 + off + 200, R + iv, hv(v, 3), 1))
        else:
            # slow part: long root, syncopated octave pop on 2&, walk on 3
            if t0 not in anticipated:
                bass.append((t0, t0 + 690, R, hv(100, 4), 1))
            if len(chords) > 1:
                bass.append((t0 + 720, t0 + 900, R + 12, hv(88, 4), 1))
                bass.append((t0 + 960, t0 + 1420, low(chords[1][1][0]), hv(94, 4), 1))
            else:
                bass.append((t0 + 720, t0 + 880, R + 12, hv(88, 4), 1))
                bass.append((t0 + 960, t0 + 1180, R + seventh(c0) if seventh(c0) != 12 else R + fifth(c0), hv(84, 4), 1))
                if antic:
                    bass.append((t0 + 1200, t0 + 1440 + 560, low(nxt[2][0][1][0]), hv(98, 4), 1))
                else:
                    bass.append((t0 + 1200, t0 + 1400, R + fifth(c0), hv(70, 4), 1))
    # pad
    if lvl['pad']:
        r, pcs, _ = tones(c0, t0, t0 + BAR)
        for p in voice(r, pcs, 57, 76, t0, t0 + BAR):
            pad.append((t0, t0 + BAR - 10, p, 44, 2))
        voice(r, pcs)
    # drums: clear 3/4 with a backbeat and some bite
    if lvl['drums'] or lvl['hats']:
        last_of_phrase = (pos % 4 == 3)
        pushed = t0 in anticipated          # previous bar already hit this ONE on its 3&
        if lvl['drums']:
            if pos % 4 == 0 and not pushed:
                drums.append((t0, t0 + 600, 49, hv(96 if fast else 84, 4), 9))       # crash on phrase ONE
            if not pushed:
                drums.append((t0, t0 + 120, 36, hv(120, 2), 9))
            drums.append((t0 + 720, t0 + 840, 36, hv(100 if fast else 84, 4), 9))
            if fast:
                drums.append((t0 + 480, t0 + 600, 38, hv(112, 3), 9))               # backbeat on 2
            else:
                drums.append((t0 + 480, t0 + 560, 37, hv(70, 4), 9))                # rim tick on 2
            if fill:
                # 16th fill on beat 3: snare, high tom, mid tom, low tom + kick/crash into next bar
                for k, (nt, vv) in enumerate([(38, 104), (50, 100), (47, 104), (45, 110)]):
                    drums.append((t0 + 960 + k * 120, t0 + 960 + k * 120 + 100, nt, hv(vv, 3), 9))
            else:
                drums.append((t0 + 960, t0 + 1080, 38, hv(124, 2), 9))              # big snare on 3
                drums.append((t0 + 960, t0 + 1080, 39, hv(96 if fast else 70, 4), 9))   # clap layer
                if antic:
                    # anticipation: kick + cymbal on 3&, tied over the bar line with the bass
                    drums.append((t0 + 1200, t0 + 1320, 36, hv(118, 2), 9))
                    drums.append((t0 + 1200, t0 + 1800, 49 if (pos + 1) % 4 == 0 else 46, hv(96 if fast else 82, 4), 9))
                    if fast:
                        drums.append((t0 + 1200, t0 + 1300, 38, hv(96, 4), 9))
                else:
                    drums.append((t0 + 1320, t0 + 1380, 38, hv(40, 4), 9))          # ghost
        if lvl['hats']:
            accents = [100, 52, 86, 54, 88, 56] if fast else [90, 40, 70, 42, 72, 40]
            for i in range(6):
                if fill and i >= 4: break
                tt = t0 + i * 240 + random.randint(-3, 3)
                if i == 0 and pushed:
                    continue                                                         # let the push ring
                if antic and i == 5:
                    continue
                if fast and i == 0:
                    drums.append((tt, tt + 200, 53, hv(92, 3), 9))                   # ride bell on ONE
                note = 46 if (i == 5 and (last_of_phrase or not fast) and lvl['drums'] and pos % 2 == 1) else 42
                drums.append((tt, tt + 90, note, hv(accents[i] - (14 if not lvl['drums'] else 0), 4), 9))
    if sec == 'A1' and lvl['hats'] and not lvl['drums']:
        drums.append((t0, t0 + 120, 36, hv(96, 3), 9))   # A1: kick on ONE once the bass enters

# soft cymbal at section entries


# ---------- write ----------
def track(name, ns, chn, prog, metas=(), bendlist=()):
    evs = [(0, b'\xFF\x03' + bytes([len(name)]) + name.encode())]
    evs += list(metas)
    if prog is not None:
        evs.append((0, bytes([0xC0 | chn, prog])))
    for t, v in bendlist:
        evs.append((t, bytes([0xE0 | chn, v & 0x7F, v >> 7])))
    # clean same-pitch overlaps
    ns = sorted(ns)
    last = {}
    clean = []
    for s, e, p, v, c in ns:
        if p in last and last[p][1] > s:
            prevn = last[p]
            clean[clean.index(prevn)] = (prevn[0], s, prevn[2], prevn[3], prevn[4])
        n = (s, max(e, s + 10), p, v, c); clean.append(n); last[p] = n
    for s, e, p, v, c in clean:
        if e - s < 10: continue
        evs.append((s, bytes([0x90 | chn, p, max(1, min(127, v))])))
        evs.append((e, bytes([0x80 | chn, p, 0])))
    # note-offs before note-ons at the same tick
    evs.sort(key=lambda x: (x[0], 0 if x[1][0] & 0xF0 == 0x80 else 1))
    return evs

meta = []
for t, k, typ, data in trs[0]:
    if k == 'meta' and typ in (0x51, 0x58, 0x06):
        meta.append((t, bytes([0xFF, typ, len(data)]) + data))

piano = [(s_, e_, p, max(20, int(v * 0.72)), 5) for s_, e_, p, v, c in g1]
# --- lean version: Rhodes only as punchy stabs in the fast parts, no pad ---
FAST = [(24240, 34320), (58320, 68400), (69360, 69360 + 16 * BAR)]
rhodes = [n for n in rhodes if any(a_ <= n[0] < b_ for a_, b_ in FAST)]
# --- the drop before B2: last bar of A4 empties out, a 32nd hi-hat roll builds into B2 ---
DROP = 46800 + 7 * BAR
drums = [n for n in drums if not (DROP + 200 <= n[0] < DROP + BAR)]
bass = [(s_, min(e_, DROP + 420) if s_ < DROP + 10 and e_ > DROP else e_, p, v, c) for s_, e_, p, v, c in bass
        if not (DROP + 200 <= s_ < DROP + BAR)]
for k in range(16):
    t = DROP + 960 + k * 30
    drums.append((t, t + 25, 42, 30 + k * 5, 9))
out = [
    track('Piano (main progression)', piano, 5, 0, meta),
    track('Lead (melody)', lead, 3, 81),
    track('Guitar 4 (electric)', [(s, e, p, v, 4) for s, e, p, v, c in g4], 4, 27, (), g4b),
    track('Bass', bass, 1, 38),
    track('Rhodes stabs (B and coda)', rhodes, 0, 4),
    track('Drums', drums, 9, 0),
]
write(OUT, tpb, out)
print('written', OUT)
