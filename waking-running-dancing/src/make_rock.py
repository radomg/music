#!/usr/bin/env python3
"""
Build the rock version by PATCHING the band version.

The first attempt at this was written from scratch, with its own riffs and its
own drum patterns. That threw away everything the band version had earned -
the Waking motif, the blue notes, the transitions carrying the lead across
section joins, the continuous line over the medley, the harmonised Dancing.
It was a different piece that happened to use the same chords.

This is the same piece, arranged louder. Nothing melodic changes. What changes
is what a rock arrangement actually changes:

  TEMPO      84 rather than 66. Enough to drive; not so fast that the ground
             loses its weight. 92 was too quick - at that pace the sparse
             sections stop being sparse and start sounding under-written.

  VOICING    only where chords are STRUCK. The strummed section becomes power
             chords, because a major third at gain generates intermodulation
             the ear reads as dissonance. The arpeggiated sections keep their
             thirds - they are single notes in sequence, never stacked, and
             stripping them would gut the melodies.

  WEIGHT     the guitar is doubled an octave down in the driving sections
             only, and the bass fills out to eighths where it was sparse.

  KIT        harder patterns, crash accents on section entries.
"""

import os

s = open('build_band.py').read()

# ---------------------------------------------------------------- tempo
s = s.replace("TEMPO_BPM  = 66", "TEMPO_BPM  = 84")

# ------------------------------------------------------- patches and output
s = s.replace('GTR_PROGRAM  = 25', 'GTR_PROGRAM  = 30')     # distortion
s = s.replace('SOLO_PROGRAM = 26', 'SOLO_PROGRAM = 29')     # overdrive
s = s.replace('HIGH_PROGRAM = 25', 'HIGH_PROGRAM = 27')     # clean electric
s = s.replace('DRONE_PROGRAM = 25', 'DRONE_PROGRAM = 30')   # feedback
s = s.replace('"out_band")', '"out_rock")')

# ------------------------------------------------------------ power chords
s = s.replace('''def chords_strummed(offset=0):''',
'''def to_power(notes, beat=BEAT):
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


def chords_strummed(offset=0):''')

s = s.replace('''    g = S.build(CHORD_PATTERN, voices, beat=BEAT, sixteenth=S16TH,
                offset=offset)
    return g, [], []''',
'''    g = S.build(CHORD_PATTERN, voices, beat=BEAT, sixteenth=S16TH,
                offset=offset)
    g = to_power(g)
    # doubled an octave down for weight - the one section that should feel
    # like a wall rather than a guitar
    g = g + [(p - 12, st + 4, l, max(1, v - 18)) for p, st, l, v in g
             if p - 12 >= 40]
    return g, [], []''')

# The upper voice exists to fill a triad out - it adds the third over D and E
# and the seventh over A. In a power-chord section that is precisely the note
# being removed, so it is switched off there rather than fought.
s = s.replace('''        if r >= 1 and ADD_UPPER_VOICE:''',
'''        if ADD_UPPER_VOICE and not cfg.get("no_upper"):''')
# matched on the generated text, not on make_band's source string - by the
# time this runs the config line has already been rewritten once
s = s.replace("dict(kit=DR.RUNNING, blue=True,",
              "dict(kit=DR.RUNNING, no_upper=True, blue=True,")

# ------------------------------------------------------------------- kit
s = s.replace('''    if cfg.get("kit"):''', '''    if cfg.get("kit"):''')
s = s.replace('''            kit += DR.render(cfg["kit"], offset=offset + r * BAR,
                             vel_scale=cfg.get("kit_gain", 1.0),
                             sixteenth=cfg.get("kit_step", DR.S16))''',
'''            kg = cfg.get("kit_gain", 1.0)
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
                            int(round(112 * min(1.0, kg)))))''')

# ------------------------------------------------------------------ bass
s = s.replace('''def bass_theme(offset=0):''',
'''def bass_quarters(offset=0, vel=96):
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


def bass_theme(offset=0):''')
# Dancing keeps a simpler bass. Straight eighths under a triplet guitar is
# two against three for the whole section - a legitimate polyrhythm, but here
# it just blurs the lilt the section exists for.
s = s.replace('    return g, [], bass_held(offset)',
              '    return g, [], bass_quarters(offset)')
s = s.replace('late_bass=lambda o: bass_held(o, anticipate=(2, 6)),',
              'late_bass=lambda o: bass_eighths(o),')

# ----------------------------------------------------------------- bells
# Sitting gets a bell layer, above everything else. The section already tops
# out at D6, so from D#6 up the register is empty and a bell sits there
# without competing - which is where these instruments want to be anyway.
#
# Two strikes a phrase, not more. What makes Sitting work is its space: the
# offbeat chops leave the downbeat open and a quarter of the section silent.
# A bell every beat would fill exactly that gap and become a part; a bell
# every four beats stays atmosphere.
#
# Written twice, tubular bells then glockenspiel, so both can be heard and
# one chosen. They are on separate channels and never sound together.
s = s.replace('''DRONE_CH     = 4''',
'''BELL_CH      = 7
BELL_PROGRAM = 14          # 14 Tubular Bells
GLOCK_CH     = 8
GLOCK_PROGRAM = 9          # 9 Glockenspiel
DRONE_CH     = 4''')

s = s.replace('''def write_midi(path, gtr, low, high, drone, bass, name, bends=None,
               solo=None, kit=None, voc=None):''',
'''def write_midi(path, gtr, low, high, drone, bass, name, bends=None,
               solo=None, kit=None, voc=None, bell=None, glock=None):''')
s = s.replace('''    if kit:
        # no program change - channel 10 is percussion by definition
        tracks.append(notes_to_track(kit, "Drums", 0, DRUM_CH))''',
'''    if bell:
        tracks.append(notes_to_track(bell, "Bells", BELL_PROGRAM, BELL_CH))
    if glock:
        tracks.append(notes_to_track(glock, "Glockenspiel", GLOCK_PROGRAM,
                                     GLOCK_CH))
    if kit:
        # no program change - channel 10 is percussion by definition
        tracks.append(notes_to_track(kit, "Drums", 0, DRUM_CH))''')

s = s.replace('''def to_power(notes, beat=BEAT):''',
'''# Chord tones per beat, in the vibraphone register - above the guitar chops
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


def to_power(notes, beat=BEAT):''')

# Wire the bells into the section builder and the assembled piece. Sitting is
# the only section that gets them.
s = s.replace('''    solo, kit, voc = [], [], []''',
              '''    solo, kit, voc = [], [], []
    bell, glock = [], []''')
# anchored on the drone block, which is stable text - "if cfg.get(\"kit\"):"
# had already been rewritten by the kit-balance patch and no longer matched
s = s.replace('''        if cfg.get("vocal"):''',
'''        if cfg.get("bells"):
            bell += bells(offset + r * BAR,
                          style=VIB_ORDER[r % len(VIB_ORDER)])
            glock += []
        if cfg.get("vocal"):''')
s = s.replace('''    return g, lo, high, drone, b, bends, solo, kit, voc''',
              '''    return g, lo, high, drone, b, bends, solo, kit, voc, bell, glock''')
s = s.replace('''        g, lo, high, drone, b, bends, solo, kit, voc = section_notes(fn, cfg)''',
              '''        g, lo, high, drone, b, bends, solo, kit, voc, bell, glock = section_notes(fn, cfg)''')
s = s.replace('''            g, lo, high, drone, b, _bends, solo, kit, voc = section_notes(fn, cfg)''',
              '''            g, lo, high, drone, b, _bends, solo, kit, voc, _bl, _gl = section_notes(fn, cfg)''')
s = s.replace('''        write_midi(path, g, lo, high, drone, b, name, bends, solo, kit, voc)''',
              '''        write_midi(path, g, lo, high, drone, b, name, bends, solo, kit,
                   voc, bell, glock)''')
# Anchored on the INTRO line, not on the allsolo line. Inserting a line
# between "allsolo, allkit, allvoc = ..." and "pos = 0" broke the intro
# patch's own two-line anchor, and the whole piece silently lost its
# eight-beat offset - which is why the bells appeared to land in Talking.
# Inserted BEFORE the allsolo line, not after it. The intro patch runs later
# in this file and anchors on the two lines "allsolo, allkit, allvoc = ..."
# followed by "pos = 0"; putting anything between them breaks that match and
# the piece silently loses its intro offset.
s = s.replace('''    allsolo, allkit, allvoc = [], [], []''',
              '''    allbell, allglock = [], []
    allsolo, allkit, allvoc = [], [], []''')
s = s.replace('''        allvoc += [(p, s + pos, l, v) for p, s, l, v in voc]''',
'''        allvoc += [(p, s + pos, l, v) for p, s, l, v in voc]
        allbell += [(p, s + pos, l, v) for p, s, l, v in bell]
        allglock += [(p, s + pos, l, v) for p, s, l, v in glock]''')
s = s.replace('''               allbend, allsolo, allkit, allvoc)''',
              '''               allbend, allsolo, allkit, allvoc,
               G.sanitize(allbell), G.sanitize(allglock))''')
s = s.replace("dict(kit=DR.SITTING, kit_gain=0.8,",
              "dict(kit=DR.SITTING, kit_gain=0.8, bells=True,")
# Dreaming too, but at the sparse setting only. It is the closing section and
# the sparsest thing in the piece, so bells there answer Sitting and tie the
# ending back to it - but two strikes a phrase, never the build. Dreaming's
# identity is its silence, and the whole reason Sitting's bells work is that
# they grow; giving the same growth to two sections would make neither
# special.
s = s.replace("dict(kit=DR.DREAMING, kit_gain=0.8,",
              "dict(kit=DR.DREAMING, kit_gain=0.8, bells=True, bells_style=\"sparse\",")
s = s.replace('''            bell += bells(offset + r * BAR,
                          style=VIB_ORDER[r % len(VIB_ORDER)])''',
'''            bell += bells(offset + r * BAR,
                          style=cfg.get("bells_style")
                          or VIB_ORDER[r % len(VIB_ORDER)])''')

# The medley's last two bars quote Dreaming and Waking, which have the two
# sparsest kits in the piece - 3 and 5 hits. So the drums fall away exactly
# where the piece is at its peak, and the final crash arrives out of silence.
# A rock arrangement puts a FILL there: the bar before the last chord builds
# rather than empties.
s = s.replace('''            allkit += mkt''',
'''            allkit += mkt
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
                allkit.append((36, _fill + k * BEAT, 60, 112))''')

# The medley carried no bells at all - they were unpacked from section_notes
# and thrown away. The Sitting bar gets them back, in the downbeat style
# rather than whichever style that phrase happened to use, so the quote reads
# as the section rather than as one moment of it.
s = s.replace('''            allsolo += MS.build(pos)''',
'''            allsolo += MS.build(pos)
            # Bar 5 of the medley quotes Sitting, and the medley alternates
            # halves of the ground - bar 5 is an even bar, so it covers beats
            # 1-4. Taking the bells from beats 5-8 put the wrong four chords
            # against it.
            _sit = pos + 4 * 4 * BEAT
            allbell += [(p, _sit + st, l, v)
                        for p, st, l, v in bells(0, style="downbeat")
                        if st < 4 * BEAT]''')

# ---------------------------------------------------------------- chops
# The two slow sections hold their chords - Sitting rings across its own
# attacks and Dreaming holds one chord for two bars. Sustained distortion
# there is a wash with nothing in it, and it is where the kit gets buried
# worst, because there is no gap for a snare to speak into.
#
# Chops replace the sustain with short muted stabs: the same chord, the same
# harmony, struck and stopped. Rhythm guitar playing rather than holding. The
# silence between the stabs is what lets the drums through.
s = s.replace('''def to_power(notes, beat=BEAT):''',
'''def chop(notes, beat=BEAT, per_beat=2, length=None):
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


def to_power(notes, beat=BEAT):''')

# Applied to Sitting, not Dreaming. Dreaming is the sparsest thing in the
# piece and chopping its held chords took it from 98 notes to 300 - the
# section's whole identity is its silence. Sitting is the one that rings
# continuously, and a continuous wash of distortion is exactly where a
# backbeat vanishes.
# Sitting's cascade is four voices per beat, each ringing two beats. Chopping
# them individually gave eight attacks a beat and no silence at all - denser
# than the wash it replaced. The chord has to be chopped as a UNIT: root and
# fifth, struck twice a beat and stopped. Same harmony, a third of the notes,
# and gaps the snare can speak into.
s = s.replace('''        for j, p in enumerate(voices):
            g.append((p, t + j * S16TH, BEAT * 2, 84 - j * 3))
    return g, [], bass_held(offset, vel=70)''',
'''        # Offbeat chops, an octave higher. Every beat treated the same: the
        # chord on the "and", the downbeat left to the bass and the ride.
        # The chops carry the section; the single note on the downbeat is
        # the upper voice passing through and should stay under them.
        r = ROOT[i] + 24
        at = t + E8TH
        g.append((r, at, E8TH - 100, 108))
        g.append((r + 7, at + 6, E8TH - 106, 102))
        g.append((r + 12, at + 12, E8TH - 112, 94))
    return g, [], bass_held(offset, vel=70)''')

# -------------------------------------------------------------- rock phrasing
# The Talking and Smiling lines were written for an acoustic arrangement: even
# note values, every note a different pitch, no repetition. That reads as a
# melody, not as a rock lead.
#
# What makes a lead sound like rock, with no pitch bend available:
#   REPEATED NOTES - a rock lick hammers the same pitch two or three times.
#                    Melodic writing avoids that; rock lives on it.
#   TRIPLET BURSTS - three fast notes crammed into one beat, then space.
#   PENTATONIC     - the G natural and the blue notes, leaned on rather than
#                    passed through.
# The pitches stay chord tones; only the rhythm and repetition change.
s = s.replace('''    if solo and cfg.get("solo_octaves"):''',
'''    if solo and cfg.get("rock_phrasing"):
        _r = []
        for i, (p, st, l, v) in enumerate(sorted(solo, key=lambda n: n[1])):
            _r.append((p, st, min(l, S16TH * 2 - 20), v))
            gap = 0
            if i + 1 < len(solo):
                nxt = sorted(solo, key=lambda n: n[1])[i + 1]
                gap = nxt[1] - st
            # repeat the note where there is room - the single most audible
            # difference between a written melody and a played lick
            if gap >= 3 * S16TH:
                _r.append((p, st + S16TH * 2, S16TH - 15, max(1, v - 12)))
            if gap >= 4 * S16TH:
                _r.append((p, st + S16TH * 3, S16TH - 15, max(1, v - 6)))
        solo = _r
    if solo and cfg.get("solo_octaves"):''')

s = s.replace("dict(kit=DR.TALKING, solo_octaves=True, blue=True,",
              "dict(kit=DR.TALKING, rock_phrasing=True, solo_octaves=True, blue=True,")
# Smiling's line already runs in eighths, so there is no room between notes
# for a repeat - rock_phrasing does nothing to it. Octave doubling is the
# device that fits a fast line: the same notes, twice the weight.
s = s.replace("dict(kit=DR.SMILING, blue=True,",
              "dict(kit=DR.SMILING, solo_octaves=True, blue=True,")

# ------------------------------------------------------------ solo register
# A lead an octave down gets buried: the rhythm guitar sits in A3-A4 almost
# continuously, and a straight transposition puts 98-100% of solo notes inside
# it. Two ways to go low and still be heard, and they suit different sections.
#
# OCTAVES - the lead doubles itself an octave below. Classic rock lead: the
# lower octave gives the weight, the upper stays above the rhythm and keeps it
# audible. Used where the rhythm part is busy.
#
# DROPPED - a straight octave down, used only in Dreaming, which is the one
# section sparse enough to leave the register empty. The whole point of that
# section is its silences, so there is room below for once.
s = s.replace('''    if solo and cfg.get("blue"):''',
'''    if solo and cfg.get("solo_octaves"):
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
    if solo and cfg.get("blue"):''')

s = s.replace("dict(kit=DR.TALKING, blue=True,",
              "dict(kit=DR.TALKING, solo_octaves=True, blue=True,")
s = s.replace("solo=\"3f_sparse\", solo_from=0, solo_skip_bar=True,",
              "solo=\"3f_sparse\", solo_from=0, solo_skip_bar=True,")

# ------------------------------------------------------- the medley, low bar
# The medley solo is one continuous line and does not follow the sections -
# that is the point of it. But bar 7 quotes Dreaming, which now has a low
# solo, and that bar is already the line's descent: C#5 A4 G#4 on its way
# home. Dropping just that bar an octave echoes the section, deepens the
# descent, and makes the return to A4 in the final bar a lift rather than a
# continuation. One bar, in the rock build only.
s = s.replace('''            allsolo += MS.build(pos)''',
'''            allsolo += MS.build(pos)''')

# ---------------------------------------------------------------- the intro
# A single note, a quarter of silence, then the same note again swelling into
# feedback before the theme starts. Distortion is the only voice here that can
# hold a note without an envelope closing on it, and an intro that exploits
# that says what the arrangement is before a bar has been played.
#
# The feedback is written as the fundamental with its octave and twelfth
# entering after it and rising in level - which is what a guitar actually does
# as it feeds back: the harmonic overtakes the note.
s = s.replace('''def build_sequence(use_bend, outdir):''',
'''INTRO_BEATS = 8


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


def build_sequence(use_bend, outdir):''')

s = s.replace('''    allsolo, allkit, allvoc = [], [], []
    pos = 0''',
'''    allsolo, allkit, allvoc = [], [], []
    _ig, _ib = intro(0)
    allg += _ig
    allb += _ib
    pos = INTRO_BEATS * BEAT''')


# ------------------------------------------------------------- the pause
# The rest between Waking and Running doubles from two beats to four. At two
# it was a breath; at four the chord has time to decay into feedback, which is
# the one thing this arrangement's guitar can do that the others cannot. The
# ring extends with it, so the chord sustains the whole way rather than
# stopping and leaving silence.
s = s.replace('''    PAUSE_AFTER = {0}
    GAP = 2 * BEAT''',
'''    PAUSE_AFTER = {0}
    GAP = 4 * BEAT''')

# --------------------------------------------------------------- the ending
# The piece opens on one sustained A and closes on the same thing. The A9 the
# other versions end on contains a major third, which is the note this whole
# arrangement removes; bookending with the bare octave says the ending belongs
# to THIS version rather than being inherited from the acoustic one.
s = s.replace('''            _hi, _g, last = final_chord_medley(pos)''',
'''            _hi, _g, last = final_chord_medley(pos)
            _outro = last + BEAT''')
s = s.replace('''            allhi.append(_hi)
            allg.append(_g)''',
'''            # no added ninth and no third - the same two notes as the intro
            # One strike on the closing chord. The piece opens on a bare A
            # and closes on the same, and a bell over it is the only voice
            # that can ring the full eight beats without being re-struck.
            allbell.append((81, _outro + 20, 8 * BEAT, 76))
            allg.append((57, _outro, 8 * BEAT, 80))
            allg.append((45, _outro + 10, 8 * BEAT, 74))
            allb.append((33, _outro, 8 * BEAT, 70))''')


# ------------------------------------------------------------- the pause
# The rest between Waking and Running doubles from two beats to four. At two
# it was a breath; at four the chord has time to decay into feedback, which is
# the one thing this arrangement's guitar can do that the others cannot. The
# ring extends with it, so the chord sustains the whole way rather than
# stopping and leaving silence.
s = s.replace('''    PAUSE_AFTER = {0}
    GAP = 2 * BEAT''',
'''    PAUSE_AFTER = {0}
    GAP = 4 * BEAT''')

# --------------------------------------------------------------- the ending
# Distortion sustains where an acoustic decays - a held power chord at gain
# rings until it is stopped, and a rock arrangement ends on that rather than
# on a 2-second decay. The closing chord is extended to eight beats and the
# top voices are given the longest tails, so the fundamental fades before the
# ninth does and the last thing audible is the colour rather than the root.
s = s.replace('''            ring_to = last + 3 * BEAT''',
              '''            ring_to = last + 8 * BEAT''')

# the kit stops before the sustain rather than playing through it, but the
# crash is what a rock ending actually is - it decays with the chord
s = s.replace('''    allsolo, allkit = G.sanitize(allsolo), G.sanitize(allkit)''',
'''    if allkit:
        _lastbeat = max(n[1] for n in allg)
        allkit.append((49, _lastbeat, 60, 118))      # crash on the final chord
        allkit.append((36, _lastbeat, 60, 114))      # and the kick under it
    allsolo, allkit = G.sanitize(allsolo), G.sanitize(allkit)''')

# NOTE: this must come after the 8-beat extension is written, or it is simply
# overwritten by it. The medley's own chord now decays into the outro instead
# of ringing through it.
s = s.replace('''            ring_to = last + 8 * BEAT''',
              '''            ring_to = last + BEAT - 40''')

open('build_rock.py', 'w').write(s)
print("build_rock.py written from build_band.py")
