#!/usr/bin/env python3
"""
Vocal line for Waking.

The guitar states the theme in even quarters. This runs against it in dotted
quarters and eighths - 1.5 + 0.5, four pairs to the phrase - so the long notes
sit across the bar and the short ones land on the AND of the even beats, in
the gaps the guitar leaves. Same harmony, different rhythm entirely.

Sung range, roughly A3 to E5. Chosen over the guitar's own register so the
line reads as a voice rather than another string.

Every pitch is a chord tone of the beat it lands on. The long notes carry the
harmony; the short ones are the ones that can move.
"""

BEAT = 480
E8 = BEAT // 2
DOTTED = BEAT + E8

A3, B3, C4s, D4, E4, F4s, G4, A4, B4, C5s, D5, E5 = (
    57, 59, 61, 62, 64, 66, 67, 69, 71, 73, 74, 76)

# chord tones per beat of the ground, in the vocal register
TONES = [
    [69, 73, 64, 67],        # 1  A7   A4 C#5 E4 G4
    [66, 69, 62, 74],        # 2  D    F#4 A4 D4 D5
    [64, 68, 71, 76],        # 3  E    E4 G#4 B4 E5
    [71, 62, 66, 69],        # 4  Bm7  B4 D4 F#4 A4
    [69, 73, 64, 67],        # 5  A7
    [71, 62, 66, 69],        # 6  Bm7
    [66, 69, 62, 74],        # 7  D
    [69, 73, 64, 67],        # 8  A7
]


def _tone(tick, want):
    """Nearest chord tone to `want` for the beat this tick falls in."""
    beat = int(tick // BEAT) % 8
    return min(TONES[beat], key=lambda p: abs(p - want))


def _phrase(contour, offset, vel_long, vel_short):
    """
    contour: eight target pitches, alternating long and short.
    Returns (pitch, start, length, velocity).
    """
    out, t, i = [], 0, 0
    while t < 8 * BEAT and i < len(contour):
        long_note = (i % 2 == 0)
        dur = DOTTED if long_note else E8
        p = _tone(t, contour[i])
        out.append((p, offset + t,
                    dur - (40 if long_note else 15),
                    vel_long if long_note else vel_short))
        t += dur
        i += 1
    return out


# Four phrases, so the line develops rather than repeating. The long notes
# stay in a narrow band; the short ones do the moving.
PHRASES = [
    [69, 66, 64, 62, 69, 66, 69, 73],      # settled, mostly low
    [73, 69, 68, 66, 73, 71, 74, 69],      # lifts into the second half
    [76, 74, 71, 69, 73, 69, 66, 64],      # highest, then falls away
    [69, 66, 64, 62, 69, 62, 66, 69],      # returns to where it began
]


def build(phrase_index, offset, vel_long=78, vel_short=62):
    return _phrase(PHRASES[phrase_index % len(PHRASES)], offset,
                   vel_long, vel_short)
