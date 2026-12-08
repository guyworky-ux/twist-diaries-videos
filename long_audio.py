# Long-form score: calm procedural pad + drone, whooshes on chapter cards, booms on reveals, ducked ~-24 dB under voice.
import json, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, resample_poly
from shots import SPECIAL
SR = 48000
def lp(x, f): return sosfilt(butter(2, f, 'low', fs=SR, output='sos'), x)
def bp(x, a, b): return sosfilt(butter(2, [a, b], 'band', fs=SR, output='sos'), x)
rng = np.random.default_rng(11)
tm = json.load(open("timing.json")); total = tm["total"]; L = tm["lines"]; CH = tm["chapters"]
n = int(total * SR); t = np.arange(n) / SR
# pad: slow chord changes every 8 s (Dm Bb F C / Am F G Em feel), detuned sines, soft
prog = [(73.42, (1, 1.189, 1.498)), (58.27, (1, 1.26, 1.498)), (87.31, (1, 1.26, 1.498)), (65.41, (1, 1.26, 1.498))]
m = np.zeros(n); bar = 8.0
for i in range(int(total / bar) + 1):
    root, ch = prog[i % 4]; s = int(i * bar * SR); e = min(n, int((i + 1) * bar * SR) + SR * 2)
    if s >= n: break
    tt = np.arange(e - s) / SR; seg = np.zeros(e - s)
    for r in ch:
        for o, a in [(1, 0.5), (2, 0.35), (4, 0.12)]:
            f = root * r * o
            seg += a * (np.sin(2 * np.pi * f * tt) + 0.6 * np.sin(2 * np.pi * f * 1.004 * tt + 1.3))
    fade = np.minimum(1, np.minimum(tt / 2.0, (tt[-1] - tt + 1e-9) / 2.0))
    m[s:e] += seg * fade * 0.05
m = lp(m, 1400)
m += np.sin(2 * np.pi * 36.7 * t) * 0.04 * (0.6 + 0.4 * np.sin(2 * np.pi * t / 23))  # drone
m += lp(rng.standard_normal(n), 300) * 0.02  # air
def whoosh(dur=0.7, amp=0.35):
    k = int(dur * SR); x = rng.standard_normal(k); out = np.zeros(k); seg = k // 10
    for i in range(10):
        y = bp(x[i * seg:(i + 1) * seg], 250 + i * 300, 500 + i * 500); out[i * seg:i * seg + len(y)] = y
    return out * np.sin(np.linspace(0, np.pi, k)) ** 2 * amp
def boom(amp=0.8):
    k = int(2.0 * SR); tt = np.arange(k) / SR; f = 30 + 45 * np.exp(-tt * 5)
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt / 0.6) + lp(rng.standard_normal(k), 700) * np.exp(-tt / 0.08) * 0.4) * amp
def add(x, at):
    s = max(0, int(at * SR)); e = min(n, s + len(x)); m[s:e] += x[:e - s]
for c in CH: add(whoosh(), c["card"] - 0.2); add(boom(0.35), c["card"] + 0.1)
for li in [43, 55, 97, 107]: add(boom(0.7), L[li]["start"])
add(boom(0.6), 0.05)
v, vsr = sf.read("voice.wav"); v = resample_poly(v, SR, vsr); v = np.pad(v, (0, max(0, n - len(v))))[:n]
env = np.sqrt(np.abs(lp(v ** 2, 4))); env = env / (env.max() + 1e-9)
duck = 1 - 0.72 * np.clip(env * 6, 0, 1)
m = m * duck; m = m / (np.abs(m).max() + 1e-9) * 0.42
end = L[SPECIAL["end"]]["start"]; ei = int(end * SR); m[ei:] *= np.linspace(1, 1.6, n - ei)  # music up for end screen
mix = v / (np.abs(v).max() + 1e-9) * 0.9 + m
mix[-int(3 * SR):] *= np.linspace(1, 0, int(3 * SR))
sf.write("mix.wav", (mix / np.abs(mix).max() * 0.95).astype(np.float32), SR); print("mix ok", n / SR)
