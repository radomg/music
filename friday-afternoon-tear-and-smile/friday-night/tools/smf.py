"""Minimal stdlib MIDI reader/writer."""
import struct

def _vlq(data, i):
    v = 0
    while True:
        b = data[i]; i += 1
        v = (v << 7) | (b & 0x7F)
        if not b & 0x80:
            return v, i

def read(path):
    data = open(path, 'rb').read()
    assert data[:4] == b'MThd'
    hl = struct.unpack('>I', data[4:8])[0]
    fmt, ntr, tpb = struct.unpack('>HHH', data[8:14])
    i = 8 + hl
    tracks = []
    for _ in range(ntr):
        assert data[i:i+4] == b'MTrk'
        ln = struct.unpack('>I', data[i+4:i+8])[0]
        j = i + 8; end = j + ln
        t = 0; run = None; evs = []
        while j < end:
            d, j = _vlq(data, j); t += d
            s = data[j]
            if s == 0xFF:
                typ = data[j+1]; l, k = _vlq(data, j+2)
                evs.append((t, 'meta', typ, data[k:k+l])); j = k + l
            elif s in (0xF0, 0xF7):
                l, k = _vlq(data, j+1); j = k + l
            else:
                if s & 0x80:
                    run = s; j += 1
                st = run; hi = st & 0xF0; ch = st & 0x0F
                if hi in (0xC0, 0xD0):
                    evs.append((t, hi, ch, (data[j],))); j += 1
                else:
                    evs.append((t, hi, ch, (data[j], data[j+1]))); j += 2
        tracks.append(evs); i = end
    return tpb, tracks

def notes(evs):
    """Return list of (start, end, pitch, vel, ch)."""
    on = {}; out = []
    for t, k, ch, a in evs:
        if k == 0x90 and a[1] > 0:
            on.setdefault((ch, a[0]), []).append((t, a[1]))
        elif k == 0x80 or (k == 0x90 and a[1] == 0):
            st = on.get((ch, a[0]))
            if st:
                s, v = st.pop(0); out.append((s, t, a[0], v, ch))
    out.sort()
    return out

def _wvlq(v):
    b = [v & 0x7F]; v >>= 7
    while v:
        b.append(0x80 | (v & 0x7F)); v >>= 7
    return bytes(reversed(b))

def write(path, tpb, tracks):
    """tracks: list of lists of (tick, bytes) raw events (bytes without delta)."""
    out = struct.pack('>4sIHHH', b'MThd', 6, 1, len(tracks), tpb)
    for evs in tracks:
        evs = sorted(evs, key=lambda e: (e[0], e[2] if len(e) > 2 else 0))
        body = b''; last = 0
        for e in evs:
            t, raw = e[0], e[1]
            body += _wvlq(t - last) + raw; last = t
        body += b'\x00\xFF\x2F\x00'
        out += b'MTrk' + struct.pack('>I', len(body)) + body
    open(path, 'wb').write(out)
