#!/usr/bin/env python3
"""
Drum kit for the band version.

GM percussion, channel 10. Patterns are written as one string per beat, four
characters to a beat, so they read on the page the way the strum patterns do.

At 66 BPM a 16th is 227ms - slow enough that a busy kit sounds cluttered
rather than driving. These patterns are deliberately sparse and lean on the
ride and hat for motion instead of on subdivision.

Characters:
    K  kick          S  snare         s  ghost snare
    h  closed hat    o  open hat      r  ride
    b  ride bell     x  side stick    .  rest
    1  kick + hat    2  snare + hat   3  kick + ride   4  snare + ride
"""

PPQ = 480
BEAT = PPQ
S16 = PPQ // 4

KICK, SNARE, HAT, OPENHAT, RIDE, BELL, STICK = 36, 38, 42, 46, 51, 53, 37

VOICE = {
    "K": (KICK, 96), "S": (SNARE, 92), "s": (SNARE, 42),
    "h": (HAT, 58), "o": (OPENHAT, 66), "r": (RIDE, 60),
    "b": (BELL, 72), "x": (STICK, 54),
}

COMBO = {"1": ("K", "h"), "2": ("S", "h"), "3": ("K", "r"), "4": ("S", "r")}


def render(pattern, offset=0, beat=BEAT, sixteenth=S16, vel_scale=1.0,
           length=60):
    """pattern: list of 4-char strings, one per beat."""
    out = []
    for i, bar in enumerate(pattern):
        t0 = offset + i * beat
        for k, ch in enumerate(bar):
            if ch == ".":
                continue
            for c in COMBO.get(ch, (ch,)):
                if c not in VOICE:
                    continue
                p, v = VOICE[c]
                out.append((p, t0 + k * sixteenth, length,
                            max(1, min(127, int(round(v * vel_scale))))))
    return out


# ---------------------------------------------------------------- patterns

# Waking - side stick and a soft kick. Barely a kit at all: the theme is
# stated plainly and a backbeat here would answer a question nobody asked.
WAKING = ["K.h.", "..x.", "..h.", "..x.",
          "K.h.", "..x.", "..h.", "..x."]

# Running - a straight backbeat: snare squarely on beats 2, 4, 6 and 8.
# The earlier version put it on the AND of those beats, half a beat late,
# which is a shuffle feel rather than a backbeat and undercut the one section
# meant to drive.
RUNNING = ["1.h.", "2.h.", "1.hh", "2.ho",
           "1.h.", "2.h.", "1.hh", "2.ho"]

# Dancing - THREE characters per beat, not four: this section is in triplets
# and the kit was being rendered on a 16th grid, so its hats landed at 240
# ticks while the guitar played at 160 and 320. Every off-beat hit was 80
# ticks out - audibly flamming against the part it was meant to lock with.
#
# Backbeat on 4 and 8 only, not every even beat: a snare on every second beat
# would flatten the triplet lilt into a march.
DANCING = ["K.h", "s.h", "K.h", "2.h",
           "K.h", "s.h", "K.h", "2.h"]
DANCING_TRIPLET = True

# Talking - backbeat on the ride rather than the hat, so it drives without
# getting bright. The kick still asks and the snare still answers, but they
# now do it on the beat instead of around it.
TALKING = ["3.r.", "4.r.", "3.rr", "4.r.",
           "3.r.", "4.rs", "3.rr", "4.r."]

# Sitting - ride and bell only, no kick, no snare. The section is a wash and
# the kit should be weather rather than pulse.
SITTING = ["b...", "r...", "r...", "r...",
           "b...", "r...", "r...", "r..."]

# Smiling - backbeat too, but light: ghost snares on the offbeats around it
# so it lifts rather than stamps. Open hat carries the phrase into each bar.
SMILING = ["K.h.", "2.h.", "K.hs", "2.ho",
           "K.h.", "2.h.", "K.hh", "2.so"]

# Dreaming - present now, but still mostly air. Kick on the odd bars, side
# stick answering, one open hat per phrase. Deliberately no snare backbeat:
# the section runs on its silences and a backbeat would fill exactly the space
# that makes it work.
DREAMING = ["K...", "..x.", "..r.", "....",
            "K...", "..x.", "..ro", "..x."]
