#!/usr/bin/env python3
"""
Blue notes for the solo lines.

In A major the blue notes are C natural (flat third), D# / Eb (flat fifth) and
G natural (flat seventh). G is already in the piece - it is the seventh of the
A7 the ground uses - so the two that add anything new are C and D#.

Neither belongs to any chord here, and that is the point: the tension comes
from a note that does not fit, arriving briefly and then resolving up a
semitone into one that does. Used any other way over a ground this fixed they
just sound wrong, because there is no chord change coming to absolve them.

Three rules, all of which matter:

  SHORT      a blue note is an inflection, not a destination. These are a
             16th, against solo notes of an eighth or longer.
  RESOLVED   every one is immediately followed by the chord tone a semitone
             above it. The resolution is what makes it read as blues rather
             than as a mistake.
  SPARING    second repetitions only, and not every phrase. A blue note that
             recurs on schedule stops being a surprise, which was the only
             thing it was for.
"""

BEAT = 480
S16 = BEAT // 4

FLAT_THIRD = 0      # C natural - resolves up to C#
FLAT_FIFTH = 3      # D# - resolves up to E

# which pitch class each blue note leans into
RESOLVES_TO = {0: 1, 3: 4}

# The blue notes of A major are blue RELATIVE TO A: C natural is the flat
# third and D# the flat fifth OF A. They are only idiomatic where the chord
# underneath is an A - there C# is the third and E the fifth, and the flat
# version leaning up into it is the whole gesture.
#
# Anywhere else they are not blue, they are just chromatic:
#   D# over an E chord is the major seventh - a leading tone, not a blue note
#   D# over a D chord is a semitone above the ROOT - simply a clash
#
# Ground: 1 A7  2 D  3 E  4 Bm7  5 A7  6 Bm7  7 D  8 A7
A_BEATS = {0, 4, 7}


def _blue_before(target, lead_ticks=S16, vel_drop=8, beat=None):
    """
    A blue note a semitone below `target`, immediately preceding it.

    Only makes one where the target is a pitch a blue note actually leans
    into: C# (the major third) and E (the fifth). Anywhere else there is no
    blues idiom to invoke and the note would simply be out of key.
    """
    p, s, l, v = target
    if p % 12 not in RESOLVES_TO.values():
        return None
    if s < lead_ticks:
        return None
    # Test the beat the BLUE NOTE lands in, not the beat of its target. The
    # note is placed a 16th early, so a target on the downbeat of an A chord
    # puts its blue note in the previous beat - and in Waking that was a D
    # chord, giving a D# a semitone above the sounding root. The target was
    # in the right place and the blue note was not.
    if beat is not None and int((s - lead_ticks) // BEAT) % 8 not in A_BEATS:
        return None
    return (p - 1, s - lead_ticks, lead_ticks - 12, max(1, v - vel_drop))


def decorate(notes, phrase_len=8 * BEAT, phrases=(0, 1, 2, 3), max_per_phrase=3,
             offset=0):
    """
    Add blue notes to the given phrases of a solo line.

    `phrases` are indices. Restricting to the later statements keeps the first
    plain so there is something to be a departure from - but where a section
    is long and the solo sparse, using every phrase is the difference between
    a colour and a rarity nobody notices.
    """
    out = list(notes)
    added = {}
    for n in sorted(notes, key=lambda x: x[1]):
        ph = int((n[1] - offset) // phrase_len)
        if ph not in phrases:
            continue
        if added.get(ph, 0) >= max_per_phrase:
            continue
        # do not crowd: leave room before the target for the blue note itself
        if any(abs(m[1] - (n[1] - S16)) < S16 for m in notes if m is not n):
            continue
        b = _blue_before(n, beat=int(n[1] // BEAT))
        # (the beat test inside uses the blue note's own landing position)
        if b:
            out.append(b)
            added[ph] = added.get(ph, 0) + 1
    return sorted(out, key=lambda x: x[1])
