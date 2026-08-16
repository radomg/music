#!/usr/bin/env python3
"""
String expression via pitch bend - vibrato and scoops.

Pitch bend is per CHANNEL, not per note. Anything sharing a channel with
a bending note bends with it, so the melody has to be isolated on its own
channel before any of this is usable.

Values are 14-bit, centre 8192. With the default +/-2 semitone bend range,
one semitone is 4096 units, so one cent is 40.96 units.
"""

import math

CENTRE = 8192


def _units_per_cent(bend_range=2.0):
    return (8192.0 / bend_range) / 100.0


def _ms_per_tick(ppq, bpm):
    return 60000.0 / (ppq * bpm)


def _wave(phase, depth_units, bias):
    """
    bias 1.0 = fully upward: the pitch rests on the note and rises, never
    dropping below it. This is how a string actually behaves - you push it
    sharp, you cannot fret a note and bend it flat. A symmetric sine sounds
    flat for half of every cycle, which on a sustained clean tone reads as
    being out of tune rather than as expression.

    bias 0.0 = symmetric, which is only correct on an ALREADY BENT note,
    where the player can relax the bend below the arrived pitch as well as
    push past it.

    `depth_units` is the TOTAL excursion, not the amplitude: an upward
    vibrato of depth d travels from 0 to +d.
    """
    half = depth_units / 2.0
    up = half * (1.0 - math.cos(phase))          # 0 .. depth, starts at rest
    sym = half * math.sin(phase)                 # -depth/2 .. +depth/2
    return bias * up + (1.0 - bias) * sym


def vibrato(start, length, depth_cents=20.0, rate_hz=5.2, delay_frac=0.35,
            ppq=480, bpm=66, step_ticks=8, bend_range=2.0, release_frac=0.12,
            bias=1.0):
    """
    Delayed vibrato on one note.

    A player does not shake the string the instant it is plucked - the note
    speaks first, then the vibrato blooms. `delay_frac` is how far into the
    note the movement starts, and the depth ramps in over that boundary
    rather than switching on, which is what stops it sounding like an LFO.

    `depth_cents` is the total excursion. Tasteful guitar vibrato is roughly
    15-25 cents in total; past about 35 it stops sounding like a hand.

    Returns [(tick, value), ...] ending back at centre.
    """
    upc = _units_per_cent(bend_range)
    mspt = _ms_per_tick(ppq, bpm)
    amp = depth_cents * upc
    delay = length * delay_frac
    ramp = max(1.0, length * 0.25)          # how long the depth takes to arrive
    rel_start = length * (1.0 - release_frac)

    ev = []
    t = 0
    while t < length:
        if t < delay:
            env = 0.0
        else:
            env = min(1.0, (t - delay) / ramp)
        if t > rel_start:                    # ease back out before the note ends
            env *= max(0.0, (length - t) / (length - rel_start))
        if env > 0.0:
            phase = 2 * math.pi * rate_hz * ((t - delay) * mspt / 1000.0)
            val = CENTRE + int(round(_wave(phase, amp, bias) * env))
            ev.append((start + int(t), max(0, min(16383, val))))
        t += step_ticks
    ev.append((start + length - 2, CENTRE))
    return ev


def slide(start, length, semitones, at, ramp=55, bend_range=2.0,
          ppq=480, bpm=66, step=8, vib_cents=0.0, vib_rate=4.6,
          vib_onset=0.25, vib_bias=0.3):
    """
    Pull-up / pull-down: one struck note bent to a new pitch part-way through.

    This is the real version of a hammer-on or pull-off - the string is never
    re-struck, the pitch just moves, so there is no second attack transient.
    `at` is where the movement begins relative to the note start, `ramp` how
    long it takes. Vibrato can be layered on top and oscillates around the
    ARRIVED pitch, not around centre.

    The channel is returned to centre just after the note releases, so the
    next note-on is in tune.
    """
    upc = _units_per_cent(bend_range)
    mspt = _ms_per_tick(ppq, bpm)
    target = semitones * 100.0 * upc

    ev = [(start, CENTRE)]
    for i in range(1, 13):                      # the movement itself
        f = i / 12.0
        eased = 1.0 - (1.0 - f) ** 2            # settles into pitch
        ev.append((start + int(at + f * ramp),
                   CENTRE + int(round(target * eased))))

    hold = at + ramp
    t = float(hold)
    tail = max(1.0, (length - hold) * vib_onset)
    while t < length - 6:
        val = target
        if vib_cents:
            # on an already-bent note the player can relax the bend as well
            # as push it, so this one is allowed to be partly symmetric
            env = min(1.0, (t - hold) / tail)
            phase = 2 * math.pi * vib_rate * ((t - hold) * mspt / 1000.0)
            val += _wave(phase, vib_cents * upc, vib_bias) * env
        ev.append((start + int(t), CENTRE + int(round(val))))
        t += step
    ev.append((start + length - 3, CENTRE + int(round(target))))
    ev.append((start + length + 4, CENTRE))     # release, before the next note
    return [(t, max(0, min(16383, v))) for t, v in ev]


def scoop(start, cents=-35.0, dur_ticks=45, steps=7, bend_range=2.0):
    """
    Bend up into the note - the finger arrives slightly under the pitch and
    pushes into it. Very short; too long and it reads as an error.
    """
    upc = _units_per_cent(bend_range)
    ev = []
    for i in range(steps + 1):
        f = i / float(steps)
        # ease-out so it settles rather than ramping linearly
        eased = 1.0 - (1.0 - f) ** 2
        val = CENTRE + int(round(cents * upc * (1.0 - eased)))
        ev.append((start + int(f * dur_ticks), max(0, min(16383, val))))
    return ev


def build_bends(notes, plan, span=480, ppq=480, bpm=66, bend_range=2.0,
                slot_bias=120):
    """
    Apply an expression plan to a single melody line.

    `plan` maps beat-slot index -> dict of options, e.g.
        {2: dict(vib=28), 4: dict(vib=32, scoop=-40), 7: dict(vib=22)}

    Slots not in the plan are left alone, which matters: vibrato on every
    note is worse than none at all.

    `slot_bias` shifts the note before the slot is worked out. Melody notes
    often sit late in their beat (on the and, or behind a strum), and an
    anticipated chord sits early - without the bias those land in the
    neighbouring slot and pick up the wrong instruction. 120 suits notes
    that trail their beat; 240 suits parts containing anticipations.
    """
    ev = []
    for p, s, l, v in sorted(notes, key=lambda n: n[1]):
        slot = int((s + slot_bias) // span) % 8
        opt = plan.get(slot)
        if not opt:
            continue
        if opt.get("scoop"):
            ev += scoop(s, cents=opt["scoop"], bend_range=bend_range)
        if opt.get("slide"):
            # a slide replaces the vibrato call: vibrato has to ride on top
            # of the arrived pitch, not be generated separately around centre
            ev += slide(s, l, opt["slide"],
                        at=opt.get("slide_at", span - 25),
                        ramp=opt.get("slide_ramp", 55),
                        vib_cents=opt.get("vib", 0),
                        vib_rate=opt.get("rate", 4.6),
                        ppq=ppq, bpm=bpm, bend_range=bend_range)
        elif opt.get("vib"):
            ev += vibrato(s, l, depth_cents=opt["vib"],
                          rate_hz=opt.get("rate", 5.2),
                          delay_frac=opt.get("delay", 0.35),
                          bias=opt.get("bias", 1.0),
                          ppq=ppq, bpm=bpm, bend_range=bend_range)
    return clean_bends(ev)


def build_chord_bends(notes, plan, span=480, ppq=480, bpm=66, bend_range=2.0,
                      slot_bias=240):
    """
    Whole-chord vibrato.

    Where a melody cannot be separated onto its own channel, the alternative
    is to move every voice together - which is what a player does anyway when
    they shake a held chord. Notes in the same beat are treated as one event,
    using the earliest onset and the latest release, so a strummed chord gets
    a single coherent bend instead of one per string fighting each other.

    Depths here should be roughly half what a single line takes: a whole
    chord moving 30 cents sounds seasick, where one note does not.
    """
    groups = {}
    for p, s, l, v in notes:
        beat = int((s + slot_bias) // span)
        g = groups.setdefault(beat, [s, s + l])
        g[0] = min(g[0], s)
        g[1] = max(g[1], s + l)

    ev = []
    for beat, (start, end) in sorted(groups.items()):
        opt = plan.get(beat % 8)
        if not opt:
            continue
        length = end - start
        if opt.get("scoop"):
            ev += scoop(start, cents=opt["scoop"], bend_range=bend_range)
        if opt.get("vib"):
            ev += vibrato(start, length, depth_cents=opt["vib"],
                          rate_hz=opt.get("rate", 4.6),
                          delay_frac=opt.get("delay", 0.45),
                          bias=opt.get("bias", 1.0),
                          ppq=ppq, bpm=bpm, bend_range=bend_range)
    return clean_bends(ev)


def clean_bends(ev):
    """
    Sort, drop duplicate consecutive values, and guarantee the channel is
    left at centre. Redundant bend events waste bandwidth on hardware and
    can choke slower mobile synths.
    """
    ev = sorted(ev, key=lambda e: e[0])
    out, last = [], None
    for t, v in ev:
        if out and out[-1][0] == t:
            out[-1] = (t, v)
            last = v
            continue
        if v == last:
            continue
        out.append((t, v))
        last = v
    if out and out[-1][1] != CENTRE:
        out.append((out[-1][0] + 2, CENTRE))
    return out
