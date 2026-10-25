"""Dark, early-60s style (bass and low notes forward, soft top, narrower stereo, light saturation). Mix a clean (unclipped) bounce: EQ, then -14 LUFS with a soft peak limit at -1.5 dB."""
import sys, subprocess, numpy as np
from scipy.io import wavfile
from scipy.signal import lfilter, butter, sosfilt
src, dst = sys.argv[1], sys.argv[2]
sr, x = wavfile.read(src); x = x.astype(np.float64) / 32768
def peaking(f0, g, q):
    A = 10 ** (g / 40); w = 2 * np.pi * f0 / sr; al = np.sin(w) / (2 * q); c = np.cos(w)
    b = np.array([1 + al * A, -2 * c, 1 - al * A]); a = np.array([1 + al / A, -2 * c, 1 - al / A]); return b / a[0], a / a[0]
def hshelf(f0, g, s=0.9):
    A = 10 ** (g / 40); w = 2 * np.pi * f0 / sr; c = np.cos(w); al = np.sin(w) / 2 * np.sqrt((A + 1 / A) * (1 / s - 1) + 2); sq = 2 * np.sqrt(A) * al
    b = np.array([A * ((A + 1) + (A - 1) * c + sq), -2 * A * ((A - 1) + (A + 1) * c), A * ((A + 1) + (A - 1) * c - sq)])
    a = np.array([(A + 1) - (A - 1) * c + sq, 2 * ((A - 1) - (A + 1) * c), (A + 1) - (A - 1) * c - sq]); return b / a[0], a / a[0]
for b, a in (peaking(100, 2.5, 0.7), peaking(200, 1.0, 0.9), peaking(350, -1.0, 1.0), peaking(1200, 1.0, 0.8), peaking(2800, 1.5, 0.8), hshelf(6000, -1.5)):
    x = lfilter(b, a, x, axis=0)
x = sosfilt(butter(2, 30, "hp", fs=sr, output="sos"), x, axis=0)
x = sosfilt(butter(2, 14000, "lp", fs=sr, output="sos"), x, axis=0)          # no shimmer on top, like a 60s tape
mid_, side = (x[:, 0] + x[:, 1]) / 2, (x[:, 0] - x[:, 1]) / 2; side *= 0.6                    # narrower, more centred image
x = np.stack([mid_ + side, mid_ - side], 1)
x = np.tanh(x / np.abs(x).max() * 1.6) / np.tanh(1.6)                                          # gentle tape-like saturation: warmth and thicker low notes
tmp = dst + ".tmp.wav"; wavfile.write(tmp, sr, (x / np.abs(x).max() * 0.5 * 32767).astype(np.int16))
out = subprocess.run(["ffmpeg", "-nostats", "-i", tmp, "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
I = float([l for l in out.splitlines() if l.strip().startswith("I:")][-1].split()[1])
y = x / np.abs(x).max() * 0.5 * 10 ** ((-14 - I) / 20)
lim = 10 ** (-1.5 / 20); k = 0.7 * lim
y = np.where(np.abs(y) > k, np.sign(y) * (k + 0.3 * lim * np.tanh((np.abs(y) - k) / (0.3 * lim))), y)
wavfile.write(dst, sr, (y * 32767).astype(np.int16)); import os; os.remove(tmp)
