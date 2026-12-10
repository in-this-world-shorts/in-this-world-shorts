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
    gl = SC["glow"]["start"]
    rv = SC["reveal"]["start"]
    t_noob = A("noob", wt(SC["noob"], "L2", "Noob"))
    happy = gain([(0, 1), (nb - 0.01, 1), (nb + 0.05, 0), (rv - 0.05, 0), (rv + 0.4, 1.0), (TOTAL - 0.3, 1.2), (TOTAL + 0.5, 0)])
    sad = gain([(0, 0), (t_noob, 0), (t_noob + 0.6, 1), (gl + 0.5, 1), (gl + 1.5, 0), (TOTAL + 1, 0)])
    music = happy_track(N) * happy + sad_track(N) * sad * 1.4
    mix += music * 0.55

    for s in SHOTS:
        if s["name"] not in ("intro", "noob", "hug", "glow"):
            put(s_whoosh(0.35), s["start"] - 0.12, 0.45)

    S = SC["intro"]
    put(s_pop(), A("intro", ls(S, "L0") - 0.05), 0.8)
    put(s_pop(), A("intro", wt(S, "L0", "everyone")), 0.7)
    put(s_powerup(), A("intro", wt(S, "L0", "pet")), 0.9)
    for k in range(5):
        put(s_flap(), A("intro", 0.3 + k * 0.7), 0.5)
    put(s_fire(1.2), A("intro", 0.4), 0.2)

    S = SC["hatch"]
    t_egg, t_land, t_crack, t_drag = wt(S, "L1", "egg"), wt(S, "L1", "sky", end=True), wt(S, "L1", "crack"), wt(S, "L1", "dragon")
    put(s_fall(), A("hatch", t_egg), 0.6)
    put(s_thud(), A("hatch", t_land), 1.0)
    put(s_boing(), A("hatch", t_land + 0.05), 0.4)
    put(s_bonk(), A("hatch", t_crack), 0.7)
    put(s_boom(), A("hatch", t_crack + 0.02), 0.5)
    put(s_spawn(), A("hatch", t_drag - 0.2), 0.7)
    put(s_powerup(), A("hatch", t_drag), 0.8)
    put(s_cheer(1.5), A("hatch", t_drag + 0.2), 0.2)

    S = SC["dragons"]
    put(s_zap(0.5), A("dragons", wt(S, "L1b", "lightning")), 0.6)
    put(s_zap(0.4), A("dragons", wt(S, "L1b", "lightning") + 0.5), 0.4)
    put(s_fire(1.4), A("dragons", wt(S, "L1b", "fire") - 0.05), 1.0)
    put(s_grow(), A("dragons", ls(S, "L1c")), 0.6)
    put(s_boom(), A("dragons", wt(S, "L1c", "house")), 0.9)
    put(s_thud(), A("dragons", wt(S, "L1c", "house") + 0.05), 0.8)

    S = SC["noob"]
    put(s_scratch(), A("noob", 0.0), 0.9)
    tn = wt(S, "L2", "Noob")
    put(s_pop() * 0.5, A("noob", tn), 0.5)
    for k in range(5):
        put(s_cricket(), A("noob", tn + 0.4 + k * 0.5), 1.0)
    put(s_buzzer(), A("noob", ls(S, "L2b")), 0.5)
    put(s_boom(), A("noob", wt(S, "L2b", "Nothing")), 0.6)

    S = SC["care"]
    put(s_swish(), A("care", wt(S, "L3", "kept") + 0.1), 0.6)
    put(s_thud() * 0.5, A("care", wt(S, "L3", "kept") + 0.5), 0.5)
    put(s_ding(), A("care", wt(S, "L3", "warm")), 0.4)
    for k in range(4):
        put(s_ding() * 0.5, A("care", wt(S, "L3", "sang") + k * 0.2), 0.35)
    put(s_swish(), A("care", wt(S, "L3", "even") - 0.1), 0.5)
    for k in range(4):
        put(s_cricket(), A("care", ls(S, "L3b") + k * 0.45), 1.0)
    put(s_trombone(), A("care", ls(S, "L3b") + 0.3), 0.4)

    S = SC["laugh"]
    for lid, off, g in (("H1", 0.3, 0.55), ("H2", 0.6, 0.5), ("H3", 1.0, 0.5), ("H1", 1.7, 0.45), ("H2", 2.2, 0.4)):
        a = load_voice(os.path.join(HERE, "..", "..", "engine", "laughs", f"{lid}.wav"))
        put(a, A("laugh", off + ls(S, "L4")), g)
    for k in range(4):
        put(s_pop() * 0.6, A("laugh", ls(S, "L4") + 0.15 * k), 0.5)

    S = SC["hug"]
    put(s_ding(), A("hug", wt(S, "L5", "hugged")), 0.3)
    put(s_ding(), A("hug", wt(S, "L5b", "friend")), 0.4)

    S = SC["glow"]
    t_cr = ls(S, "L6b") + kit.T["L6b"]["words"][0][1]
    put(s_slide_up(), A("glow", wt(S, "L6", "glow") - 0.2), 0.6)
    for k in range(6):
        put(s_tick(), A("glow", wt(S, "L6", "egg") + k * 0.3), 0.5)
    put(s_bonk(), A("glow", t_cr), 0.8)
    put(s_boom(), A("glow", t_cr + 0.02), 1.0)
    put(s_powerup(), A("glow", t_cr + 0.1), 0.8)

    S = SC["reveal"]
    put(s_grow(), A("reveal", ls(S, "L7")), 0.9)
    put(s_boom(), A("reveal", ls(S, "L7") + 0.5), 0.8)
    put(s_fanfare(), A("reveal", wt(S, "L7", "rainbow")), 0.8)
    put(s_cheer(2.0), A("reveal", wt(S, "L7", "rainbow") + 0.2), 0.2)
    W_ = {w: wt(S, "L7b", w) for w in ("Fire", "Lightning", "Ice", "all")}
    put(s_fire(0.9), A("reveal", W_["Fire"] - 0.05), 1.0)
    put(s_zap(0.5), A("reveal", W_["Lightning"]), 0.6)
    put(s_slide_up(), A("reveal", W_["Ice"] - 0.05), 0.5)
    put(s_ding(), A("reveal", W_["Ice"]), 0.5)
    put(s_powerup(), A("reveal", W_["all"]), 1.0)
    put(s_boom(), A("reveal", W_["all"] + 0.05), 0.8)

    S = SC["ride"]
    put(s_fanfare(), A("ride", 0.05), 0.8)
    put(s_cheer(3.5), A("ride", 0.1), 0.35)
    put(s_kaching(), A("ride", wt(S, "L8", "coolest")), 0.6)
    for k in range(5):
        put(s_flap(), A("ride", 0.2 + k * 0.6), 0.5)

    S = SC["outro"]
    put(s_pop(), A("outro", ls(S, "L9")), 0.7)
    put(s_pop(), A("outro", wt(S, "L9", "your")), 0.7)
    put(s_ding(), A("outro", wt(S, "L9", "Comment")), 0.5)

    st = master(vo, mix)
    sf.write(HERE + "/out/audio.wav", st[: int(TOTAL * SR)], SR)
    print("audio ok", round(TOTAL, 2))


if __name__ == "__main__":
    main()
