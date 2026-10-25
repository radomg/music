"""Mix FL Studio Mobile stems: repair clipped peaks per stem, EQ per stem, sum with the balance set in FL (stems are post-fader),
write a 16-bit bounce with headroom for the riff splice and the warm master chain.
usage: mix_stems.py stems_dir out.wav"""
import sys, os, numpy as np
from scipy.io import wavfile
from scipy.interpolate import CubicSpline
from scipy.signal import lfilter
D, OUT = sys.argv[1], sys.argv[2]
SR = 48000
def declip(ch, thr=0.999, maxrun=64, ctx=6, cap=2.5):
    y = ch.copy(); idx = np.flatnonzero(np.abs(ch) >= thr)
    if not len(idx): return y, 0
    runs = np.split(idx, np.flatnonzero(np.diff(idx) > 1) + 1); fixed = 0
    for r in runs:
        a, b = r[0], r[-1]
        if len(r) > maxrun or a < ctx or b + ctx >= len(ch): continue
        xs = np.r_[np.arange(a - ctx, a), np.arange(b + 1, b + 1 + ctx)]
        seg = CubicSpline(xs, ch[xs], bc_type="natural")(np.arange(a, b + 1)); sg = np.sign(ch[a])
        y[a:b + 1] = sg * np.clip(sg * seg, thr, cap); fixed += 1
    return y, fixed
def peaking(x, f0, g, q):
    A = 10 ** (g / 40); w = 2 * np.pi * f0 / SR; al = np.sin(w) / (2 * q); c = np.cos(w)
    b = np.array([1 + al * A, -2 * c, 1 - al * A]); a = np.array([1 + al / A, -2 * c, 1 - al / A])
    return lfilter(b / a[0], a / a[0], x, axis=0)
EQ = {  # (freq, dB, Q): mud out of the acoustic and the piano, a little presence where it is missing
    "Classical_Acoustic":    [(250, -3, 1.0), (450, -2, 1.0), (3000, 2, 0.8)],
    "Electric_Piano_Bright": [(300, -3, 1.0), (800, 2, 1.0), (1500, 4, 0.8), (3000, 3, 0.8)],
    "Distortion_Feedback":   [(300, -2, 1.0)],
    "Strat_Soft_2":          [(300, -1.5, 1.0), (2500, 1, 0.8)],
    "Strat_Mute_2":          [(350, -1.5, 1.0)],
    "Hofner_Pick":           [],
    "Drumaxx_Dance_B":       [(5000, 1.5, 0.8)],
}
GAIN = {"Electric_Piano_Bright": 5.0, "Classical_Acoustic": -1.5}      # dB on top of the FL faders
MODE = sys.argv[3] if len(sys.argv) > 3 else ""
SKIP = set()
if MODE.startswith("nopiano"):                                   # guitar-band version: no piano, the acoustic carries the harmony
    SKIP.add("Electric_Piano_Bright"); GAIN["Classical_Acoustic"] = 2.0
    if MODE.endswith("clean"): SKIP.add("Distortion_Feedback"); GAIN.update({"Strat_Soft_2": -2.0, "Drumaxx_Dance_B": -1.5})
    else: SKIP.add("Strat_Soft_2")
if MODE == "single":                                             # the release: no piano, acoustic forward, bass a little down, lead a little up,
                                                                 # distorted lead until the coda, clean Strat in the coda; the piano only in the coda
    GAIN.update({"Classical_Acoustic": 2.0, "Hofner_Pick": -2.0, "Distortion_Feedback": 1.5, "Strat_Soft_2": -2.5, "Electric_Piano_Bright": 0.0})
if len(sys.argv) > 3 and sys.argv[3] == "blend": GAIN.update({"Strat_Soft_2": -2.5, "Distortion_Feedback": -9.0, "Drumaxx_Dance_B": -1.0})   # one lead: clean Strat in front, distortion 6.5 dB under it as colour
if len(sys.argv) > 3 and sys.argv[3] == "soft": GAIN.update({"Strat_Soft_2": -2.0, "Drumaxx_Dance_B": -1.5})   # softer version: clean lead a little under, drums lighter
L = 0; st = {}
for n in EQ:
    if n in SKIP or not os.path.exists(os.path.join(D, n + ".wav")): continue
    sr, x = wavfile.read(os.path.join(D, n + ".wav")); x = x.astype(np.float64); assert sr == SR
    fx = 0
    for c in range(x.shape[1]): x[:, c], f_ = declip(x[:, c]); fx += f_
    for f0, g, q in EQ[n]: x = peaking(x, f0, g, q)
    x = x * 10 ** (GAIN.get(n, 0) / 20); st[n] = x; L = max(L, len(x)); print(f"{n:22s} repaired {fx} clipped runs")
if MODE == "single":                                             # hand-over at the coda: the clean Strat fades in over the last beat of A3,
    B_ = 60 / 84.0001; t_ = lambda b: int(b * B_ * SR)              # the distortion keeps playing under it and fades out over the first 2 bars of the coda
    x = st["Strat_Soft_2"]; w = np.zeros(len(x)); w[t_(160):t_(161)] = np.sin(np.linspace(0, np.pi / 2, t_(161) - t_(160))) ** 2; w[t_(161):] = 1
    st["Strat_Soft_2"] = x * w[:, None]
    x = st["Distortion_Feedback"]; w = np.ones(len(x)); w[t_(161):t_(169)] = np.cos(np.linspace(0, np.pi / 2, t_(169) - t_(161))) ** 2; w[t_(169):] = 0
    st["Distortion_Feedback"] = x * w[:, None]
    x = st["Electric_Piano_Bright"]; w = np.zeros(len(x)); w[t_(160.5):t_(161)] = np.sin(np.linspace(0, np.pi / 2, t_(161) - t_(160.5))) ** 2; w[t_(161):] = 1
    st["Electric_Piano_Bright"] = x * w[:, None]
mix = np.zeros((L, 2))
for n, x in st.items(): mix[:len(x)] += x
mix *= 10 ** (-6 / 20) / np.abs(mix).max()
wavfile.write(OUT, SR, (mix * 32767).astype(np.int16)); print("summed, peak -6 dBFS")
