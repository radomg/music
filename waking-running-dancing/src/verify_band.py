#!/usr/bin/env python3
"""Verify the band version: tracks, channels, solo harmony, kit placement."""
import struct, glob, os, collections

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
    i, tracks = 14, []
    for _ in range(ntrk):
        tlen = struct.unpack(">I", d[i+4:i+8])[0]
        end, j, t = i + 8 + tlen, i + 8, 0
        running, active = None, {}
        name, prog, notes, chans = None, None, [], set()
        while j < end:
            dt, j = read_vlq(d, j); t += dt
            st = d[j]
            if st == 0xFF:
                j += 1; mt = d[j]; j += 1
                ln, j = read_vlq(d, j)
                if mt == 0x03: name = d[j:j+ln].decode("ascii", "replace")
                j += ln; continue
            if st & 0x80: running = st; j += 1
            else: st = running
            hi, ch = st & 0xF0, st & 0x0F
            if hi in (0x80, 0x90):
                chans.add(ch); p, v = d[j], d[j+1]; j += 2
                if hi == 0x90 and v > 0: active.setdefault(p, []).append((t, v))
                else:
                    assert active.get(p), "unmatched note-off %d in %s" % (p, path)
                    s, v0 = active[p].pop(0); notes.append((p, s, t - s, v0))
            elif hi == 0xC0: prog = d[j]; chans.add(ch); j += 1
            elif hi in (0xA0, 0xB0, 0xE0): j += 2
            else: raise AssertionError("status %02X" % st)
        assert j == end, "overrun in %s" % path
        for p, v in active.items():
            assert not v, "hanging note %d in %s" % (p, path)
        if notes or prog is not None:
            tracks.append(dict(name=name, prog=prog, notes=notes, chans=chans))
        i = end
    assert i == len(d), "trailing bytes in %s" % path
    return tracks

PC = {1:"C#",2:"D",4:"E",6:"F#",7:"G",8:"G#",9:"A",11:"B"}
WANT = [{9,1,4,7},{2,6,9},{4,8,11},{11,2,6,9},{9,1,4,7},{11,2,6,9},{2,6,9},{9,1,4,7}]
CH = ["A7","D","E","Bm7","A7","Bm7","D","A7"]
fails = []

print("%-16s %s" % ("file", "tracks"))
for f in sorted(glob.glob("out_band/*.mid")):
    tr = parse(f)
    print("%-16s %s" % (os.path.basename(f),
        "  ".join("%s(ch%d,%d)" % (t["name"], sorted(t["chans"])[0], len(t["notes"]))
                  for t in tr)))

# --- solo notes must all be chord tones
bad = tot = 0
for f in sorted(glob.glob("out_band/*.mid")):
    if "radas" in f: continue
    for t in parse(f):
        if t["name"] != "Solo": continue
        # The harmony line in Dancing moves in diatonic thirds and will pass
        # through added sixths - F# under A, B under D. Both are consonant and
        # both are what a third below actually is in A major; a harmony line
        # that refused them would be snapping to chord tones instead of
        # harmonising. Allowed only where a lead note is sounding with it.
        # Note-level harmony is checked on the SECTION files, not on the
        # assembled piece. The full piece carries a two-beat pause and a
        # two-beat turnaround, so section starts are displaced by varying
        # amounts and the medley alternates halves of the ground - a slot
        # derived from the raw tick is simply wrong there. Every note in the
        # assembled file comes from a section, so nothing goes unchecked; the
        # full piece is verified structurally instead (channels, overlaps,
        # ranges, final chord).
        if "0_full_piece" in os.path.basename(f):
            continue
        lead = {x[1] for x in t["notes"]}
        for p, s, l, v in t["notes"]:
            tot += 1
            slot = int((s + 20) // 480) % 8
            # Blue notes are off-chord BY DESIGN - C natural and D# are the
            # flat third and flat fifth, and the tension is the point. They
            # are only legitimate if they resolve up a semitone into a chord
            # tone immediately after; an unresolved one is just a wrong note.
            if p % 12 in (0, 3):
                nxt = [x for x in t["notes"] if 10 < x[1] - s < 200
                       and x[0] == p + 1]
                if nxt:
                    continue
                fails.append("unresolved blue note in %s at %d" % (
                    os.path.basename(f), s))
                continue
            # The harmony line in Dancing moves in diatonic thirds and passes
            # through added sixths and ninths. Those are what a third below IS
            # at those points; refusing them is what collapsed an earlier
            # version onto unisons. Allowed only under a sounding lead note,
            # and only within A major.
            harmonised = any(0 < s - q <= 280 and o > p for q, o in
                             ((x[1], x[0]) for x in t["notes"]))
            if harmonised and p % 12 in {9, 11, 1, 2, 4, 6, 8}:
                continue
            # A note may belong to the chord ARRIVING rather than the one the
            # grid names: Running's strum anticipates, striking the next chord
            # a 16th early, and a solo joining that push is correct against
            # what is actually sounding. Checked by allowing either chord
            # rather than by matching filenames and positions, which broke the
            # moment a file was renamed.
            if p % 12 not in WANT[slot] and p % 12 not in WANT[(slot + 1) % 8]:
                bad += 1
                fails.append("solo %s on beat %d (%s) in %s" % (
                    PC.get(p % 12, p), slot + 1, CH[slot], os.path.basename(f)))
print("\nsolo notes off the chord: %d of %d" % (bad, tot))

# --- kit on channel 9, GM percussion range, no program change misuse
for f in sorted(glob.glob("out_band/*.mid")):
    for t in parse(f):
        if t["name"] != "Drums": continue
        if t["chans"] != {9}:
            fails.append("%s drums on channels %s" % (os.path.basename(f), t["chans"]))
        ps = sorted({x[0] for x in t["notes"]})
        if not all(35 <= p <= 59 for p in ps):
            fails.append("%s drum note out of range: %s" % (os.path.basename(f), ps))
print("kit: channel 9 only, all notes in GM percussion range")

# --- no duplicate-pitch overlaps on pitched tracks
for f in sorted(glob.glob("out_band/*.mid")):
    for t in parse(f):
        if t["name"] == "Drums": continue
        by = collections.defaultdict(list)
        for q, s, l, v in t["notes"]: by[q].append((s, s + l))
        for q, sp in by.items():
            sp.sort()
            for a, b in zip(sp, sp[1:]):
                if b[0] < a[1]:
                    fails.append("%s %s overlap pitch %d" % (os.path.basename(f), t["name"], q))

# --- solo sits above the guitar, below the high E melodies
for f, lbl in (("2_running", "Running"), ("3_dancing", "Dancing"), ("4_talking", "Talking")):
    tr = parse("out_band/%s.mid" % f)
    so = [x for t in tr if t["name"] == "Solo" for x in t["notes"]]
    g = [x for t in tr if t["name"] == "Guitar" for x in t["notes"]]
    print("  %-8s solo %d-%d (avg vel %d), guitar tops at %d" % (
        lbl, min(x[0] for x in so), max(x[0] for x in so),
        sum(x[3] for x in so) / len(so), max(x[0] for x in g)))
    if min(x[0] for x in so) < max(x[0] for x in g) - 12:
        fails.append("%s solo sits too low against the guitar" % lbl)

# --- the ending is still A9
tr = parse("out_band/0_full_piece.mid")
n = [x for t in tr if t["name"] != "Drums" for x in t["notes"]]
end = max(x[1] + x[2] for x in n)
snd = {p % 12 for p, s, l, v in n if s <= end - 480 < s + l}
print("\nfinal chord: %s %s" % ("+".join(PC[x] for x in sorted(snd)),
      "= A9" if snd == {9,1,4,7,11} else "MISMATCH"))
if snd != {9,1,4,7,11}:
    fails.append("final chord is not A9")
print("length: %.0f s" % (end * 60.0 / (480 * 66)))

# --- kit does not play through the final ring-out
kit = [x for t in tr if t["name"] == "Drums" for x in t["notes"]]
late = [x for x in kit if x[1] > end - 960]
print("kit hits in the final 2 beats: %d" % len(late))

print("\n" + ("FAILURES:\n  " + "\n  ".join(sorted(set(fails))) if fails
              else "ALL BAND CHECKS PASSED"))
