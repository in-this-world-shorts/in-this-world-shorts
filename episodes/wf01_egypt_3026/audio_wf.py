import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "engine"))
import numpy as np
import soundfile as sf
from sfx import *
from audiomix import load_voice, master
from shots import SHOTS, TOTAL, wt, ls, le

N = int((TOTAL + 0.5) * SR)
SC = {s["name"]: s for s in SHOTS}


def A(name, local):
    return SC[name]["start"] + local


def gain(keys):
    ts = np.arange(N) / SR
    k = sorted(keys)
    return np.interp(ts, [a for a, _ in k], [g for _, g in k])


# double-harmonic scale on D (Egyptian flavour)
SCALE = [62, 63, 66, 67, 69, 70, 73, 74]


def pluck(m, d=0.5, amp=0.12):
    t = tt(d)
    f = hz(m)
    y = (np.sin(2 * np.pi * f * t) + 0.5 * np.sin(2 * np.pi * 2 * f * t) + 0.25 * np.sin(2 * np.pi * 3 * f * t)) * dec(len(t), 7)
    return y * amp * env(len(t), 0.002, 0.05)


def pad(ms, d, amp=0.05):
    y = sum(osc(hz(m) * (1 + 0.002 * i), d, "saw") for i, m in enumerate(ms))
    return lowpass(y, 1400) * amp * env(int(d * SR), 0.6, 0.8)


def frame_drum(lo=True):
    if lo:
        return osc(lambda t: 110 * np.exp(-t * 18) + 50, 0.35) * dec(int(0.35 * SR), 9) * 0.9
    return lowpass(noise(0.12), 2500) * dec(int(0.12 * SR), 30) * 0.5


def track(n, bpm=96):
    b = 60 / bpm
    out = np.zeros(n + SR * 4)

    def add(y, at):
        i = int(at * SR)
        if i + len(y) < len(out):
            out[i:i + len(y)] += y

    t, bar = 0.0, 0
    pat = [0, 2, 3, 4, 3, 2, 1, 0, 4, 5, 6, 7, 6, 4, 3, 2]
    roots = [(50, 57), (50, 57), (46, 53), (49, 56)]
    while t * SR < n:
        r = roots[bar % 4]
        add(pad([r[0], r[1], r[0] + 12], 4 * b), t)
        add(osc(hz(r[0] - 12), 4 * b, "tri") * 0.12 * env(int(4 * b * SR), 0.05, 0.3), t)
        for s16 in range(16):
            add(pluck(SCALE[pat[(s16 + bar * 3) % 16]] + (12 if bar % 2 else 0), 0.45, 0.07), t + s16 * b / 4)
        for beat in range(4):
            add(frame_drum(True) * (0.8 if beat in (0, 2) else 0.45), t + beat * b)
            add(frame_drum(False), t + beat * b + b / 2)
            if beat == 3:
                add(frame_drum(False), t + beat * b + 3 * b / 4)
        t += 4 * b
        bar += 1
    return out[:n]


def riser(d=3.5):
    n = noise(d)
    e = np.linspace(0, 1, len(n)) ** 2
    hp = n - lowpass(n, 600)
    return hp * e * 0.9 + osc(lambda t: 200 + 900 * (t / d) ** 2, d, "saw") * e * 0.06


def heartbeat():
    y = np.zeros(int(0.7 * SR))
    for off, a in ((0.0, 1.0), (0.22, 0.7)):
        h = osc(lambda t: 60 * np.exp(-t * 10) + 40, 0.25) * dec(int(0.25 * SR), 14) * a
        i = int(off * SR)
        y[i:i + len(h)] += h
    return y


def rumble(d=6.0):
    n = lowpass(noise(d), 220)
    return n * np.minimum(1, np.linspace(0, 4, len(n))) * np.minimum(1, np.linspace(6, 0, len(n))) * 3.0


def laser(d=0.9):
    return osc(lambda t: 900 + 300 * np.sin(2 * np.pi * 7 * t), d, "square", 0.3) * 0.08 * env(int(d * SR), 0.02, 0.3)


def hum(d=1.2):
    return osc(lambda t: 55 + 50 * (t / d), d, "saw") * 0.18 * env(int(d * SR), 0.05, 0.3)


def main():
    bed = np.zeros(N)
    vo = np.zeros(N)

    def put(y, at, g=1.0, buf=None):
        buf = bed if buf is None else buf
        i = int(at * SR)
        if i < 0:
            y, i = y[-i:], 0
        j = min(N, i + len(y))
        if j > i:
            buf[i:j] += y[: j - i] * g

    for s in SHOTS:
        for lid, (st, dur) in s["lines"].items():
            put(load_voice(HERE + f"/vo/{lid}.wav"), s["start"] + st, 1.0, vo)

    b0 = SC["build"]["start"]
    rk = A("reveal", wt(SC["reveal"], "W6", "rocket"))
    ch = SC["choice"]["start"]
    music_g = gain([(0, 1), (b0 - 0.3, 1), (b0, 0), (rk - 0.01, 0), (rk + 0.05, 1.25), (ch, 1.0), (TOTAL - 0.4, 1.0), (TOTAL + 0.5, 0)])
    bed += track(N) * music_g * 0.9

    for s in SHOTS[1:]:
        put(s_whoosh(0.35), s["start"] - 0.15, 0.5)
    S = SC["hook"]
    put(s_boom(), A("hook", wt(S, "W0", "What")), 0.8)
    put(s_whoosh(1.2), A("hook", 0.0), 0.7)
    put(s_boom(), A("hook", wt(S, "W0", "three")), 0.7)
    put(s_ding(), A("hook", wt(S, "W0", "three")), 0.3)
    put(pad([62, 66, 69, 74], 3.0, 0.07), A("hook", ls(S, "W1")), 1.0)

    S = SC["c4"]
    put(s_pop(), A("c4", ls(S, "W2")), 0.6)
    for k in range(3):
        put(s_whoosh(0.6), A("c4", 0.8 + k * 1.3), 0.7)
    ts = wt(S, "W2", "faster")
    put(s_boom(), A("c4", ts), 1.0)
    put(s_zap(0.3) if "s_zap" in globals() else s_whoosh(0.3), A("c4", ts), 0.4)

    S = SC["c3"]
    put(s_pop(), A("c3", ls(S, "W3")), 0.6)
    put(hum(1.4), A("c3", wt(S, "W3", "robot") - 0.3), 0.9)
    put(s_ding(), A("c3", wt(S, "W3", "robot")), 0.3)
    put(laser(2.2), A("c3", wt(S, "W3", "guards")), 1.0)

    S = SC["c2"]
    put(s_pop(), A("c2", ls(S, "W4")), 0.6)
    put(rumble(3.0), A("c2", 0.4), 0.35)
    put(s_whoosh(1.0), A("c2", wt(S, "W4", "breaks")), 0.8)
    put(s_kaching(), A("c2", wt(S, "W4", "Fifty")), 0.5)

    S = SC["build"]
    for k in range(5):
        put(heartbeat(), A("build", 0.2 + k * 0.85), 1.0)
    put(riser(SC["build"]["dur"] + 0.6), A("build", 0.0), 0.7)

    S = SC["reveal"]
    put(s_boom(), rk, 1.2)
    put(s_boom(), rk + 0.05, 0.8)
    put(rumble(8.0), rk + 0.2, 0.9)
    lt = A("reveal", wt(S, "W7", "launched"))
    put(s_boom(), lt, 1.0)
    put(s_whoosh(1.5), lt, 0.8)
    put(s_cheer(3.0), lt + 0.3, 0.25)

    S = SC["choice"]
    put(s_pop(), A("choice", wt(S, "W8", "flying")), 0.7)
    put(s_pop(), A("choice", wt(S, "W8", "pyramid")), 0.7)
    put(s_ding(), A("choice", wt(S, "W9", "Comment")), 0.5)

    st = master(vo, bed)
    sf.write(HERE + "/out/audio.wav", st[: int(TOTAL * SR)], SR)
    print("audio ok", round(TOTAL, 2))


if __name__ == "__main__":
    main()
