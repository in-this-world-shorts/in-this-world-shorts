import random
import numpy as np
import soundfile as sf

SR = 44100
rng = np.random.default_rng(7)




def tt(d):
    return np.arange(int(d * SR)) / SR


def env(n, a=0.005, r=0.1, sustain=True):
    e = np.ones(n)
    na = min(n, max(1, int(a * SR)))
    nr = min(n, max(1, int(r * SR)))
    e[:na] = np.linspace(0, 1, na)
    if sustain:
        e[n - nr:] *= np.linspace(1, 0, nr)
    return e


def dec(n, k):
    return np.exp(-np.arange(n) / SR * k)


def osc(f, d, kind="sine", duty=0.5):
    t = tt(d)
    if callable(f):
        ph = np.cumsum(f(t)) / SR
    else:
        ph = f * t
    ph = ph % 1.0
    if kind == "sine":
        return np.sin(2 * np.pi * ph)
    if kind == "square":
        return np.where(ph < duty, 1.0, -1.0)
    if kind == "tri":
        return 4 * np.abs(ph - 0.5) - 1
    if kind == "saw":
        return 2 * ph - 1
    raise ValueError


def noise(d):
    return rng.uniform(-1, 1, int(d * SR))


def lowpass(x, cut):
    a = np.exp(-2 * np.pi * cut / SR)
    y = np.empty_like(x)
    acc = 0.0
    for i, v in enumerate(x):
        acc = (1 - a) * v + a * acc
        y[i] = acc
    return y


def hz(m):
    return 440 * 2 ** ((m - 69) / 12)


# ---------------------------------------------------------------- SFX
def s_pop():
    d = 0.09
    return osc(lambda t: 380 + 9000 * t, d) * dec(int(d * SR), 40) * 0.8


def s_coin():
    a = osc(988, 0.07, "square", 0.25) * 0.35
    b = osc(1319, 0.28, "square", 0.25) * dec(int(0.28 * SR), 12) * 0.35
    return np.concatenate([a, b])


def s_kaching():
    d = 0.9
    t = tt(d)
    bell = (np.sin(2 * np.pi * 2093 * t) + 0.6 * np.sin(2 * np.pi * 3136 * t) + 0.4 * np.sin(2 * np.pi * 4186 * t)) * dec(len(t), 5) * 0.35
    clk = np.zeros(len(t))
    nn = noise(0.06) * dec(int(0.06 * SR), 60) * 0.6
    clk[: len(nn)] += nn
    out = bell + clk
    c = s_coin()
    out[int(0.05 * SR): int(0.05 * SR) + len(c)] += c * 0.8
    return out


def s_whoosh(d=0.45, up=True):
    n = noise(d)
    e = np.sin(np.linspace(0, np.pi, len(n))) ** 2
    y = lowpass(n, 2500) * e * 1.6
    return y


def s_thud():
    d = 0.35
    return osc(lambda t: 150 * np.exp(-t * 9) + 45, d) * dec(int(d * SR), 10) * 1.0


def s_boing():
    d = 0.5
    return osc(lambda t: 260 + 140 * np.sin(2 * np.pi * 14 * t) * np.exp(-t * 4) + 200 * t, d) * dec(int(d * SR), 6) * 0.45


def s_scratch():
    d = 0.5
    t = tt(d)
    f = lambda t: 300 + 1600 * np.abs(np.sin(2 * np.pi * 3 * t))
    y = osc(f, d, "saw") * 0.35 + lowpass(noise(d), 3000) * 0.9
    return y * np.minimum(1, dec(len(t), 3) * 1.4)


def s_buzzer():
    d = 0.45
    y = (osc(140, d, "square") + osc(147, d, "square")) * 0.22
    return y * env(len(y), 0.01, 0.08)


def s_boom():
    d = 1.1
    y = osc(lambda t: 90 * np.exp(-t * 3) + 35, d) * dec(int(d * SR), 3.5) * 1.1 + lowpass(noise(d), 600) * dec(int(d * SR), 5) * 1.2
    return y


def s_bonk():
    d = 0.3
    return (osc(lambda t: 900 * np.exp(-t * 18) + 250, d) * dec(int(d * SR), 14) * 0.9)


def s_cricket():
    d = 0.42
    t = tt(d)
    gate = (np.sin(2 * np.pi * 28 * t) > 0.2).astype(float) * np.sin(np.pi * t / d)
    return np.sin(2 * np.pi * 4300 * t) * gate * 0.12


def s_trombone():
    out = []
    for i, m in enumerate((55, 54, 53, 52)):
        d = 0.42 if i < 3 else 1.1
        f = hz(m)
        y = osc(lambda t, f=f: f * (1 + (0.012 * np.sin(2 * np.pi * 6 * t) if d > 1 else 0)), d, "saw")
        y = lowpass(y, 900) * env(len(y), 0.02, 0.12) * 0.7
        out.append(y)
    return np.concatenate(out)


def s_slide_up():
    d = 0.5
    return osc(lambda t: 500 + 2400 * (t / d) ** 1.5, d) * env(int(d * SR), 0.01, 0.06) * 0.35


def s_tick():
    d = 0.03
    return noise(d) * dec(int(d * SR), 200) * 0.5


def s_swish():
    d = 0.22
    return lowpass(noise(d), 5000) * np.sin(np.linspace(0, np.pi, int(d * SR))) * 0.5


def s_ding():
    d = 1.0
    t = tt(d)
    return (np.sin(2 * np.pi * 1568 * t) + 0.5 * np.sin(2 * np.pi * 2352 * t)) * dec(len(t), 4) * 0.4


def s_clank():
    d = 0.25
    t = tt(d)
    return (np.sin(2 * np.pi * 1850 * t) + np.sin(2 * np.pi * 2730 * t) + np.sin(2 * np.pi * 4100 * t)) * dec(len(t), 22) * 0.3


def s_cheer(d=2.5):
    n = lowpass(noise(d), 1800)
    e = np.minimum(1, np.linspace(0, 3, len(n))) * np.minimum(1, np.linspace(4, 0, len(n)))
    return n * e * 1.3


def s_fanfare():
    out = np.zeros(int(1.4 * SR))
    for i, m in enumerate((72, 76, 79, 84)):
        d = 0.16 if i < 3 else 0.9
        y = osc(hz(m), d, "square", 0.3) * env(int(d * SR), 0.005, 0.15) * 0.22
        st = int(i * 0.15 * SR)
        out[st: st + len(y)] += y
    return out


# ---------------------------------------------------------------- music
def note(m, d, kind, amp, duty=0.5, k=0.0):
    y = osc(hz(m), d, kind, duty) * amp
    e = env(len(y), 0.004, min(0.05, d / 3))
    if k:
        e *= dec(len(y), k)
    return y * e


def kick():
    return osc(lambda t: 140 * np.exp(-t * 25) + 45, 0.25) * dec(int(0.25 * SR), 12)


def snare():
    return noise(0.18) * dec(int(0.18 * SR), 22) * 0.5 + osc(200, 0.18) * dec(int(0.18 * SR), 30) * 0.3


def hat():
    return noise(0.04) * dec(int(0.04 * SR), 90) * 0.25


def happy_track(n):
    bpm = 128
    b = 60 / bpm
    out = np.zeros(n + SR * 2)
    chords = [(60, 64, 67), (55, 59, 62), (57, 60, 64), (53, 57, 60)]
    mel = [[72, 74, 76, 79, 76, 74, 72, 67], [71, 72, 74, 79, 74, 72, 71, 67], [72, 76, 79, 81, 79, 76, 72, 76], [77, 76, 74, 72, 74, 72, 69, 67]]
    t, bar = 0.0, 0
    K, S_, Hh = kick(), snare(), hat()

    def add(y, at):
        i = int(at * SR)
        if i + len(y) < len(out):
            out[i: i + len(y)] += y

    while t * SR < n:
        ch = chords[bar % 4]
        for beat in range(4):
            bt = t + beat * b
            add(K * 0.55, bt) if beat in (0, 2) else add(S_ * 0.55, bt)
            add(Hh, bt + b / 2)
            add(Hh * 0.6, bt)
            for e8 in range(2):
                add(note(ch[0] - 24, b / 2 * 0.9, "square", 0.10, 0.5), bt + e8 * b / 2)
            for s16 in range(4):
                m = ch[(beat * 4 + s16) % 3] + 12
                add(note(m, b / 4 * 0.8, "square", 0.035, 0.25, 8), bt + s16 * b / 4)
        if bar % 8 >= 4:
            for i, m in enumerate(mel[bar % 4]):
                add(note(m, b / 2 * 0.85, "square", 0.06, 0.3, 3), t + i * b / 2)
        t += 4 * b
        bar += 1
    return out[:n]


def sad_track(n):
    bpm = 78
    b = 60 / bpm
    out = np.zeros(n + SR * 4)
    chords = [(57, 60, 64), (53, 57, 60), (48, 52, 55), (55, 59, 62)]
    t, bar = 0.0, 0

    def add(y, at):
        i = int(at * SR)
        if i + len(y) < len(out):
            out[i: i + len(y)] += y

    while t * SR < n:
        ch = chords[bar % 4]
        for m in ch:
            add(note(m, 4 * b, "tri", 0.05), t)
        add(note(ch[0] - 24, 4 * b, "tri", 0.14), t)
        for i, m in enumerate((ch[0] + 12, ch[1] + 12, ch[2] + 12, ch[1] + 12)):
            add(note(m, b * 0.9, "sine", 0.08, k=2.5), t + i * b)
        t += 4 * b
        bar += 1
    return out[:n]


def gain_env(keys):
    """keys: list of (time, gain) linear interpolation."""
    ts = np.arange(N) / SR
    k = sorted(keys)
    return np.interp(ts, [a for a, _ in k], [g for _, g in k])


