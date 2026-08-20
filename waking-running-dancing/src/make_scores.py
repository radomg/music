#!/usr/bin/env python3
"""
Write MusicXML scores for every section, from the ungrooved source.

Run after build_band.py. Output goes to ../scores/.
"""

import os
import build_band as B
import solos as SO
import score as SC

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scores")

# section slug -> (builder, label, is_triplet)
SECTIONS = [(s[0], s[1], s[2], s[3]) for s in B.SECTIONS]
TRIPLET = {"3b_triplet"}


def clean_source(fn, cfg, slug, phrases=2):
    """
    The parts as written, before swing, humanize or accents.

    Two phrases rather than four: the score is for reading, and four identical
    statements of the same eight bars is padding on the page. A repeat mark
    says it better, and any notation program will add one.
    """
    gtr, low, high, bass, solo = [], [], [], [], []
    for r in range(phrases):
        out = fn(offset=r * B.BAR)
        g, lo, b = out[0], out[1], out[2]
        gtr += g
        low += lo
        bass += b
        if cfg.get("solo"):
            solo += SO.build(cfg["solo"], r, r * B.BAR)
        if cfg.get("high_melody"):
            plan = cfg["high_melody"]
            high += B.high_melody(plan[r % len(plan)], r * B.BAR, g + lo)
    # Clip anything ringing past the last bar line. In performance a note
    # bleeding into the next phrase is correct; on the page it adds an empty
    # extra measure with a tie into nothing.
    end = phrases * B.BAR
    clip = lambda ns: [(p, s, min(l, end - s), v) for p, s, l, v in ns
                       if s < end and min(l, end - s) > 20]
    return clip(gtr + low), clip(high), clip(solo), clip(bass)


def main():
    os.makedirs(OUT, exist_ok=True)
    written = []
    for slug, name, fn, cfg in SECTIONS:
        fn2, cfg2 = B.resolve(fn, cfg, False)
        gtr, high, solo, bass = clean_source(fn2, cfg2, slug)
        # Sections whose guitar rings across its own attacks are notated as
        # the attack rhythm plus a let-ring marking, which is how guitar music
        # is written; otherwise the cascade alone needs eight voices.
        RINGING = {"3d_cascade", "3f_sparse"}
        parts = [("Guitar", gtr, {"octave_down": 1,
                                  "ring": slug in RINGING})]
        if high:
            parts.append(("High E", high, {"octave_down": 1}))
        if solo:
            parts.append(("Solo", solo, {"octave_down": 1,
                                         "triplet": slug in TRIPLET}))
        if bass:
            parts.append(("Bass", bass, {"octave_down": 1}))
        fname = B.FILENAMES[slug].replace(".mid", ".musicxml")
        path = os.path.join(OUT, fname)
        bars = SC.write_score(path, parts, name)
        written.append((fname, len(parts), bars))
    for f, p, b in written:
        print("%-24s %d parts, %d bars" % (f, p, b))


if __name__ == "__main__":
    main()
