#!/usr/bin/env python3
"""
Groove engine - post-processes a note list to add feel.

Four independent layers, all optional:
    swing      delays off-beat eighths
    accents    velocity shaped by position in the bar
    push       named slots anticipated by a 16th
    humanize   small deterministic timing/velocity jitter

Notes are (pitch, start, length, velocity) tuples throughout.
"""

import random

PPQ   = 480
BEAT  = PPQ
E8TH  = PPQ // 2
S16TH = PPQ // 4


# ------------------------------------------------------------------ swing

def swing(notes, amount=0.18, grid=E8TH, group_window=0):
    """
    Delay every off-grid subdivision. amount 0.0 = straight,
    0.33 = full triplet swing. 0.15-0.20 is a light shuffle.

    `group_window` clusters nearby onsets and decides the delay from the
    FIRST onset of each cluster, applying it to the whole cluster. Without
    it, a strum straddling the subdivision has only the one string that sits
    exactly on it delayed, which shunts that string past its neighbour and
    reverses part of the sweep. The hand swings, not the individual strings.
    """
    push = int(round(amount * grid))
    if group_window <= 0:
        out = []
        for p, s, l, v in notes:
            if grid - 4 <= (s % (grid * 2)) <= grid + 4:
                out.append((p, s + push, max(30, l - push), v))
            else:
                out.append((p, s, l, v))
        return out

    onsets = sorted({n[1] for n in notes})
    delay, prev, cur = {}, None, 0
    for t in onsets:
        if prev is None or t - prev > group_window:
            cur = push if (grid - 4 <= (t % (grid * 2)) <= grid + 4) else 0
        delay[t] = cur
        prev = t
    return [(p, s + delay[s], max(30, l - delay[s]), v) for p, s, l, v in notes]


# ---------------------------------------------------------------- accents

# velocity multiplier by 16th position within a bar (16 slots)
ACCENT_BAR = [
    1.00, 0.78, 0.86, 0.80,   # beat 1
    0.92, 0.78, 0.88, 0.82,   # beat 2
    0.97, 0.78, 0.86, 0.80,   # beat 3
    0.90, 0.80, 0.94, 0.86,   # beat 4  (lift into the next downbeat)
]


def accent(notes, depth=1.0, bar_ticks=4 * BEAT):
    """Shape velocity by where the note falls in the bar."""
    out = []
    for p, s, l, v in notes:
        idx = int((s % bar_ticks) / S16TH) % len(ACCENT_BAR)
        mult = 1.0 + (ACCENT_BAR[idx] - 1.0) * depth
        out.append((p, s, l, max(1, min(127, int(round(v * mult))))))
    return out


# ------------------------------------------------------------------ push

def push_slots(notes, slots, bar_ticks=4 * BEAT, amount=S16TH, span=BEAT):
    """
    Anticipate notes landing in the given beat slots by `amount` ticks.
    slots are indices into the full riff (0-7).
    """
    sl = set(slots)
    out = []
    for p, s, l, v in notes:
        i = int(s // span)
        if i in sl:
            ns = max(0, s - amount)
            out.append((p, ns, l + (s - ns), min(127, v + 6)))
        else:
            out.append((p, s, l, v))
    return out


# -------------------------------------------------------------- humanize

def humanize(notes, seed=7, time_jitter=7, vel_jitter=6, group_window=0):
    """
    Deterministic micro-variation. Same seed -> same feel every build.

    Timing jitter is applied PER ONSET, not per note: everything starting
    on the same tick moves together, and note length is preserved. A real
    player pushes or drags a whole beat, not individual strings - and it
    means built-in legato overlaps survive the process intact.

    `group_window` extends that to onsets that are merely CLOSE rather than
    identical, which matters for strums. The strings in one stroke are
    deliberately 11-16 ticks apart; jittering each independently by +/-5
    reorders them, and a downstroke that arrives high-string-first is not a
    downstroke any more. Set this wider than the strum spread so the whole
    stroke moves as one hand.
    """
    rng = random.Random(seed)
    onsets = sorted({n[1] for n in notes})
    shift = {}
    if group_window > 0:
        # Clustered on the GAP from the previous onset rather than distance
        # from a group anchor: with an anchor, a stroke that begins close
        # behind the previous one gets split across two shift groups and its
        # strings scatter. Strokes are internally 8-16 ticks apart and are
        # separated from each other by a whole subdivision, so the gap is the
        # reliable boundary.
        prev = None
        cur = 0
        for t in onsets:
            if prev is None or t - prev > group_window:
                cur = rng.randint(-time_jitter, time_jitter) if time_jitter else 0
            shift[t] = cur
            prev = t
    else:
        for t in onsets:
            shift[t] = rng.randint(-time_jitter, time_jitter) if time_jitter else 0
    out = []
    for p, s, l, v in notes:
        ns = max(0, s + shift[s])
        dv = rng.randint(-vel_jitter, vel_jitter)
        out.append((p, ns, l, max(1, min(127, v + dv))))
    return out


# ----------------------------------------------------------- ghost notes

def ghosts(notes, positions, pitch, bar_ticks=4 * BEAT, bars=2,
           offset=0, vel=32, length=70):
    """
    Palm-muted filler. positions are 16th indices within a bar.
    These sit under the riff and are what actually makes it breathe.
    """
    out = list(notes)
    for b in range(bars):
        for pos in positions:
            t = offset + b * bar_ticks + pos * S16TH
            out.append((pitch, t, length, vel))
    return out


def slot_accent(notes, pattern, span=BEAT, depth=1.0):
    """
    Per-beat accent map across the riff. `pattern` is one multiplier per
    beat slot and cycles. Unlike ACCENT_BAR this follows the phrase rather
    than the bar, so the shape survives however the riff is subdivided.
    """
    out = []
    for p, s, l, v in notes:
        idx = int(s // span) % len(pattern)
        mult = 1.0 + (pattern[idx] - 1.0) * depth
        out.append((p, s, l, max(1, min(127, int(round(v * mult))))))
    return out


def voice_accent(notes, window=45, top=1.10, bottom=0.92, inner=0.88):
    """
    Weight voices inside each chord or dyad: melody on top projects,
    inner voices sit back, the lowest note keeps enough weight to anchor.
    Notes starting within `window` ticks count as one attack, which is what
    lets this work on strummed chords where the voices are deliberately
    spread.
    """
    idx = sorted(range(len(notes)), key=lambda i: notes[i][1])
    groups, cur = [], [idx[0]] if idx else []
    for a, b in zip(idx, idx[1:]):
        if notes[b][1] - notes[cur[0]][1] <= window:
            cur.append(b)
        else:
            groups.append(cur)
            cur = [b]
    if cur:
        groups.append(cur)

    out = list(notes)
    for grp in groups:
        if len(grp) < 2:
            continue
        by_pitch = sorted(grp, key=lambda i: notes[i][0])
        for rank, i in enumerate(by_pitch):
            if i == by_pitch[-1]:
                m = top
            elif i == by_pitch[0]:
                m = bottom
            else:
                m = inner
            p, s, l, v = out[i]
            out[i] = (p, s, l, max(1, min(127, int(round(v * m)))))
    return out


def pass_dynamics(notes, bar_ticks, gains=(1.0, 1.06)):
    """
    Slightly different weight on each repeat of the phrase so a looped
    section does not sound copy-pasted.
    """
    out = []
    for p, s, l, v in notes:
        g = gains[int(s // bar_ticks) % len(gains)]
        out.append((p, s, l, max(1, min(127, int(round(v * g))))))
    return out


def damp_to_chord(notes, chord_pcs, beat=BEAT, floor=100, gap=12):
    """
    Let a note ring into the next beat only if it belongs to that chord.

    This is what a hand does without thinking: common tones are left to ring
    across a change and everything else is stopped. Written out as fixed note
    lengths it has to be enforced, otherwise a long ring turns the harmony
    into whatever the previous chord was - a third held over a change can
    replace the chord underneath it entirely.

    `chord_pcs` is one set of pitch classes per beat, cycling.
    """
    out = []
    n = len(chord_pcs)
    for p, s, l, v in notes:
        end = s + l
        first = int(s // beat)
        b = first + 1
        while b * beat < end:
            if (p % 12) not in chord_pcs[b % n]:
                end = b * beat - gap
                break
            b += 1
        out.append((p, s, max(floor, end - s), v))
    return out


# ------------------------------------------------------------- sanitize

def sanitize(notes, min_gap=6):
    """
    After all the shifting, make sure no two identical pitches overlap.
    Trims the earlier note rather than dropping anything.
    """
    by = {}
    for n in notes:
        by.setdefault(n[0], []).append(list(n))
    out = []
    for p, group in by.items():
        group.sort(key=lambda n: n[1])
        drop = set()
        for i, (a, b) in enumerate(zip(group, group[1:])):
            if a[1] + a[2] > b[1] - min_gap:
                room = b[1] - min_gap - a[1]
                if room < 20:
                    # Too close to separate by trimming. The old code clamped
                    # to a 30-tick floor and left the overlap in place, which
                    # is a stuck note on that pitch. A note under 20 ticks is
                    # a few milliseconds and inaudible, so the earlier one is
                    # dropped instead of being kept at a length that collides.
                    drop.add(i)
                else:
                    a[2] = room
        out.extend(tuple(n) for i, n in enumerate(group) if i not in drop)
    out.sort(key=lambda n: (n[1], n[0]))
    return out
