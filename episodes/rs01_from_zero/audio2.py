import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "engine"))
import numpy as np
import soundfile as sf
from sfx import *
from shots import SHOTS, TOTAL, SC, wt, ls, le

N = int((TOTAL + 0.5) * SR)


def A(name, local):
    return SC[name]["start"] + local


def gain(keys):
    ts = np.arange(N) / SR
    k = sorted(keys)
    return np.interp(ts, [a for a, _ in k], [g for _, g in k])


def s_rumble(d=1.5):
    n = lowpass(noise(d), 160)
    return n * np.minimum(1, np.linspace(0, 3, len(n))) * dec(len(n), 1.2) * 4


def s_fire(d=0.8):
    n = lowpass(noise(d), 900)
    e = np.minimum(1, np.linspace(0, 6, len(n))) * dec(len(n), 2.2)
    return n * e * 2.2


def s_flap():
    return s_swish()[: int(0.12 * SR)] * 0.8


def main():
    mix, vo = np.zeros(N), np.zeros(N)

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

    # music: happy, sad dip (nobody came..pigeon), tense (truck..boss), epic back at "it's on"
    d1 = A("day1", ls(SC["day1"], "L4"))
    kid = A("kid", wt(SC["kid"], "L6", "until"))
    tr = A("truck", 0.0)
    on = A("boss", ls(SC["boss"], "L19"))
    happy = gain([(0, 1), (d1, 1), (d1 + 0.4, 0), (kid, 0), (kid + 0.6, 1), (tr - 0.2, 1), (tr + 0.2, 0), (on - 0.05, 0), (on + 0.2, 1.15), (TOTAL - 0.3, 1.1), (TOTAL + 0.5, 0)])
    sad = gain([(0, 0), (d1, 0), (d1 + 0.4, 1), (kid, 1), (kid + 0.5, 0), (tr - 0.2, 0), (tr + 0.3, 1.3), (on - 0.05, 1.3), (on + 0.1, 0), (TOTAL + 1, 0)])
    music = happy_track(N) * happy + sad_track(N) * sad * 1.4
    v_env = np.convolve(np.abs(vo), np.ones(2205) / 2205, mode="same")
    duck = 1 - 0.45 * np.clip(v_env / 0.04, 0, 1)
    duck = np.convolve(duck, np.ones(4410) / 4410, mode="same")
    mix += music * duck * 0.5

    for s in SHOTS[1:]:
        put(s_whoosh(0.35), s["start"] - 0.12, 0.4)

    S = SC["intro"]
    put(s_pop(), A("intro", wt(S, "L0", "started")), 0.7)
    put(s_pop(), A("intro", wt(S, "L0", "restaurant")), 0.7)
    put(s_scratch(), A("intro", wt(S, "L0", "zero")), 0.8)
    put(s_boom(), A("intro", wt(S, "L0", "zero")), 0.6)

    S = SC["pan"]
    put(s_clank(), A("pan", wt(S, "L1", "pan")), 0.6)
    put(s_ding(), A("pan", wt(S, "L1", "recipe")), 0.6)
    put(s_slide_up(), A("pan", wt(S, "L1", "secret")), 0.4)

    S = SC["box"]
    t = wt(S, "L2", "cardboard")
    put(s_whoosh(0.4, up=False), A("box", t - 0.35), 0.6)
    put(s_thud(), A("box", t + 0.05), 1.0)
    put(s_boing(), A("box", t + 0.1), 0.4)

    S = SC["day1"]
    put(s_ding(), A("day1", ls(S, "L3")), 0.5)
    put(s_boing(), A("day1", wt(S, "L3", "flipped")), 0.6)
    put(s_thud() * 0.5, A("day1", wt(S, "L3", "flipped") + 0.9), 0.5)
    tk = ls(S, "L4")
    while tk < le(S, "L4"):
        put(s_tick(), A("day1", tk), 0.6)
        tk += 0.25
    for k in range(4):
        put(s_cricket(), A("day1", wt(S, "L4", "Nobody") + 0.2 + 0.5 * k), 0.9)
    put(s_trombone(), A("day1", le(S, "L4") - 0.1), 0.4)

    S = SC["pigeon"]
    x = wt(S, "L5", "pigeon") - 0.3
    while x < wt(S, "L5", "stole") + 1.4:
        put(s_flap(), A("pigeon", x), 0.5)
        x += 0.13
    put(s_whoosh(0.5), A("pigeon", wt(S, "L5", "stole")), 0.9)
    put(s_bonk(), A("pigeon", wt(S, "L5", "stole") + 0.2), 0.5)

    S = SC["kid"]
    put(s_ding(), A("kid", wt(S, "L6", "until")), 0.4)
    put(s_pop(), A("kid", wt(S, "L7", "bite")), 0.8)
    put(s_slide_up(), A("kid", wt(S, "L7", "eyes")), 0.7)
    put(s_fanfare(), A("kid", wt(S, "L7", "huge")), 0.6)

    S = SC["line"]
    for k in range(3):
        put(s_pop(), A("line", wt(S, "L8", "friends") - 0.1 + 0.08 * k), 0.5)
        put(s_pop(), A("line", wt(S, "L8", "parents") - 0.1 + 0.08 * k), 0.5)
    for k in range(14):
        put(s_pop() * 0.6, A("line", wt(S, "L9", "line") + 0.1 * k), 0.4)
    put(s_cheer(2.0), A("line", wt(S, "L9", "around")), 0.25)

    S = SC["money"]
    t = wt(S, "L10", "made")
    for k in range(10):
        put(s_coin(), A("money", t + 0.1 * k), 0.4)
    put(s_kaching(), A("money", wt(S, "L10", "dollars")), 0.8)
    put(s_cheer(2.0), A("money", wt(S, "L10", "Fifty", which=1)), 0.3)

    S = SC["upgrade"]
    for w in ("table", "stove", "sign"):
        put(s_pop(), A("upgrade", wt(S, "L11", w)), 0.8)
        put(s_kaching(), A("upgrade", wt(S, "L11", w) + 0.05), 0.4)
    put(s_fire(0.8), A("upgrade", wt(S, "L11", "stove")), 0.4)

    S = SC["day2"]
    put(s_ding(), A("day2", ls(S, "L12")), 0.5)
    put(s_cheer(3.0), A("day2", wt(S, "L12", "customers")), 0.3)
    for k in range(6):
        put(s_swish(), A("day2", wt(S, "L13", "Pancakes") + 0.2 * k), 0.4)
    put(s_cheer(2.0), A("day2", wt(S, "L13", "cheering")), 0.35)
    put(s_fire(1.2), A("day2", wt(S, "L13", "fire") - 0.05), 0.9)
    put(s_boom(), A("day2", wt(S, "L13", "fire")), 0.5)

    S = SC["hundred"]
    t = wt(S, "L14", "made")
    for k in range(14):
        put(s_coin(), A("hundred", t + 0.08 * k), 0.4)
    put(s_kaching(), A("hundred", wt(S, "L14", "dollars")), 0.9)
    put(s_fanfare(), A("hundred", wt(S, "L14", "day")), 0.6)

    S = SC["truck"]
    put(s_scratch(), A("truck", ls(S, "L15")), 0.8)
    put(s_rumble(2.0), A("truck", wt(S, "L15", "truck") - 0.4), 0.9)
    put(s_thud(), A("truck", wt(S, "L15", "parked")), 1.0)
    put(s_buzzer(), A("truck", wt(S, "L16", "Mega")), 0.4)
    put(s_boom(), A("truck", wt(S, "L16", "Mega")), 0.6)

    S = SC["boss"]
    for lid, off, g in (("H1", 0.0, 0.5), ("H2", 0.3, 0.5), ("H3", 0.7, 0.45)):
        a, _ = sf.read(os.path.join(HERE, "..", "..", "engine", "laughs", f"{lid}.wav"))
        put(a, A("boss", wt(S, "L17", "laughed") + off), g)
    put(s_pop(), A("boss", ls(S, "L18") - 0.1), 0.6)
    put(s_boom(), A("boss", wt(S, "L19", "on")), 0.9)
    put(s_fire(1.5), A("boss", ls(S, "L19")), 0.9)

    S = SC["choose"]
    put(s_ding(), A("choose", wt(S, "L20", "help")), 0.5)
    put(s_whoosh(0.5), A("choose", ls(S, "L21") - 0.1), 0.9)
    put(s_pop(), A("choose", ls(S, "L21") + 0.25), 0.7)
    put(s_whoosh(0.5), A("choose", ls(S, "L22") - 0.1), 0.9)
    put(s_pop(), A("choose", ls(S, "L22") + 0.25), 0.7)

    S = SC["vote"]
    put(s_pop(), A("vote", wt(S, "L23", "A")), 0.7)
    put(s_pop(), A("vote", wt(S, "L23", "B")), 0.7)
    put(s_ding(), A("vote", wt(S, "L23", "Comment")), 0.6)
    put(s_fanfare(), A("vote", wt(S, "L23", "winner")), 0.5)

    S = SC["end"]
    put(s_pop(), A("end", wt(S, "L24", "Subscribe") - 0.1), 0.8)
    put(s_ding(), A("end", wt(S, "L24", "follow")), 0.7)
    put(s_cheer(2.5), A("end", wt(S, "L24", "Subscribe")), 0.3)

    mix = mix * 0.8 + vo
    mix = np.tanh(mix * 1.1) / np.tanh(1.1)
    mix = mix / (np.abs(mix).max() + 1e-9) * 0.93
    sf.write(HERE + "/out/audio.wav", np.stack([mix, mix], 1)[: int(TOTAL * SR)], SR)
    print("audio ok", round(TOTAL, 2))


if __name__ == "__main__":
    main()
