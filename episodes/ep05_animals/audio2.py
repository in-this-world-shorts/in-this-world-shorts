import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "engine"))
MODELS = os.path.expanduser("~/models")
import random
import numpy as np
import soundfile as sf
from sfx import *
from audiomix import load_voice, master
from shots import SHOTS, TOTAL, wt, ls, le
import kit

N = int((TOTAL + 0.5) * SR)
SC = {s["name"]: s for s in SHOTS}


def A(name, local):
    return SC[name]["start"] + local


def gain(keys):
    ts = np.arange(N) / SR
    k = sorted(keys)
    return np.interp(ts, [a for a, _ in k], [g for _, g in k])


def s_zap(d=0.5):
    t = tt(d)
    buzz = np.sign(np.sin(2 * np.pi * (90 + 40 * np.sin(2 * np.pi * 30 * t)) * t)) * 0.25
    crack = noise(d) * (np.random.default_rng(1).random(len(t)) > 0.7) * 0.6
    return (buzz + lowpass(crack, 6000)) * dec(len(t), 5)


def s_powerup():
    out = np.zeros(int(1.0 * SR))
    for i, m in enumerate((60, 64, 67, 72, 76, 79, 84)):
        y = osc(hz(m), 0.12, "square", 0.25) * env(int(0.12 * SR), 0.003, 0.05) * 0.18
        st = int(i * 0.07 * SR)
        out[st: st + len(y)] += y
    sh = osc(2093, 0.5) * dec(int(0.5 * SR), 6) * 0.2
    out[int(0.45 * SR): int(0.45 * SR) + len(sh)] += sh
    return out


def s_fire(d=0.8):
    n = lowpass(noise(d), 900)
    e = np.minimum(1, np.linspace(0, 6, len(n))) * dec(len(n), 2.2)
    return n * e * 2.2 + lowpass(noise(d), 3000) * e * 0.4


def s_grow():
    d = 0.9
    return osc(lambda t: 70 + 200 * (t / d) + 25 * np.sin(2 * np.pi * 12 * t), d, "saw") * env(int(d * SR), 0.02, 0.2) * 0.3


def s_spawn():
    d = 0.6
    a = osc(lambda t: 400 + 1800 * (t / d), d) * env(int(d * SR), 0.01, 0.2) * 0.25
    b = osc(lambda t: 600 + 2400 * (t / d), d, "tri") * env(int(d * SR), 0.01, 0.2) * 0.12
    return a + b


def s_fall():
    d = 0.9
    return osc(lambda t: 1800 - 1500 * (t / d), d) * env(int(d * SR), 0.01, 0.1) * 0.3


def s_flap():
    return s_swish()[: int(0.12 * SR)] * 0.8


def s_woof():
    d = 0.22
    t = tt(d)
    f = 260 - 120 * t / d
    y = osc(lambda t: 260 - 140 * t / d, d, "saw") * 0.5 + lowpass(noise(d), 1200) * 0.5
    return lowpass(y, 1800) * env(len(t), 0.01, 0.08) * 0.8


def s_meow():
    d = 0.55
    return osc(lambda t: 600 + 350 * np.sin(np.pi * t / d), d, "tri") * env(int(d * SR), 0.03, 0.2) * 0.35


def s_moo():
    d = 0.9
    return lowpass(osc(lambda t: 120 + 25 * np.sin(np.pi * t / d), d, "saw"), 900) * env(int(d * SR), 0.08, 0.3) * 0.6


def s_tweet():
    d = 0.18
    return osc(lambda t: 2600 + 1400 * np.sin(2 * np.pi * 14 * t), d) * env(int(d * SR), 0.005, 0.06) * 0.25


def main():
    mix = np.zeros(N)
    vo = np.zeros(N)

    def put(y, at, g=1.0, buf=None):
        buf = mix if buf is None else buf
        i = int(at * SR)
        if i < 0:
            y, i = y[-i:], 0
        j = min(N, i + len(y))
        if j > i:
            buf[i:j] += y[: j - i] * g

    for s in SHOTS:
        for lid, (st, dur) in s["lines"].items():
            a = load_voice(HERE + f"/vo/{lid}.wav")
            put(a, s["start"] + st, 1.0, vo)

    nb = SC["noob"]["start"]
    t_noob = A("noob", wt(SC["noob"], "L2", "Noob"))
    t_help = A("help", wt(SC["help"], "L5", "Every"))
    t_storm = A("storm", wt(SC["storm"], "L6", "thunderstorm"))
    t_knew = A("calm", wt(SC["calm"], "L7", "knew"))
    t_barn = A("lead", wt(SC["lead"], "L7b", "barn"))
    happy = gain([(0, 1), (nb - 0.01, 1), (nb + 0.05, 0), (t_help - 0.3, 0), (t_help + 0.3, 0.8), (t_storm - 0.3, 0.8), (t_storm, 0),
                  (t_knew - 0.1, 0), (t_knew + 0.3, 0.9), (t_barn - 0.2, 0.9), (t_barn + 0.4, 1.1), (TOTAL - 0.3, 1.2), (TOTAL + 0.5, 0)])
    sad = gain([(0, 0), (t_noob, 0), (t_noob + 0.6, 1), (t_help - 0.3, 1), (t_help + 0.3, 0), (t_storm - 0.1, 0), (t_storm + 0.4, 0.9),
                (t_knew - 0.1, 0.9), (t_knew + 0.3, 0), (TOTAL + 1, 0)])
    music = happy_track(N) * happy + sad_track(N) * sad * 1.4
    mix += music * 0.55
    wind = lowpass(np.random.default_rng(4).standard_normal(N), 700) * 0.6
    wg = gain([(0, 0), (t_storm - 0.2, 0), (t_storm + 0.5, 1), (t_barn - 0.2, 1), (t_barn + 0.4, 0), (TOTAL + 1, 0)])
    mix += wind * wg * (0.7 + 0.3 * np.sin(np.arange(N) / SR * 1.7))

    for s in SHOTS:
        if s["name"] not in ("intro", "noob", "storm"):
            put(s_whoosh(0.35), s["start"] - 0.12, 0.45)

    S = SC["intro"]
    put(s_pop(), A("intro", ls(S, "L0") - 0.05), 0.8)
    put(s_pop(), A("intro", wt(S, "L0", "everyone")), 0.7)
    put(s_powerup(), A("intro", wt(S, "L0", "talk")), 0.9)
    for k in range(4):
        put(s_pop() * 0.6, A("intro", wt(S, "L0", "talk") + 0.15 * k), 0.4)

    S = SC["morning"]
    put(s_pop(), A("morning", wt(S, "L1", "chats")), 0.5)
    put(s_woof(), A("morning", wt(S, "L1", "dog") + 0.2), 0.5)
    put(s_ding(), A("morning", wt(S, "L1", "morning")), 0.5)

    S = SC["tricks"]
    put(s_pop(), A("tricks", wt(S, "L1b", "jokes") - 0.2), 0.5)
    for k in range(3):
        put(s_tweet(), A("tricks", wt(S, "L1b", "birds") + 0.12 * k), 0.4)
    put(s_moo(), A("tricks", wt(S, "L1c", "cow") + 0.1), 0.4)
    put(s_ding(), A("tricks", wt(S, "L1c", "homework")), 0.5)

    S = SC["noob"]
    put(s_scratch(), A("noob", 0.0), 0.9)
    tn = wt(S, "L2", "Noob")
    put(s_pop() * 0.5, A("noob", tn), 0.5)
    for k in range(2):
        put(s_cricket(), A("noob", tn + 0.4 + k * 0.5), 1.0)
    put(s_pop(), A("noob", wt(S, "L2b", "hello")), 0.5)
    put(s_meow(), A("noob", wt(S, "L2b", "meow") + 0.45), 0.5)
    put(s_cricket(), A("noob", wt(S, "L2b", "meow") + 0.9), 0.8)

    S = SC["tries"]
    for k in range(5):
        put(s_tick(), A("tries", wt(S, "L3", "translator") + k * 0.14), 0.4)
    put(s_boom(), A("tries", wt(S, "L3", "Boom")), 1.0)
    put(s_thud(), A("tries", wt(S, "L3", "Boom")), 0.6)
    for k in range(2):
        put(s_woof() * 0.8, A("tries", wt(S, "L3b", "barking") + 0.15 + 0.25 * k), 0.4)
    put(s_whoosh(0.8), A("tries", wt(S, "L3b", "ran")), 0.8)
    put(s_trombone(), A("tries", wt(S, "L3b", "away") + 0.3), 0.35)

    S = SC["laugh"]
    for lid, off, g in (("H1", 0.3, 0.55), ("H2", 0.6, 0.5), ("H3", 1.0, 0.5), ("H1", 1.7, 0.45), ("H2", 2.2, 0.4)):
        a = load_voice(os.path.join(HERE, "..", "..", "engine", "laughs", f"{lid}.wav"))
        put(a, A("laugh", off + ls(S, "L4")), g)
    for k in range(4):
        put(s_pop() * 0.6, A("laugh", ls(S, "L4") + 0.15 * k), 0.5)

    S = SC["help"]
    put(s_ding(), A("help", 0.8), 0.5)
    for k in range(14):
        put(s_tick(), A("help", wt(S, "L5", "Every") + k * 0.3), 0.35)
    for k in range(3):
        put(s_tweet(), A("help", ls(S, "L5b") + 0.3 + 0.2 * k), 0.35)
    put(s_swish(), A("help", wt(S, "L5b", "brushed")), 0.5)
    put(s_woof() * 0.7, A("help", wt(S, "L5b", "found") + 0.3), 0.35)
    put(s_fanfare(), A("help", wt(S, "L5b", "puppy") + 0.4), 0.6)

    S = SC["storm"]
    put(s_boom(), A("storm", wt(S, "L6", "thunderstorm")), 1.0)
    put(s_zap(0.5), A("storm", wt(S, "L6", "thunderstorm")), 0.4)
    put(s_boom(), A("storm", wt(S, "L6", "thunderstorm") + 1.6), 0.6)
    put(s_moo(), A("storm", wt(S, "L6", "scared") + 0.2), 0.4)
    for k in range(10):
        put(s_thud() * 0.7, A("storm", ls(S, "L6b") + k * 0.21), 0.5)
    put(s_whoosh(1.2), A("storm", ls(S, "L6b")), 0.7)
    for k in range(4):
        put(s_pop() * 0.6, A("storm", wt(S, "L6c", "shouted") + 0.12 * k), 0.5)
    for k in range(8):
        put(s_thud() * 0.5, A("storm", ls(S, "L6c") + k * 0.4), 0.35)
    put(s_buzzer(), A("storm", wt(S, "L6c", "too")), 0.45)

    S = SC["calm"]
    put(s_scratch(), A("calm", wt(S, "L7", "words")), 0.4)
    put(s_powerup(), A("calm", wt(S, "L7", "knew")), 0.8)
    put(s_moo(), A("calm", wt(S, "L7", "knew") + 0.4), 0.35)

    S = SC["lead"]
    put(s_ding(), A("lead", wt(S, "L7b", "calm")), 0.5)
    put(s_moo(), A("lead", wt(S, "L7b", "hand") + 0.3), 0.35)
    put(s_slide_up(), A("lead", wt(S, "L7b", "led")), 0.5)
    put(s_fanfare(), A("lead", wt(S, "L7b", "barn")), 0.8)
    put(s_cheer(2.0), A("lead", wt(S, "L7b", "barn")), 0.35)

    S = SC["cat"]
    for k in range(4):
        put(s_cricket(), A("cat", 0.2 + k * 0.9), 0.5)
    put(s_meow(), A("cat", wt(S, "L9", "walked")), 0.3)
    put(s_powerup(), A("cat", wt(S, "L9", "thank")), 0.6)
    put(s_fanfare(), A("cat", wt(S, "L9", "Noob", 1) + 0.2), 0.8)
    put(s_cheer(2.0), A("cat", wt(S, "L9", "Noob", 1) + 0.2), 0.35)

    S = SC["outro"]
    put(s_pop(), A("outro", ls(S, "L10")), 0.7)
    put(s_pop(), A("outro", wt(S, "L10", "talk")), 0.7)
    put(s_ding(), A("outro", wt(S, "L10", "Comment")), 0.5)

    st = master(vo, mix)
    sf.write(HERE + "/out/audio.wav", st[: int(TOTAL * SR)], SR)
    print("audio ok", round(TOTAL, 2))


if __name__ == "__main__":
    main()
