#!/usr/bin/env python3
"""
Harmonised guitar for Dancing: two lines a third apart, moving together.

The technique is diatonic thirds - the harmony line takes the scale degree two
steps below the lead, so the interval alternates between a major and a minor
third depending on where in the scale it falls. That variation is what makes
it sound like harmony rather than a parallel-transposed copy.

One complication: the ground uses A7, whose G natural is outside A major.
A strict scale third under a G would give a non-chord tone, so the harmoniser
falls back to the nearest chord tone below whenever the scale answer does not
belong to the chord underneath. In practice that happens on the A7 beats only.

Both lines are written to the same rhythm and sent to the same track, so the
result reads as one thicker instrument rather than two players.
"""

BEAT = 480
S16 = BEAT // 4
E8 = BEAT // 2

# A major. The table has to extend BELOW the lowest note any lead reaches:
# it used to start at A4, so a lead note of G#4 fell off the bottom, hit the
# crude pitch-3 fallback and produced an F natural - a note outside the key
# entirely, and the only genuinely sour note the harmoniser ever made.
SCALE = [61, 62, 64, 66, 68, 69, 71, 73, 74, 76, 78, 80, 81, 83, 85, 86, 88]

CHORD_PCS = [
    {9, 1, 4, 7}, {2, 6, 9}, {4, 8, 11}, {11, 2, 6, 9},
    {9, 1, 4, 7}, {11, 2, 6, 9}, {2, 6, 9}, {9, 1, 4, 7},
]


def _clashes(pitch, beat):
    """True if this note sits a semitone from a chord tone of the beat."""
    pcs = CHORD_PCS[beat % 8]
    if pitch % 12 in pcs:
        return False
    return any((pitch % 12 - p) % 12 in (1, 11) for p in pcs)


def third_below(pitch, beat):
    """
    Scale degree two steps below `pitch`.

    The interval is left alone even when the result is not a chord tone. An
    earlier version snapped every note to the nearest chord tone, and the
    "harmony" collapsed onto unisons and fourths - which is not a harmony line
    at all. A diatonic third that passes through a ninth or a sixth for one
    note is exactly what two guitars playing together sound like; forcing
    every note into the chord is what makes it sound like a machine.

    The one real exception is the G natural of A7, which has no diatonic third
    below it in A major. That drops a minor third to E, a chord tone.
    """
    if pitch % 12 == 7:                 # G natural, the flat seventh
        return pitch - 3
    if pitch in SCALE:
        i = SCALE.index(pitch)
        if i >= 2:
            cand = SCALE[i - 2]
            # A sixth or a ninth under the chord is fine - that is what a
            # diatonic third IS in places, and forcing it out collapses the
            # harmony onto unisons. But a delayed note can land a semitone
            # from a chord tone, which is not colour, it is just wrong. Only
            # those get moved, and only to the next scale degree down.
            if _clashes(cand, beat):
                j = SCALE.index(cand)
                if j >= 1 and not _clashes(SCALE[j - 1], beat):
                    return SCALE[j - 1]
            return cand
    return pitch - 3


TRIP = BEAT // 3


def harmonise(lead, delay=4, alternate=None, vel_drop=12):
    """
    Return the harmony line for a lead, note for note.

    `delay` is how far the harmony note trails its lead note. At 4 ticks the
    two fuse into one thicker instrument; at a 16th (120) they stay fused but
    the pair rolls; at an 8th (240) they separate into two players trading.

    `alternate` takes a list of delays cycled note by note, so the offset does
    not become a mechanical tic - a player doubling a line drifts around the
    beat rather than sitting a fixed distance behind it.

    Note that this solo is in TRIPLETS. A straight 8th delay is 1.5 triplets
    and lands between the lead's notes; TRIP (160) sits on the grid instead.
    """
    out = []
    for i, (p, s, l, v) in enumerate(lead):
        d = alternate[i % len(alternate)] if alternate else delay
        # A harmony note must never reach the next lead note. With alternate
        # delays it is easy to overshoot - TRIP*2 is 320 ticks and the lead
        # notes here are 320 apart, so every third harmony landed exactly on
        # the following lead note and harmonised the wrong pitch. Cap at two
        # thirds of the gap so the pair always reads as a pair.
        if i + 1 < len(lead):
            d = min(d, max(20, int((lead[i + 1][1] - s) * 0.66)))
        # Harmonise against the beat the note LANDS on, not the one its lead
        # note came from. With any real delay the harmony can cross a bar or
        # beat line, and a third worked out against the old chord then sounds
        # against the new one - which is how a C# ended up over the D chord.
        beat = int((s + d) // BEAT)
        out.append((third_below(p, beat), s + d, max(60, l - d // 2),
                    max(1, v - vel_drop)))
    return out


def double_stops(notes, positions, step=None, table=None, offset=0):
    """
    Thicken chosen notes into two-note stops, a third or fourth below.

    A single line is the wrong texture for the loudest section in a piece.
    Rock and blues leads play double stops exactly where the band leans -
    on the chord change - and Running's anticipations are precisely that
    moment. One extra note on the push makes the lead arrive with the
    guitar instead of over it.

    `positions` are grid positions (in `step` units) to thicken. The added
    note is picked from the chord ARRIVING at that position, since these
    land on anticipations where the guitar has already moved.
    """
    step = step or (BEAT // 4)
    table = table or CHORD_PCS
    ANTICIPATED = {7: 2, 23: 6}
    out = []
    for p, s, l, v in notes:
        # position WITHIN the phrase. Measured absolutely, only the first
        # phrase ever matched - every later one is offset by a whole phrase
        # and its 16th 7 is 16th 39, 71, 103.
        pos = int(round(((s - offset) % (8 * BEAT)) / float(step)))
        if pos not in positions:
            continue
        beat = ANTICIPATED.get(pos, int(s // BEAT) % 8)
        pcs = table[beat % 8]
        # nearest chord tone a third to a fifth below
        cand = [q for q in range(p - 7, p - 2) if q % 12 in pcs]
        if not cand:
            continue
        out.append((max(cand), s + 6, max(60, l - 10), max(1, v - 14)))
    return out

