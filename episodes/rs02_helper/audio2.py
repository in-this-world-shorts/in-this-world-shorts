import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "engine"))
import numpy as np
import soundfile as sf
from sfx import *
from audiomix import load_voice, master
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
            a = load_voice(HERE + f"/vo/{lid}.wav")
            put(a, s["start"] + st, 1.0, vo)

    # music: happy -> tense from "busiest hour" through refund/idea -> happy again at Leo's idea
    zap = A("busy", 0.0)
    idea = A("idea", wt(SC["idea"], "L13", "idea"))
    let = A("letter", 0.0)
    ch = A("choose", 0.0)
    happy = gain([(0, 1), (zap - 0.2, 1), (zap + 0.3, 0), (idea - 0.05, 0), (idea + 0.4, 1.1), (let - 0.2, 1.1), (let + 0.3, 0.3), (ch - 0.2, 0.3), (ch + 0.2, 1), (TOTAL - 0.3, 1.1), (TOTAL + 0.5, 0)])
    sad = gain([(0, 0), (zap - 0.2, 0), (zap + 0.3, 1.3), (idea - 0.05, 1.3), (idea + 0.2, 0), (let - 0.2, 0), (let + 0.3, 0.7), (ch - 0.2, 0.7), (ch + 0.1, 0), (TOTAL + 1, 0)])
    music = happy_track(N) * happy + sad_track(N) * sad * 1.4
    mix += music * 0.55

    for s in SHOTS[1:]:
        put(s_whoosh(0.35), s["start"] - 0.12, 0.4)

    S = SC["recap"]
    put(s_ding(), A("recap", wt(S, "L0", "Last")), 0.5)
    put(s_fanfare(), A("recap", wt(S, "L0", "A!")), 0.6)
    put(s_cheer(2.0), A("recap", wt(S, "L0", "A!")), 0.3)
    put(s_whoosh(0.5), A("recap", wt(S, "L0b", "hired") - 0.1), 0.8)
    put(s_pop(), A("recap", wt(S, "L0b", "helper")), 0.8)

    S = SC["meet"]
    put(s_ding(), A("meet", wt(S, "L1", "Leo")), 0.6)
    for k in range(5):
        put(s_boing(), A("meet", wt(S, "L1", "two") - 0.2 + k / 1.3), 0.4)
    put(s_slide_up(), A("meet", wt(S, "L1", "same")), 0.5)

    S = SC["day3"]
    put(s_ding(), A("day3", ls(S, "L2")), 0.5)
    put(s_whoosh(0.5), A("day3", wt(S, "L2", "twice")), 0.8)
    put(s_pop(), A("day3", wt(S, "L2", "twice")), 0.7)
    for k in range(8):
        put(s_swish(), A("day3", wt(S, "L3", "Pancakes") + 0.2 * k), 0.4)
    put(s_cheer(2.0), A("day3", wt(S, "L3", "quick")), 0.35)

    S = SC["steal"]
    for k in range(4):
        put(s_pop() * 0.7, A("steal", wt(S, "L4", "came") - 0.5 + 0.35 * k + 1.6), 0.5)
    put(s_slide_up(), A("steal", wt(S, "L4", "try")), 0.5)

    S = SC["twohund"]
    t = wt(S, "L5", "had")
    for k in range(10):
        put(s_coin(), A("twohund", t + 0.08 * k), 0.4)
    put(s_kaching(), A("twohund", wt(S, "L5", "dollars")), 0.9)
    put(s_cheer(2.0), A("twohund", wt(S, "L5", "dollars")), 0.3)

    S = SC["boss"]
    put(s_trombone(), A("boss", wt(S, "L6", "laughing")), 0.5)

    S = SC["busy"]
    put(s_cheer(3.0), A("busy", 0.1), 0.3)
    put(s_slide_up(), A("busy", wt(S, "L7", "busiest")), 0.4)

    S = SC["zap"]
    put(s_buzzer(), A("zap", wt(S, "L8", "Zap")), 0.7)
    put(s_boom(), A("zap", wt(S, "L8", "Zap")), 0.9)
    put(s_scratch(), A("zap", wt(S, "L8", "Zap") + 0.05), 0.6)
    put(s_thud(), A("zap", wt(S, "L8", "out")), 0.8)

    S = SC["cold"]
    put(s_bonk(), A("cold", wt(S, "L9", "No")), 0.6)
    for k in range(8):
        put(s_tick(), A("cold", ls(S, "L10") + 0.3 + 0.32 * k), 0.5)
    for k in range(3):
        put(s_cricket(), A("cold", le(S, "L10") + 0.1 + 0.4 * k), 0.7)

    S = SC["refund"]
    put(s_scratch(), A("refund", wt(S, "L11", "fifty")), 0.5)
    for k in range(5):
        put(s_coin(), A("refund", wt(S, "L11", "fifty") + 0.12 * k), 0.3)
    put(s_trombone(), A("refund", wt(S, "L12", "cry")), 0.5)

    S = SC["idea"]
    put(s_ding(), A("idea", wt(S, "L13", "idea") - 0.1), 0.9)
    put(s_slide_up(), A("idea", wt(S, "L13", "idea")), 0.5)
    put(s_pop(), A("idea", wt(S, "L14", "problem")), 0.6)
    put(s_clank(), A("idea", wt(S, "L14", "stove") - 0.15), 0.7)
    put(s_fanfare(), A("idea", wt(S, "L14", "stove")), 0.5)

    S = SC["street"]
    put(s_clank(), A("street", wt(S, "L15", "set")), 0.6)
    put(s_fire(1.0), A("street", wt(S, "L15", "set") + 0.3), 0.6)
    for k in range(6):
        t0 = wt(S, "L16", "flipped") + 0.45 * k
        put(s_boing(), A("street", t0), 0.35)
        put(s_pop() * 0.7, A("street", t0 + 1.0), 0.4)

    S = SC["show"]
    put(s_cheer(3.0), A("show", wt(S, "L17", "crowd")), 0.4)
    put(s_fanfare(), A("show", wt(S, "L17", "show")), 0.5)
    put(s_cheer(3.0), A("show", wt(S, "L18", "friends")), 0.45)

    S = SC["threehund"]
    t = wt(S, "L19", "three")
    for k in range(14):
        put(s_coin(), A("threehund", t + 0.08 * k), 0.4)
    put(s_kaching(), A("threehund", wt(S, "L19", "dollars")), 0.9)
    put(s_fanfare(), A("threehund", wt(S, "L19", "best")), 0.6)
    put(s_cheer(2.5), A("threehund", wt(S, "L19", "best")), 0.35)

    S = SC["letter"]
    put(s_whoosh(0.6, up=False), A("letter", wt(S, "L20", "slid") - 0.2), 0.7)
    put(s_ding(), A("letter", wt(S, "L20", "slid") + 0.5), 0.6)
    put(s_boom(), A("letter", ls(S, "L21") - 0.1), 0.6)
    put(s_fanfare(), A("letter", wt(S, "L21", "Festival")), 0.6)

    S = SC["choose"]
    put(s_ding(), A("choose", wt(S, "L22", "help")), 0.5)
    put(s_whoosh(0.5), A("choose", ls(S, "L23") - 0.1), 0.9)
    put(s_pop(), A("choose", ls(S, "L23") + 0.25), 0.7)
    put(s_whoosh(0.5), A("choose", ls(S, "L24") - 0.1), 0.9)
    put(s_pop(), A("choose", ls(S, "L24") + 0.25), 0.7)

    S = SC["vote"]
    put(s_pop(), A("vote", wt(S, "L25", "A")), 0.7)
    put(s_pop(), A("vote", wt(S, "L25", "B")), 0.7)
    put(s_ding(), A("vote", wt(S, "L25", "Comment")), 0.6)
    put(s_fanfare(), A("vote", wt(S, "L25", "winner")), 0.5)

    S = SC["end"]
    put(s_pop(), A("end", wt(S, "L26", "Subscribe") - 0.1), 0.8)
    put(s_ding(), A("end", wt(S, "L26", "follow")), 0.7)
    put(s_cheer(2.5), A("end", wt(S, "L26", "Subscribe")), 0.3)

    st = master(vo, mix)
    sf.write(HERE + "/out/audio.wav", st[: int(TOTAL * SR)], SR)
    print("audio ok", round(TOTAL, 2))


if __name__ == "__main__":
    main()
