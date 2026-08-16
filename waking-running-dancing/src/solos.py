#!/usr/bin/env python3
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

RUNNING_A, RUNNING_B = [(2, 76), (4, 74), (6, 69), (7, 71), (10, 76), (12, 74), (18, 76), (20, 74), (22, 69), (23, 74), (26, 78), (28, 76)], [(2, 79), (4, 78), (6, 74), (7, 76), (10, 76), (12, 69), (18, 73), (20, 78), (22, 78), (23, 78), (26, 78), (28, 69)]
DANCING_A, DANCING_B = [(0, 69), (2, 76), (4, 74), (6, 76), (8, 76), (10, 74), (12, 76), (14, 69), (16, 74), (18, 78), (20, 69), (22, 73)], [(0, 73), (2, 79), (4, 74), (6, 68), (8, 76), (10, 74), (12, 79), (14, 76), (16, 69), (18, 74), (20, 78), (22, 69)]
TALKING_A, TALKING_B = [(0, 76), (1, 76), (3, 73), (8, 76), (9, 76), (11, 68), (16, 76), (17, 79), (19, 76), (24, 78), (26, 74), (27, 74)], [(0, 69), (1, 73), (3, 69), (8, 76), (9, 76), (11, 76), (16, 79), (17, 76), (19, 73), (24, 69), (26, 78), (27, 69)]
DREAMING_A, DREAMING_B = [(2, 79), (7, 74), (14, 74), (18, 69), (25, 69), (29, 69)], [(2, 79), (7, 78), (14, 74), (18, 73), (25, 69), (29, 69)]
SMILING_A, SMILING_B = [(0, 69), (2, 73), (4, 78), (6, 78), (8, 76), (12, 78), (14, 74), (16, 73), (18, 76), (20, 78), (24, 81), (26, 78), (28, 79), (30, 76)], [(0, 73), (2, 76), (4, 78), (6, 81), (8, 76), (12, 74), (14, 78), (16, 76), (18, 79), (20, 78), (24, 78), (26, 81), (28, 79), (30, 79)]
WAKING_A, WAKING_B = [(4, 69), (6, 78), (9, 71), (12, 74), (14, 81), (17, 76), (20, 78), (22, 83), (25, 81), (29, 73), (31, 69)], [(4, 74), (6, 81), (9, 76), (12, 78), (14, 83), (17, 81), (20, 81), (22, 86), (25, 86), (29, 76), (31, 69)]
SITTING_A, SITTING_B = [(0, 76), (4, 81), (8, 83), (12, 86), (16, 81), (20, 83), (24, 86), (28, 81)], [(0, 81), (4, 86), (8, 88), (12, 86), (16, 79), (20, 83), (24, 86), (28, 85)]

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
    pairs = lines[phrase_index % len(lines)]
    return [(p, offset + pos * step, note_len, vel) for pos, p in pairs]
