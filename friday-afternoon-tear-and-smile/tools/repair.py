#!/usr/bin/env python3
"""Prepare an FL Studio Mobile export for mastering: rebuild clipped peak tops,
add headroom and re-centre the stereo balance.   (needs numpy + scipy)

usage: python3 repair.py export.wav repaired.wav [balance_dB]
  balance_dB > 0 moves the image to the right (the exports lean ~1.4 dB left -> default 1.4)
"""
import sys, wave
import numpy as np
from scipy.interpolate import CubicSpline

src, dst = sys.argv[1], sys.argv[2]
bal = float(sys.argv[3]) if len(sys.argv) > 3 else 1.4
w = wave.open(src); sr = w.getframerate()
x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).reshape(-1, 2).astype(np.float64)
runs = 0
for ch in range(2):
    y = x[:, ch]; clip = np.abs(y) >= 32700
    idx = np.flatnonzero(np.diff(np.r_[0, clip.astype(int), 0]))
    for a, b in zip(idx[::2], idx[1::2]):
        lo, hi = max(0, a - 6), min(len(y), b + 6)
        k = np.r_[np.arange(lo, a), np.arange(b, hi)]
        if len(k) >= 4:
            y[a:b] = CubicSpline(k, y[k])(np.arange(a, b)); runs += 1
x *= 10 ** (-4 / 20)                                   # headroom for the rebuilt peaks
x[:, 0] *= 10 ** (-bal / 40); x[:, 1] *= 10 ** (bal / 40)
o = wave.open(dst, 'wb'); o.setnchannels(2); o.setsampwidth(2); o.setframerate(sr)
o.writeframes(np.clip(np.round(x), -32768, 32767).astype(np.int16).tobytes()); o.close()
print(f"rebuilt {runs} clipped spots, balance moved {bal} dB to the right")
