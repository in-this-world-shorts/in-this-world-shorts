import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "engine"))
MODELS = os.path.expanduser("~/models")
import random
import numpy as np
import soundfile as sf
from sfx import *
from shots import SHOTS, TOTAL, wt, ls, le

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
            a, _ = sf.read(HERE + f"/vo/{lid}.wav")
            put(a, s["start"] + st, 1.0, vo)

    # music envelopes: happy theme, sad section (noob..laugh), epic at copy/strong/outro
    nb = SC["noob"]["start"]
    tw = SC["tower"]["start"]
    cp = SC["copy"]["start"]
    happy = gain([(0, 1), (nb - 0.01, 1), (nb + 0.05, 0), (tw - 0.05, 0), (tw + 0.6, 0.8), (cp, 0.9), (cp + 0.3, 1.2), (TOTAL - 0.3, 1.2), (TOTAL + 0.5, 0)])
    t_noob = A("noob", wt(SC["noob"], "L2", "Noob"))
    sad = gain([(0, 0), (t_noob, 0), (t_noob + 0.6, 1), (tw - 0.05, 1), (tw + 0.3, 0), (TOTAL + 1, 0)])
    music = happy_track(N) * happy + sad_track(N) * sad * 1.4
    v_env = np.convolve(np.abs(vo), np.ones(2205) / 2205, mode="same")
    duck = 1 - 0.45 * np.clip(v_env / 0.04, 0, 1)
    duck = np.convolve(duck, np.ones(4410) / 4410, mode="same")
    mix += music * duck * 0.55

    for s in SHOTS:
        if s["name"] not in ("intro", "noob"):
            put(s_whoosh(0.35), s["start"] - 0.12, 0.45)

    # intro
    S = SC["intro"]
    put(s_pop(), A("intro", ls(S, "L0") - 0.05), 0.8)
    put(s_pop(), A("intro", wt(S, "L0", "everyone")), 0.7)
    put(s_powerup(), A("intro", wt(S, "L0", "superpower")), 0.9)
    put(s_fire(1.2), A("intro", 0.2), 0.15)

    # spawn
    S = SC["spawn"]
    t_sp = wt(S, "L1", "spawn")
    for i in range(4):
        put(s_spawn(), A("spawn", t_sp - 0.35 + 0.22 * i), 0.6)
        put(s_pop(), A("spawn", t_sp - 0.1 + 0.22 * i), 0.5)
    put(s_whoosh(0.5), A("spawn", wt(S, "L1", "speed") - 0.1), 1.0)
    put(s_zap(0.4), A("spawn", wt(S, "L1", "speed")), 0.5)
    put(s_slide_up(), A("spawn", wt(S, "L1", "Flying") - 0.1), 0.6)
    put(s_fire(1.0), A("spawn", wt(S, "L1", "Fire") - 0.05), 0.9)
    put(s_grow(), A("spawn", wt(S, "L1b", "giant") - 0.1), 0.8)
    put(s_boom(), A("spawn", wt(S, "L1b", "giant") + 0.35), 0.8)

    # noob
    S = SC["noob"]
    put(s_scratch(), A("noob", 0.0), 0.9)
    tn = wt(S, "L2", "Noob")
    put(s_spawn()[::2] * 0.5, A("noob", tn - 0.2), 0.5)
    put(s_pop() * 0.5, A("noob", tn), 0.5)
    for k in range(5):
        put(s_cricket(), A("noob", tn + 0.4 + k * 0.5), 1.0)
    put(s_buzzer(), A("noob", ls(S, "L2b")), 0.5)
    put(s_boom(), A("noob", wt(S, "L2b", "Nothing")), 0.7)

    # fail
    S = SC["fail"]
    t_run, t_jump, t_fell = wt(S, "L3", "run"), wt(S, "L3", "jump"), ls(S, "L3b")
    x = 0.3
    while x < t_run - 0.2:
        put(s_flap(), A("fail", x), 0.6)
        x += 0.11
    put(s_whoosh(0.6), A("fail", t_run + 0.1), 1.0)
    put(s_slide_up()[::-1], A("fail", t_run + 0.4), 0.4)
    for k in range(3):
        put(s_boing() * 0.6, A("fail", t_jump + k * 0.45), 0.5)
    put(s_boing(), A("fail", t_fell + 0.25), 0.6)
    put(s_fall(), A("fail", t_fell + 0.4), 0.6)
    t_land = wt(S, "L3b", "obby", end=True) - 0.05
    put(s_thud(), A("fail", t_land), 1.0)
    put(s_bonk(), A("fail", t_land + 0.05), 0.6)
    put(s_trombone(), A("fail", t_land + 0.35), 0.5)

    # laugh
    S = SC["laugh"]
    for lid, off, g in (("H1", 0.3, 0.55), ("H2", 0.6, 0.5), ("H3", 1.0, 0.5), ("H1", 1.7, 0.45), ("H2", 2.2, 0.4)):
        a, _ = sf.read(os.path.join(HERE, "..", "..", "engine", "laughs", f"{lid}.wav"))
        put(a, A("laugh", off + ls(S, "L4")), g)
    for k in range(4):
        put(s_pop() * 0.6, A("laugh", ls(S, "L4") + 0.15 * k), 0.5)

    # tower
    S = SC["tower"]
    t_fell, t_jump, t_save = wt(S, "L5", "fell"), wt(S, "L5b", "jumped"), wt(S, "L5b", "save")
    put(s_fall(), A("tower", t_fell), 0.6)
    put(s_whoosh(1.5), A("tower", t_fell + 0.3), 0.6)
    put(s_boing(), A("tower", t_jump), 0.6)
    put(s_thud(), A("tower", t_save), 0.8)
    put(s_ding(), A("tower", t_save + 0.05), 0.4)
    put(s_thud(), A("tower", t_save + 0.55), 0.8)
    put(s_fanfare(), A("tower", t_save + 0.6), 0.6)
    put(s_cheer(2.0), A("tower", t_save + 0.6), 0.25)

    # touch
    S = SC["touch"]
    t_tch, t_crazy = wt(S, "L6", "touched"), wt(S, "L6", "crazy")
    put(s_ding(), A("touch", t_tch), 0.6)
    put(s_boom(), A("touch", t_tch + 0.02), 0.7)
    for k in range(5):
        put(s_zap(0.4), A("touch", t_tch + 0.2 + k * 0.45), 0.45)
    put(s_powerup(), A("touch", ls(S, "L6b")), 0.9)
    put(s_whoosh(0.5), A("touch", wt(S, "L6b", "power") - 0.1), 1.0)

    # copy
    S = SC["copy"]
    t7 = ls(S, "L7")
    t_touch = wt(S, "L7", "touched")
    for x in (-24, -12, 0):
        tt_ = t7 + (x + 36) / 40 * (t_touch + 0.3 - t7)
        put(s_pop(), A("copy", tt_), 0.7)
        put(s_coin(), A("copy", tt_ + 0.05), 0.4)
    x = t7
    while x < wt(S, "L7b", "Speed") - 0.2:
        put(s_flap() * 0.5, A("copy", x), 0.4)
        x += 0.1
    W_ = {w: wt(S, "L7b", w) for w in ("Speed", "Flying", "Fire", "Giant", "All")}
    put(s_whoosh(0.5), A("copy", W_["Speed"] - 0.1), 1.0)
    put(s_zap(0.3), A("copy", W_["Speed"]), 0.4)
    put(s_slide_up(), A("copy", W_["Flying"] - 0.05), 0.6)
    put(s_fire(1.0), A("copy", W_["Fire"] - 0.05), 0.9)
    put(s_grow(), A("copy", W_["Giant"] - 0.1), 0.8)
    put(s_boom(), A("copy", W_["Giant"] + 0.3), 0.6)
    put(s_powerup(), A("copy", W_["All"]), 1.0)
    put(s_boom(), A("copy", W_["All"] + 0.05), 0.8)
    for k in range(4):
        put(s_zap(0.35), A("copy", W_["All"] + 0.3 + k * 0.4), 0.35)

    # strong
    S = SC["strong"]
    put(s_fanfare(), A("strong", 0.05), 0.8)
    put(s_cheer(3.8), A("strong", 0.1), 0.35)
    put(s_kaching(), A("strong", wt(S, "L8", "strongest")), 0.6)
    put(s_fire(2.5), A("strong", 0.3), 0.2)

    # outro
    S = SC["outro"]
    put(s_pop(), A("outro", ls(S, "L9")), 0.7)
    put(s_pop(), A("outro", wt(S, "L9", "would")), 0.7)
    put(s_ding(), A("outro", wt(S, "L9", "Comment")), 0.5)

    mix = mix * 0.8 + vo
    mix = np.tanh(mix * 1.1) / np.tanh(1.1)
    mix = mix / (np.abs(mix).max() + 1e-9) * 0.93
    sf.write(HERE + "/out/audio.wav", np.stack([mix, mix], 1)[: int(TOTAL * SR)], SR)
    print("audio ok", round(TOTAL, 2))


if __name__ == "__main__":
    main()
