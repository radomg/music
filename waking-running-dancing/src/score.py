#!/usr/bin/env python3
"""
MusicXML score export.

Writes .musicxml, which opens in MuseScore, Finale, Sibelius, Dorico and most
notation software. Standard library only, like everything else here.

The score is generated from the UNGROOVED source, not from the rendered MIDI.
Humanize moves onsets by up to seven ticks and swing displaces off-beats by
another twenty or more; notated literally that produces 128th rests, ties
across nothing, and durations no player could read. The performance data and
the notation are different artefacts of the same piece, and only one of them
should be quantised.

What this does NOT attempt:
  - drum notation (a percussion staff needs its own mapping and clef)
  - the pitch-bend version's slides and vibrato (notate as plain notes)
  - beaming decisions (left to the notation program, which does it better)
"""

import os
import xml.sax.saxutils as sx

PPQ = 480
DIVISIONS = 480          # MusicXML divisions per quarter note
BEATS_PER_BAR = 4

# note type by duration in divisions
TYPES = [
    (1920, "whole", 0), (1440, "half", 1), (960, "half", 0),
    (720, "quarter", 1), (480, "quarter", 0), (360, "eighth", 1),
    (240, "eighth", 0), (180, "16th", 1), (160, "eighth", 0),
    (120, "16th", 0), (80, "16th", 0), (60, "32nd", 0), (30, "64th", 0),
]

SHARP_SPELLING = {
    0: ("C", 0), 1: ("C", 1), 2: ("D", 0), 3: ("D", 1), 4: ("E", 0),
    5: ("F", 0), 6: ("F", 1), 7: ("G", 0), 8: ("G", 1), 9: ("A", 0),
    10: ("A", 1), 11: ("B", 0),
}

# A major has F#, C#, G#. Anything else needs an explicit accidental.
KEY_SHARPS = {6, 1, 8}


def _spell(midi):
    step, alter = SHARP_SPELLING[midi % 12]
    octave = midi // 12 - 1
    return step, alter, octave


def _note_type(dur):
    """Nearest notatable type at or below `dur`, with dot count."""
    for d, t, dots in TYPES:
        if dur >= d - 4:
            return t, dots, d
    return "64th", 0, 30


def _split(dur):
    """Break a duration into notatable pieces, longest first."""
    out = []
    left = dur
    guard = 0
    while left > 24 and guard < 12:
        t, dots, d = _note_type(left)
        out.append((t, dots, min(d, left)))
        left -= d
        guard += 1
    return out or [("quarter", 0, dur)]


def _xml_note(midi, dur, ntype, dots, chord=False, tie=None,
              triplet=False, accidental=None, voice=1):
    p = []
    p.append("        <note>")
    if chord:
        p.append("          <chord/>")
    if midi is None:
        p.append("          <rest/>")
    else:
        step, alter, octave = _spell(midi)
        p.append("          <pitch>")
        p.append("            <step>%s</step>" % step)
        if alter:
            p.append("            <alter>%d</alter>" % alter)
        p.append("            <octave>%d</octave>" % octave)
        p.append("          </pitch>")
    p.append("          <duration>%d</duration>" % dur)
    p.append("          <voice>%d</voice>" % voice)
    if tie:
        p.append('          <tie type="%s"/>' % tie)
    p.append("          <type>%s</type>" % ntype)
    for _ in range(dots):
        p.append("          <dot/>")
    if accidental:
        p.append("          <accidental>%s</accidental>" % accidental)
    if triplet:
        p.append("          <time-modification>")
        p.append("            <actual-notes>3</actual-notes>")
        p.append("            <normal-notes>2</normal-notes>")
        p.append("          </time-modification>")
    if tie:
        p.append("          <notations><tied type=\"%s\"/></notations>" % tie)
    p.append("        </note>")
    return p


def _accidental_for(midi, spelled_alter):
    """
    An explicit accidental where the note is outside A major.

    The blue notes are the reason this exists: C natural and D# are the flat
    third and flat fifth, and a reader needs to see them marked. G natural
    likewise - it is the seventh of A7 and appears constantly, but the key
    signature says G sharp.
    """
    pc = midi % 12
    if pc in KEY_SHARPS:
        return None                       # covered by the key signature
    if spelled_alter == 1:
        return "sharp"                    # D#, A# - outside the key
    if pc in (7, 0, 2, 4, 9, 11):
        # G, C, D, E, A, B naturals. Only G and C contradict the signature.
        return "natural" if pc in (7, 0) else None
    return None


def let_ring(notes, grid=120):
    """
    Clip each note to the next attack, for sections that ring.

    The cascade holds every note two full beats over a texture attacking four
    times a bar, which is eight simultaneous voices - true as sound, illegible
    as notation. Guitar music writes the attack rhythm and marks the passage
    "let ring", leaving the sustain to the player. This does the same: the
    score shows what is struck and when, and a `lasciare vibrare` direction
    carries the rest.
    """
    out = []
    starts = sorted({int(round(s / float(grid))) * grid for _p, s, _l, _v in notes})
    for p, s, l, v in notes:
        qs = int(round(s / float(grid))) * grid
        nxt = [t for t in starts if t > qs]
        cap = (nxt[0] - qs) if nxt else l
        out.append((p, s, max(grid, min(l, cap)), v))
    return out


def split_voices(notes, grid=120):
    """
    Assign notes to voices so that no voice contains overlapping notes.

    A guitar part where a bass note rings for two beats under a melody moving
    in quarters is two voices, not one - written as a single sequence the
    durations sum to more than the bar holds. Onsets are quantised to a 16th
    first, so a deliberate 6-tick strum roll becomes a chord rather than five
    separate entries.
    """
    # Quantise LENGTH as well as onset. The source shortens every note for
    # articulation - a quarter is written 465 ticks so the next one speaks
    # cleanly - and notated literally that becomes a dotted eighth followed by
    # a 16th rest, on every note in the piece. The legato overlaps do the
    # opposite: a hammer-on written 10 ticks long into its neighbour reads as
    # two voices colliding. Rounding both to the 16th grid removes the
    # performance detail that has no business on a page.
    q = []
    for p, s, l, v in notes:
        qs = int(round(s / float(grid))) * grid
        ql = max(grid, int(round(l / float(grid))) * grid)
        q.append((qs, p, ql, v))
    q.sort(key=lambda n: (n[0], -n[1]))
    voices = []
    for s, p, l, v in q:
        for voice in voices:
            fits = True
            for vs, _vp, vl, _vv in voice:
                if s == vs and l == vl:
                    continue          # same onset and length: a chord, not a
                                      # collision. Without this every note of
                                      # a strummed triad claimed its own voice
                                      # and Running notated as nine staves of
                                      # one note each.
                if not (s >= vs + vl - 8 or s + l <= vs + 8):
                    fits = False
                    break
            if fits:
                voice.append((s, p, l, v))
                break
        else:
            voices.append([(s, p, l, v)])
    return [[(p, s, l, v) for s, p, l, v in voice] for voice in voices]


def part_to_measures(notes, bars, triplet=False, transpose_display=0,
                     ring=False):
    """
    Turn (pitch, start, length, velocity) into MusicXML measures.

    Notes starting at the same tick become a chord. Gaps become rests. Notes
    crossing a bar line are split and tied. Overlaps are trimmed rather than
    rendered as chords, because a guitar part where every voice rings into the
    next is correct as performance and unreadable as notation.
    """
    if ring:
        notes = let_ring(notes)
    voices = split_voices(notes)
    out = []
    for bar in range(bars):
        lo = bar * BEATS_PER_BAR * DIVISIONS
        hi = lo + BEATS_PER_BAR * DIVISIONS
        lines = ['    <measure number="%d">' % (bar + 1)]
        if bar == 0:
            lines += [
                "      <attributes>",
                "        <divisions>%d</divisions>" % DIVISIONS,
                "        <key><fifths>3</fifths></key>",
                "        <time><beats>4</beats><beat-type>4</beat-type></time>",
                "        <clef><sign>G</sign><line>2</line>"
                "<clef-octave-change>-1</clef-octave-change></clef>"
                if transpose_display else
                "        <clef><sign>G</sign><line>2</line></clef>",
                "      </attributes>",
            ]
            if ring:
                lines += [
                    "      <direction placement=\"above\">",
                    "        <direction-type><words>let ring</words>"
                    "</direction-type>",
                    "      </direction>",
                ]
        for vi, voice in enumerate(voices):
            if vi:
                # rewind the cursor and write the next voice over the same bar
                lines.append("      <backup><duration>%d</duration></backup>"
                             % (BEATS_PER_BAR * DIVISIONS))
            by_onset = {}
            for p, s, l, v in voice:
                if lo <= s < hi:
                    by_onset.setdefault(s, []).append((p, l))
            pos = lo
            for o in sorted(by_onset):
                if o > pos:
                    for t, dots, d in _split(o - pos):
                        lines += _xml_note(None, d, t, dots, voice=vi + 1)
                    pos = o
                group = by_onset[o]
                longest = max(l for _p, l in group)
                avail = min(longest, hi - o)
                t, dots, d = _note_type(avail)
                d = min(d, avail)
                tie = "start" if o + longest > hi - 8 else None
                for k, (p, l) in enumerate(group):
                    _st, alter, _oc = _spell(p)
                    acc = _accidental_for(p, alter)
                    lines += _xml_note(p, d, t, dots, chord=(k > 0), tie=tie,
                                       triplet=triplet, accidental=acc,
                                       voice=vi + 1)
                pos = o + d
            if pos < hi:
                for t, dots, d in _split(hi - pos):
                    lines += _xml_note(None, d, t, dots, voice=vi + 1)
        lines.append("    </measure>")
        out += lines
    return out


def write_score(path, parts, title, composer="Rado"):
    """
    parts: list of (name, notes, options) where options may set
           'triplet' and 'octave_down'.
    """
    bars = 0
    for _n, notes, _o in parts:
        if notes:
            end = max(s + l for _p, s, l, _v in notes)
            bars = max(bars, int(-(-end // (BEATS_PER_BAR * DIVISIONS))))

    x = ['<?xml version="1.0" encoding="UTF-8"?>',
         '<!DOCTYPE score-partwise PUBLIC '
         '"-//Recordare//DTD MusicXML 3.1 Partwise//EN" '
         '"http://www.musicxml.org/dtds/partwise.dtd">',
         '<score-partwise version="3.1">',
         "  <work><work-title>%s</work-title></work>" % sx.escape(title),
         "  <identification><creator type=\"composer\">%s</creator>"
         "</identification>" % sx.escape(composer),
         "  <part-list>"]
    for i, (name, _notes, _o) in enumerate(parts):
        x.append('    <score-part id="P%d"><part-name>%s</part-name>'
                 "</score-part>" % (i + 1, sx.escape(name)))
    x.append("  </part-list>")
    for i, (name, notes, opts) in enumerate(parts):
        x.append('  <part id="P%d">' % (i + 1))
        x += part_to_measures(notes, bars,
                              triplet=opts.get("triplet", False),
                              transpose_display=opts.get("octave_down", 0),
                              ring=opts.get("ring", False))
        x.append("  </part>")
    x.append("</score-partwise>")
    with open(path, "w") as f:
        f.write("\n".join(x) + "\n")
    return bars
