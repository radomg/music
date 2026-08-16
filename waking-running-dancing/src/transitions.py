#!/usr/bin/env python3
"""
Solo transitions between sections.

Four of the six boundaries leave a hole in the solo line: two because the
following section holds its solo back for a late bass entry, two because the
solo starts at bar 2. Ten beats of silence at Waking -> Running is long enough
that the lead reads as having stopped rather than as having paused.

Two devices, used together:

  SUSTAIN  the last note of the outgoing section is extended across the
           boundary. Cheapest and most effective - the line does not stop, it
           thins to one note. The note must be a chord tone of what it lands
           in, so it is picked from the arriving harmony rather than simply
           held.

  PICKUP   two or three notes in the beat before the new entry, leading into
           its first pitch by step. A pickup is what makes an entrance sound
           prepared instead of abrupt, and it is the reason a held note alone
           is not quite enough over a gap this long.

Both are written into the solo track, so they take the solo's patch and sit
in its register.
"""

BEAT = 480
S16 = BEAT // 4
E8 = BEAT // 2

# chord tones per beat of the ground, solo register
TONES = [
    [69, 73, 76, 79], [74, 78, 69, 81], [76, 68, 71, 64], [71, 74, 78, 69],
    [69, 73, 76, 79], [71, 74, 78, 69], [74, 78, 69, 81], [69, 73, 76, 79],
]


def _tone_at(tick, want, section_start=0):
    """Nearest chord tone to `want` for the beat this tick falls in."""
    beat = int((tick - section_start) // BEAT) % 8
    return min(TONES[beat], key=lambda p: abs(p - want))


def sustain(last_note, through_to, section_start=0, vel_drop=10):
    """
    Extend the outgoing section's final note to `through_to`.

    Returns a replacement for that note. The pitch is re-picked against the
    harmony it now covers - a note held into a chord it does not belong to is
    worse than the silence it replaced.
    """
    p, s, l, v = last_note
    held = _tone_at(s, p, section_start)
    return (held, s, max(l, through_to - s), max(1, v - vel_drop))


def pickup(target_pitch, target_tick, section_start=0, count=3,
           vel=70, note_len=None):
    """
    Two or three notes leading into `target_pitch`, arriving just before it.

    The line approaches from below by step, so the entry note is the top of a
    small rise rather than an isolated event. Sits in the beat immediately
    before the target.
    """
    note_len = note_len or (S16 * 2 - 20)
    out = []
    for i in range(count, 0, -1):
        t = target_tick - i * S16 * 2
        if t < 0:
            continue
        want = target_pitch - 2 * i
        out.append((_tone_at(t, want, section_start), t, note_len,
                    max(1, vel - 4 * i)))
    return out
