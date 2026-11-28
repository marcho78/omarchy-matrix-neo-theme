# Matrix Neo's sounds, synthesised: small 8-bit mono WAVs, embedded in the face.
#   purge (an agent purged), combo (a chain going up), bullet (bullet time drops in)
import os, sys, wave
import numpy as np
RATE = 11025
out = sys.argv[1]
rng = np.random.default_rng(7)
def tone(f0, f1, dur, shape="square"):
    t = np.arange(int(RATE * dur)) / RATE
    f = f0 * (f1 / f0) ** (t / dur)
    ph = np.cumsum(f) / RATE
    return {"square": np.sign(np.sin(2 * np.pi * ph)), "sine": np.sin(2 * np.pi * ph), "saw": 2 * (ph % 1) - 1}[shape]
def env(n, power=1.8):
    t = np.linspace(0, 1, n)
    return np.clip(t / 0.01, 0, 1) * (1 - t) ** power
def save(name, x, vol):
    x = np.clip(x * vol, -1, 1)
    with wave.open(os.path.join(out, name), "wb") as w:
        w.setnchannels(1); w.setsampwidth(1); w.setframerate(RATE)
        w.writeframes(np.round(x * 127 + 128).astype(np.uint8).tobytes())
    print(name)
# purge: a digital crackle falling in pitch, with a bright click on top
n = int(RATE * 0.22)
crack = rng.uniform(-1, 1, n) * (np.arange(n) % 3 == 0)
p = tone(2400, 300, 0.22) * 0.55 + crack * np.linspace(0.7, 0, n) * 0.6
save("purge.wav", p * env(n, 1.4), 0.7)
# combo: two quick rising blips
a = tone(880, 1320, 0.06); b = tone(1320, 1980, 0.08)
c = np.concatenate([a * env(len(a), 1.0), np.zeros(int(RATE * 0.015)), b * env(len(b), 1.2)])
save("combo.wav", c, 0.5)
# bullet: a deep falling whoosh, the world slowing down
n = int(RATE * 0.9)
w = tone(220, 38, 0.9, "saw") * 0.6 + tone(110, 28, 0.9, "sine") * 0.6
noise = np.convolve(rng.uniform(-1, 1, n), np.ones(24) / 24, "same") * 2.2
save("bullet.wav", (w + noise * np.linspace(1, 0.2, n)) * env(n, 1.1), 0.8)
