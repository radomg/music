import struct, pickle

TPB = 128
EIGHTH = TPB // 2
QUARTER = TPB
BAR44 = QUARTER * 4
BAR34 = QUARTER * 3
TRIPLET = BAR34 // 4
BPM = 96

D_bar  = [50, 57, 62, 66, 57, 62]
G_bar  = [50, 55, 59, 67, 55, 59]
Em_bar = [52, 55, 59, 64, 55, 62]
A_bar  = [52, 55, 61, 64, 55, 67]
chord_map = {'D': D_bar, 'G': G_bar, 'Em': Em_bar, 'A': A_bar}

DUR6 = [EIGHTH, EIGHTH, EIGHTH, QUARTER, EIGHTH, QUARTER]
DUR5 = [EIGHTH, EIGHTH, EIGHTH, QUARTER, EIGHTH]

CHORD_ROOT = {'D': 50, 'G': 43, 'Em': 40, 'A': 45}
CHORD_TONES = {
    'D':  (50, 54, 57),
    'G':  (43, 47, 50),
    'Em': (40, 43, 47),
    'A':  (45, 49, 52),
}
HELD_A7_CHORD = [33, 40, 45, 67]   # A1(root) E2(5th) A2(octave) + G4(7th, high accent) - power-chord style, no mud
HELD_B7_CHORD = [n + 2 for n in HELD_A7_CHORD]   # transposed +2 -> B7 sustained ending

# Full chord voicings for the keyboard, which now carries the harmonic color
# instead of the distorted guitar (avoids mud from thirds/sevenths under distortion)
KEYBOARD_E7_CHORD = [64, 76, 78, 83, 88, 92, 98]   # E4 E5 F#5(9th) B5 E6 G#6 D7(7th) - raised again, added the 9th
KEYBOARD_B7_CHORD = [47, 59, 66, 71, 75, 81]   # B2 B3 F#4 B4 D#5 A5(7th) - for the final sustained ending only
PICKUP_A7_CHORD = [33, 45, 52, 57, 61, 67]   # A1 A2 E3 A3 C#4 G4(7th) - for the opening pickup only

TRANSPOSE = 2
FINAL_CHORD_MAP = {
    'E':   [n + TRANSPOSE for n in D_bar],
    'A2':  [n + TRANSPOSE for n in G_bar],
    'F#m': [n + TRANSPOSE for n in Em_bar],
    'B7':  [n + TRANSPOSE for n in A_bar],
}
FINAL_CHORD_ROOT = {'E': CHORD_ROOT['D'] + TRANSPOSE, 'A2': CHORD_ROOT['G'] + TRANSPOSE,
                     'F#m': CHORD_ROOT['Em'] + TRANSPOSE, 'B7': CHORD_ROOT['A'] + TRANSPOSE}
FINAL_CHORD_TONES = {'E': tuple(n + TRANSPOSE for n in CHORD_TONES['D']),
                      'A2': tuple(n + TRANSPOSE for n in CHORD_TONES['G']),
                      'F#m': tuple(n + TRANSPOSE for n in CHORD_TONES['Em']),
                      'B7': tuple(n + TRANSPOSE for n in CHORD_TONES['A'])}

BAR_LEN = {'4/4': BAR44, '3/4': BAR34, '2/4': QUARTER * 2, '1/4': QUARTER}

# ---------- Middle 8 ----------
MID8_GUITAR = {
    'Bm':  [66, 62, 59, 66],   # F#4 D4 B3 F#4
    'G8':  [67, 62, 59, 59],   # G4 D4 B3 B3
    'F#7': [61, 58, 52, 61],   # C#4 Bb3 E3 C#4
    'Em7_8': [64, 62, 59, 64], # E4 D4 B3 E4
    'A7_8':  [67, 64, 61, 67], # G4 E4 C#4 G4
    'B7':  [66, 63, 57, 66],   # F#4 D#4 A3 F#4
    'D':   [69, 66, 62, 69],   # A4 F#4 D4 A4 - the resolution chord for mid8 #2's opening
}
MID8_BASS_ROOT = {'Bm': 35, 'G8': 31, 'F#7': 30, 'Em7_8': 28, 'A7_8': 33, 'B7': 35, 'D': 38}
mid8_sequence = ['Bm', 'G8', 'F#7', 'Bm', 'Bm', 'G8', 'Em7_8', 'A7_8']
mid8_sequence_2 = ['D', 'G8', 'F#7', 'Bm', 'Bm', 'G8', 'F#7', 'B7']


def write_varlen(value):
    buf = value & 0x7F
    out = bytearray([buf])
    value >>= 7
    while value:
        out.insert(0, (value & 0x7F) | 0x80)
        value >>= 7
    return bytes(out)


def make_note_track(events, program, channel):
    events = sorted(events, key=lambda e: (e[0], 0 if e[1] == 'off' else 1))
    data = bytearray()
    data += write_varlen(0) + bytes([0xC0 | channel, program])
    prev = 0
    for abs_tick, typ, note, vel in events:
        delta = abs_tick - prev
        prev = abs_tick
        status = (0x90 if typ == 'on' else 0x80) | channel
        data += write_varlen(delta) + bytes([status, note, vel])
    data += write_varlen(0) + bytes([0xFF, 0x2F, 0x00])
    return data


def heavy_wall_of_sound(events, total_ticks):
    """Straight/mechanical timing (no swing), loud + fairly uniform dynamics,
    with a slow crescendo across the whole piece for that building-intensity feel."""
    result = []
    for tick, typ, pitch, vel in events:
        if typ == 'on':
            frac = min(1.0, tick / max(1, total_ticks))
            base = 100 + int(frac * 24)   # crescendo: ~100 at start, ~124 near the end
            new_vel = min(127, base)
            result.append((tick, typ, pitch, new_vel))
        else:
            result.append((tick, typ, pitch, 0))
    return result


def heavy_drums(events):
    """Turn the soft waltz-kit hits into something that can sit under distortion:
    rim taps become full snare hits, everything gets louder."""
    result = []
    for tick, typ, note, vel in events:
        new_note = note
        boost = 0
        if note == 37:      # side-stick rim tap -> full snare
            new_note = 38
            boost = 30
        elif note == 36:    # kick
            boost = 22
        elif note == 42:    # closed hi-hat
            boost = 20
        elif note == 49:    # crash
            boost = 10
        elif note == 38:    # already snare (fill hits)
            boost = 15
        elif note in (50, 45, 41):   # toms
            boost = 18
        new_vel = min(127, vel + boost) if typ == 'on' else 0
        result.append((tick, typ, new_note, new_vel))
    return result


def double_guitar_down_octave(events, detune_ticks=6):
    """Second guitar doubling the same riff an octave down, slightly offset in time
    for that thickened, double-tracked 'two guitars in unison' effect. Floors at E1
    so held-chord low notes don't drop into mud territory."""
    result = []
    for tick, typ, pitch, vel in events:
        shift = detune_ticks if typ == 'on' else -detune_ticks
        new_tick = max(0, tick + shift)
        new_pitch = max(28, pitch - 12)
        new_vel = max(1, vel - 6) if typ == 'on' else 0
        result.append((new_tick, typ, new_pitch, new_vel))
    return result


def build_pass(transition):
    prog = [[n, '4/4', None] for n in (['D', 'G', 'Em', 'A'] * 3)]
    prog[-1][2] = transition
    return prog


pass1_bars = build_pass('walkup_fill')
mid8_bars = [[c, '4/4', 'mid8'] for c in mid8_sequence]
pass2_bars = build_pass('held')
mid8_bars_2 = [[c, '4/4', 'mid8'] for c in mid8_sequence_2]
final_prog = [[n, '4/4', 'final_prog'] for n in (['E', 'A2', 'F#m', 'B7'] * 3)]
final_prog[-1][2] = 'final_open'   # last B7 becomes the sustained, unresolved ending
ending_coda = ([['E', '3/4', 'coda_arp']] * 4
               + [['E', '4/4', 'coda_dance_both']] * 4
               + [['E', '4/4', 'coda_dance_solo']] * 6
               + [['E', '4/4', 'coda_resolve']])   # after the final B7
transition_pivot = [['E', '1/4', 'pivot']]
all_bars = pass1_bars + mid8_bars + pass2_bars + transition_pivot + mid8_bars_2 + final_prog + ending_coda

# ---------- bar tick starts ----------
bar_starts = []
t = 0
for name, meter, trans in all_bars:
    bar_starts.append(t)
    t += BAR_LEN[meter] if trans != 'held' else BAR44
total_ticks = t

ending_coda_start = bar_starts[52]
ending_ranges = [
    (ending_coda_start, ending_coda_start + BAR34 * 8),
]

def in_ending_range(tick):
    return any(lo <= tick < hi for lo, hi in ending_ranges)

HELD_E7_ROOT = 52   # E3 - raised an octave, guitar plays just this now, keyboard carries the full chord
HELD_B7_ROOT = 47   # B2

# ---------- Three solos trading in pass 2's progression (bars 28-38), like Abbey Road's "The End" ----------
import random
random.seed(7)

SIXTEENTH = EIGHTH // 2

# Paul / "Taxman": fast bursts with rests - diatonic to D major (D E F# G A B C#) - thinned a bit, still bursty
PAUL_SOLO = [
    (62, SIXTEENTH), (64, SIXTEENTH), (66, SIXTEENTH * 2),
    (59, SIXTEENTH * 2), (None, SIXTEENTH), (66, SIXTEENTH),
    (69, SIXTEENTH * 2), (66, SIXTEENTH), (62, SIXTEENTH * 2),
    (59, SIXTEENTH * 3),
]
# Paul variant B - same shape/character, answers the phrase differently
PAUL_SOLO_B = [
    (66, SIXTEENTH), (69, SIXTEENTH), (66, SIXTEENTH * 2),
    (62, SIXTEENTH * 2), (None, SIXTEENTH), (59, SIXTEENTH),
    (62, SIXTEENTH * 2), (66, SIXTEENTH), (69, SIXTEENTH * 2),
    (66, SIXTEENTH * 3),
]
# John / "You Can't Do That": bluesy, repetitive riff-hook - diatonic (swapped the Bb for B)
JOHN_SOLO = [
    (50, EIGHTH), (50, EIGHTH), (54, EIGHTH), (55, EIGHTH),
    (59, EIGHTH), (55, EIGHTH), (54, EIGHTH), (50, EIGHTH),
]
# John variant B - same riff shape, moved up a step (a classic "sequence" move for a riff)
JOHN_SOLO_B = [
    (54, EIGHTH), (54, EIGHTH), (57, EIGHTH), (59, EIGHTH),
    (62, EIGHTH), (59, EIGHTH), (57, EIGHTH), (54, EIGHTH),
]
# George / "Something": rising line, a reaching leap up into a sustained peak, then a graceful descent
GEORGE_SOLO = [
    (62, SIXTEENTH * 1), (66, SIXTEENTH * 2), (69, SIXTEENTH * 5),
    (67, SIXTEENTH * 2), (66, SIXTEENTH * 4), (62, SIXTEENTH * 2),
]
# George variant B - same arc, reaching a step higher for the return
GEORGE_SOLO_B = [
    (64, SIXTEENTH * 1), (69, SIXTEENTH * 2), (71, SIXTEENTH * 5),
    (69, SIXTEENTH * 2), (66, SIXTEENTH * 4), (64, SIXTEENTH * 2),
]

def solo_total(phrase):
    return sum(d for _, d in phrase)

# normalize each to exactly one bar (512 ticks) by scaling the last note if needed
def fit_to_bar(phrase, target=512):
    total = solo_total(phrase)
    if total == target:
        return phrase
    diff = target - total
    p, d = phrase[-1]
    return phrase[:-1] + [(p, d + diff)]

PAUL_BAR = fit_to_bar(PAUL_SOLO)
PAUL_BAR_B = fit_to_bar(PAUL_SOLO_B)
JOHN_BAR = fit_to_bar(JOHN_SOLO)
JOHN_BAR_B = fit_to_bar(JOHN_SOLO_B)
GEORGE_BAR = fit_to_bar(GEORGE_SOLO)
GEORGE_BAR_B = fit_to_bar(GEORGE_SOLO_B)
SOLO_PHRASE = {
    'Paul': {'A': PAUL_BAR, 'B': PAUL_BAR_B},
    'John': {'A': JOHN_BAR, 'B': JOHN_BAR_B},
    'George': {'A': GEORGE_BAR, 'B': GEORGE_BAR_B},
}
SOLO_SEQUENCE = ['Paul', 'George', 'John', 'Paul', 'George', 'John']
SOLO_VEL = {'Paul': 100, 'John': 105, 'George': 85}
SOLO_GAP = {'Paul': -6, 'John': -10, 'George': -5}

# guitar 2 anchor chords for the solo section: scale degrees 1-4-6 of the current chord
ANCHOR_CHORD = {name: [notes[0], notes[3], notes[5]] for name, notes in chord_map.items()}
# D: [50,66,62] (bass, highest, last)  G: [50,67,59]  Em: [52,64,62]  A: [52,64,67]

# guitar 2 in the main progression: call-and-response instead of constant harmony.
# Bar 1 of each D-G-Em-A cycle: guitar 2 just doubles quietly (guitar 1's moment alone).
# Bar 2: a short lick borrowed from Paul's phrasing. Bar 3: a lick borrowed from John's
# bluesy riff. Bar 4 (turnaround): the same sus2/sus4->5th transition figure the piano
# plays there, so guitar 2 echoes/reinforces the transition instead of harmonizing.
LICK_PAUL = [(69, SIXTEENTH), (66, SIXTEENTH), (64, SIXTEENTH), (62, SIXTEENTH * 2)]   # A-F#-E-D descending run, contrasts the piano's rising fills
LICK_JOHN = [(62, SIXTEENTH), (59, SIXTEENTH), (55, SIXTEENTH * 2), (59, SIXTEENTH * 2)]   # D-B-G-B, a bluesy dip-and-return
LICK_GEORGE = [(62, SIXTEENTH), (66, SIXTEENTH * 2), (69, SIXTEENTH * 3)]  # D-F#(held)-A(held longer), legato reach like George's own phrasing
NEXT_CHORD_G2 = {'D': 'G', 'G': 'Em', 'Em': 'A', 'A': 'D',
                 'E': 'A2', 'A2': 'F#m', 'F#m': 'B7', 'B7': 'E'}

def build_lick_guitar2(bar_indices):
    """See comment above - call-and-response guitar 2 part for the main progression."""
    events = []
    pos_counter = {}
    for i in bar_indices:
        name, meter, trans = all_bars[i]
        bar_start = bar_starts[i]
        pos = pos_counter.get('n', 0)
        pos_counter['n'] = pos + 1
        slot = pos % 4
        notes = FINAL_CHORD_MAP[name] if trans == 'final_prog' else chord_map[name]
        bass_low = notes[0] - 12
        octshift = TRANSPOSE if trans == 'final_prog' else 0
        if slot == 0:
            # bar 1: guitar 1 alone - guitar 2 just doubles quietly, full arpeggio shape
            low = [n - 12 for n in notes]
            tt = bar_start
            for note, d in zip(low, DUR6):
                events.append((tt, 'on', note, 53))
                events.append((tt + d - 4, 'off', note, 0))
                tt += d
        elif slot in (1, 2):
            # bars 2-3: bass note for grounding, then a borrowed lick in the second half
            events.append((bar_start, 'on', bass_low, 58))
            events.append((bar_start + QUARTER - 6, 'off', bass_low, 0))
            lick = LICK_PAUL if slot == 1 else LICK_JOHN
            tt = bar_start + 256
            for note, d in zip([n + octshift for n, _ in lick], [d for _, d in lick]):
                events.append((tt, 'on', note, 85))
                events.append((tt + d - 4, 'off', note, 0))
                tt += d
        else:
            # bar 4 (turnaround): if this bar has a walking-line variation (guitar 1's
            # A/B7 bars), guitar 2 mimics it directly at the same octave - otherwise
            # falls back to the bass note + George-lick used everywhere else
            if i in walking_line_capture:
                for tick, ty, note, vel in walking_line_capture[i]:
                    events.append((tick, ty, note, max(20, vel - 15) if ty == 'on' else 0))
            else:
                events.append((bar_start, 'on', bass_low, 58))
                events.append((bar_start + QUARTER - 6, 'off', bass_low, 0))
                first_pitch = LICK_GEORGE[0][0] + octshift
                grace = first_pitch - 2
                events.append((bar_start + 256 - 16, 'on', grace, 63))
                events.append((bar_start + 256 - 4, 'off', grace, 0))
                tt = bar_start + 256
                for note, d in zip([n + octshift for n, _ in LICK_GEORGE], [d for _, d in LICK_GEORGE]):
                    events.append((tt, 'on', note, 81))
                    events.append((tt + d - 4, 'off', note, 0))
                    tt += d
    return events

# dance melody with a driving, repetitive riff feel - like John's solo character
# crossed with the "You Can't Do That" main riff. Each note is (pitch, duration, legato)
# where legato=True means this note arrives via hammer-on or slide from the previous
# note (same string in the real guitar part) - played connected, no fresh pick attack.
DANCE_PATTERN_1 = {
    'D': [(74, EIGHTH, False), (74, EIGHTH, False), (79, EIGHTH, False),
          (74, EIGHTH, False), (59, EIGHTH, False), (74, EIGHTH, True)],   # B3 hammers onto D
    'A': [(69, EIGHTH, False), (69, EIGHTH, False), (74, EIGHTH, False),
          (69, EIGHTH, False), (54, EIGHTH, False), (69, EIGHTH, True)],   # F#3 hammers onto A
}
DANCE_PATTERN_2 = {
    'D': [(74, EIGHTH, False), (71, EIGHTH, False), (74, EIGHTH, False),
          (76, EIGHTH, True), (74, EIGHTH, True), (78, EIGHTH, False)],    # D-slide-E-slide-D, ends on F#5
    'A': [(69, EIGHTH, False), (66, EIGHTH, False), (69, EIGHTH, False),
          (71, EIGHTH, True), (69, EIGHTH, True), (54, EIGHTH, False)],    # A-slide-B-slide-A, ends on F#3
}
DANCE_PATTERN_3 = {
    'D': [(74, EIGHTH, False), (74, EIGHTH, False), (74, EIGHTH, False),
          (79, EIGHTH, False), (76, EIGHTH, False), (74, EIGHTH, True)],   # E slides down to D at the end
    'A': [(69, EIGHTH, False), (69, EIGHTH, False), (69, EIGHTH, False),
          (74, EIGHTH, False), (71, EIGHTH, False), (69, EIGHTH, True)],   # B slides down to A at the end
}
DANCE_PATTERNS = [DANCE_PATTERN_1, DANCE_PATTERN_2, DANCE_PATTERN_3]

SHUFFLE_LONG = round(QUARTER * 2 / 3)    # ~85 ticks - the "swung" long half of the beat
SHUFFLE_SHORT = QUARTER - SHUFFLE_LONG    # ~43 ticks - the short half

def build_dance_guitar2(bar_indices):
    events = []
    counters = {}
    rnd = random.Random(11)
    for i in bar_indices:
        name, meter, trans = all_bars[i]
        bar_start = bar_starts[i]
        idx = counters.get(name, 0)
        counters[name] = idx + 1
        pattern = DANCE_PATTERNS[idx % 3][name]
        tt = bar_start
        for pos, (note, d, legato) in enumerate(pattern):
            if note is not None:
                jitter = 0 if (legato or pos == 0) else rnd.randint(-4, 4)
                vel = (58 + rnd.randint(-3, 3)) if legato else (68 + rnd.randint(-4, 6))
                gap = 0 if legato else 6   # legato notes connect directly, no gap (hammer-on/slide feel)
                events.append((tt + jitter, 'on', note, vel))
                events.append((tt + d - gap, 'off', note, 0))
            tt += d
    return events

# ---------- pitch-bend ornaments (semitone = 4096 units, assuming standard +/-2 semitone bend range) ----------
SEMITONE = 4096
CENTER = 8192

def make_slide(on_tick, dur, direction):
    """Guitar-style slide: 'up' bends INTO the note from below, 'down' bends
    the note down and away near its end. Resets to center right after."""
    events = []
    if direction == 'up':
        events.append((on_tick, 'bend', CENTER - int(1.2 * SEMITONE)))
        events.append((on_tick + int(dur * 0.35), 'bend', CENTER))
    else:
        events.append((on_tick + int(dur * 0.55), 'bend', CENTER))
        events.append((on_tick + int(dur * 0.95), 'bend', CENTER - int(1.5 * SEMITONE)))
    events.append((on_tick + dur, 'bend', CENTER))
    return events

def make_bend_updown(on_tick, dur):
    """Bend-and-release: pitch rises then falls back, all within the note."""
    events = [
        (on_tick, 'bend', CENTER),
        (on_tick + int(dur * 0.35), 'bend', CENTER + int(1.0 * SEMITONE)),
        (on_tick + int(dur * 0.7), 'bend', CENTER),
        (on_tick + dur, 'bend', CENTER),
    ]
    return events

guitar_bend_events = []
solo_notes_capture = []
closing_solo_capture = []

# ---------- GUITAR: generate base pattern ----------
guitar_generated = []
walking_line_capture = {}
pass1_a_counter = {'n': 0}
coda_arp_counter = {'n': 0}
coda_dance_counter = {'n': 0}
coda_solo_start_idx = {'i': None}
t = 0
for i, (name, meter, trans) in enumerate(all_bars):
    octave_bump = 12 if (37 <= i <= 40) else 0   # second half of 2nd mid8 stays raised; rest at baseline
    if trans == 'held':
        guitar_generated.append((t, 'on', HELD_E7_ROOT, 95))
        guitar_generated.append((t + BAR44 - 5, 'off', HELD_E7_ROOT, 0))
        t += BAR44
        continue
    if trans == 'final_open':
        note = HELD_B7_ROOT + octave_bump
        guitar_generated.append((t, 'on', note, 88))
        guitar_generated.append((t + int(BAR44 * 1.8), 'off', note, 0))  # long ring, past the barline
        t += BAR44
        continue
    if trans == 'coda_arp':
        # 4 bars: E arpeggio in the original 3/4 "ending" style, alternating
        # 1-5-1-3-5 and 1-5-1-2-3 (ascending) scale-degree patterns across bars
        root, fifth, octave, third = 64, 71, 76, 80   # E4 B4 E5 G#5 - raised an octave
        second = 78   # F#5
        idx = coda_arp_counter['n']
        coda_arp_counter['n'] += 1
        if idx % 2 == 0:
            notes = [root, fifth, octave, third, fifth]     # 1 5 1 3 5
        else:
            notes = [root, fifth, octave, second, third]    # 1 5 1 2 3, going higher
        seq = [(n, d) for n, d in zip(notes, DUR5)]
        for note, d in seq:
            vel = 100 if d == QUARTER else 85
            guitar_generated.append((t, 'on', note, vel))
            guitar_generated.append((t + d - 3, 'off', note, 0))
            t += d
        continue
    if trans == 'coda_dance_both':
        # 4 bars: E dance melody, played by both guitars (guitar 1's copy here)
        idx = coda_dance_counter['n']
        coda_dance_counter['n'] += 1
        pattern = [(n + TRANSPOSE, d, legato) for n, d, legato in DANCE_PATTERNS[idx % 3]['D']]
        tt = t
        for note, d, legato in pattern:
            jitter = 0 if legato else random.randint(-4, 4)
            vel = (66 + random.randint(-3, 3)) if legato else (80 + random.randint(-4, 6))
            gap = 0 if legato else 6
            guitar_generated.append((tt + jitter, 'on', note, vel))
            guitar_generated.append((tt + d - gap, 'off', note, 0))
            tt += d
        t += 512
        continue
    if trans == 'coda_dance_solo':
        if coda_solo_start_idx['i'] is None:
            coda_solo_start_idx['i'] = i
        # 6 bars: guitar 1 opens with the dance melody's first phrase (as requested),
        # builds into an original, energetic solo, then fades out gradually over the
        # last 3 bars - the spirit is driving, escalating early rock and roll energy,
        # not derived from any specific recording
        rel = i - coda_solo_start_idx['i']
        E_SCALE = [64, 66, 68, 69, 71, 73, 76, 78, 80, 81, 83, 85, 88, 90, 92]
        if rel == 0:
            seq = [(n + TRANSPOSE, d) for n, d, _ in DANCE_PATTERN_1['D']]
            base_vel = 90
        elif rel == 1:
            seq = [(76, EIGHTH), (78, EIGHTH), (80, EIGHTH), (78, EIGHTH), (76, EIGHTH), (73, EIGHTH), (76, EIGHTH), (80, EIGHTH)]
            base_vel = 102
        elif rel == 2:
            seq = [(p, SIXTEENTH) for p in (E_SCALE[4:13] + [E_SCALE[12]] * 7)]
            base_vel = 110
        elif rel == 3:
            seq = [(88, SIXTEENTH * 3), (85, SIXTEENTH), (88, SIXTEENTH * 3), (85, SIXTEENTH),
                   (83, SIXTEENTH * 2), (80, SIXTEENTH * 2), (78, SIXTEENTH * 2), (76, SIXTEENTH * 2)]
            base_vel = 112
        elif rel == 4:
            seq = [(80, QUARTER), (78, QUARTER), (76, QUARTER), (73, QUARTER)]
            base_vel = 80
        else:
            seq = [(76, QUARTER), (73, QUARTER), (69, QUARTER * 2)]  # final fade - long, spaced, quiet
            base_vel = 48
        tot = sum(d for _, d in seq)
        if tot != 512:
            p_last, d_last = seq[-1]
            seq[-1] = (p_last, d_last + (512 - tot))
        tt = t
        n_notes = len(seq)
        for k, (note, d) in enumerate(seq):
            fade = 1.0 if rel < 3 else max(0.25, 1.0 - (k / max(1, n_notes - 1)) * 0.5)
            vel = max(15, int(base_vel * fade)) + random.randint(-3, 3)
            guitar_generated.append((tt, 'on', note, min(127, vel)))
            guitar_generated.append((tt + d - 3, 'off', note, 0))
            tt += d
        t += 512
        continue
    if trans == 'coda_resolve':
        # the final resolution: one long sustained E (the tonic) - after all the
        # unresolved endings elsewhere in the piece, this one resolves. Fade it out
        # using volume automation in FL Studio Mobile rather than stepped MIDI velocity.
        dur = int(BAR44 * 2.2)
        guitar_generated.append((t, 'on', 64, 90))
        guitar_generated.append((t + dur - 5, 'off', 64, 0))
        t += BAR44
        continue
    if trans == 'pivot':
        t += QUARTER   # a beat of silence between the sustained A7 and middle 8 #2
        continue
    if trans == 'mid8':
        notes = [n + octave_bump for n in MID8_GUITAR[name]]
        for note in notes:
            guitar_generated.append((t, 'on', note, 88))
            guitar_generated.append((t + QUARTER - 5, 'off', note, 0))
            t += QUARTER
        continue
    if 47 <= i <= 51:
        # closing solo trade-off, transposed to E: Paul(2 bars) - George(2 bars) - John(1 bar)
        rel = i - 47   # 0,1 = Paul  2,3 = George  4 = John
        if rel < 2:
            soloist, variant = 'Paul', ('A' if rel == 0 else 'B')
        elif rel < 4:
            soloist, variant = 'George', ('A' if rel == 2 else 'B')
        else:
            soloist, variant = 'John', 'A'
        phrase = SOLO_PHRASE[soloist][variant]
        vel_base = SOLO_VEL[soloist]
        gap = SOLO_GAP[soloist]
        if soloist == 'John':
            grace = phrase[0][0] - 1 + TRANSPOSE
            guitar_generated.append((t - 14, 'on', grace, 88))
            guitar_generated.append((t - 3, 'off', grace, 0))
        bt = t
        bar_end = t + 512 - 2
        for idx, (note, dur) in enumerate(phrase):
            jitter = random.randint(-4, 4)
            vel = max(30, min(127, vel_base + random.randint(-8, 8)))
            if note is not None:
                on_tick = max(0, bt + jitter)
                final_pitch = note + TRANSPOSE
                off_tick = min(on_tick + dur - gap, bar_end)
                if soloist == 'Paul' and idx == 6:
                    g = final_pitch - 2
                    guitar_generated.append((on_tick - 16, 'on', g, 80))
                    guitar_generated.append((on_tick - 4, 'off', g, 0))
                elif soloist == 'John' and idx == 4:
                    g = final_pitch + 2
                    guitar_generated.append((on_tick - 16, 'on', g, 90))
                    guitar_generated.append((on_tick - 4, 'off', g, 0))
                guitar_generated.append((on_tick, 'on', final_pitch, vel))
                guitar_generated.append((off_tick, 'off', final_pitch, 0))
                closing_solo_capture.append((on_tick, off_tick, note + TRANSPOSE - 12, vel))
            bt += dur
        t += 512
        continue
    if 20 <= i <= 30:
        # pass 2's progression: trading solos instead of the normal arpeggio
        rel = i - 20
        pair_idx = rel // 2
        half = rel % 2
        soloist = SOLO_SEQUENCE[pair_idx % 6]
        occurrence = 0 if pair_idx < 3 else 1
        if occurrence == 0:
            variant = 'A' if half == 0 else 'B'
        else:
            variant = 'B' if half == 0 else 'A'
        phrase = SOLO_PHRASE[soloist][variant]
        vel_base = SOLO_VEL[soloist]
        gap = SOLO_GAP[soloist]
        george_extra = 0   # was +12, removed - one octave lower per feedback
        john_extra = 12 if soloist == 'John' else 0   # John's solo sounded better up an octave
        if soloist == 'John' and half == 0:
            # a little grace-note hammer into the riff for extra rawness
            grace = phrase[0][0] - 1 + octave_bump + john_extra
            guitar_generated.append((t - 14, 'on', grace, 88))
            guitar_generated.append((t - 3, 'off', grace, 0))
        bt = t
        bar_end = t + 512 - 2   # nothing from this bar's solo should ring past here
        for idx, (note, dur) in enumerate(phrase):
            jitter = random.randint(-4, 4)
            vel = max(30, min(127, vel_base + random.randint(-8, 8)))
            if note is not None:
                on_tick = max(0, bt + jitter)
                final_pitch = note + octave_bump + george_extra + john_extra
                off_tick = min(on_tick + dur - gap, bar_end)
                # ornaments as short grace notes instead of pitch bend (no unrealistic bend speed)
                if soloist == 'Paul' and idx == 6:
                    g = final_pitch - 2
                    guitar_generated.append((on_tick - 16, 'on', g, 80))
                    guitar_generated.append((on_tick - 4, 'off', g, 0))
                elif soloist == 'John' and idx == 4:
                    g = final_pitch + 2
                    guitar_generated.append((on_tick - 16, 'on', g, 90))
                    guitar_generated.append((on_tick - 4, 'off', g, 0))
                guitar_generated.append((on_tick, 'on', final_pitch, vel))
                guitar_generated.append((off_tick, 'off', final_pitch, 0))
                solo_notes_capture.append((on_tick, off_tick, note, vel))
            bt += dur
        t += 512
        continue
    notes = FINAL_CHORD_MAP[name] if trans == 'final_prog' else chord_map[name]
    notes = [n + octave_bump for n in notes]
    if name == 'B7' and trans == 'final_prog':
        # walking-ascending idea, transposed up a whole step to match the final section
        _wl_start = len(guitar_generated)
        seq = [(59, QUARTER), (61, QUARTER), (63, QUARTER), (64, QUARTER)]   # B3 C#4 D#4 E4
        for k, (note, d) in enumerate(seq):
            vel = 110 if k == 0 else 95
            guitar_generated.append((t, 'on', note, vel))
            guitar_generated.append((t + d - 3, 'off', note, 0))
            t += d
        walking_line_capture[i] = list(guitar_generated[_wl_start:])
        continue
    if name == 'A' and trans in (None, 'walkup_fill') and i < 12:
        # variation on the three A bars in pass 1's progression - walking (stepwise)
        # lines through the A Mixolydian scale, instead of jumping between chord tones
        _wl_start = len(guitar_generated)
        occ = pass1_a_counter['n']
        pass1_a_counter['n'] += 1
        if occ == 0:
            # ascending walk, boosted velocity + extra gap on the note before it so
            # the first note doesn't get swallowed by the previous bar's tail
            seq = [(57, QUARTER), (59, QUARTER), (61, QUARTER), (62, QUARTER)]
            if guitar_generated:
                last_on, last_ty, last_note, last_vel = guitar_generated[-1]
                if last_ty == 'off':
                    guitar_generated[-1] = (min(last_on, t - 12), last_ty, last_note, last_vel)
            for k, (note, d) in enumerate(seq):
                vel = 110 if k == 0 else 95
                guitar_generated.append((t, 'on', note, vel))
                guitar_generated.append((t + d - 3, 'off', note, 0))
                t += d
        elif occ == 1:
            # descending walk, lower and more compact register
            seq = [(62, QUARTER), (61, QUARTER), (59, QUARTER), (57, QUARTER)]
            for note, d in seq:
                guitar_generated.append((t, 'on', note, 95))
                guitar_generated.append((t + d - 3, 'off', note, 0))
                t += d
        else:
            # mixed walk: 2 down then 2 higher up (walking notes raised an octave per
            # user preference), avoiding guitar 2's lick via velocity, not shortened time
            seq = [(71, QUARTER), (69, QUARTER), (71, QUARTER), (61, QUARTER)]
            for k, (note, d) in enumerate(seq):
                vel = 92 if k < 2 else 78
                guitar_generated.append((t, 'on', note, vel))
                guitar_generated.append((t + d - 3, 'off', note, 0))
                t += d
        if trans == 'walkup_fill':
            # override the last note played, whichever variation this was, so the
            # smooth pivot into middle 8 is always preserved - must update BOTH the
            # 'on' event and its matching 'off' event, or the old pitch's 'off' is
            # left orphaned and the new pitch never gets turned off (stuck note)
            for k in range(len(guitar_generated) - 1, -1, -1):
                if guitar_generated[k][1] == 'on':
                    on_t, ty, note, vel = guitar_generated[k]
                    guitar_generated[k] = (on_t, ty, 73, vel)
                    if k + 1 < len(guitar_generated) and guitar_generated[k + 1][1] == 'off':
                        off_t, off_ty, _, off_vel = guitar_generated[k + 1]
                        guitar_generated[k + 1] = (off_t, off_ty, 73, off_vel)
                    break
        walking_line_capture[i] = list(guitar_generated[_wl_start:])
        continue
    if meter == '4/4':
        seq = [(n, d) for n, d in zip(notes, DUR6)]
    else:
        seq = [(n, d) for n, d in zip(notes[:5], DUR5)]
    if trans == 'walkup_fill':
        # smooth the transition into middle 8: last beat becomes a quarter-note E7 pivot
        seq = list(seq)
        seq[-1] = (64, seq[-1][1])   # E4 - root of E7, replacing the plain A7 7th here
    for note, d in seq:
        vel = 100 if d == QUARTER else 85
        guitar_generated.append((t, 'on', note, vel))
        guitar_generated.append((t + d - 3, 'off', note, 0))
        t += d

MID8_CHORD_TONES = {
    # root, 3rd, 5th, 7th(or octave if no altered 7th)
    'Bm':     [35, 38, 42, 47],   # B1 D2 F#2 B2(octave)
    'G8':     [31, 35, 38, 43],   # G1 B1 D2 G2(octave)
    'F#7':    [30, 34, 37, 40],   # F#1 A#1 C#2 E2(b7)
    'Em7_8':  [28, 31, 35, 38],   # E1 G1 B1 D2(b7)
    'A7_8':   [33, 37, 40, 43],   # A1 C#2 E2 G2(b7)
    'B7':     [35, 39, 42, 45],   # B1 D#2 F#2 A2(b7)
    'D':      [38, 42, 45, 50],   # D2 F#2 A2 D3(octave) - resolution chord
}

# ---------- KEYBOARD: block chords for the main progression, plus the two sustained moments ----------
D_TRIAD = [62, 66, 69]      # D F# A - one octave up
D_SUS2 = [62, 64, 69]        # D E A
A7_CHORD = [57, 61, 64, 67]  # A C# E G(7th)
A7_SUS4 = [57, 62, 64, 67]   # A D E G(7th)
D_ENDING_CHORDS = [D_TRIAD, D_TRIAD, D_TRIAD, D_SUS2]
A_ENDING_CHORDS = [A7_CHORD, A7_CHORD, A7_CHORD, A7_SUS4]

keyboard_events = []
coda_kb_idx = {'n': 0}
t = 0
NEXT_CHORD = {'D': 'G', 'G': 'Em', 'Em': 'A', 'A': 'D',
              'E': 'A2', 'A2': 'F#m', 'F#m': 'B7', 'B7': 'E'}
ALL_ROOTS = {**CHORD_ROOT, **FINAL_CHORD_ROOT}

keyboard_counters = {}
for name, meter, trans in all_bars:
    if trans == 'pivot':
        t += QUARTER   # keyboard stays silent here
    elif trans == 'held':
        for n in KEYBOARD_E7_CHORD:
            keyboard_events.append((t, 'on', n, 85))
            keyboard_events.append((t + BAR44 - 5, 'off', n, 0))
        t += BAR44
    elif trans == 'final_open':
        for n in KEYBOARD_B7_CHORD:
            keyboard_events.append((t, 'on', n, 82))
            keyboard_events.append((t + int(BAR44 * 2.5), 'off', n, 0))
        t += BAR44
    elif meter == '4/4' and trans in (None, 'walkup_fill', 'final_prog'):
        # block chord for the main progression - the low note cycles root -> 3rd -> 5th
        # across each of the 3 repetitions of the progression
        root = FINAL_CHORD_ROOT[name] if trans == 'final_prog' else CHORD_ROOT[name]
        tones = FINAL_CHORD_TONES[name] if trans == 'final_prog' else CHORD_TONES[name]
        idx = keyboard_counters.get(name, 0)
        low_tone = tones[idx % 3]
        keyboard_counters[name] = idx + 1
        octave_shift = 24 if trans == 'final_prog' else 12   # main progression up an octave; E-A-F#m-B7 up two
        chord = [low_tone - 12, tones[0], tones[1], tones[2]]
        chord = [n + octave_shift for n in chord]
        for n in chord:
            keyboard_events.append((t, 'on', n, 68))
            keyboard_events.append((t + BAR44 - 8, 'off', n, 0))
        # ornament on every chord change: a quick sus2/sus4-into-5th pivot
        # anticipating whatever chord comes next
        next_name = NEXT_CHORD[name]
        next_root = ALL_ROOTS[next_name]
        fill = [next_root + 2 + octave_shift, next_root + 5 + octave_shift, next_root + 7 + octave_shift]
        trip = QUARTER // 3
        fill_start = t + BAR44 - QUARTER
        for k, note in enumerate(fill):
            dur = trip if k < 2 else (QUARTER - 2 * trip)
            keyboard_events.append((fill_start, 'on', note, 72))
            keyboard_events.append((fill_start + dur - 4, 'off', note, 0))
            fill_start += dur
        t += BAR44
    elif trans in ('coda_arp', 'coda_dance_both', 'coda_dance_solo'):
        tones = FINAL_CHORD_TONES['E']
        chord = [n + 12 for n in (tones[0] - 12, tones[0], tones[1], tones[2])]
        if trans == 'coda_dance_solo':
            idx = coda_kb_idx['n']
            coda_kb_idx['n'] += 1
            vel = max(15, 55 - idx * 12)   # fades out under the solo
        else:
            vel = 55
        bl = BAR_LEN[meter]
        for n in chord:
            keyboard_events.append((t, 'on', n, vel))
            keyboard_events.append((t + bl - 8, 'off', n, 0))
        t += bl
    elif trans == 'coda_resolve':
        tones = FINAL_CHORD_TONES['E']
        chord = [n for n in (tones[0] - 12, tones[0], tones[1], tones[2], tones[0] + 12)]
        dur = int(BAR44 * 2.2)
        for n in chord:
            keyboard_events.append((t, 'on', n, 45))
            keyboard_events.append((t + dur - 8, 'off', n, 0))
        t += BAR44
    elif meter == '3/4' and trans is None and name in ('D', 'A'):
        # D-ending / A7-ending: chord stabs synced to the same 4-notes-per-bar
        # rhythm as the guitar/bass - D D D Dsus2, or A7 A7 A7 A7sus4
        chords = D_ENDING_CHORDS if name == 'D' else A_ENDING_CHORDS
        for chord in chords:
            for n in chord:
                keyboard_events.append((t, 'on', n, 66))
                keyboard_events.append((t + TRIPLET - 6, 'off', n, 0))
            t += TRIPLET
    elif trans == 'mid8':
        # 8 eighth-note chord stabs, bouncing between two voicings for motion
        root, third, fifth, seventh = MID8_CHORD_TONES[name]
        base_chord = [n + 48 for n in (root, third, fifth)]        # octave 5
        bounce_chord = [root + 48, third + 48, fifth + 60]          # top note bounces up an octave
        for e in range(8):
            chord = base_chord if e % 2 == 0 else bounce_chord
            for n in chord:
                keyboard_events.append((t, 'on', n, 60 if e % 2 == 0 else 64))
                keyboard_events.append((t + EIGHTH - 6, 'off', n, 0))
            t += EIGHTH
    else:
        t += BAR_LEN[meter]




guitar_events = list(guitar_generated)

# ---------- BASS ----------
bass_events = []
coda_bass_idx = {'n': 0}
t = 0
counters = {}

def ending_pattern(root_low, climax_interval):
    third_low = root_low + 4
    fifth_low = root_low + 7
    climax = root_low + climax_interval
    return [
        [root_low, root_low, root_low, root_low],
        [root_low, root_low, root_low, third_low],
        [root_low, root_low, root_low, fifth_low],
        [root_low, root_low, root_low, climax],
    ]

D_ending_pattern = ending_pattern(CHORD_ROOT['D'] - 12, 12)
A_ending_pattern = ending_pattern(CHORD_ROOT['A'] - 12, 10)
d_count = 0
a_count = 0

mid8_bar_counter = {'n': 0}
rhythm_guitar_source = []   # captures bass's triplet moments, to be doubled by rhythm guitar

for idx, (name, meter, trans) in enumerate(all_bars):
    if trans == 'pivot':
        t += QUARTER   # a beat of silence between the sustained A7 and middle 8 #2
        continue
    if trans == 'held':
        bass_events.append((t, 'on', 40, 85))   # E2 - raised an octave, matches the sustained E7
        bass_events.append((t + BAR44 - 5, 'off', 28, 0))
        t += BAR44
        continue
    if trans == 'final_open':
        bass_events.append((t, 'on', 35, 75))  # B1 - transposed root
        bass_events.append((t + int(BAR44 * 1.8), 'off', 35, 0))
        t += BAR44
        continue
    if trans == 'mid8':
        pos = mid8_bar_counter['n'] % 8
        mid8_bar_counter['n'] += 1
        root, third, fifth, seventh = MID8_CHORD_TONES[name]
        if pos == 3:
            # hemiola: 3 evenly-spaced notes across the 4/4 bar (3-over-4, Macca-style)
            step = BAR44 // 3
            seq = [(root, step), (fifth, step), (seventh, BAR44 - 2 * step)]
            for note, dur in seq:
                bass_events.append((t, 'on', note, 92))
                bass_events.append((t + dur - 4, 'off', note, 0))
                rhythm_guitar_source.append((t, dur, note))
                t += dur
        elif pos == 7:
            # ascending arpeggio for first 3 beats, triplet flourish on the last beat
            for note in (root, third, fifth):
                bass_events.append((t, 'on', note, 92))
                bass_events.append((t + QUARTER - 5, 'off', note, 0))
                t += QUARTER
            trip = QUARTER // 3
            resolve = 38 if name == 'A7_8' else (40 if name == 'B7' else seventh)
            trip_notes = [seventh, seventh + 12, resolve]
            for k, note in enumerate(trip_notes):
                dur = trip if k < 2 else (QUARTER - 2 * trip)
                bass_events.append((t, 'on', note, 96))
                bass_events.append((t + dur - 3, 'off', note, 0))
                rhythm_guitar_source.append((t, dur, note))
                t += dur
        else:
            # ascending arpeggio countermelody: root -> 3rd -> 5th -> 7th/octave
            for note in (root, third, fifth, seventh):
                bass_events.append((t, 'on', note, 92))
                bass_events.append((t + QUARTER - 5, 'off', note, 0))
                t += QUARTER
        continue
    if trans in ('coda_arp', 'coda_dance_both', 'coda_dance_solo'):
        root = FINAL_CHORD_ROOT['E']
        low = root - 12
        if trans == 'coda_dance_solo':
            rel = coda_bass_idx['n']
            coda_bass_idx['n'] += 1
            base_vel = max(30, 90 - rel * 15)   # fades out alongside guitar 1's solo
        else:
            base_vel = 82
        n_notes = 3 if trans == 'coda_arp' else 4
        for _ in range(n_notes):
            bass_events.append((t, 'on', low, base_vel))
            bass_events.append((t + QUARTER - 5, 'off', low, 0))
            t += QUARTER
        continue
    if trans == 'coda_resolve':
        dur = int(BAR44 * 2.2)
        bass_events.append((t, 'on', 28, 60))   # E1 - the grounding resolution
        bass_events.append((t + dur - 5, 'off', 28, 0))
        t += BAR44
        continue
    root = (FINAL_CHORD_ROOT[name] if trans == 'final_prog' else CHORD_ROOT[name])
    low = root - 12
    if meter == '4/4' and trans == 'walkup_fill':
        seq = [(45, QUARTER), (47, QUARTER), (49, QUARTER), (50, QUARTER)]
    elif meter == '4/4':
        idx2 = counters.get(name, 0)
        tones = FINAL_CHORD_TONES[name] if trans == 'final_prog' else CHORD_TONES[name]
        high = tones[idx2 % 3]
        counters[name] = idx2 + 1
        seq = [(low, QUARTER), (low, QUARTER), (low, QUARTER), (high, QUARTER)]
    else:
        if name == 'D':
            notes = D_ending_pattern[d_count % 4]
            d_count += 1
        else:
            notes = A_ending_pattern[a_count % 4]
            a_count += 1
        seq = [(n, TRIPLET) for n in notes]
    for note, dur in seq:
        vel = 92 if note != seq[0][0] else 85
        bass_events.append((t, 'on', note, vel))
        bass_events.append((t + dur - 3, 'off', note, 0))
        t += dur

# ---------- DRUMS ----------
drum_events = []
KICK, SNARE_RIM, SNARE, HIHAT, CRASH = 36, 37, 38, 42, 49
TOM_HI, TOM_LO, TOM_FLOOR = 50, 45, 41

def hit(lst, note, tick, vel, dur):
    lst.append((tick, 'on', note, vel))
    lst.append((tick + dur, 'off', note, 0))

t = 0
section_starts = {0, 12, 20, 33, 41, 53}
last_idx = len(all_bars) - 1

# running position counters, reset whenever we leave that section type
prog_pos = 0     # 0..11 within a 12-bar D-G-Em-A (or transposed) progression
end_pos = 0       # counts bars within each 4-bar ending block (D-ending / A7-ending)
mid8_pos_d = 0    # 0..7 within a mid8 phrase

for i, (name, meter, trans) in enumerate(all_bars):
    is_prog_bar = (meter == '4/4' and trans != 'mid8')

    if trans == 'pivot':
        t += QUARTER   # a beat of silence between the sustained A7 and middle 8 #2
        continue
    if trans == 'held':
        hit(drum_events, CRASH, t, 90, 130)
        hit(drum_events, KICK, t, 85, 30)
        prog_pos = (prog_pos + 1) if is_prog_bar else 0
        t += BAR44
        continue
    if trans == 'final_open':
        hit(drum_events, CRASH, t, 70, 400)  # soft swell, then silence - let it fade
        prog_pos = (prog_pos + 1) if is_prog_bar else 0
        t += BAR44
        continue
    if trans == 'mid8':
        pos = mid8_pos_d % 8
        mid8_pos_d += 1
        prog_pos = 0
        for e in range(8):
            hit(drum_events, HIHAT, t + e * EIGHTH, 50, 16)
        if pos % 4 == 0:
            hit(drum_events, CRASH, t, 95, 80)   # phrase-start accent
            hit(drum_events, KICK, t, 90, 26)
        else:
            hit(drum_events, KICK, t, 85, 26)
        hit(drum_events, SNARE, t + 128, 68, 22)
        if pos % 4 == 3:
            # turnaround: descending tom fill instead of plain backbeat, echoing the
            # progression sections' turnaround fill
            for k, (note, ft) in enumerate([(TOM_HI, 256), (TOM_LO, 320), (TOM_FLOOR, 384), (TOM_FLOOR, 448)]):
                hit(drum_events, note, t + ft, 75 + k * 6, 26)
        else:
            hit(drum_events, SNARE, t + 256, 72, 22)
            hit(drum_events, SNARE, t + 384, 70, 22)
        t += BAR44
        continue

    bar_len = BAR_LEN[meter]
    n_eighths = 8 if meter == '4/4' else 6
    for e in range(n_eighths):
        hit(drum_events, HIHAT, t + e * EIGHTH, 55, 16)

    if i in section_starts:
        hit(drum_events, CRASH, t + 0, 100, 80)
        hit(drum_events, KICK, t + 0, 95, 26)
    else:
        hit(drum_events, KICK, t + 0, 90, 26)

    if meter == '4/4':
        # Ringo-style backbeat: kick 1&3, snare 2&4, with a descending tom
        # turnaround fill on the 4th bar of every progression cycle
        is_turnaround = is_prog_bar and (prog_pos % 4 == 3) and trans is None
        hit(drum_events, KICK, t + 256, 80, 26)   # kick on beat 3
        hit(drum_events, SNARE, t + 128, 88, 22)   # backbeat 2
        if trans == 'walkup_fill':
            for k, ft in enumerate([384, 416, 448, 480]):
                hit(drum_events, SNARE, t + ft, 70 + k * 8, 28)
        elif is_turnaround:
            for k, (note, ft) in enumerate([(TOM_HI, 384), (TOM_LO, 432), (TOM_FLOOR, 480)]):
                hit(drum_events, note, t + ft, 78 + k * 6, 24)
        else:
            hit(drum_events, SNARE, t + 384, 92, 22)   # backbeat 4
    else:
        # 3/4 waltz feel: kick 1, snare on 3 (lilting), with tom accents
        # alternating bar-to-bar for variety instead of an identical loop
        hit(drum_events, SNARE, t + 256, 82, 22)
        if end_pos % 2 == 1:
            hit(drum_events, TOM_LO, t + 128, 65, 20)
        end_pos += 1

    if is_prog_bar:
        prog_pos += 1
    else:
        prog_pos = 0

    if i == last_idx:
        hit(drum_events, CRASH, t + 288, 105, 100)
    t += bar_len

# ---------- WRITE FILE ----------
tempo_data = bytearray()
microsec_per_beat = int(60_000_000 / BPM)
tempo_data += write_varlen(0) + bytes([0xFF, 0x51, 0x03]) + microsec_per_beat.to_bytes(3, 'big')
tempo_data += write_varlen(0) + bytes([0xFF, 0x58, 0x04, 3, 2, 24, 8])
tempo_data += write_varlen(0) + bytes([0xFF, 0x2F, 0x00])

# ---------- PICKUP: one quarter-note of keyboard A7 before bar 1, everything else shifts +1 beat ----------
PICKUP = QUARTER

def shift(events, amount):
    return [(tick + amount, typ, n, v) for tick, typ, n, v in events]

def make_note_track_with_bends(note_events, bend_events, program, channel):
    events = [(tick, 'on', n, v) for tick, typ, n, v in note_events if typ == 'on']
    events += [(tick, 'off', n, v) for tick, typ, n, v in note_events if typ == 'off']
    events += [(tick, 'bend', val, None) for tick, typ, val in bend_events]
    events.sort(key=lambda e: (e[0], {'off': 0, 'bend': 1, 'on': 2}[e[1]]))
    data = bytearray()
    data += write_varlen(0) + bytes([0xC0 | channel, program])
    prev = 0
    for e in events:
        tick = e[0]
        delta = max(0, tick - prev)
        prev = max(prev, tick)
        if e[1] == 'on':
            data += write_varlen(delta) + bytes([0x90 | channel, e[2], e[3]])
        elif e[1] == 'off':
            data += write_varlen(delta) + bytes([0x80 | channel, e[2], 0])
        elif e[1] == 'bend':
            v = max(0, min(16383, e[2]))
            lsb = v & 0x7F
            msb = (v >> 7) & 0x7F
            data += write_varlen(delta) + bytes([0xE0 | channel, lsb, msb])
    data += write_varlen(0) + bytes([0xFF, 0x2F, 0x00])
    return data

guitar_events = shift(heavy_wall_of_sound(guitar_events, total_ticks), PICKUP)

guitar_bend_events = [(tick + PICKUP, typ, val) for tick, typ, val in guitar_bend_events]
guitar_track = make_note_track(guitar_events, program=30, channel=0)   # Distortion Guitar
solo_start_tick = bar_starts[20] + PICKUP
solo_end_tick = bar_starts[31] + PICKUP   # start of the 'held' bar - solos stop there

def filter_paired(events, exclude_start, exclude_end):
    """Pair on/off by pitch (stack per pitch) then drop whole notes that overlap
    the excluded range, instead of filtering on/off independently - filtering
    independently can strand an 'on' with no matching 'off' (a stuck note)."""
    on_stack = {}
    paired = []
    for tick, typ, pitch, vel in sorted(events, key=lambda e: (e[0], 0 if e[1] == 'off' else 1)):
        if typ == 'on':
            on_stack.setdefault(pitch, []).append((tick, vel))
        else:
            if on_stack.get(pitch):
                on_tick, vel = on_stack[pitch].pop(0)
                paired.append((on_tick, tick, pitch, vel))
    kept = []
    for on_tick, off_tick, pitch, vel in paired:
        overlaps = on_tick < exclude_end and off_tick > exclude_start
        if not overlaps:
            kept.append((on_tick, 'on', pitch, vel))
            kept.append((off_tick, 'off', pitch, 0))
    return kept

doubled_events = filter_paired(double_guitar_down_octave(guitar_events), solo_start_tick, solo_end_tick)

closing_solo_start = bar_starts[47] + PICKUP
closing_solo_end = bar_starts[52] + PICKUP
doubled_events = filter_paired(
    [(t, ty, n, v) for t, ty, n, v in doubled_events],
    closing_solo_start, closing_solo_end
)

# guitar 2 in the coda's arpeggio section: plays in unison with guitar 1's now-raised
# notes, instead of the generic octave-down doubling (which would otherwise cancel
# out guitar 1's octave raise and leave guitar 2 sounding unchanged)
coda_arp_start = bar_starts[53] + PICKUP
coda_arp_end = bar_starts[57] + PICKUP
doubled_events = filter_paired(
    [(t, ty, n, v) for t, ty, n, v in doubled_events],
    coda_arp_start, coda_arp_end
)
coda_arp_g2 = [(t, ty, n, v) for t, ty, n, v in guitar_events if coda_arp_start <= t < coda_arp_end]
doubled_events += [(t, ty, n, max(20, v - 15) if ty == 'on' else v) for t, ty, n, v in coda_arp_g2]

# guitar 2 in the coda: plays the dance melody alongside guitar 1 for 4 bars, then
# continues it alone for 4 more while guitar 1 solos - exclude the dance portion
# from generic octave-doubling (coda_arp keeps normal doubling, that part is fine)
coda_dance_start = bar_starts[57] + PICKUP
coda_dance_end = bar_starts[64] + BAR44 + PICKUP
doubled_events = filter_paired(
    [(t, ty, n, v) for t, ty, n, v in doubled_events],
    coda_dance_start, coda_dance_end
)
coda_g2_dance = []
_coda_g2_counter = {'n': 0}
for i in range(57, 65):
    bar_start = bar_starts[i]
    idx = _coda_g2_counter['n']
    _coda_g2_counter['n'] += 1
    pattern = [(n + TRANSPOSE, d, legato) for n, d, legato in DANCE_PATTERNS[idx % 3]['D']]
    tt = bar_start
    for pos, (note, d, legato) in enumerate(pattern):
        jitter = 0 if (legato or pos == 0) else random.randint(-4, 4)
        vel = (58 + random.randint(-3, 3)) if legato else (68 + random.randint(-4, 6))
        gap = 0 if legato else 6
        coda_g2_dance.append((tt + jitter, 'on', note, vel))
        coda_g2_dance.append((tt + d - gap, 'off', note, 0))
        tt += d
coda_g2_dance = [(t + PICKUP, ty, n, v) for t, ty, n, v in coda_g2_dance]
doubled_events += coda_g2_dance

# guitar 2 becomes a duet/harmony partner in: pass 1's progression, both D/A7 endings,
# and the non-solo part of the final transposed progression
harmony_ranges = [
    (bar_starts[0] + PICKUP, bar_starts[12] + PICKUP),
    (bar_starts[41] + PICKUP, bar_starts[47] + PICKUP),
]
for lo, hi in harmony_ranges:
    doubled_events = filter_paired([(t, ty, n, v) for t, ty, n, v in doubled_events], lo, hi)

harmony_events = build_lick_guitar2(list(range(0, 12))) + build_lick_guitar2(list(range(41, 47)))
harmony_events = [(t + PICKUP, ty, n, v) for t, ty, n, v in harmony_events]
doubled_events += harmony_events

# final sustained B7: guitar 2 gets the 5th (F#) instead of just doubling the root,
# so the guitars aren't just bare low notes - some harmonic color even before piano enters.
# It's short though - just a bit past the drums' crash decay, shorter than guitar 1 and piano.
final_open_start = bar_starts[52] + PICKUP
final_open_end = final_open_start + 480
doubled_events = filter_paired(
    [(t, ty, n, v) for t, ty, n, v in doubled_events],
    final_open_start, final_open_end
)
doubled_events.append((final_open_start, 'on', 42, 70))   # F#1 - the 5th of B7
doubled_events.append((final_open_start + 480, 'off', 42, 0))

ANCHOR_CHORD_T = {'E': [n + TRANSPOSE for n in ANCHOR_CHORD['D']], 'A2': [n + TRANSPOSE for n in ANCHOR_CHORD['G']],
                   'F#m': [n + TRANSPOSE for n in ANCHOR_CHORD['Em']], 'B7': [n + TRANSPOSE for n in ANCHOR_CHORD['A']]}
ANCHOR_CHORD_ALL = {**ANCHOR_CHORD, **ANCHOR_CHORD_T}

solo_notes_shifted = [(on + PICKUP, off + PICKUP, note, vel) for on, off, note, vel in solo_notes_capture]
closing_solo_shifted = [(on + PICKUP, off + PICKUP, note, vel) for on, off, note, vel in closing_solo_capture]

# guitar 2 during the solo section: mimics whichever soloist is playing, at its own
# (unbumped) register - creating a natural echo/doubling under all three, not just George
anchor_t = solo_start_tick
for i in range(20, 31):
    bar_start = anchor_t
    for on_tick, off_tick, note, vel in solo_notes_shifted:
        if bar_start <= on_tick < bar_start + BAR44:
            doubled_events.append((on_tick, 'on', note, vel))
            doubled_events.append((off_tick, 'off', note, 0))
    anchor_t += BAR44

# same treatment for the closing solo section (bars 62-66)
anchor_t2 = closing_solo_start
for i in range(47, 52):
    bar_start = anchor_t2
    for on_tick, off_tick, note, vel in closing_solo_shifted:
        if bar_start <= on_tick < bar_start + BAR44:
            doubled_events.append((on_tick, 'on', note, vel))
            doubled_events.append((off_tick, 'off', note, 0))
    anchor_t2 += BAR44
doubled_track = make_note_track(doubled_events, program=30, channel=2)

bass_events = shift([(t, typ, n, (min(127, v + 15) if typ == 'on' else 0)) for t, typ, n, v in bass_events], PICKUP)
bass_track = make_note_track(bass_events, program=34, channel=1)   # Electric Bass (pick) - more attack

drum_events = shift(heavy_drums(drum_events), PICKUP)
drum_track = make_note_track(drum_events, program=0, channel=9)

# keyboard (pad) for the main progression chords + the sustained A7/B7 moments, plus the pickup
pickup_chord = [n for n in PICKUP_A7_CHORD]
pickup_events = []
for n in pickup_chord:
    pickup_events.append((0, 'on', n, 80))
    pickup_events.append((PICKUP - 5, 'off', n, 0))
keyboard_events = pickup_events + shift(keyboard_events, PICKUP)
keyboard_events = [(t, ty, n, (min(127, v + 27) if ty == 'on' else v)) for t, ty, n, v in keyboard_events]
keyboard_track = make_note_track(keyboard_events, program=88, channel=3)   # Pad 1 (new age) / warm pad

def chunk(data):
    return b'MTrk' + struct.pack('>I', len(data)) + bytes(data)

header = b'MThd' + struct.pack('>IHHH', 6, 1, 6, TPB)
out = (header + chunk(tempo_data) + chunk(guitar_track) + chunk(doubled_track)
       + chunk(bass_track) + chunk(drum_track) + chunk(keyboard_track))

with open('/mnt/user-data/outputs/DGEmA_arpeggio_FINAL.mid', 'wb') as f:
    f.write(out)

print("Total bars:", len(all_bars), "Total ticks:", total_ticks)
print("Ending ranges:", ending_ranges)
print("Keyboard events:", len(keyboard_events))
