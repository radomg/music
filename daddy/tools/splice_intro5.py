"""v5: riff 1.5 dB louder than v4. v4: no B pre-roll, no recorded ending, shorter ring. Rado's recording woven into the arranged mix:
 - his intro bar (A7) at the start and in both B->A transitions; his guitar runs 1.5 beats on into each A while the band fades back in
 - before each transition his own last 1.5 beats of B fade in over the band, and the band then rings 2 beats under his bar
 - his own ending (Dm -> D) replaces the arranged final Dm bar
usage: splice_intro3.py bounce.wav intro_long.wav preroll.wav ending.wav out.wav"""
import sys, numpy as np
from scipy.io import wavfile
rd = lambda p: (lambda r: (r[0], r[1].astype(np.float64) / 32768))(wavfile.read(p))
SR, mix = rd(sys.argv[1]); _, rec = rd(sys.argv[2]); _, pre = rd(sys.argv[3]); _, end = rd(sys.argv[4])
B = 60 / 84.0001; t = lambda beats: int(round(beats * B * SR))
BAR, OUT, IN, RING, PRE = t(4), t(1.5), t(1.0), t(0.9), t(1.5)
def rms(a): a = a[np.abs(a).max(1) > 1e-4]; return np.sqrt((a ** 2).mean())
g = rms(mix[t(3):t(35)]) / rms(rec[:BAR]) * 10 ** (-3.0 / 20)
rec = rec[:BAR + OUT] * g; pre = pre[:PRE] * g; end = end * g
fi = int(0.004 * SR); rec[:fi] *= np.linspace(0, 1, fi)[:, None]
rec[BAR:] *= 0.7 * np.cos(np.linspace(0, np.pi / 2, OUT))[:, None]
pre *= 0.75 * np.sin(np.linspace(0, np.pi / 2, PRE))[:, None] ** 2                          # his B fades in under the band
up = np.sin(np.linspace(0.45, np.pi / 2, IN))[:, None]
ring = np.cos(np.linspace(0, np.pi / 2, RING))[:, None]                                      # only the landing (kick, crash, bass) rings under his first beat; the arranged snare roll after it is left out
def bar_block(prev_end, a_start):
    y = rec.copy() * (10 ** (2.0 / 20) if prev_end is not None else 1.0)          # the riff in the two B->A transitions 2 dB louder than in the intro
    if prev_end is not None: y[:RING] += mix[t(prev_end):t(prev_end) + RING] * ring
    band = mix[t(a_start):t(a_start) + OUT].copy(); band[:IN] *= up; y[BAR:] += band
    return y
def b_end(a, b):                                       # band from beat a to b, with his B fading in over the last 1.5 beats
    return mix[t(a):t(b)].copy()                     # no pre-roll of his B (it made the join rough)
fin = end.copy(); fin[:RING] += mix[t(225):t(225) + RING] * ring
fo = int(0.5 * SR); fin[-fo:] *= np.linspace(1, 0, fo)[:, None]
parts = [bar_block(None, 3), b_end(3, 63)[OUT:], bar_block(63, 66), b_end(66, 126)[OUT:], bar_block(126, 129), mix[t(129) + OUT:]]   # the arranged coda ending
out = np.vstack(parts)
wavfile.write(sys.argv[5], SR, (np.clip(out, -1, 1) * 32767).astype(np.int16))
print("his guitar gain %.1f dB, length %.2f s" % (20 * np.log10(g), len(out) / SR))
