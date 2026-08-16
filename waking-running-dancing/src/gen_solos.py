#!/usr/bin/env python3
"""
Write solos.py with every line generated FROM the chord table.

Two lessons are baked in here.

Writing pitches by hand and checking afterwards produced 24 wrong notes out of
62 on the first attempt. Choosing each pitch from the chord actually sounding
at that position makes the error impossible rather than merely detectable.

And the grid matters: Dancing is in triplets, and its solo was first written on
the 16th grid. Notes at 16th positions 6, 18 and 30 landed at 1.5, 4.5 and 7.5
beats - inside the NEXT chord from the one their pitch was chosen for. Three
lead notes came out wrong. Triplet sections now count in thirds of a beat.
"""

BEAT, S16, TRIP = 480, 120, 160

# 16th positions where a section's guitar ANTICIPATES - it strikes the next
# chord early. A solo note there must be picked from the chord ARRIVING, not
# the one the grid says. Otherwise the solo harmonises the chord the guitar
# has just left, and the push never happens as an ensemble.
ANTICIPATED = {7: 2, 23: 6}          # 16th -> the beat whose chord arrives

TONES = [
    [69, 73, 76, 79],        # 1  A7   A4 C#5 E5 G5
    [74, 78, 69, 81],        # 2  D    D5 F#5 A4 A5
    [76, 68, 71, 64],        # 3  E    E5 G#4 B4 E4
    [71, 74, 78, 69],        # 4  Bm7  B4 D5 F#5 A4
    [69, 73, 76, 79],        # 5  A7
    [71, 74, 78, 69],        # 6  Bm7
    [74, 78, 69, 81],        # 7  D
    [69, 73, 76, 79],        # 8  A7
]
WIDE = [sorted(set(t + [p + 12 for p in t if p + 12 <= 88])) for t in TONES]


def _pick(opts, want, prev):
    """
    Nearest chord tone to `want`, following the CONTOUR first and using prev
    only to break exact ties. Averaging the two pulled every choice toward the
    previous note and collapsed the lines into repeated D5s - correct, and
    completely inert.
    """
    best = min(abs(p - want) for p in opts)
    near = [p for p in opts if abs(p - want) == best]
    if len(near) == 1 or prev is None:
        return near[0]
    return max(near, key=lambda p: abs(p - prev))


def _beat_at(pos, step, anticipate=False):
    beat = int(pos * step // BEAT) % 8
    if anticipate and pos in ANTICIPATED:
        return ANTICIPATED[pos]
    return beat


def shaped(positions, starts, shape, step=S16, table=None, anticipate=False):
    """
    Build a motif that keeps its SHAPE regardless of chord.

    `shape` gives the degree offsets within each group - (0, +2, +1) means
    take a chord tone, then two tones higher, then one back down. Choosing by
    DEGREE rather than by nearest pitch guarantees the figure moves, where the
    nearest-pitch picker kept returning the same note whenever two positions
    of a motif shared a chord.
    """
    table = table or TONES
    out = []
    for gi, base in enumerate(starts):
        for si, off in enumerate(shape):
            pos = positions[gi * len(shape) + si]
            beat = _beat_at(pos, step, anticipate)
            opts = sorted(table[beat])
            i = min(range(len(opts)), key=lambda k: abs(opts[k] - base))
            out.append((pos, opts[max(0, min(len(opts) - 1, i + off))]))
    return out


def line(positions, contour, step=S16, table=None, anticipate=False):
    table = table or TONES
    out, prev = [], None
    for pos, want in zip(positions, contour):
        beat = _beat_at(pos, step, anticipate)
        p = _pick(table[beat], want, prev)
        out.append((pos, p))
        prev = p
    return out


# Running - the original line, with one note added at each anticipation.
#
# The original played at 16ths 2, 4, 6, 10, 12 and 18, 20, 22, 26, 28 - a
# loose, breathing line that sat out where the guitar pushes. Adding 7 and 23
# puts the solo ON both anticipations without disturbing anything else: the
# note at 6 now leads straight into the push a 16th later, so the pair reads
# as a lean into the chord change rather than a single stab.
#
# The added notes are picked from the ARRIVING chord, not the grid's beat.
# At 16th 7 the guitar has already moved to E; a note chosen for beat 2's D
# would harmonise the chord being left and make the push sound like an error.
RUN_POS = [2, 4, 6, 7, 10, 12,  18, 20, 22, 23, 26, 28]
RUN_A = line(RUN_POS, [76, 73, 69, 71, 78, 74,  76, 73, 69, 74, 78, 76],
             anticipate=True)
RUN_B = line(RUN_POS, [81, 79, 76, 76, 78, 69,  73, 76, 79, 78, 78, 69],
             anticipate=True)

# Dancing - on the TRIPLET grid: 3 per beat, so 0,1,2 = beat 1
DAN_POS = [0, 2, 4, 6, 8, 10, 12, 14, 16, 18, 20, 22]
DAN_A = line(DAN_POS, [69, 76, 73, 78, 81, 74, 76, 71, 73, 76, 69, 73], step=TRIP)
DAN_B = line(DAN_POS, [73, 81, 76, 69, 78, 74, 79, 76, 69, 73, 76, 69], step=TRIP)

# Talking - short phrases, real silence between, repeated notes
TALK_POS = [0, 1, 3, 8, 9, 11, 16, 17, 19, 24, 26, 27]
TALK_A = line(TALK_POS, [76, 76, 73, 78, 78, 69, 76, 79, 76, 78, 74, 74])
TALK_B = line(TALK_POS, [69, 73, 69, 74, 78, 74, 79, 76, 73, 69, 76, 69])

# Dreaming - six notes over eight beats, long and wide apart
DREAM_POS = [2, 7, 14, 18, 25, 29]
DREAM_A = line(DREAM_POS, [79, 76, 74, 71, 69, 64])
DREAM_B = line(DREAM_POS, [81, 78, 76, 74, 71, 69])

# Smiling - the joyful one, rises and keeps rising
SMILE_POS = [0, 2, 4, 6, 8, 12, 14, 16, 18, 20, 24, 26, 28, 30]
SMILE_A = line(SMILE_POS, [69, 73, 76, 78, 81, 78, 76, 73, 76, 79, 81, 78, 81, 76])
SMILE_B = line(SMILE_POS, [73, 76, 79, 81, 76, 74, 78, 76, 79, 81, 78, 81, 83, 81])

# Waking - built on a MOTIF, not on isolated notes.
#
# The earlier version was five leaps with no repeating rhythm: notes that fit
# the harmony but formed no shape, so there was nothing to recognise or sing
# back. A melody needs a short figure that RECURS at different pitches - that
# recurrence is what the ear holds on to.
#
# The motif here is three notes: long, short, long - a step up then a fall.
# It appears four times across the phrase, each time starting a step higher
# and then, on the last, falling back to where it began. That final descent
# is what makes it sound finished rather than merely stopped.
#
#   beats 2-3    motif on A     rise to C#, fall to A
#   beats 4-5    motif on C#    rise to E,  fall to C#
#   beats 6-7    motif on E     rise to A,  fall to F#
#   beats 8      the fall alone, landing low
# The contour is written against what each beat can actually PLAY. An earlier
# attempt asked for rises the chord could not supply and the picker returned
# the same note three times, flattening the motif into a monotone.
#
#   beats 2-3   D   -> Bm7   A4  F#5  E5     up a sixth, step down
#   beats 4-5   Bm7 -> A7    D5  A5   G5     same shape, higher
#   beats 6-7   Bm7 -> D     F#5 A5   F#5    same shape, peak
#   beat  8     A7               C#5  A4     the fall alone, landing home
# Each motif must CROSS a chord change, or its three notes sit on one chord
# and the picker has nothing to move between - the third statement came out
# as F#5 three times for exactly that reason.
#   beats 2-3   D    -> E     A4  F#5  E5
#   beats 4-5   Bm7  -> A7    D5  F#5  E5
#   beats 6-7   Bm7  -> D     F#5 A5   F#5
#   beat  8     A7              C#5 A4
# The motif is (0, +2, +1) in chord degrees: a note, two tones up, one back
# down. Written as degrees rather than pitches it keeps its shape on every
# chord - the nearest-pitch picker kept flattening it to a monotone whenever
# two notes of a motif shared a chord.
# The closing note moves from 16th 28 to 29 - a sixteenth later, inside beat
# 8 rather than on its downbeat. Beat 8 is the A chord, so a blue note leaning
# into it now lands on the A too; at 28 the blue note fell into beat 7's D and
# was a semitone above the sounding root. One sixteenth is the whole change,
# and the motif's shape is untouched.
WAKE_POS = [4, 6, 9,  12, 14, 17,  20, 22, 25,  29, 31]
_SHAPE = (0, 2, 1)
# WIDE table: a single octave gives some beats only four notes, so a +2
# degree step ran off the end and returned the same pitch twice.
WAKE_A = shaped(WAKE_POS[:9], [69, 73, 78], _SHAPE, table=WIDE) + line(WAKE_POS[9:], [73, 69])
WAKE_B = shaped(WAKE_POS[:9], [73, 78, 81], _SHAPE, table=WIDE) + line(WAKE_POS[9:], [76, 69])

# Sitting - grown from the Sitting bar of the medley: one long note per beat,
# slower than the wash underneath. Needs the wide table to keep climbing.
SIT_POS = [0, 4, 8, 12, 16, 20, 24, 28]
SIT_A = line(SIT_POS, [76, 81, 83, 85, 81, 83, 85, 83], table=WIDE)
SIT_B = line(SIT_POS, [81, 85, 86, 85, 79, 83, 88, 85], table=WIDE)

src = '''#!/usr/bin/env python3
"""
Solo lines, generated against the chord table.

Every note is a chord tone of the beat it lands on. With a ground this fixed
there is nowhere for a wrong note to resolve to - a passing tone that would be
fine over a moving progression just sits there being wrong, because the same
chord is still underneath it a bar later.

Pairs are (grid position in the phrase, pitch). Dancing counts in TRIPLETS;
everything else counts in 16ths.
"""

BEAT = 480
S16 = BEAT // 4
E8 = BEAT // 2
TRIP = BEAT // 3

TRIPLET_SOLOS = {"3b_triplet"}

RUNNING_A, RUNNING_B = %r, %r
DANCING_A, DANCING_B = %r, %r
TALKING_A, TALKING_B = %r, %r
DREAMING_A, DREAMING_B = %r, %r
SMILING_A, SMILING_B = %r, %r
WAKING_A, WAKING_B = %r, %r
SITTING_A, SITTING_B = %r, %r

SOLOS = {
    "01_chords":  ([RUNNING_A, RUNNING_B], E8 - 30, 84),
    "3b_triplet": ([DANCING_A, DANCING_B], TRIP - 20, 86),
    "3c_travis":  ([TALKING_A, TALKING_B], E8 - 40, 82),
    "3f_sparse":  ([DREAMING_A, DREAMING_B], BEAT + E8, 70),
    "3e_contour": ([SMILING_A, SMILING_B], E8 - 25, 86),
    "00_theme":   ([WAKING_A, WAKING_B], BEAT - 40, 74),
    "3d_cascade": ([SITTING_A, SITTING_B], BEAT - 30, 88),
}


def build(slug, phrase_index, offset):
    """One phrase of solo; phrase_index alternates between the two lines."""
    if slug not in SOLOS:
        return []
    lines, note_len, vel = SOLOS[slug]
    step = TRIP if slug in TRIPLET_SOLOS else S16
    pairs = lines[phrase_index %% len(lines)]
    return [(p, offset + pos * step, note_len, vel) for pos, p in pairs]
''' % (RUN_A, RUN_B, DAN_A, DAN_B, TALK_A, TALK_B, DREAM_A, DREAM_B,
       SMILE_A, SMILE_B, WAKE_A, WAKE_B, SIT_A, SIT_B)

open('solos.py', 'w').write(src)
print("solos.py written cleanly")
