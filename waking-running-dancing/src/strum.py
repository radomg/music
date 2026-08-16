#!/usr/bin/env python3
"""
Rhythm guitar strumming.

What separates a real rhythm part from repeated block chords is the picking
hand. It never stops moving: it travels down on every on-16th and up on every
off-16th whether or not it touches the strings. So the direction of any given
stroke is decided by WHERE it falls in the bar, not by choice - and the holes
in a pattern are strokes where the hand missed the strings deliberately.

Three consequences modelled here:
  * downstrokes sweep low string to high, upstrokes sweep high to low
  * upstrokes usually catch only the top few strings, and are quieter
  * the gaps are not silence - they are muted strokes, the percussive chick
    that carries the pulse between chords

Pattern characters, one per 16th:
    D  accented downstroke, all voices
    d  lighter downstroke
    U  upstroke, top voices only
    u  lighter upstroke
    x  muted stroke (very quiet, very short)
    >  anticipation: strike the NEXT chord here instead
    .  hand passes, strings untouched
"""

S16TH_DEFAULT = 120

DOWN, UP = 1, -1


def stroke(voices, t, direction, spread, vel, length, voice_count=None):
    """
    One pass of the pick across the strings.

    `spread` is the time between adjacent strings. A downstroke starts at the
    lowest voice; an upstroke starts at the highest. Upstrokes are normally
    faster and narrower - the hand is on its way back and only clips the top.
    """
    vs = sorted(voices)
    if direction == UP:
        vs = list(reversed(vs))
    if voice_count:
        vs = vs[:voice_count]
    out = []
    for j, p in enumerate(vs):
        # first string contacted speaks loudest, the rest fall away slightly
        v = int(round(vel * (1.0 - 0.055 * j)))
        st = t + j * spread
        out.append((p, st, max(55, length - j * spread), max(1, min(127, v))))
    return out


def validate(pattern):
    """
    The hand's direction is not a free choice - it is wherever the hand is.
    On-16ths are downstrokes, off-16ths upstrokes. A pattern asking for an
    upstroke on an on-16th describes a hand that teleported, and it will
    render as a chord sweeping the wrong way. Caught here rather than left
    to be heard.
    """
    bad = []
    for i, bar in enumerate(pattern):
        for k, ch in enumerate(bar):
            if ch in "Dd" and k % 2 == 1:
                bad.append("beat %d pos %d: '%s' is a downstroke on an off-16th"
                           % (i + 1, k, ch))
            if ch in "Uu" and k % 2 == 0:
                bad.append("beat %d pos %d: '%s' is an upstroke on an on-16th"
                           % (i + 1, k, ch))
    if bad:
        raise ValueError("strum pattern contradicts hand direction:\n  "
                         + "\n  ".join(bad))
    return True


def build(pattern, chords, beat=480, sixteenth=S16TH_DEFAULT, offset=0,
          down_spread=16, up_spread=11, mute_spread=8,
          vel=None, ring_final=True):
    """
    Render a strum pattern.

    `pattern` is one 4-character string per beat; `chords` is the voice list
    for each beat. Both must be the same length.
    """
    validate(pattern)
    if vel is None:
        vel = dict(D=96, d=76, U=72, u=60, x=30, gt=92)
    notes = []
    n = len(pattern)

    for i, bar in enumerate(pattern):
        t0 = offset + i * beat
        voices = chords[i]
        for k, ch in enumerate(bar):
            if ch == ".":
                continue
            t = t0 + k * sixteenth
            # direction is fixed by position, not by the character: on-16ths
            # are downstrokes because that is where the hand happens to be
            direction = DOWN if k % 2 == 0 else UP
            if ch == "x":
                notes += stroke(voices, t, direction, mute_spread,
                                vel["x"], 55)
            elif ch == ">":
                # anticipation - the next chord arrives early, on the way up
                nxt = chords[(i + 1) % n]
                notes += stroke(nxt, t, UP, up_spread, vel["gt"],
                                sixteenth * 3)
            elif ch in "Dd":
                last = (i == n - 1) and ring_final
                length = beat * 2 if last else beat - sixteenth
                notes += stroke(voices, t, DOWN, down_spread,
                                vel[ch], length)
            elif ch in "Uu":
                notes += stroke(voices, t, UP, up_spread, vel[ch],
                                sixteenth * 2, voice_count=2)
    return notes
