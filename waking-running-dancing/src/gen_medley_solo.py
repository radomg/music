#!/usr/bin/env python3
"""
One continuous solo across the whole medley.

The medley changes texture every bar; a solo that changed with it would just
be seven fragments. This is the opposite - one line that runs straight
through, and it is what makes the eight bars read as a single passage rather
than a sequence of quotations. It is the only place in the piece where any
voice ignores the section boundaries.

The medley alternates halves of the ground, so bar 1 sits over beats 1-4,
bar 2 over beats 5-8, and so on. The chord table has to follow that.
"""
BEAT, S16 = 480, 120
# Two octaves of each chord, so a rising contour has somewhere to go. With one
# octave the line kept hitting the ceiling and repeating the same G5.
def _oct(base):
    return sorted(set(base + [p + 12 for p in base if p + 12 <= 86]))

TONES = [_oct(t) for t in (
    [69, 73, 76, 79], [74, 78, 69, 81], [76, 68, 71, 64], [71, 74, 78, 69],
    [69, 73, 76, 79], [71, 74, 78, 69], [74, 78, 69, 81], [69, 73, 76, 79],
)]

def tone(pos, want, prev=None):
    """pos is a 16th index across the whole 8-bar medley."""
    bar = pos // 16
    beat_in_bar = (pos % 16) // 4
    ground_beat = (bar % 2) * 4 + beat_in_bar
    opts = TONES[ground_beat]
    best = min(abs(p - want) for p in opts)
    near = [p for p in opts if abs(p - want) == best]
    if len(near) == 1 or prev is None:
        return near[0]
    return max(near, key=lambda p: abs(p - prev))

# Rises across the first five bars, peaks over Sitting, then descends to land
# on A at the very end. Density thins toward the close so the A9 has air.
POS = [
    2, 4, 6,            # bar 1  Waking
    16, 18, 20, 22,     # bar 2  Running
    32, 35, 38,         # bar 3  Dancing
    48, 49, 51, 54,     # bar 4  Talking
    64, 68, 72,         # bar 5  Sitting
    80, 82, 84, 86, 88, # bar 6  Smiling
    96, 100, 104,       # bar 7  Dreaming
    112, 114, 117, 120, # bar 8  Waking - the motif, then the landing
]
CONTOUR = [
    69, 73, 76,
    78, 81, 79, 76,
    73, 76, 79,
    81, 84, 81, 78,
    76, 80, 83,
    85, 83, 80, 78, 76,
    74, 71, 69,
    69, 78, 76, 69,     # the Waking motif: up a sixth, part-way back, home
]
DUR = [
    2, 2, 2,
    2, 2, 2, 2,
    3, 3, 3,
    1, 2, 3, 2,
    4, 4, 4,
    2, 2, 2, 2, 2,
    4, 4, 4,
    2, 3, 3, 8,
]

line, prev = [], None
for pos, want, dur in zip(POS, CONTOUR, DUR):
    p = tone(pos, want, prev)
    line.append((pos, p, dur))
    prev = p

# Blue notes in the last two bars only.
#
# The medley is a summary, so a blue note early in it would colour a bar that
# is meant to be a quotation of a section heard plainly minutes ago. Held to
# the end, they do the opposite job: the line has climbed to C#6 and is coming
# home, and a flat third and flat fifth on the way down put a shadow over the
# arrival. Each is a 16th and resolves up a semitone, same rule as everywhere
# else - the tension only works because it is immediately answered.
BLUE_RESOLVES = {1: 0, 4: 3}          # C# <- C natural,  E <- D#
blue = []
for pos, p, dur in line:
    if pos < 96:                      # bars 7 and 8 only
        continue
    flat = BLUE_RESOLVES.get(p % 12)
    if flat is None:
        continue
    if any(abs(q - (pos - 1)) < 1 for q, _p, _d in line):
        continue
    blue.append((pos - 1, p - 1, 1))

# One placed by hand. The automatic rule finds only the C natural before the
# C#5 in bar 7, because the closing motif - A4 G5 D5 A4 - contains no E for a
# flat fifth to lean into. Rather than bend the motif to suit the device, a
# D#-E pair is dropped into the gap the motif already leaves between its
# second and third notes. It shadows the descent without displacing anything.
blue.append((115, 75, 1))             # D#5, the flat fifth
blue.append((116, 76, 2))             # resolving up to E5
line = sorted(line + blue)

src = '''#!/usr/bin/env python3
"""
The medley solo: one continuous line across all eight bars.

The last bar closes with the WAKING motif - the same figure the opening
section's solo is built from, up a large interval and part-way back down.
Ending on the piece's own motif rather than on three unrelated notes makes
the medley resolve to something the ear has already learned, which is the
whole reason the theme returns there at all.

The medley changes texture every bar. A solo that changed with it would be
seven fragments; this runs straight through and is what makes the passage read
as one thing rather than a sequence of quotations. It is the only voice in the
piece that ignores the section boundaries.

Generated against the medley's own chord table - the medley alternates halves
of the ground, so bar 1 sits over beats 1-4 and bar 2 over beats 5-8, and a
line written against the plain 8-beat table would be wrong in every even bar.

Entries are (16th index across the medley, pitch, length in 16ths).
"""

BEAT = 480
S16 = BEAT // 4

LINE = %r


def build(offset, vel=84):
    """Whole medley solo, positioned from the medley's first tick."""
    out = []
    for pos, p, dur in LINE:
        out.append((p, offset + pos * S16, dur * S16 - 25, vel))
    return out
''' % (line,)
open('medley_solo.py','w').write(src)
print('medley_solo.py written')
