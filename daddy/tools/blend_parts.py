"""Blend Rado's recorded guitar softly under sections of a bounce (background double): every beat time-stretched (pitch kept)
onto one beat of the song, high-passed at 250 Hz, a given number of dB under the band, faded in over the first 2 beats.
usage: blend_parts.py bounce.wav recording.wav bars.json out.wav dB_under  then pairs  his_first_bar:his_last_bar@our_start_beat[+silent_beats] ..."""
import sys, json, subprocess, os, tempfile, numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt
src, recp, barsp, dst = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
TEX = sys.argv[5].endswith("t"); under = float(sys.argv[5].rstrip("t"))      # "15t": texture mode (band-limited, smeared, no distinct attacks)
SR, mix = wavfile.read(src); mix = mix.astype(np.float64) / 32768
B = 60 / 84.0001; t = lambda beats: int(round(beats * B * SR))
bars = json.load(open(barsp))["bars"]; tmp = tempfile.mkdtemp(); L1 = t(1); XF = int(0.004 * SR)
def rms(a): a = a[np.abs(a).max(1) > 1e-4]; return np.sqrt((a ** 2).mean())
for spec in sys.argv[6:]:
    rng, at = spec.split("@"); delay = 0.0
    if "+" in at: at, delay = at.split("+"); delay = float(delay)
    b0, b1 = map(int, rng.split(":")); at = float(at)
    bounds = []
    for i in range(b0, b1 + 1):
        bt = bars[i]["beats"]; nxt = bt[4] if len(bt) > 4 else bars[i + 1]["beats"][0]
        bounds += [(bt[k], bt[k + 1] if k < 3 else nxt) for k in range(4)]
    segs = []
    for k, (a_, b_) in enumerate(bounds):
        o = os.path.join(tmp, f"s{k}.wav")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{a_:.4f}", "-t", f"{b_ - a_ + 0.03:.4f}", "-i", recp,
                        "-af", f"rubberband=tempo={(b_ - a_) / B:.5f}:pitchq=quality:transients=crisp,aresample={SR}", "-ac", "2", "-c:a", "pcm_s16le", o], check=True)
        _, y = wavfile.read(o); y = y.astype(np.float64) / 32768
        y = y[:L1] if len(y) >= L1 else np.vstack([y, np.zeros((L1 - len(y), 2))])
        y[:XF] *= np.linspace(0, 1, XF)[:, None]; y[-XF:] *= np.linspace(1, 0, XF)[:, None]; segs.append(y)
    rb = sosfilt(butter(2, 250, "hp", fs=SR, output="sos"), np.vstack(segs), axis=0)
    if TEX:
        rb = sosfilt(butter(2, [350, 3500], "bandpass", fs=SR, output="sos"), rb, axis=0)
        sm = np.zeros_like(rb)
        for d, gg in ((0.031, 0.5), (0.047, 0.45), (0.071, 0.4), (0.113, 0.35), (0.167, 0.3)):
            n = int(d * SR); sm[n:] += gg * rb[:-n][:, ::-1]
        rb = 0.6 * rb + sm                                         # smeared copy: heard as a halo, not as a second player
    d0 = t(delay); rb[:d0] = 0; fi = t(2); rb[d0:d0 + fi] *= np.sin(np.linspace(0, np.pi / 2, fi))[:, None] ** (2 if delay else 1)   # optional silent start (e.g. while his intro still rings into the A)
    band = mix[t(at):t(at) + len(rb)]; g = rms(band) / rms(rb) * 10 ** (-under / 20)
    mix[t(at):t(at) + len(rb)] += rb * g
    print(f"his bars {b0}-{b1} under beat {at:g}: {len(bounds)} beats, {under} dB under the band")
wavfile.write(dst, SR, (np.clip(mix, -1, 1) * 32767).astype(np.int16))
