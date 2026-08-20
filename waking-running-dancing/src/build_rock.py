#!/usr/bin/env python3
"""
Theme and fingerpicked elaborations, 66 BPM.

Theme, one dyad per beat, 8 beats:
    (A3,C#4) (A3,D4) (B3,E4) (B3,D4) (A3,E4) (B3,D4) (A3,D4) (A3,C#4)
Key: A major. Harmony: A - D - E - Bm - A - Bm - D - A  (I IV V ii I ii IV I)

The sequence opens with the theme stated plainly, then elaborates.
Sections that need weight underneath get a second track on its own
channel with a bass patch; the rest stay solo guitar, so the bass
entering and leaving is part of the arrangement.

Standard library only.
"""

import struct
import os
import groove as G
import expression as X
import strum as S
import drums as DR
import solos as SO
import vocal as VO
import medley_solo as MS
import harmony as HA
import blue as BL
import transitions as TR

# ---------------------------------------------------------------- settings

PPQ        = 480
BEAT       = PPQ
E8TH       = PPQ // 2
TRIP       = PPQ // 3
S16TH      = PPQ // 4
TEMPO_BPM  = 84

GTR_PROGRAM  = 30          # 25 Steel, 24 Nylon, 27 Clean Electric
BASS_PROGRAM = 33          # 33 Fingered Bass, 32 Acoustic Bass
GTR_CH       = 0           # melody - carries all pitch bend
LOW_CH       = 2           # lower guitar voice, kept off ch0 so it does NOT bend
HIGH_CH      = 3           # high E string, its own track so it can take its own patch
VOCAL_CH     = 6           # the sung line, own track so it can take a voice
VOCAL_PROGRAM = 53         # 53 Voice Aahs. 54 Voice Oohs, 52 Choir Aahs
SOLO_CH      = 5           # lead line, own track and patch
SOLO_PROGRAM = 29          # 26 Jazz Guitar. 24 nylon / 56 trumpet also work
DRUM_CH      = 9           # GM percussion is channel 10, zero-indexed as 9
BELL_CH      = 7
BELL_PROGRAM = 14          # 14 Tubular Bells
GLOCK_CH     = 8
GLOCK_PROGRAM = 9          # 9 Glockenspiel
DRONE_CH     = 4           # the cascade drone - own track again, it wants a
DRONE_PROGRAM = 30         # different patch from the picked parts entirely
HIGH_PROGRAM = 27          # change freely - this voice is meant to be re-voiced
BASS_CH      = 1
BEND_RANGE   = 2.0         # semitones; must match the synth's setting

REPEATS    = 4     # phrases per section
SWING_ON   = True
# Pitch bend is OFF by default. It only renders correctly if the synth honours
# both the bend messages and the declared +/-2 semitone range, and if it keeps
# the tracks on separate channels. When any of that fails the result is not a
# missing effect, it is a detuned part - so the safe build is the default and
# the expressive one is opt-in.
USE_BEND   = False
ADD_UPPER_VOICE = True    # extra top voice on the repeat of each phrase
STRUM      = 18            # ticks between voices in a strum (~34ms at 66 BPM)

OUTDIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out_rock")

# ---------------------------------------------------------------- pitches

E1, A1, B1, C2s, D2, E2, F2s, G2s, A2, B2, D3, E3 = 28, 33, 35, 37, 38, 40, 42, 44, 45, 47, 50, 52
A3, B3 = 57, 59
C4s, D4, E4, F4s, G4s, A4 = 61, 62, 64, 66, 68, 69
D5 = 74

RIFF  = [(A3, C4s), (A3, D4), (B3, E4), (B3, D4),
         (A3, E4),  (B3, D4), (A3, D4), (A3, C4s)]
# Third voice completing each dyad into a triad. Beat 3 takes G# and not G
# natural: the riff is A B C# D E, which is A major, and the chord over (B,E)
# is therefore E major - the V - not E minor. A G natural here is the one note
# that would drag the whole piece into D major / A mixolydian.
THIRD = [E4, F4s, G4s, F4s, C4s, F4s, F4s, E4]

# chord roots per beat: A - D - E - Bm - A - Bm - D - A
ROOT  = [A1, D2, E2, B1, A1, B1, D2, A1]
FIFTH = [E2, A2, B2, F2s, E2, F2s, A2, E2]

BAR = len(RIFF) * BEAT

# Pitch classes of each beat's chord, sevenths included so the added upper
# voice counts as a chord tone rather than something to damp.
#            A7          D         E        Bm7
_A7 = {9, 1, 4, 7}; _D = {2, 6, 9}; _E = {4, 8, 11}; _Bm7 = {11, 2, 6, 9}
CHORD_PCS = [_A7, _D, _E, _Bm7, _A7, _Bm7, _D, _A7]

# ---------------------------------------------------------------- accents
# One multiplier per beat slot, following the 8-beat phrase.
# Slot:            1     2     3     4     5     6     7     8
# Chord:           A     D     E    Bm     A    Bm     D     A

# Theme: strong downbeat, secondary stress at slot 5 where the harmony
# returns to A, and a taper on the last beat so the phrase closes rather
# than just stopping.
ACC_THEME  = [1.00, 0.80, 0.93, 0.85, 0.97, 0.83, 0.90, 0.76]

# Chords: same skeleton, but slots 3 and 7 are lifted because those are
# the anticipated strums - an early chord that arrives quietly sounds like
# a mistake, so the push and the accent have to agree. They are held just
# under the downbeat: push_slots already adds its own velocity bonus, and
# left at 1.00 here the anticipations end up louder than beat 1.
ACC_CHORDS = [1.00, 0.79, 0.93, 0.84, 0.95, 0.81, 0.94, 0.86]


# ---------------------------------------------------------------- midi io

def vlq(n):
    out = bytearray([n & 0x7F])
    n >>= 7
    while n:
        out.insert(0, (n & 0x7F) | 0x80)
        n >>= 7
    return bytes(out)


def track_chunk(events):
    events = sorted(events, key=lambda e: (e[0], e[1]))
    data = bytearray()
    prev = 0
    for tick, _o, payload in events:
        data += vlq(tick - prev) + payload
        prev = tick
    data += vlq(0) + b"\xFF\x2F\x00"
    return b"MTrk" + struct.pack(">I", len(data)) + bytes(data)


def meta_track(name, bpm):
    us = int(round(60_000_000 / bpm))
    nm = name.encode("ascii", "replace")
    return track_chunk([
        (0, 0, b"\xFF\x03" + vlq(len(nm)) + nm),
        (0, 1, b"\xFF\x58\x04" + bytes([4, 2, 24, 8])),
        (0, 2, b"\xFF\x51\x03" + us.to_bytes(3, "big")),
    ])


def bend_range_events(channel, semitones=2):
    """
    RPN 0,0 - pitch bend sensitivity.

    Without this a file only HOPES the synth defaults to the General MIDI
    +/-2 semitones. Plenty of mobile synths and SoundFonts default to +/-12
    instead, which renders an intended 1-semitone bend as 6 semitones - the
    part is then wildly out of tune while the note data is perfectly correct.
    Declaring it costs six events and removes the guess.
    """
    cc = 0xB0 | channel
    return [
        (0, 0, bytes([cc, 101, 0])),        # RPN MSB = 0
        (0, 0, bytes([cc, 100, 0])),        # RPN LSB = 0  -> bend sensitivity
        (0, 0, bytes([cc, 6, semitones])),  # data entry MSB = semitones
        (0, 0, bytes([cc, 38, 0])),         # data entry LSB = cents
        (0, 0, bytes([cc, 101, 127])),      # null RPN so nothing else edits it
        (0, 0, bytes([cc, 100, 127])),
    ]


def notes_to_track(notes, name, program, channel, bends=None):
    ev = []
    nm = name.encode("ascii", "replace")
    ev.append((0, 0, b"\xFF\x03" + vlq(len(nm)) + nm))
    ev.append((0, 1, bytes([0xC0 | channel, program])))
    # declared on every channel, not just bending ones: if a player folds the
    # tracks onto one channel, the range still holds
    if bends:
        # only where the channel actually bends. Emitted unconditionally these
        # show up in a DAW as MIDI CC #100 / #101 automation tracks - pure
        # clutter in a build that has no bend anywhere.
        ev += bend_range_events(channel, int(BEND_RANGE))
    for pitch, start, length, vel in notes:
        ev.append((start + length, 2, bytes([0x80 | channel, pitch, 0])))
        ev.append((start, 3, bytes([0x90 | channel, pitch, vel])))
    for tick, val in (bends or []):
        # order 1: bend must land before the note-on it belongs to
        ev.append((tick, 1, bytes([0xE0 | channel, val & 0x7F, (val >> 7) & 0x7F])))
    return track_chunk(ev)


def write_midi(path, gtr, low, high, drone, bass, name, bends=None,
               solo=None, kit=None, voc=None, bell=None, glock=None):
    """Tempo track plus whichever instrument parts are non-empty."""
    tracks = [meta_track(name, TEMPO_BPM),
              notes_to_track(gtr, "Guitar", GTR_PROGRAM, GTR_CH, bends)]
    if low:
        tracks.append(notes_to_track(low, "Guitar Low", GTR_PROGRAM, LOW_CH))
    if high:
        tracks.append(notes_to_track(high, "High E", HIGH_PROGRAM, HIGH_CH))
    if drone:
        tracks.append(notes_to_track(drone, "Drone", DRONE_PROGRAM, DRONE_CH))
    if voc:
        tracks.append(notes_to_track(voc, "Vocal", VOCAL_PROGRAM, VOCAL_CH))
    if solo:
        tracks.append(notes_to_track(solo, "Solo", SOLO_PROGRAM, SOLO_CH))
    if bell:
        tracks.append(notes_to_track(bell, "Bells", BELL_PROGRAM, BELL_CH))
    if glock:
        tracks.append(notes_to_track(glock, "Glockenspiel", GLOCK_PROGRAM,
                                     GLOCK_CH))
    if kit:
        # no program change - channel 10 is percussion by definition
        tracks.append(notes_to_track(kit, "Drums", 0, DRUM_CH))
    if bass:
        tracks.append(notes_to_track(bass, "Bass", BASS_PROGRAM, BASS_CH))
    with open(path, "wb") as f:
        f.write(b"MThd" + struct.pack(">IHHH", 6, 1, len(tracks), PPQ))
        for t in tracks:
            f.write(t)


# ----------------------------------------------------------- bass patterns

def bass_roots(offset=0, length=BEAT, vel=84, slots=None):
    """Root on every beat, or only on the given slots."""
    n = []
    for i in range(len(RIFF)):
        if slots is not None and i not in slots:
            continue
        n.append((ROOT[i], offset + i * BEAT, length, vel))
    return n


def bass_held(offset=0, vel=78, anticipate=()):
    """
    Root held two beats at a time - one note per chord pair.

    `anticipate` lists slots where the root arrives a 16th early. Under a
    strum pattern that anticipates its chord changes, a bass sitting squarely
    on the beat is a 16th BEHIND the chord it is supporting - about 200ms at
    this tempo, which reads as the bass dragging rather than as syncopation.
    The bass has to lean with the chord, not against it.
    """
    n = []
    for i in range(0, len(RIFF), 2):
        early = S16TH if i in anticipate else 0
        n.append((ROOT[i], offset + i * BEAT - early,
                  2 * BEAT - 20 + early, vel))
    return n


def bass_quarters(offset=0, vel=96):
    """Root on the beat. For sections whose guitar is in triplets."""
    return [(ROOT[i], offset + i * BEAT, BEAT - 25, vel)
            for i in range(len(RIFF))]


def bass_eighths(offset=0, vel=98, anticipate=(2, 6)):
    """
    Root on every eighth. The engine under a rock arrangement.

    `anticipate` lists slots where the root arrives a 16th early, with the
    guitar. The strum pushes its chord change on those beats, and a bass
    sitting squarely on the beat is a 16th BEHIND the chord it supports -
    about 180ms here, which reads as dragging rather than as syncopation.
    The same fault was found and fixed in the band version; switching to
    plain eighths for the rock arrangement reintroduced it.
    """
    n = []
    for i in range(len(RIFF)):
        t = offset + i * BEAT
        early = S16TH if i in anticipate else 0
        n.append((ROOT[i], t - early, E8TH - 20 + early, vel))
        n.append((ROOT[i], t + E8TH, E8TH - 20, vel - 14))
    return n


def bass_theme(offset=0):
    """
    Theme bass: root on the beat, a second chord tone on the and.

    A root on every beat states the harmony but does nothing with it. Pairing
    each root with a higher chord tone gives the line its own shape while
    still landing the root on every downbeat, so nothing about the harmony
    gets vaguer.

    The upper note is the FIFTH for the first half and the THIRD for the
    second, which is what stops the figure being eight copies of itself: the
    same rhythm, but the interval narrows as the phrase goes on.

    It answers on the LAST 16th of the beat, not on the and. On the and it
    landed exactly where the high E string plays, and with the root already
    doubling the guitar's downbeat the bass was simply the other two parts
    added together - all weight, no rhythm of its own. On the last 16th the
    three interlock instead:

        guitar   X . . .    on the beat
        high E   . . X .    on the and
        bass     X . . X    the beat and the a

    The final answer is a G#, the leading tone, walking up into the A that
    opens the next phrase. It is the only non-chord tone in the part.

    beat:   1      2      3      4      5      6      7      8
    chord:  A      D      E      Bm7    A      Bm7    D      A
    root:   A1     D2     E2     B1     A1     B1     D2     A1
    a:      E2     A2     B2     F#2    C#2    D2     F#2    G#2
            <----------- fifths ----------->  <---- thirds ---->
    """
    FIG = [(A1, E2), (D2, A2), (E2, B2), (B1, F2s),
           (A1, C2s), (B1, D2), (D2, F2s), (A1, G2s)]
    n = []
    for i, (root, upper) in enumerate(FIG):
        t = offset + i * BEAT
        # the root has to stay clearly on top of the note that answers it -
        # once the accent map and humanize have had their say a 10-point gap
        # is not enough, and on some beats the answer came out louder than
        # the downbeat it belongs to
        n.append((root, t, 3 * S16TH - 25, 94 if i % 2 == 0 else 86))
        n.append((upper, t + 3 * S16TH, S16TH - 15, 58))
    return n


def bass_walk(offset=0, vel=82):
    """Root on the beat, fifth on the second half. Gentle motion."""
    n = []
    for i in range(len(RIFF)):
        t = offset + i * BEAT
        n.append((ROOT[i], t, E8TH - 20, vel))
        if i % 2 == 1:
            n.append((FIFTH[i], t + E8TH, E8TH - 20, vel - 12))
    return n


# ---------------------------------------------------------- theme + arps
# every builder returns (guitar_notes, bass_notes); bass may be empty

def theme(offset=0):
    """
    Theme - stated plainly, with the two semitone moves played as bends.

    Slots 1-2 and 7-8 are the same lower note under a C#/D pair, so those
    are not two notes at all - the string is struck once and pulled. The
    melody note spans both beats and the pitch moves inside it, which is why
    there is no note-on at slots 2 and 8: a second attack is exactly what a
    pull-up does not have. The lower A3 sustains underneath, as it would
    under a real hand.
    """
    SUSTAIN = (0, 6)              # melody notes that span two beats and bend
    SILENT = (1, 7)               # arrival beats - reached by bending, not struck
    mel, low = [], []
    for i, (bass, top) in enumerate(RIFF):
        t = offset + i * BEAT
        if i in SUSTAIN:
            low.append((bass, t, 2 * BEAT - 15, 84))
        elif i not in SILENT:
            low.append((bass, t, BEAT - 15, 84))
        if i in SILENT:
            continue
        dur = (2 * BEAT - 21) if i in SUSTAIN else (BEAT - 21)
        mel.append((top, t + 6, dur, 92))
    return mel, low, bass_theme(offset)


# ---------------------------------------------------------- expression
# Which melody notes get worked, and how hard. Not every note: vibrato
# on all eight is worse than none, it turns into a wobble.
#
# slot 2  E4   first real peak - moderate, arrives late
# slot 4  E4   phrase midpoint, the strongest note - scooped into and widest
# slot 6  D4   settling - gentler, slower rate
# slot 7  C#4  final note, longest ring - narrow and slow, just enough to
#              stop the ending sounding synthetic
# Depths are TOTAL excursion and vibrato is upward-biased by default: the
# pitch rests on the note and rises. 18-24 cents is a hand; past ~35 it stops
# sounding like one, and anything that dips below the fretted pitch just
# sounds flat. That applies to the sections below - the theme itself now
# carries NO vibrato, so its pitch sits dead still except where it is
# deliberately travelling between the two notes of a bend.
THEME_EXPRESSION = {
    # slot 1: C#4 struck, pulled UP a semitone into the D on beat 2.
    # The move starts 25 ticks early - bends tend to render slightly behind
    # the grid, so aiming at the beat lands late.
    0: dict(slide=+1, slide_at=BEAT - 25, slide_ramp=55),
    4: dict(scoop=-16),
    # slot 7: D4 struck, released DOWN a semitone into the closing C#.
    # Slower ramp than the pull-up - a release settles, it does not snap.
    6: dict(slide=-1, slide_at=BEAT - 25, slide_ramp=70),
}

# Whole-chord vibrato for the strummed section. Every voice moves together,
# which is what a hand does on a held chord anyway. Depth is roughly half
# what a single line takes - a whole triad shifting 30 cents sounds seasick.
# Only the two structural A chords: the midpoint and the close.
CHORDS_EXPRESSION = {
    4: dict(vib=11, rate=4.6, delay=0.50),
    7: dict(vib=13, rate=4.2, delay=0.45),
}

# Cascade: one shimmer on the final chord only. Everything rings two beats
# here, so a bend anywhere earlier would drag the previous chord with it.
CASCADE_EXPRESSION = {
    7: dict(vib=9, rate=3.8, delay=0.55),
}

# Sparse: the melody is isolated on its own channel, so this can be worked
# like the theme. The phrase-joint notes at slots 4 and 8 ring longest and
# take the most; slot 5 gets a scoop as the phrase turns over.
SPARSE_EXPRESSION = {
    3: dict(vib=20, rate=4.6, delay=0.45),
    4: dict(vib=22, rate=5.0, delay=0.35, scoop=-14),
    7: dict(vib=18, rate=4.0, delay=0.50),
}


# Chord tones per beat, in the vibraphone register - above the guitar chops
# (which top at E5) and clear of the solo.
VIB_TONES = [
    [81, 85, 88], [86, 78, 81], [88, 80, 83], [83, 86, 78],
    [81, 85, 88], [83, 86, 78], [86, 78, 81], [81, 85, 88],
]

# One style per phrase, in order. The part enters as two struck notes and
# ends playing eighths - the vibraphone builds while the section around it
# stays exactly the same, which is the only thing in Sitting that changes
# across its four phrases.
VIB_ORDER = ["sparse", "downbeat", "arpeggio", "eighths"]
VIB_STYLE = "downbeat"


def bells(offset=0, vel=72, style=None):
    """
    The vibraphone part.

    A vibraphone is not a bell - softer attack, longer decay, and it survives
    being played as a line rather than as punctuation. So the two-strikes-a-
    phrase argument no longer applies, and the guitar chops sit on the OFFBEAT,
    which leaves every downbeat open for it.

    styles:
      sparse    two a phrase, the original bell placement
      downbeat  one a beat, on the beat the chops leave empty - the two parts
                interlock rather than overlap
      eighths   two a beat, filling both halves
      arpeggio  three rising notes per chord, spread across two beats
    """
    style = style or VIB_STYLE
    n = []
    if style == "sparse":
        return [(81, offset + 8, 4 * BEAT, vel),
                (88, offset + 4 * BEAT + 8, 4 * BEAT, vel - 6)]
    for i in range(8):
        t = offset + i * BEAT
        tones = VIB_TONES[i]
        if style == "downbeat":
            n.append((tones[0], t + 6, BEAT - 40, vel if i % 2 == 0 else vel - 8))
        elif style == "eighths":
            n.append((tones[0], t + 6, E8TH - 30, vel))
            n.append((tones[1], t + E8TH + 6, E8TH - 30, vel - 10))
        elif style == "arpeggio":
            # Three notes spread across two beats. Each is picked from the
            # chord of the beat it LANDS in, not from the beat the figure
            # started on - the ground changes chord every beat, so a figure
            # spanning two of them is over a different chord by its third note.
            if i % 2 == 0:
                step = 2 * BEAT // 3
                for k in range(3):
                    at = t + k * step
                    beat = int((at - offset) // BEAT) % 8
                    want = VIB_TONES[i][min(k, 2)]
                    p = min(VIB_TONES[beat], key=lambda q: abs(q - want))
                    n.append((p, at + 6, step - 30, vel - k * 4))
    return n


def chop(notes, beat=BEAT, per_beat=2, length=None):
    """
    Cut sustained chords into short repeated stabs.

    Each held chord becomes `per_beat` strikes a beat, each stopped well
    before the next. Pitches are untouched - this is an articulation change,
    not a harmonic one.
    """
    length = length or (beat // per_beat - 70)
    out = []
    for p, s, l, v in notes:
        n = max(1, int(round(l / float(beat) * per_beat)))
        step = beat // per_beat
        for k in range(n):
            t = s + k * step
            out.append((p, t, length,
                        max(1, v - (0 if k % per_beat == 0 else 14))))
    return out


def to_power(notes, beat=BEAT):
    """
    Drop the third from anything struck as a chord.

    A major third at high gain generates intermodulation the ear reads as
    dissonance - it is why rock guitar plays root and fifth and leaves the
    third to the bass. Applied ONLY to simultaneous stacks: notes played in
    sequence are a melody, and stripping thirds from an arpeggio would remove
    the tune rather than clean up the chord.
    """
    # Measured against the CHORD ROOT, not the lowest sounding note. The
    # voicings here are not in root position - the D chord is voiced A3-D4-F#4
    # with the fifth at the bottom - so testing intervals from the lowest note
    # called F# a sixth and left it in place.
    ROOT_PC = [9, 2, 4, 11, 9, 11, 2, 9]      # A D E Bm A Bm D A
    groups = {}
    for n in notes:
        groups.setdefault(int(n[1] // 40), []).append(n)
    out = []
    for _k, g in groups.items():
        if len(g) < 3:
            out += g
            continue
        root = ROOT_PC[int(g[0][1] // beat) % 8]
        for p, st, l, v in g:
            if (p - root) % 12 in (3, 4):
                continue
            out.append((p, st, l, v))
    return out


def chords_strummed(offset=0):
    """
    4 - Rhythm guitar.  Solo guitar.
    Chords: A - D - E - Bm - A - Bm - D - A.

    Read the pattern as the picking hand: on-16ths are downstrokes, off-16ths
    upstrokes, and the hand keeps that motion whether or not it touches the
    strings. The '>' on beats 2 and 6 is an anticipation - the next chord
    arrives early on an upstroke and is then NOT restruck on its downbeat,
    which is why beats 3 and 7 begin with a rest. That is what an anticipated
    chord actually is, and it replaces the crude whole-beat shove that was
    doing this job before. The 'x' strokes are muted chicks holding the pulse
    between changes.
    """
    voices = [sorted({b, t, THIRD[i]}) for i, (b, t) in enumerate(RIFF)]
    g = S.build(CHORD_PATTERN, voices, beat=BEAT, sixteenth=S16TH,
                offset=offset)
    g = to_power(g)
    # doubled an octave down for weight - the one section that should feel
    # like a wall rather than a guitar
    g = g + [(p - 12, st + 4, l, max(1, v - 18)) for p, st, l, v in g
             if p - 12 >= 40]
    return g, [], []


# Picking hand: position 0 and 2 are downstrokes, 1 and 3 upstrokes.
# beat:            1       2       3       4       5       6       7       8
# chord:           A       D       E       Bm      A       Bm      D       A
CHORD_PATTERN = ["D.dU", "dxd>", "..dU", "Dxd.", "D.dU", "dxd>", "..dU", "D..."]


# ------------------------------------------------- second-pass upper voice
# An added top voice that appears only on the REPEAT of the phrase, so the
# second time round is richer than the first.
#
#   over A  -> G natural  (makes A7  - the b7 pulls toward the D)
#   over D  -> F#          (the third)
#   over E  -> G#          (the third)
#   over Bm -> A           (makes Bm7 - the b7 again, and the key's tonic)
#
# The line is now continuous and barely moves: G F# G# A G A F# G. Every step
# is a semitone or a tone, and the A on the Bm beats is its high point.
#
# Note the G natural is not the one removed earlier for being out of key. That
# one was a chord THIRD making E minor. This is a deliberate flat seventh over
# A, which is a colour, and it turns the repeat mixolydian.
G4n = 67
UPPER_VOICE = {0: G4n, 1: F4s, 2: G4s, 3: A4,
               4: G4n, 5: A4,  6: F4s, 7: G4n}


def upper_voice(existing, offset):
    """
    Sound the added voice, skipping any pitch already present in that beat.
    The theme is bare dyads so it gains all six notes; sections that already
    carry a third voice only gain the G naturals, because their F# and G# are
    sounding anyway and doubling them at the same octave just thickens the
    attack instead of adding a line.
    """
    extra = []
    for slot, p in sorted(UPPER_VOICE.items()):
        t = offset + slot * BEAT
        clash = any(q == p and s < t + BEAT and s + l > t
                    for q, s, l, v in existing)
        if clash:
            continue
        extra.append((p, t + 8, BEAT - 60, 74))
    return extra


def trim_semitone_clash(notes, incoming, gap=14, floor=90):
    """
    Shorten any note still ringing a semitone away from an entering note.

    sanitize() only reconciles IDENTICAL pitches, so a long-ringing G# and an
    entering G natural pass straight through it - they are different pitches
    and never trip the overlap check. In the cascade, where every note rings
    two full beats, that produced 200ms of G against G#. The older note gives
    way; the entering one is the line.
    """
    if not incoming:
        return notes
    out = []
    for p, s, l, v in notes:
        end = s + l
        for q, t, _ql, _qv in incoming:
            if abs(p - q) == 1 and s < t < end:
                end = min(end, t - gap)
        out.append((p, s, max(floor, end - s), v))
    return out


# ---------------------------------------------- high E string, first pass
# Chord tones picked out on the top string, so the FIRST statement has some
# sparkle of its own rather than waiting for the repeat to get interesting.
#
#   beat 1  A  -> A4   (root, 5th fret)
#   beat 3  E  -> B4   (fifth, 7th fret)
#   beat 5  A  -> C#5  (third, 9th fret)
#   beat 7  D  -> A4   (fifth, back down to 5th fret)
#
# Strong beats only. A note on every beat would make pass 1 as busy as pass 2
# and flatten the arc between them; on alternate beats it reads as the top
# string being caught while the hand moves, and the line climbs the string
# and comes back: A - B - C# - A.
A4h, B4h, C5s = 69, 71, 73
THEME_HIGH = {0: A4h, 2: B4h, 4: C5s, 6: A4h}


def high_string(offset=0):
    """Struck on the and of the beat so it answers the melody rather than
    doubling its attack, and left to ring into the following beat."""
    return [(p, offset + slot * BEAT + E8TH, BEAT + E8TH, 66)
            for slot, p in sorted(THEME_HIGH.items())]


def extract_high(notes, beat=BEAT, min_pitch=64):
    """
    Move the top note of each beat onto the high E string track.

    Whatever is highest in a voicing is what the picking hand catches on the
    top string, so that is the note to lift out. `min_pitch` is E4 - the open
    high E - because anything below it is being played on a different string
    and does not belong in this part.

    Every instance of the top pitch in the beat moves, not just the first: in
    a Travis pattern the top string is struck twice a beat and both hits are
    the same gesture.
    """
    by = {}
    for p, s, l, v in notes:
        by.setdefault(int(s // beat), []).append(p)
    top = {b: max(ps) for b, ps in by.items()}
    high, rest = [], []
    for n in notes:
        b = int(n[1] // beat)
        if n[0] == top.get(b) and n[0] >= min_pitch:
            high.append(n)
        else:
            rest.append(n)
    return rest, high


# ------------------------------------- high E string, chord-anchored melody
# Every note is a chord tone of the beat it lands on, so the line can be as
# active as it likes without ever needing to be checked against the harmony.
# Available on the top string:
#     A / A7   E4  A4  C#5   (+ G4)
#     D        F#4 A4  D5
#     E        E4  G#4 B4
#     Bm7      F#4 A4  B4  D5
#
# beat:              1     2     3     4     5     6     7     8
# chord:             A     D     E    Bm7    A    Bm7    D     A
A4h, B4h, C5s, D5h, E4h, F4sh, G4sh = 69, 71, 73, 74, 64, 66, 68

HIGH_MELODIES = {
    # sparse - strong beats only, the shape the theme opened with
    "sparse": {0: A4h, 2: B4h, 4: C5s, 6: A4h},
    # arc - climbs to the D over the Bm and comes back down
    "arc": {0: A4h, 1: A4h, 2: B4h, 3: D5h, 4: C5s, 5: B4h, 6: A4h, 7: A4h},
    # fall - answers the arc, starting high and settling into the middle
    "fall": {0: C5s, 1: D5h, 2: B4h, 3: A4h, 4: E4h, 5: F4sh, 6: F4sh, 7: E4h},
    # lift - sits low then rises across the second half
    "lift": {0: E4h, 2: G4sh, 3: F4sh, 4: A4h, 5: B4h, 6: D5h, 7: C5s},
    # float - four long notes, one every other beat, climbing to a leap.
    # Built for the cascade, where the guitar is a continuous wash of ringing
    # 16ths: a line that shares that rhythm disappears into it however loud it
    # is. This one is slower than everything under it and ends above it.
    "float": {0: 69, 2: 71, 4: 73, 6: 78},      # A4  B4  C#5  F#5
}


# Drone pair for the high E string. A and E are the only two notes that
# survive the whole progression together: root+fifth over A, ninth over D,
# a sus4 over E, an eleventh over Bm7. All consonant, nothing to damp.
# Placed at E5 and A5, above the top of the cascade, so the drone is the
# ceiling of the texture rather than another voice inside it.
DRONE = (76, 81)


def high_drone(offset, pitches=DRONE, every=4 * BEAT, vel=80, roll=14):
    """
    Struck once a bar and left to ring. Deliberately NOT damped to the chord -
    holding through the changes is the whole point of a drone, and the two
    notes are chosen so it never needs to be.
    """
    n = []
    t = 0
    while t < BAR:
        for j, p in enumerate(pitches):
            n.append((p, offset + t + j * roll, every - 40 - j * roll, vel - j * 5))
        t += every
    return n


def high_melody(plan, offset, existing, phrase_end=None,
                onset_off=None, note_len=None):
    """
    Lay a melody over one phrase, skipping any pitch already sounding in the
    guitar part at that moment - doubling the same note on two tracks at the
    same octave just smears the attack instead of adding a line.
    """
    out = []
    for slot, p in sorted(HIGH_MELODIES[plan].items()):
        t = offset + slot * BEAT
        onset = t + (E8TH if onset_off is None else onset_off)
        # only a genuine simultaneity counts. Testing the whole beat threw away
        # notes whose twin had already stopped ringing, which thinned the line
        # badly in the strummed section where the top voice covers most of
        # this register.
        if any(q == p and s <= onset < s + l for q, s, l, v in existing):
            continue
        l = (BEAT + S16TH) if note_len is None else note_len
        if phrase_end is not None:
            # never ring past the end of the phrase - the same rule the parts
            # underneath follow. Without it the last note of a phrase carries
            # into whatever comes next, which is exactly what made the old
            # sparse ending smear.
            l = max(200, min(onset + l, phrase_end + S16TH) - onset)
        out.append((p, onset, l, 76))
    return out


def theme_nobend(offset=0):
    """
    Theme, hammer-on / pull-off version - NO pitch bend anywhere.

    The bent version depends on the synth honouring pitch bend AND on the
    tracks staying on separate channels. If a player ignores bend, beat 2
    sounds C# where a D belongs and beat 8 sounds D where a C# belongs -
    both plain wrong notes against the bass. If a player instead folds the
    tracks onto one channel, the bend drags the lower voice and bass with it.

    This version cannot fail either way: the transitions are real note-ons,
    overlapped by OVERLAP ticks and dropped in velocity so they read as
    hammered rather than struck. Same music, no dependency on the playback.
    """
    OVERLAP = 10
    g = []
    for i, (bass, top) in enumerate(RIFF):
        t = offset + i * BEAT
        if i in (0, 6):
            g.append((bass, t, 2 * BEAT - 15, 84))            # lower voice holds
            g.append((top, t + 6, BEAT + OVERLAP, 92))        # struck
        elif i in (1, 7):
            # The hammer velocity is compensated for the accent map. Beats 2
            # and 8 are the two weakest slots in ACC_THEME (0.80 and 0.76),
            # and they are exactly where the hammered notes fall - so the
            # articulation drop and the phrase taper were compounding and the
            # pull-off came out at 55% of the note before it, where 75-80% is
            # what reads as hammered rather than as a mistake. Dividing here
            # leaves the articulation drop and cancels the double dip.
            g.append((top, t + 6, BEAT - 21,
                      int(round(74 / ACC_THEME[i]))))
        else:
            g.append((bass, t, BEAT - 15, 84))
            g.append((top, t + 6, BEAT - 21, 92))
    return g, [], bass_theme(offset)


def arp_b_triplet(offset=0):
    """
    3B - Triplet roll.  With bass.
    Three per beat: low, third, top. Bass holds two beats at a time
    underneath so the roll has something still to turn against.
    """
    g = []
    for i, (bass, top) in enumerate(RIFF):
        t = offset + i * BEAT
        third = THIRD[i]
        for j, p in enumerate((bass, third, top)):
            g.append((p, t + j * TRIP, BEAT - j * 40,
                      86 - j * 4 + (6 if j == 2 else 0)))
    return g, [], bass_quarters(offset)


def arp_c_travis(offset=0):
    """
    3C - Travis 16ths.  With bass.
    Four per beat: low, top, third, top. The sub-octave anchor that used
    to sit inside the guitar part now lives on the bass track as a walking
    root-fifth, which frees the guitar thumb to stay in its own register.
    """
    g = []
    for i, (bass, top) in enumerate(RIFF):
        t = offset + i * BEAT
        third = THIRD[i]
        for j, (p, v) in enumerate([(bass, 90), (top, 80),
                                    (third, 76), (top, 84)]):
            g.append((p, t + j * S16TH, BEAT - j * 30, v))
    return g, [], bass_walk(offset)


def arp_d_cascade(offset=0):
    """
    3D - Cascade.  With bass.
    Four ascending 16ths per beat, every note ringing two full beats.
    Nothing is damped, so the harmony blooms into the next chord. Bass
    holds long and quiet to keep the root audible through the wash.
    """
    g = []
    for i, (bass, top) in enumerate(RIFF):
        t = offset + i * BEAT
        third = THIRD[i]
        voices = [bass, third, top, top + 12 if top + 12 <= D5 else top]
        # Offbeat chops, an octave higher. Every beat treated the same: the
        # chord on the "and", the downbeat left to the bass and the ride.
        # The chops carry the section; the single note on the downbeat is
        # the upper voice passing through and should stay under them.
        r = ROOT[i] + 24
        at = t + E8TH
        g.append((r, at, E8TH - 100, 108))
        g.append((r + 7, at + 6, E8TH - 106, 102))
        g.append((r + 12, at + 12, E8TH - 112, 94))
    return g, [], bass_held(offset, vel=70)


def arp_e_contour(offset=0):
    """
    3E - Contour wave.  Solo guitar.
    Odd beats climb, even beats fall. Dropping the bass here thins the
    texture right before the sparse section, so the final entry lands harder.
    """
    g = []
    for i, (bass, top) in enumerate(RIFF):
        t = offset + i * BEAT
        third = THIRD[i]
        voices = [bass, third, top, third]
        if i % 2:
            voices = list(reversed(voices))
        for j, p in enumerate(voices):
            g.append((p, t + j * S16TH, BEAT - 40, 88 - j * 5))
    return g, [], []


def arp_f_sparse(offset=0):
    """
    3F - Sparse.  With bass, and expression on the melody.
    Two notes per beat placed wide, long ring, whole beats left empty at
    the phrase joints. Bass enters only on alternating chords and holds,
    so the silences stay silent.
    The top line goes to the melody channel and everything else to the
    lower channel - this is the one elaboration sparse enough that a single
    voice can be isolated and worked without smearing its neighbours.
    """
    mel, low = [], []
    for i, (bass, top) in enumerate(RIFF):
        t = offset + i * BEAT
        third = THIRD[i]
        joint = i in (3, 7)
        # Onsets sit in the FIRST half of the beat. They used to enter late -
        # the third arrived a 16th before the bar line - which meant the only
        # way to avoid it colouring the next chord was to cut it almost as
        # soon as it spoke. Entering early gives a note a whole beat to ring
        # inside its own harmony.
        low.append((bass, t, 2 * BEAT, 70 if joint else 80))
        mel.append((top, t + (E8TH if joint else S16TH), 2 * BEAT,
                    78 if joint else 86))
        if not joint and i % 2 == 0:
            low.append((third, t + E8TH, 2 * BEAT, 68))
    # Bass on every beat. It used to play only on 0/2/4/6, which meant half
    # the chords inherited the previous root - beat 4 came out as an E7 where
    # a Bm belongs. Sparseness now comes from length and dynamics rather than
    # from leaving roots out.
    bass = []
    for i in range(len(RIFF)):
        strong = (i % 2 == 0)
        bass.append((ROOT[i], offset + i * BEAT,
                     2 * BEAT - 60 if strong else BEAT - 60,
                     76 if strong else 60))
    mel = G.damp_to_chord(mel, CHORD_PCS, beat=BEAT)
    low = G.damp_to_chord(low, CHORD_PCS, beat=BEAT)
    bass = G.damp_to_chord(bass, CHORD_PCS, beat=BEAT)

    # Nothing rings past the end of the phrase. The last beat's notes are the
    # one place damp_to_chord cannot help: A is a common tone with the A that
    # opens the next phrase, so the low A3 was legitimately allowed to ring two
    # full beats and smeared straight through the phrase boundary. A player
    # would let the chord decay into the turnaround, not carry it over.
    end_cap = offset + BAR + S16TH
    clip = lambda ns: [(p, s, max(120, min(s + l, end_cap) - s), v)
                       for p, s, l, v in ns]
    return clip(mel), clip(low), clip(bass)


# File names follow the part names, numbered so they still sort in playing
# order. The words are assigned to the section each one actually describes,
# which is not the order they were first listed in.
FILENAMES = {
    "00_theme":   "1_waking.mid",
    "01_chords":  "2_running.mid",
    "3b_triplet": "3_dancing.mid",
    "3c_travis":  "4_talking.mid",
    "3d_cascade": "5_sitting.mid",
    "3e_contour": "6_smiling.mid",
    "3f_sparse":  "7_dreaming.mid",
}

SECTIONS = [
    ("00_theme",   "Waking",             theme,
        dict(kit=DR.WAKING, kit_gain=0.85, blue=True, solo="00_theme", solo_from=0, solo_skip_bar=True, swing=0.00, grid=E8TH, seed=1, jitter=3,
             slot_accent=ACC_THEME, accent_depth=1.0,
             voice_accent=dict(top=1.12, bottom=0.90, inner=0.90, window=30),
             pass_gain=(0.94, 1.00, 1.06, 0.99), expression=THEME_EXPRESSION,
             high_melody=["sparse", "arc", "fall", "arc"])),
    ("01_chords",  "Running", chords_strummed,
        # the strum engine already sets stroke-by-stroke dynamics and voice
        # order, so the accent map runs shallow here and voice_accent is off -
        # it would fight the pick direction. Swing sits on the 16th grid
        # because that is the grid the hand is actually working.
        dict(kit=DR.RUNNING, no_upper=True, blue=True, double_stops=(7, 23), solo="01_chords", swing=0.08, grid=S16TH, seed=3, jitter=5, group_window=40,
             slot_accent=ACC_CHORDS, accent_depth=0.5,
             pass_gain=(0.95, 1.00, 1.06, 0.98),
             # no high E here: a strum is one sweep of the hand, and the
             # section is better as a single self-contained guitar part
             # slots 2 and 6 are where the strum pattern anticipates
             late_bass=lambda o: bass_eighths(o),
             late_bass_from=1,
             expression=CHORDS_EXPRESSION, chord_bend=True)),
    ("3b_triplet", "Dancing", arp_b_triplet, dict(kit=DR.DANCING, kit_step=160, solo="3b_triplet", harmonise=True, harm_delay_per_phrase=[120, 160, 120, 160], swing=0.00, grid=TRIP,  seed=11, jitter=6, accent=0.7,
                                                            high_extract=True)),
    ("3c_travis",  "Talking", arp_c_travis,  dict(kit=DR.TALKING, solo_octaves=True, blue=True, solo="3c_travis", swing=0.14, grid=S16TH, seed=5,  jitter=5, accent=0.7)),
    ("3d_cascade", "Sitting",      arp_d_cascade, dict(kit=DR.SITTING, kit_gain=0.8, bells=True, solo="3d_cascade", solo_from=0, solo_second_bar_only=True, swing=0.10, grid=S16TH, seed=17, jitter=6, accent=0.6,
                                                            high_drone=True, high_gain=1.25,
                                                            expression=CASCADE_EXPRESSION, chord_bend=True)),
    ("3e_contour", "Smiling", arp_e_contour, dict(kit=DR.SMILING, solo_octaves=True, blue=True, solo="3e_contour", swing=0.12, grid=S16TH, seed=23, jitter=5, accent=0.7,
                                                            late_bass=lambda o: bass_roots(o, length=BEAT - 40, vel=76),
                                                            late_bass_from=1)),
    ("3f_sparse",  "Dreaming",       arp_f_sparse,  dict(kit=DR.DREAMING, kit_gain=0.8, bells=True, bells_style="sparse", solo="3f_sparse", solo_from=0, solo_skip_bar=True, swing=0.18, grid=E8TH,  seed=29, jitter=7, accent=0.7,
                                                            high_melody=["sparse", "lift", "sparse", "arc"],
                                                            expression=SPARSE_EXPRESSION)),
]


def apply_groove(notes, cfg, bass=False, split_at=None):
    """
    If `split_at` is given, `notes` is the melody and lower voice concatenated
    and the result is returned as two lists.

    They MUST travel through the chain together: voice_accent compares the
    pitches sounding in one attack, so a melody processed on its own has
    nothing to be weighted against and the whole step silently does nothing.
    Every stage here preserves list order, which is what makes splitting the
    result back apart safe; sanitize does not, so it runs after the split.
    """
    if not notes:
        return ([], []) if split_at is not None else []
    if not SWING_ON:
        n = notes
        return ((G.sanitize(n[:split_at]), G.sanitize(n[split_at:]))
                if split_at is not None else G.sanitize(n))
    n = notes

    # Accents are applied FIRST, on the un-displaced grid. If push ran
    # first, an anticipated chord would land inside the previous slot and
    # inherit that slot's (weak) multiplier - which is the opposite of what
    # an anticipation needs. Weight is decided by which chord it is, then
    # the note gets moved.
    if cfg.get("slot_accent"):
        n = G.slot_accent(n, cfg["slot_accent"],
                          depth=cfg.get("accent_depth", 1.0) * (0.7 if bass else 1.0))
    else:
        n = G.accent(n, cfg.get("accent", 0.7) * (0.5 if bass else 1.0))

    # voice weighting inside each attack - melody projects, inner parts sit back
    if cfg.get("voice_accent") and not bass:
        n = G.voice_accent(n, **cfg["voice_accent"])

    # anticipated chord slots - guitar only, the bass keeps the true beat
    if cfg.get("push") and not bass:
        n = G.push_slots(n, cfg["push"])
    # bass does not get swung: it is the reference the guitar floats over
    if cfg.get("swing", 0) > 0 and not bass:
        n = G.swing(n, cfg["swing"], grid=cfg.get("grid", E8TH),
                     group_window=cfg.get("group_window", 0))

    if cfg.get("pass_gain"):
        n = G.pass_dynamics(n, BAR, cfg["pass_gain"])

    n = G.humanize(n, seed=cfg.get("seed", 7) + (100 if bass else 0),
                   time_jitter=(3 if bass else cfg.get("jitter", 5)),
                   group_window=cfg.get("group_window", 0))
    if split_at is not None:
        return G.sanitize(n[:split_at]), G.sanitize(n[split_at:])
    return G.sanitize(n)


# ---------------------------------------------------------------- build

def section_notes(fn, cfg, offset=0):
    g, lo, b, extras, high, drone = [], [], [], [], [], []
    solo, kit, voc = [], [], []
    bell, glock = [], []
    for r in range(REPEATS):
        gg, ll, bb = fn(offset=offset + r * BAR)
        hh = []
        if cfg.get("high_extract"):
            gg, hh = extract_high(gg)
            high += hh
        if ADD_UPPER_VOICE and not cfg.get("no_upper"):
            # hh has to be included: those notes are still sounding, they are
            # just on another track now. Without them the duplicate check
            # cannot see them and the upper voice doubles pitches that are
            # already there.
            extras += upper_voice(gg + ll + hh, offset + r * BAR)
        lb = cfg.get("late_bass")
        if lb and r >= cfg.get("late_bass_from", 1):
            # the bass holds off and enters partway through the section, so
            # the part arrives as an event rather than being there all along
            bb = bb + lb(offset + r * BAR)
        if cfg.get("high_drone"):
            # its own list, so it lands on its own track: it is a sustained
            # pad, not a picked line, and wants a different sound and level
            # from everything else
            drone += high_drone(offset + r * BAR)
        if cfg.get("bells"):
            bell += bells(offset + r * BAR,
                          style=cfg.get("bells_style")
                          or VIB_ORDER[r % len(VIB_ORDER)])
            glock += []
        if cfg.get("vocal"):
            voc += VO.build(r, offset + r * BAR)
        # Solo and kit enter with the bass. Where a section holds its bass
        # back, the whole band holds back with it - otherwise the "late entry"
        # is only the bass arriving into a texture that was already full.
        band_from = cfg.get("late_bass_from", 0) if cfg.get("late_bass") else 0
        # the solo can be held back on its own (Waking wants the theme bare
        # first), but where the BASS is late the whole band waits with it
        solo_from = max(band_from, cfg.get("solo_from", 0))
        if cfg.get("solo") and r >= solo_from:
            sn = SO.build(cfg["solo"], r, offset + r * BAR)
            if cfg.get("solo_second_bar_only"):
                # every OTHER bar: the section's own rhythm track is the point
                # of it, and a solo running continuously over the top takes
                # that away. Answering every second bar leaves the texture
                # exposed half the time.
                sn = [n for n in sn if (n[1] - offset - r * BAR) >= 4 * BEAT]
            if r == solo_from and cfg.get("solo_skip_bar"):
                # drop the first BAR of the entry phrase, not the whole
                # phrase: a phrase is two bars, so solo_from=1 alone pushed
                # the entry to bar 3 when bar 2 was wanted
                sn = [n for n in sn if n[1] >= offset + r * BAR + 4 * BEAT]
            if cfg.get("double_stops"):
                # thicken the pushes only - the loudest section wants weight
                # where the band leans, not everywhere
                sn = sn + HA.double_stops(sn, set(cfg["double_stops"]),
                                          offset=offset)
            if cfg.get("harmonise"):
                # both lines go to the same track, so it reads as one thicker
                # instrument rather than two players
                # a delay per phrase, if given: the harmony drifts further
                # behind the lead as the section goes on, so the two guitars
                # start fused and end up trading
                per = cfg.get("harm_delay_per_phrase")
                d = per[r % len(per)] if per else cfg.get("harm_delay", 4)
                alt = cfg.get("harm_alt") if not per else (
                    d if isinstance(d, list) else None)
                sn = sn + HA.harmonise(
                    sn, delay=(d if not isinstance(d, list) else 4),
                    alternate=alt)
            solo += sn
        if cfg.get("kit") and r >= band_from:
            kg = cfg.get("kit_gain", 1.0)
            _k = DR.render(cfg["kit"], offset=offset + r * BAR,
                           vel_scale=min(1.25, kg * 1.22),
                           sixteenth=cfg.get("kit_step", DR.S16))
            # The kit was not quiet - it averaged 85 against the guitar's 70.
            # It was MASKED: five distorted notes sounding at once swallow a
            # backbeat regardless of level. Raising everything equally does
            # nothing; what cuts through a wall of gain is transient contrast,
            # so kick and snare go up hard and the hats come down to make room
            # for them.
            LOUD, QUIET = {36, 38}, {42, 46, 51, 53, 37}
            kit += [(p, st, l,
                     min(127, int(v * 1.30)) if p in LOUD else
                     (int(v * 0.72) if p in QUIET else v))
                    for p, st, l, v in _k]
            if r == band_from:
                # Crash only. Adding a kick alongside it doubled whatever the
                # pattern already played on that downbeat - at the Smiling to
                # Dreaming join two kicks landed on the same tick, 93 and 104,
                # which is a flam rather than an accent.
                kit.append((49, offset + r * BAR, 60,
                            int(round(112 * min(1.0, kg)))))
        plan = cfg.get("high_melody")
        if plan:
            # a different melody each phrase, so the top voice develops across
            # the section instead of repeating one figure four times
            style = cfg.get("high_style", {})
            hm = high_melody(plan[r % len(plan)], offset + r * BAR,
                             gg + ll + hh, phrase_end=offset + (r + 1) * BAR,
                             onset_off=style.get("onset"),
                             note_len=style.get("length"))
            high += G.damp_to_chord(hm, CHORD_PCS, beat=BEAT)
        g += gg
        lo += ll
        b += bb
    # Trimmed against the WHOLE section, not pass by pass: in the cascade a
    # note rings two full beats, so an F# from the last beat of pass 1 is
    # still sounding when the added G enters on the first beat of pass 2.
    # A per-pass trim never sees across that boundary.
    if extras or high or drone:
        g = trim_semitone_clash(g, extras + high + drone)
        lo = trim_semitone_clash(lo, extras + high + drone)
        # the high track needs the same treatment against the upper voice.
        # It used to be safe to skip: everything up here was generated after
        # the fact and could be checked. Extracted notes are different - they
        # are the section's own notes on a new track, still ringing their
        # original length, and a G# held over the chord change met the A the
        # upper voice adds. A bigger floor than the guitar's: this line is
        # exposed, and a note chopped to a stub is audible.
        high = trim_semitone_clash(high, extras, floor=200)

    if lo:
        # melody and lower voice must be weighted against each other
        g, lo = apply_groove(g + lo, cfg, split_at=len(g))
    else:
        g = apply_groove(g, cfg)

    if extras:
        # The added voice is grooved SEPARATELY, with voice_accent removed.
        # It sits above the melody, so if it went through together it would be
        # read as the top line and the real melody would be demoted to an inner
        # voice - the tune quietly loses its projection on the very pass where
        # the texture gets busier. It is an added colour, not the melody.
        cfg_ex = {k: v for k, v in cfg.items() if k != "voice_accent"}
        cfg_ex["seed"] = cfg.get("seed", 7) + 50
        g = G.sanitize(g + apply_groove(extras, cfg_ex))

    if high:
        cfg_hi = {k: v for k, v in cfg.items() if k != "voice_accent"}
        cfg_hi["seed"] = cfg.get("seed", 7) + 90
        if cfg.get("high_extract"):
            # These notes were part of a voicing a moment ago and still have to
            # line up with it. Grooving them on a separate list draws different
            # random offsets, and in the cascade a -6 tick shift would put the
            # top of an ascending run in front of the note below it.
            cfg_hi["jitter"] = 2
        high = apply_groove(high, cfg_hi)
        gain = cfg.get("high_gain")
        if gain:
            # some sections bury this line by sheer density rather than by
            # being loud - the cascade has every note ringing two full beats,
            # so the top voice needs real headroom to read through it
            high = [(p, st, l, max(1, min(127, int(round(v * gain)))))
                    for p, st, l, v in high]

    if drone:
        # no accent map and almost no jitter - a drone that wanders or swells
        # stops being a drone. No high_gain either: this one is meant to sit
        # under the rest, not cut through it.
        drone = apply_groove(drone, dict(seed=cfg.get("seed", 7) + 70,
                                         jitter=2, accent=0.2))

    if solo and cfg.get("solo_octaves"):
        # Skip a doubled note that duplicates a pitch the line already plays
        # at that moment. Talking's line contains both A5 and A4, so doubling
        # the A5 produced a second A4 on top of the real one - and sanitize
        # cannot separate them, since its 30-tick floor is wider than the gap.
        _oct = []
        for p, st, l, v in solo:
            q = p - 12
            if q < 40:
                continue
            if any(r == q and s2 < st + l and s2 + l2 > st
                   for r, s2, l2, _v2 in solo):
                continue
            _oct.append((q, st + 5, l, max(1, v - 10)))
        solo = solo + _oct
    if solo and cfg.get("solo_down"):
        solo = [(p - 12, st, l, min(127, v + 10)) for p, st, l, v in solo]
    if solo and cfg.get("blue"):
        solo = BL.decorate(solo, offset=offset,
                           max_per_phrase=cfg.get("blue_max", 2))
    if solo:
        cfg_s = {k: v for k, v in cfg.items() if k != "voice_accent"}
        cfg_s["seed"] = cfg.get("seed", 7) + 130
        solo = apply_groove(solo, cfg_s)
    if voc:
        # a sung line does not swing with the guitar and does not take the
        # accent map - it has its own rhythm, which is the whole point of it
        voc = G.humanize(voc, seed=cfg.get("seed", 7) + 160,
                         time_jitter=4, vel_jitter=5)
        voc = G.sanitize(voc)
    if kit:
        # the kit keeps the true beat: it takes the section's swing so it sits
        # with the guitar, but no accent map and minimal jitter. A drummer who
        # drifts is a different problem from a guitarist who does.
        if cfg.get("swing"):
            kit = G.swing(kit, cfg["swing"], grid=cfg.get("grid", E8TH))
        kit = G.humanize(kit, seed=cfg.get("seed", 7) + 200,
                         time_jitter=3, vel_jitter=8)
        kit = G.sanitize(kit)

    b = apply_groove(b, cfg, bass=True)
    bends = []
    if cfg.get("expression"):
        # chord mode bends every voice on the channel together; melody mode
        # assumes the line has been isolated on its own channel
        fn_b = X.build_chord_bends if cfg.get("chord_bend") else X.build_bends
        bends = fn_b(g, cfg["expression"], span=BEAT, ppq=PPQ,
                     bpm=TEMPO_BPM, bend_range=BEND_RANGE,
                     slot_bias=cfg.get("slot_bias",
                                       240 if cfg.get("chord_bend") else 120))
    return g, lo, high, drone, b, bends, solo, kit, voc, bell, glock


def resolve(fn, cfg, use_bend):
    """Swap in the bend-free theme and strip expression when bend is off."""
    if use_bend:
        return fn, cfg
    cfg = {k: v for k, v in cfg.items()
           if k not in ("expression", "chord_bend", "slot_bias")}
    if fn is theme:
        fn = theme_nobend
    return fn, cfg


def build(use_bend=USE_BEND, outdir=None):
    outdir = outdir or OUTDIR
    os.makedirs(outdir, exist_ok=True)
    written = []

    for slug, name, fn0, cfg0 in SECTIONS:
        fn, cfg = resolve(fn0, cfg0, use_bend)
        g, lo, high, drone, b, bends, solo, kit, voc, bell, glock = section_notes(fn, cfg)
        if not use_bend and lo:
            g, lo = G.sanitize(g + lo), []
        path = os.path.join(outdir, FILENAMES[slug])
        write_midi(path, g, lo, high, drone, b, name, bends, solo, kit,
                   voc, bell, glock)
        written.append((path, len(g) + len(lo) + len(high) + len(drone),
                        len(b), len(solo) + len(kit) + len(voc)))

    written.append(build_sequence(use_bend, outdir))
    return written



def ring_out(notes, last_beat, ring_to, pcs, floor=90):
    """
    Let the chord on `last_beat` ring on to `ring_to`, but only its own tones.
    Anything not in the chord stops as it arrives, so a passing note from the
    beat before does not get frozen into the sustain.
    """
    out = []
    for p, s, l, v in notes:
        if s + l > last_beat - 20 and s < ring_to:
            l = (ring_to - s) if p % 12 in pcs else max(floor, last_beat - 12 - s)
        out.append((p, s, l, v))
    return out


TURN_BEATS = 2

def turnaround(offset):
    """
    One sustained E7 between the last elaboration and the closing theme.

    Struck once and left to ring for two beats. The harmony is what does the
    work here - the sparse section ends on A and the theme begins on A, so the
    join had no motion at all; landing on the dominant gives the theme
    something to resolve to. The earlier version moved within those two beats,
    which made it a little event of its own. A single chord decaying is a
    breath rather than a passage.
    """
    E2_, B3_, D4_, E4_, G4s_ = 40, 59, 62, 64, 68
    RING = 2 * BEAT + E8TH          # bleeds slightly into the theme's entry
    # The drone voice doubles the chord here - two long tones, no attack of
    # their own. It is the one patch in the arrangement built to sustain, and
    # this is the only sustained moment outside Sitting; without it the drone
    # sits silent for four minutes and appears once.
    dr = [(E4_, offset + 8, RING + BEAT, 62),
          (B3_, offset + 24, RING + BEAT, 58)]
    g = [(B3_,  offset + 0,  RING, 76),
         (D4_,  offset + 16, RING, 74),
         (E4_,  offset + 32, RING, 80),
         (G4s_, offset + 48, RING, 78)]
    hi = [(71, offset + 64, RING, 84)]          # B4, the top of the chord
    b = [(E2_, offset, RING, 80)]
    return g, hi, b, dr


# Closing melody on the high E string, over the last phrase of the reprise.
# Beats 5-7; beat 8 is the B of the A9, which arrives with the final chord.
#   beat 5  A   -> A4   (root)
#   beat 6  Bm7 -> C#5  (ninth)
#   beat 7  D   -> D5   (root)
FINAL_MELODY = {4: 69, 5: 73, 6: 74}
FINAL_HIGH_GAIN = 1.3


def final_chord_medley(offset):
    """Same closing chord, positioned for the eight-bar medley."""
    last = offset + 7 * 4 * BEAT + 3 * BEAT      # final beat of the last bar
    return (71, last + E8TH, 3 * BEAT, 88), (64, last + S16TH, 3 * BEAT, 66), last


def final_chord(offset):
    """
    Close on A9 rather than A7.

    The piece has been leaning on A7 all the way through, which is a chord
    that wants to move - it points at D. Adding the ninth gives the same
    colour somewhere to settle: A C# E G B. The B goes on the high E string
    at the 7th fret, where the rest of that voice already lives, and the
    whole chord is left to ring well past the final bar line.
    """
    last = offset + (REPEATS - 1) * BAR + 7 * BEAT
    # B on the high E string (7th fret) and the fifth filled in underneath -
    # the theme's closing beat carries A, C# and G but no E, and without the
    # fifth the chord reads as a bare seventh with a ninth stuck on it.
    high_note = (71, last + E8TH, 3 * BEAT, 88)          # B4 - the ninth
    gtr_note = (64, last + S16TH, 3 * BEAT, 66)          # E4 - the fifth
    return high_note, gtr_note, last



MEDLEY_ORDER = [0, 1, 2, 3, 4, 5, 6, 0]     # indices into SECTIONS
MEDLEY_SOURCE_PHRASE = 2                     # which phrase of each section to cut from


def build_medley(use_bend, pos, cache):
    """
    The reprise as a summary rather than a repeat: one bar from each variation
    in turn, then the theme again to close.

    Alternating halves of the ground - bar 1 takes beats 1-4, bar 2 takes 5-8,
    and so on - so the harmony runs unbroken underneath even though the texture
    changes every bar. Eight bars covers the ground four times and lands on A,
    which is what lets the closing A9 arrive without any special handling.

    Everything is cut from phrase 3 of each section, where the upper voice has
    entered and the dynamic arc is at its peak. Notes are clipped at the bar
    line: the cascade rings two full beats by design, and without clipping each
    texture would bleed into the next and the whole thing would turn to soup.
    """
    outg, outlo, outhi, outdr, outb = [], [], [], [], []
    outso, outkt, outvo = [], [], []
    src0 = MEDLEY_SOURCE_PHRASE * BAR
    HALF = 4 * BEAT

    for i, si in enumerate(MEDLEY_ORDER):
        slug, name, fn0, cfg0 = SECTIONS[si]
        if si not in cache:
            fn, cfg = resolve(fn0, cfg0, use_bend)
            g, lo, high, drone, b, _bends, solo, kit, voc, _bl, _gl = section_notes(fn, cfg)
            if not use_bend and lo:
                g, lo = G.sanitize(g + lo), []
            cache[si] = (g, lo, high, drone, b, solo, kit, voc)
        g, lo, high, drone, b, solo, kit, voc = cache[si]

        half = i % 2
        lo_t = src0 + half * HALF
        hi_t = lo_t + HALF
        dst = pos + i * HALF
        shift = dst - lo_t
        bar_end = dst + HALF + S16TH

        for src, out in ((g, outg), (lo, outlo), (high, outhi),
                         (drone, outdr), (b, outb), (solo, outso),
                         (kit, outkt), (voc, outvo)):
            for p, st, l, v in src:
                if lo_t - 20 <= st < hi_t - 20:
                    ns = st + shift
                    nl = min(l, bar_end - ns)
                    # Drum hits are written 60 ticks long, and this stub
                    # filter used a flat 70-tick floor - so every one of them
                    # was deleted and the medley came out with no kit at all.
                    # Percussion length carries no meaning, so it is exempt.
                    # Percussion is exempt from the stub filter. Drum hits
                    # are written 60 ticks long, so a flat 70-tick floor
                    # deleted every one of them and the medley came out with
                    # no kit at all. Tested by pitch range rather than by
                    # which list it is, so this file still builds standalone
                    # where no kit list exists.
                    floor = 1 if 35 <= p <= 59 and l <= 70 else 70
                    if nl > floor:
                        out.append((p, ns, nl, v))
    return outg, outlo, outhi, outdr, outb, outso, outkt, outvo


INTRO_BEATS = 8


def intro(offset=0):
    """
    One sustained A. Two bars, struck once, nothing else.

    An earlier version wrote the feedback out as notes - a twelfth entering
    after two beats, an octave after four, rising above the fundamental. That
    was modelling in MIDI what the amplifier already does, and it made an
    intro that should be one gesture into an event with three parts. A
    distortion patch feeding back generates its own harmonics; the score only
    has to hold the note and get out of the way.

    Octave doubled, which on a guitar is still one note. No bass, no kit, no
    lead: the piece opens with one string.
    """
    A2_, A3_ = 45, 57
    g = [(A3_, offset, 8 * BEAT, 76),
         (A2_, offset + 10, 8 * BEAT, 70)]
    return g, []


def build_sequence(use_bend, outdir):
    """
    Everything end to end: theme, pause, the elaborations running straight
    into one another, a turnaround, then the theme again to close.
    """
    PAUSE_AFTER = {0}
    GAP = 4 * BEAT
    A7_PCS = {9, 1, 4, 7}
    A9_PCS = {9, 1, 4, 7, 11}
    order = list(SECTIONS)
    last_idx = len(order)          # the medley sits after the last section
    cache = {}

    allg, alllo, allhi, alldr, allb, allbend = [], [], [], [], [], []
    allbell, allglock = [], []
    allsolo, allkit, allvoc = [], [], []
    _ig, _ib = intro(0)
    allg += _ig
    allb += _ib
    pos = INTRO_BEATS * BEAT
    for idx, (_slug, _name, fn0, cfg0) in enumerate(order):
        fn, cfg = resolve(fn0, cfg0, use_bend)
        g, lo, high, drone, b, bends, solo, kit, voc, bell, glock = section_notes(fn, cfg)
        if not use_bend and lo:
            g, lo = G.sanitize(g + lo), []

        allg += [(p, s + pos, l, v) for p, s, l, v in g]
        alllo += [(p, s + pos, l, v) for p, s, l, v in lo]
        allhi += [(p, s + pos, l, v) for p, s, l, v in high]
        alldr += [(p, s + pos, l, v) for p, s, l, v in drone]
        allb += [(p, s + pos, l, v) for p, s, l, v in b]
        placed = [(p, s + pos, l, v) for p, s, l, v in solo]
        if allsolo and placed:
            # Bridge the hole at a section boundary. Four of the six leave a
            # gap of five beats or more, because the incoming section holds
            # its solo back; ten beats at Waking -> Running is long enough
            # that the lead reads as having stopped rather than paused.
            prev = max(allsolo, key=lambda n: n[1] + n[2])
            nxt = min(placed, key=lambda n: n[1])
            hole = nxt[1] - (prev[1] + prev[2])
            if hole > 3 * BEAT:
                # Scale the bridge to the hole. A fixed two-beat sustain plus
                # a three-note pickup left six beats of silence at the longest
                # boundary - the device has to grow with the gap or it only
                # trims the edges of it.
                beats = hole / float(BEAT)
                hold = min(4, max(2, beats * 0.35)) * BEAT
                lead = 5 if beats > 8 else (4 if beats > 5 else 3)
                allsolo.remove(prev)
                allsolo.append(TR.sustain(prev, prev[1] + prev[2] + int(hold),
                                          section_start=pos - REPEATS * BAR))
                allsolo += TR.pickup(nxt[0], nxt[1], section_start=pos,
                                     count=lead)
        allsolo += placed
        allkit += [(p, s + pos, l, v) for p, s, l, v in kit]
        allvoc += [(p, s + pos, l, v) for p, s, l, v in voc]
        allbell += [(p, s + pos, l, v) for p, s, l, v in bell]
        allglock += [(p, s + pos, l, v) for p, s, l, v in glock]
        allbend += [(t + pos, v) for t, v in bends]

        if idx in PAUSE_AFTER:
            # sustain the closing chord of the theme through the pause, so the
            # rest is the chord decaying rather than a hole in the piece
            lb = pos + (REPEATS - 1) * BAR + 7 * BEAT
            to = pos + REPEATS * BAR + GAP - 20
            allg = ring_out(allg, lb, to, A7_PCS)
            allhi = ring_out(allhi, lb, to, A7_PCS)
            allb = ring_out(allb, lb, to, A7_PCS)

        pos += REPEATS * BAR + (GAP if idx in PAUSE_AFTER else 0)

        if idx == last_idx - 1:          # turnaround, then the medley
            tg, thi, tb, tdr = turnaround(pos)
            allg += tg
            allhi += thi
            allb += tb
            alldr += tdr
            pos += TURN_BEATS * BEAT

            mg, mlo, mhi, mdr, mb, mso, mkt, mvo = build_medley(use_bend, pos, cache)
            allg += mg
            alllo += mlo
            allhi += mhi
            alldr += mdr
            allb += mb
            allsolo += MS.build(pos)
            # Bar 5 of the medley quotes Sitting, and the medley alternates
            # halves of the ground - bar 5 is an even bar, so it covers beats
            # 1-4. Taking the bells from beats 5-8 put the wrong four chords
            # against it.
            _sit = pos + 4 * 4 * BEAT
            allbell += [(p, _sit + st, l, v)
                        for p, st, l, v in bells(0, style="downbeat")
                        if st < 4 * BEAT]
            allkit += mkt
            # The fill has to be written AFTER the medley's own kit is added,
            # or the last bar's Waking pattern lands on top of it - stray
            # sticks and hats under a tom roll.
            _fill = pos + 7 * 4 * BEAT
            allkit = [n for n in allkit if n[1] < _fill]
            SN, T1, T2, T3 = 38, 48, 47, 45
            for k in range(4):
                allkit.append((SN, _fill + k * E8TH, 60, 96 + k * 4))
            for k, d in enumerate((SN, SN, T1, T1, T2, T2, T3, T3)):
                allkit.append((d, _fill + 2 * BEAT + k * S16TH, 60,
                               100 + k * 3))
            for k in range(4):
                allkit.append((36, _fill + k * BEAT, 60, 112))
            allvoc += mvo

            _hi, _g, last = final_chord_medley(pos)
            _outro = last + BEAT
            # no added ninth and no third - the same two notes as the intro
            # One strike on the closing chord. The piece opens on a bare A
            # and closes on the same, and a bell over it is the only voice
            # that can ring the full eight beats without being re-struck.
            allbell.append((81, _outro + 20, 8 * BEAT, 76))
            allg.append((57, _outro, 8 * BEAT, 80))
            allg.append((45, _outro + 10, 8 * BEAT, 74))
            allb.append((33, _outro, 8 * BEAT, 70))
            ring_to = last + BEAT - 40
            allg = ring_out(allg, last, ring_to, A9_PCS)
            allb = ring_out(allb, last, ring_to, A9_PCS)
            allhi = ring_out(allhi, last, ring_to, A9_PCS)

    allg, alllo = G.sanitize(allg), G.sanitize(alllo)
    allhi, allb = G.sanitize(allhi), G.sanitize(allb)
    alldr = G.sanitize(alldr)
    if allkit:
        _lastbeat = max(n[1] for n in allg)
        allkit.append((49, _lastbeat, 60, 118))      # crash on the final chord
        allkit.append((36, _lastbeat, 60, 114))      # and the kick under it
    allsolo, allkit = G.sanitize(allsolo), G.sanitize(allkit)
    allvoc = G.sanitize(allvoc)
    allbend = X.clean_bends(allbend)
    path = os.path.join(outdir, "0_full_piece.mid")
    write_midi(path, allg, alllo, allhi, alldr, allb,
               "Waking Running Dancing Talking Sitting Smiling Dreaming",
               allbend, allsolo, allkit, allvoc,
               G.sanitize(allbell), G.sanitize(allglock))
    return (path, len(allg) + len(alllo) + len(allhi) + len(alldr),
            len(allb), len(allsolo) + len(allkit) + len(allvoc))


if __name__ == "__main__":
    print("tempo %d BPM, %d PPQ" % (TEMPO_BPM, PPQ))
    for label, ub, od in (("BEND-FREE (default)", False, OUTDIR),
                          ("with pitch bend", True, OUTDIR + "_bend")):
        print("\n%s" % label)
        print("%-28s %6s %6s %7s" % ("file", "gtr", "bass", "bends"))
        for p, ng, nb, nx in build(use_bend=ub, outdir=od):
            print("%-28s %6d %6s %7s" % (os.path.basename(p), ng,
                                         nb if nb else "-", nx if nx else "-"))
