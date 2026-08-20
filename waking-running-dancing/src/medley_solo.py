#!/usr/bin/env python3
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

LINE = [(2, 69, 2), (4, 74, 2), (6, 78, 10), (16, 79, 2), (18, 81, 2), (20, 78, 2), (22, 74, 10), (32, 73, 3), (34.67, 76, 3), (37.33, 78, 10), (48, 81, 1), (49, 85, 2), (51, 81, 3), (54, 78, 10), (64, 76, 4), (68, 81, 4), (72, 83, 8), (80, 85, 2), (82, 81, 2), (84, 81, 2), (86, 78, 2), (88, 74, 2), (95, 72, 1), (96, 73, 4), (100, 69, 4), (104, 68, 8), (112, 88, 1), (113, 85, 1), (114, 81, 2), (116, 78, 1), (117, 74, 1), (118, 71, 2), (120, 69, 8)]


def build(offset, vel=84):
    """
    Whole medley solo, positioned from the medley's first tick.

    Positions are 16ths, but bar 3 quotes the triplet section and its three
    notes are placed on thirds of a beat instead. Left on the 16th grid they
    played dotted eighths against a guitar in triplets - three against four,
    on top of the bar's own three-in-a-beat, which is where the medley went
    murky.
    """
    out = []
    for pos, p, dur in LINE:
        out.append((p, offset + int(round(pos * S16)), dur * S16 - 25, vel))
    return out
