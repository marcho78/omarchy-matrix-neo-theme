# THE CHOICE's two sounds, synthesised and timed to the panel's sequences (choice.agsl / neo-choice.src.owl):
#   red.ogg  (9.8 s) the pill taken (thump + braam), the pull in, the decode, the fall (riser), the flash (impact),
#            the real world (drone, the words typing), the pills decoding back in
#   blue.ogg (1.9 s) a glass ting, a cool swell washing out, the story ending
#   cd src && python3 tools/choice_sounds.py sounds/     (needs numpy and soundfile)
import os, sys
import numpy as np
import soundfile as sf

R = 44100
out = sys.argv[1]
rng = np.random.default_rng(1999)


def T(d):
    return np.arange(int(R * d)) / R


def place(buf, x, at):
    i = int(at * R)
    n = min(len(x), len(buf) - i)
    if n > 0:
        buf[i:i + n] += x[:n]


def sweep(f0, f1, d, shape="sine", curve="exp"):
    t = T(d)
    f = f0 * (f1 / f0) ** (t / d) if curve == "exp" else f0 + (f1 - f0) * t / d
    ph = 2 * np.pi * np.cumsum(f) / R
    if shape == "sine":
        return np.sin(ph)
    if shape == "saw":
        return 2 * ((ph / (2 * np.pi)) % 1) - 1
    return np.sign(np.sin(ph))


def env(d, a=0.005, power=2.0):
    t = T(d)
    return np.clip(t / max(a, 1e-4), 0, 1) * (1 - t / d) ** power


def lowpass(x, fc):
    # one pole, cutoff fixed or per sample
    fc = np.broadcast_to(np.asarray(fc, float), x.shape)
    a = np.exp(-2 * np.pi * fc / R)
    y = np.empty_like(x)
    s = 0.0
    for i in range(len(x)):
        s = (1 - a[i]) * x[i] + a[i] * s
        y[i] = s
    return y


def bandpass(x, fc, q=2.0):
    # state-variable filter, cutoff per sample
    fc = np.broadcast_to(np.asarray(fc, float), x.shape)
    f = 2 * np.sin(np.pi * np.minimum(fc, R / 6) / R)
    damp = 1.0 / q
    low = band = 0.0
    y = np.empty_like(x)
    for i in range(len(x)):
        high = x[i] - low - damp * band
        band += f[i] * high
        low += f[i] * band
        y[i] = band
    return y


def boom(d, f0, f1, power=2.2):
    return sweep(f0, f1, d) * env(d, 0.002, power)


def braam(d, root=55.0):
    t = T(d)
    x = sum(sweep(root * m * (1 + 0.004 * k), root * m * 0.97, d, "saw") * w for k, (m, w) in enumerate([(1, 1.0), (1.5, 0.6), (2, 0.5), (3, 0.25)]))
    x = lowpass(x, 300 + 1400 * np.exp(-t * 3.0))
    return np.tanh(x * 2.2) * np.clip(t / 0.04, 0, 1) * np.exp(-t * 1.6)


def tick(f=2600.0, d=0.012):
    t = T(d)
    return np.sign(np.sin(2 * np.pi * f * t)) * np.exp(-t * 400)


def noise(d):
    return rng.uniform(-1, 1, int(R * d))


def finish(x, name, peak=0.89):
    x = np.tanh(x * 1.1)
    x = x / max(1e-9, np.max(np.abs(x))) * peak
    sf.write(os.path.join(out, name), x.astype(np.float32), R, format="OGG", subtype="VORBIS")
    print(name, round(len(x) / R, 2), "s")


# ---- red: down the rabbit hole ----
red = np.zeros(int(R * 9.8))
# taken: a glass click, a deep thump, the braam
place(red, tick(5200, 0.02) * 0.5, 0.0)
place(red, tick(3100, 0.03) * 0.3, 0.0)
place(red, boom(0.9, 70, 32) * 0.9, 0.0)
place(red, braam(1.6) * 0.55, 0.02)
# pulled in: a reversed swell, rising
d = 0.85
t = T(d)
place(red, bandpass(noise(d), 300 * (12 ** (t / d)), 3.0) * (t / d) ** 2.2 * 1.8, 0.12)
# the pill decodes: a burst of crushed blips falling
d = 0.22
blips = np.zeros(int(R * d))
for k in range(14):
    b = tick(rng.uniform(900, 4200), 0.018) * rng.uniform(0.3, 0.8)
    place(blips, b, k * 0.015)
place(red, blips * 0.7 + sweep(1800, 300, d, "square") * env(d, 0.002, 1.5) * 0.25, 0.93)
# the fall: wind rising through a band, a rising chorus of tones, ticks speeding up
d = 3.65
t = T(d)
wind = bandpass(noise(d), 180 * (36 ** (t / d)), 1.6) * (0.25 + 0.75 * (t / d) ** 1.5)
tones = sum(sweep(110 * m * (1 + 0.006 * k), 880 * m * (1 + 0.006 * k), d) * w for k, (m, w) in enumerate([(1, 0.5), (1.5, 0.3), (2, 0.25), (1.004, 0.4)]))
trem = 0.6 + 0.4 * np.sin(2 * np.pi * np.cumsum(3 + 22 * (t / d) ** 2) / R)
rise = (wind * 1.4 + tones * 0.35 * trem) * np.clip(t / 0.25, 0, 1) * (0.6 + 0.4 * (t / d) ** 1.2)
place(red, rise, 1.0)
k, at = 0, 1.1
while at < 4.5:
    place(red, tick(rng.uniform(1500, 3800), 0.01) * 0.12, at)
    at += 1.0 / (8 + 26 * ((at - 1.1) / 3.4) ** 1.5)
# a breath of silence, then the flash: the impact
i0, i1 = int(4.52 * R), int(4.6 * R)
red[i0:i1] *= np.linspace(1, 0, i1 - i0)
red[i1:int(4.62 * R)] = 0
place(red, boom(2.8, 58, 28, 1.6) * 1.1, 4.6)
place(red, lowpass(noise(0.6), 2500) * env(0.6, 0.001, 3.0) * 1.6, 4.6)
d = 2.4
t = T(d)
shim = sum(np.sin(2 * np.pi * f * t + rng.uniform(0, 6)) for f in (3136, 3951, 4699, 6272, 7459)) / 5
place(red, shim * np.exp(-t * 1.6) * 0.35, 4.6)
# the real world: a low drone, and the words typing (as the panel types them)
d = 4.8
t = T(d)
drone = lowpass(sum(sweep(55 * m * (1 + 0.003 * k), 55 * m * (1 + 0.003 * k), d, "saw") for k, m in enumerate([1, 1.5, 2, 1.003])), 260)
place(red, drone * np.clip(t / 1.2, 0, 1) * np.clip((d - t) / 1.5, 0, 1) * 0.22, 5.0)
for i in range(len("WELCOME TO THE REAL WORLD.")):
    place(red, tick(rng.uniform(1700, 2300), 0.014) * 0.22, 5.4 + i / 22.0)
for i in range(24):
    place(red, tick(rng.uniform(2200, 2800), 0.01) * 0.12, 6.9 + i / 26.0)
# back: the pills decode in, a rising run of blips
for i in range(10):
    f = 660 * 2 ** (i / 6)
    place(red, np.sin(2 * np.pi * f * T(0.09)) * env(0.09, 0.003, 2.0) * 0.18, 8.85 + i * 0.07)
red[-int(0.05 * R):] *= np.linspace(1, 0, int(0.05 * R))
finish(red, "red.ogg")

# ---- blue: the story ends ----
d = 1.9
blue = np.zeros(int(R * d))
t = T(d)
ting = (np.sin(2 * np.pi * 1760 * t) + 0.5 * np.sin(2 * np.pi * 2637 * t) + 0.25 * np.sin(2 * np.pi * 4186 * t)) * np.exp(-t * 2.6)
place(blue, ting * 0.45, 0.0)
swell = lowpass(noise(d), 1200 + 6000 * np.clip(t / 0.8, 0, 1)) * np.clip(t / 0.75, 0, 1) ** 2 * np.clip((d - t) / 0.9, 0, 1)
place(blue, swell * 1.2, 0.0)
pad = sum(np.sin(2 * np.pi * f * t) for f in (523.25, 659.25, 783.99, 1046.5)) / 4
place(blue, pad * np.clip((t - 0.1) / 0.6, 0, 1) * np.clip((d - t) / 0.8, 0, 1) * 0.5, 0.0)
for i, f in enumerate((1318.5, 987.77, 830.61)):
    dd = 0.8
    place(blue, np.sin(2 * np.pi * f * T(dd)) * env(dd, 0.004, 2.5) * 0.25, 0.55 + i * 0.22)
blue[-int(0.08 * R):] *= np.linspace(1, 0, int(0.08 * R))
finish(blue, "blue.ogg", 0.8)
