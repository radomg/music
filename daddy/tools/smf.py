"""Minimal Standard MIDI File writer/reader (stdlib only)."""
import struct


def _vlq(n):
    out = [n & 0x7F]
    n >>= 7
    while n:
        out.append((n & 0x7F) | 0x80)
        n >>= 7
    return bytes(reversed(out))


def write(path, ppq, bpm, notes, timesigs, name="Guitar", program=24, channel=0):
    """notes: list of (start_tick, end_tick, pitch, velocity); timesigs: list of (tick, num, den)."""
    ev = []  # (tick, order, bytes)
    ev.append((0, 0, b"\xff\x03" + _vlq(len(name)) + name.encode()))
    us = int(round(60_000_000 / bpm))
    ev.append((0, 0, b"\xff\x51\x03" + us.to_bytes(3, "big")))
    for tick, num, den in timesigs:
        dd = {2: 1, 4: 2, 8: 3}[den]
        ev.append((tick, 0, bytes([0xFF, 0x58, 4, num, dd, 24, 8])))
    ev.append((0, 1, bytes([0xC0 | channel, program])))
    for s, e, p, v in notes:
        ev.append((e, 2, bytes([0x80 | channel, p, 0])))   # note-offs before note-ons at same tick
        ev.append((s, 3, bytes([0x90 | channel, p, v])))
    ev.sort(key=lambda x: (x[0], x[1]))
    data, last = b"", 0
    for t, _, b in ev:
        data += _vlq(t - last) + b
        last = t
    data += b"\x00\xff\x2f\x00"
    with open(path, "wb") as f:
        f.write(b"MThd" + struct.pack(">IHHH", 6, 0, 1, ppq))
        f.write(b"MTrk" + struct.pack(">I", len(data)) + data)


def read(path):
    """Return dict(ppq, tempo_us, timesigs, notes[(start,end,pitch,vel)], program)."""
    b = open(path, "rb").read()
    assert b[:4] == b"MThd"
    fmt, ntr, ppq = struct.unpack(">HHH", b[8:14])
    pos = 14
    res = {"ppq": ppq, "tempo_us": None, "timesigs": [], "notes": [], "program": None, "tracks": [], "bends": [], "cc": []}
    for _ in range(ntr):
        assert b[pos:pos + 4] == b"MTrk"
        ln = struct.unpack(">I", b[pos + 4:pos + 8])[0]
        trk = b[pos + 8:pos + 8 + ln]
        pos += 8 + ln
        i, t, run, on = 0, 0, None, {}
        n0 = len(res["notes"])
        while i < len(trk):
            d = 0
            while True:
                c = trk[i]; i += 1
                d = (d << 7) | (c & 0x7F)
                if c < 0x80:
                    break
            t += d
            st = trk[i]
            if st == 0xFF:
                typ, i = trk[i + 1], i + 2
                L = 0
                while True:
                    c = trk[i]; i += 1
                    L = (L << 7) | (c & 0x7F)
                    if c < 0x80:
                        break
                body = trk[i:i + L]; i += L
                if typ == 0x51:
                    res["tempo_us"] = int.from_bytes(body, "big")
                elif typ == 0x58:
                    res["timesigs"].append((t, body[0], 2 ** body[1]))
                continue
            if st & 0x80:
                run = st; i += 1
            kind = run & 0xF0
            if kind in (0xC0, 0xD0):
                if kind == 0xC0:
                    res["program"] = trk[i]
                i += 1
                continue
            p, v = trk[i], trk[i + 1]; i += 2
            if kind == 0xE0:
                res["bends"].append((t, run & 0x0F, (v << 7 | p) - 8192)); continue
            if kind == 0xB0:
                res["cc"].append((t, run & 0x0F, p, v)); continue
            if kind == 0x90 and v > 0:
                on.setdefault(p, []).append((t, v))
            elif kind in (0x80, 0x90):
                s, vv = on[p].pop(0)
                res["notes"].append((s, t, p, vv))
        assert not any(on.values()), "hanging notes"
        res["tracks"].append(sorted(res["notes"][n0:]))
    res["notes"].sort()
    return res


def write_multi(path, ppq, bpm, tracks, timesigs):
    """tracks: list of dict(name, notes, channel, program). Format-1 file, tempo/timesig in first track."""
    chunks = []
    for ti, t in enumerate(tracks):
        ev = [(0, 0, b"\xff\x03" + _vlq(len(t["name"])) + t["name"].encode())]
        if ti == 0:
            us = int(round(60_000_000 / bpm))
            ev.append((0, 0, b"\xff\x51\x03" + us.to_bytes(3, "big")))
            for tick, num, den in timesigs:
                ev.append((tick, 0, bytes([0xFF, 0x58, 4, num, {2: 1, 4: 2, 8: 3}[den], 24, 8])))
        ch = t["channel"]
        ev.append((0, 1, bytes([0xC0 | ch, t["program"]])))
        for s, e, p, v in t["notes"]:
            ev.append((e, 2, bytes([0x80 | ch, p, 0])))
            ev.append((s, 3, bytes([0x90 | ch, p, v])))
        for tk, b in t.get("events", []):          # raw channel messages (pitch bend, CC)
            ev.append((tk, 2.5, bytes([b[0] | ch]) + bytes(b[1:])))
        ev.sort(key=lambda x: (x[0], x[1]))
        data, last = b"", 0
        for tk, _, b in ev:
            data += _vlq(tk - last) + b
            last = tk
        data += b"\x00\xff\x2f\x00"
        chunks.append(b"MTrk" + struct.pack(">I", len(data)) + data)
    with open(path, "wb") as f:
        f.write(b"MThd" + struct.pack(">IHHH", 6, 1, len(tracks), ppq))
        for c in chunks:
            f.write(c)
