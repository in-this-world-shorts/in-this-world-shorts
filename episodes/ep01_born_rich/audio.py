import random
import numpy as np
import soundfile as sf
from timeline import SCENES, TOTAL
from scenes import wt, lstart, lend, word_times

SR = 44100
N = int((TOTAL + 0.5) * SR)
rng = np.random.default_rng(7)
SC = {s["name"]: s for s in SCENES}


def A(name, local):  # absolute time
    return SC[name]["start"] + local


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


# ---------------------------------------------------------------- build
def main():
    mix = np.zeros(N)
    vo = np.zeros(N)

    def put(y, at, g=1.0, buf=None):
        buf = mix if buf is None else buf
        i = int(at * SR)
        if i < 0:
            y, i = y[-i:], 0
        j = min(N, i + len(y))
        buf[i:j] += y[: j - i] * g

    # voice
    for s in SCENES:
        for lid, (st, dur) in s["lines"].items():
            a, sr = sf.read(f"/home/claude/short/vo/{lid}.wav")
            put(a, s["start"] + st, 1.0, vo)

    # ---------- music envelopes
    worked = A("work", wt(SC["work"], "L5", "worked"))
    broke_t = A("later", lstart(SC["later"], "L6b") + 0.05)
    later_main = A("later", lstart(SC["later"], "L6") - 0.15)
    noob_land = A("noob", wt(SC["noob"], "L2", "Noob") + 0.2)
    sp = SC["noob"]["start"]
    happy = gain_env([(0, 1), (sp - 0.01, 1), (sp + 0.05, 0), (worked - 0.05, 0), (worked + 0.05, 1),
                      (SC["later"]["start"] - 0.05, 1), (SC["later"]["start"] + 0.2, 0), (later_main - 0.05, 0), (later_main + 0.05, 1),
                      (broke_t - 0.02, 1), (broke_t + 0.02, 0), (SC["rich"]["start"] - 0.01, 0), (SC["rich"]["start"] + 0.05, 1.15), (TOTAL - 0.3, 1.1), (TOTAL + 0.5, 0)])
    sad = gain_env([(0, 0), (noob_land, 0), (noob_land + 0.6, 1), (worked - 0.1, 1), (worked, 0),
                    (broke_t + 1.0, 0), (broke_t + 1.3, 0.8), (SC["rich"]["start"] - 0.05, 0.8), (SC["rich"]["start"], 0), (TOTAL + 1, 0)])
    music = happy_track(N) * happy + sad_track(N) * sad * 1.4
    # duck under voice
    v_env = np.convolve(np.abs(vo), np.ones(2205) / 2205, mode="same")
    duck = 1 - 0.45 * np.clip(v_env / 0.04, 0, 1)
    duck = np.convolve(duck, np.ones(4410) / 4410, mode="same")
    mix += music * duck * 0.55

    # ---------- SFX
    for s in SCENES:
        if s["name"] not in ("noob", "intro"):
            put(s_whoosh(0.35), s["start"] - 0.12, 0.5)

    S = SC["intro"]
    put(s_pop(), A("intro", 0.55), 0.8)
    put(s_pop(), A("intro", wt(S, "L0", "everyone")), 0.7)
    put(s_kaching(), A("intro", wt(S, "L0", "born")), 0.8)
    r = random.Random(3)
    for k in range(14):
        put(s_coin(), A("intro", 0.3 + k * 0.29 + r.uniform(0, 0.1)), 0.18)

    S = SC["spawn"]
    for i in range(4):
        land = lstart(S, "L1") + 0.15 + 0.55 * i + 0.2
        put(s_thud(), A("spawn", land), 0.7)
        put(s_boing(), A("spawn", land + 0.02), 0.5)
        put(s_coin(), A("spawn", land + 0.15), 0.4)
        put(s_kaching(), A("spawn", land + 0.6), 0.35)
    put(s_pop(), A("spawn", wt(S, "L1", "Mansions")), 0.8)
    put(s_whoosh(0.5), A("spawn", wt(S, "L1", "Supercars") - 0.15), 0.9)
    put(s_kaching(), A("spawn", wt(S, "L1", "Everything")), 0.7)
    put(s_slide_up(), A("spawn", lstart(S, "L1b") - 0.1), 0.6)
    put(s_cheer(1.8), A("spawn", lstart(S, "L1b")), 0.25)

    S = SC["noob"]
    put(s_scratch(), A("noob", 0.0), 0.9)
    for k in range(4):
        put(s_cricket(), A("noob", 0.55 + k * 0.55), 1.0)
    put(s_thud(), A("noob", wt(S, "L2", "Noob") + 0.2), 0.6)
    put(s_buzzer(), A("noob", lstart(S, "L2b")), 0.5)
    put(s_boom(), A("noob", wt(S, "L2b", "Zero!", 1)), 0.8)

    S = SC["broke"]
    for w in ("money", "house", "coin"):
        put(s_pop(), A("broke", wt(S, "L3", w) - 0.05), 0.7)
        put(s_buzzer()[: int(0.22 * SR)], A("broke", wt(S, "L3", w) + 0.18), 0.4)
    hit = lstart(S, "L3b") + 0.1
    put(s_slide_up()[::-1], A("broke", hit - 0.45), 0.4)
    put(s_bonk(), A("broke", hit), 0.9)
    put(s_coin(), A("broke", hit + 0.55), 0.4)
    run = wt(S, "L3b", "ran")
    for k in range(8):
        put(s_pop() * 0.5, A("broke", run + k * 0.07), 0.5)
    put(s_whoosh(0.4), A("broke", run), 0.5)

    S = SC["burger"]
    put(s_ding(), A("burger", wt(S, "L4", "one-dollar")), 0.5)
    put(s_buzzer(), A("burger", wt(S, "L4", "burger") + 0.1), 0.6)
    lf = lstart(S, "L4b")
    for lid, off, g in (("H1", 0.25, 0.55), ("H2", 0.55, 0.5), ("H3", 0.95, 0.5), ("H1", 1.6, 0.45)):
        a, _ = sf.read(f"/home/claude/short/vo/{lid}.wav")
        put(a, A("burger", lf + off), g)

    S = SC["work"]
    put(s_ding(), A("work", wt(S, "L5", "thing")), 0.6)
    put(s_boom(), worked, 0.5)
    put(s_fanfare(), worked + 0.05, 0.7)
    t_sw, t_fx, t_ld, t_dn = (wt(S, "L5b", w) for w in ("swept", "fixed", "sold", "Day"))
    x = t_sw
    while x < S["dur"] - 0.3:
        put(s_swish(), A("work", x), 0.35 if x < t_dn else 0.25)
        x += 0.35 if x < t_dn else 0.16
    for k in range(5):
        put(s_clank(), A("work", t_fx + 0.2 + k * 0.22), 0.5)
    put(s_pop(), A("work", t_fx - 0.1), 0.6)
    put(s_pop(), A("work", t_ld - 0.1), 0.6)
    put(s_coin(), A("work", t_sw + 0.3), 0.4)
    put(s_coin(), A("work", t_fx + 0.4), 0.4)
    put(s_coin(), A("work", t_ld + 0.3), 0.4)
    x = t_dn
    while x < S["dur"] - 0.4:
        put(s_coin(), A("work", x), 0.25)
        x += 0.18

    S = SC["later"]
    for k in range(int((lstart(S, "L6") - 0.15) / 0.125)):
        put(s_tick(), A("later", k * 0.125), 0.6)
    put(s_whoosh(0.6), A("later", 0.0), 0.7)
    for k in range(10):
        put(s_swish(), A("later", lstart(S, "L6") + k * 0.24), 0.25)
    put(s_boom(), broke_t, 1.0)
    put(s_trombone(), broke_t + 0.35, 0.75)

    S = SC["rich"]
    put(s_fanfare(), A("rich", 0.05), 0.8)
    put(s_cheer(3.5), A("rich", 0.2), 0.35)
    x = lstart(S, "L7") + 0.3
    while x < lend(S, "L7"):
        put(s_coin(), A("rich", x), 0.22)
        x += 0.12
    put(s_kaching(), A("rich", lend(S, "L7")), 0.8)
    put(s_whoosh(0.4), A("rich", lstart(S, "L7b") - 0.15), 0.6)

    S = SC["outro"]
    put(s_pop(), A("outro", lstart(S, "L8")), 0.7)
    put(s_pop(), A("outro", wt(S, "L8", "this")), 0.7)
    put(s_ding(), A("outro", wt(S, "L8", "Comment")), 0.5)

    mix = mix * 0.8 + vo * 1.0
    mix = np.tanh(mix * 1.1) / np.tanh(1.1)
    mix = mix / (np.abs(mix).max() + 1e-9) * 0.93
    st = np.stack([mix, mix], axis=1)
    sf.write("/home/claude/short/out/audio.wav", st[: int(TOTAL * SR)], SR)
    print("audio ok", round(TOTAL, 2))


if __name__ == "__main__":
    main()
