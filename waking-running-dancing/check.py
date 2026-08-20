#!/usr/bin/env python3
"""Summarise every MIDI file in the repo: tracks, notes, duration."""
import struct, glob, os

def read_vlq(b, i):
    n = 0
    while True:
        c = b[i]; i += 1
        n = (n << 7) | (c & 0x7F)
        if not c & 0x80:
            return n, i

def parse(path):
    d = open(path, "rb").read()
    _h, fmt, ntrk, div = struct.unpack(">IHHH", d[4:14])
    # read the tempo rather than assuming it - the rock version runs at 92
    # and every duration was reported as if it were 66
    bpm = 120.0
    k = d.find(b"\xFF\x51\x03")
    if k > 0:
        bpm = 60_000_000.0 / int.from_bytes(d[k+3:k+6], "big")
    i, tracks = 14, []
    for _ in range(ntrk):
        tl = struct.unpack(">I", d[i+4:i+8])[0]
        end, j, t = i + 8 + tl, i + 8, 0
        run, act, notes, name = None, {}, [], None
        while j < end:
            dt, j = read_vlq(d, j); t += dt
            st = d[j]
            if st == 0xFF:
                j += 1; mt = d[j]; j += 1
                ln, j = read_vlq(d, j)
                if mt == 0x03: name = d[j:j+ln].decode("ascii", "replace")
                j += ln; continue
            if st & 0x80: run = st; j += 1
            else: st = run
            hi = st & 0xF0
            if hi in (0x80, 0x90):
                p, v = d[j], d[j+1]; j += 2
                if hi == 0x90 and v > 0: act.setdefault(p, []).append((t, v))
                else:
                    s, v0 = act[p].pop(0); notes.append((p, s, t - s, v0))
            elif hi == 0xC0: j += 1
            elif hi in (0xA0, 0xB0, 0xE0): j += 2
        if notes: tracks.append((name, notes))
        i = end
    return div, tracks, bpm

for d in ("acoustic", "band", "rock"):
    print("\n%s/" % d)
    for f in sorted(glob.glob(d + "/*.mid")):
        div, tr, bpm = parse(f)
        n = [x for _nm, ns in tr for x in ns]
        secs = max(x[1] + x[2] for x in n) * 60.0 / (div * bpm)
        print("  %-18s %d tracks %5d notes %6.1f s @%3.0f  %s" % (
            os.path.basename(f), len(tr), len(n), secs, bpm,
            ", ".join(nm for nm, _ in tr)))
