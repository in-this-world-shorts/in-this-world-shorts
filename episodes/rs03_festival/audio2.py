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

    # music: happy -> tense from the wind gust through "give up" -> happy again at the bananas idea
    zap = A("wind", wt(SC["wind"], "L7", "then"))
    idea = A("bananas", wt(SC["bananas"], "L11", "Bananas"))
    tv = A("tvchef", wt(SC["tvchef"], "L21", "TV"))
    ch = A("choose", 0.0)
    happy = gain([(0, 1), (zap - 0.2, 1), (zap + 0.3, 0), (idea - 0.05, 0), (idea + 0.4, 1.1), (tv - 0.2, 1.1), (tv + 0.3, 0.5), (ch - 0.2, 0.5), (ch + 0.2, 1), (TOTAL - 0.3, 1.1), (TOTAL + 0.5, 0)])
    sad = gain([(0, 0), (zap - 0.2, 0), (zap + 0.3, 1.3), (idea - 0.05, 1.3), (idea + 0.2, 0), (TOTAL + 1, 0)])
    music = happy_track(N) * happy + sad_track(N) * sad * 1.4
    mix += music * 0.55

    for s in SHOTS[1:]:
        put(s_whoosh(0.35), s["start"] - 0.12, 0.4)

    S = SC["recap"]
    put(s_ding(), A("recap", wt(S, "L0", "Last")), 0.5)
    put(s_pop(), A("recap", wt(S, "L0", "A")), 0.7)
    put(s_pop(), A("recap", wt(S, "L0", "B!")), 0.7)
    put(s_boing(), A("recap", wt(S, "L0", "tie")), 0.7)
    put(s_fanfare(), A("recap", wt(S, "L0b", "both")), 0.7)
    put(s_cheer(2.0), A("recap", wt(S, "L0b", "both")), 0.3)

    S = SC["festival"]
    put(s_fanfare(), A("festival", wt(S, "L1", "Festival")), 0.6)
    put(s_cheer(2.0), A("festival", wt(S, "L1", "Festival")), 0.35)
    for k in range(6):
        put(s_pop() * 0.6, A("festival", wt(S, "L2", "Fifty") + 0.1 * k), 0.4)
    put(s_slide_up(), A("festival", wt(S, "L2", "One") - 0.1), 0.5)
    put(s_ding(), A("festival", wt(S, "L2", "golden")), 0.6)
    for k in range(8):
        put(s_coin(), A("festival", wt(S, "L2", "prize") + 0.1 * k), 0.35)
    put(s_kaching(), A("festival", wt(S, "L2", "dollars")), 0.7)

    S = SC["rival"]
    put(s_scratch(), A("rival", wt(S, "L3", "Mega") - 0.2), 0.6)
    put(s_boom(), A("rival", wt(S, "L3", "boss")), 0.5)

    S = SC["bell"]
    for k in range(4):
        put(s_ding(), A("bell", wt(S, "L4", "Cooks") - 0.1 + 0.18 * k), 0.6)
    for k in range(8):
        put(s_tick(), A("bell", wt(S, "L4", "hour") + 0.3 * k), 0.4)

    S = SC["cook"]
    for k in range(10):
        put(s_swish(), A("cook", 0.2 + 0.45 * k), 0.3)
    put(s_fire(1.0), A("cook", 0.1), 0.3)
    put(s_cheer(2.5), A("cook", wt(S, "L6", "loved")), 0.4)
    put(s_ding(), A("cook", wt(S, "L6", "winning")), 0.5)

    S = SC["wind"]
    put(s_rumble(1.5), A("wind", wt(S, "L7", "gust") - 0.2), 0.6)
    put(s_whoosh(1.0), A("wind", wt(S, "L7", "gust") - 0.2), 0.9)
    put(s_whoosh(1.2), A("wind", ls(S, "L8")), 1.0)
    put(s_buzzer(), A("wind", wt(S, "L8", "flew")), 0.4)

    S = SC["gone"]
    put(s_scratch(), A("gone", wt(S, "L9", "Fifty")), 0.5)
    put(s_bonk(), A("gone", wt(S, "L9", "gone")), 0.6)
    for k in range(6):
        put(s_tick(), A("gone", wt(S, "L9", "ten") + 0.3 * k), 0.6)
    put(s_trombone(), A("gone", wt(S, "L10", "give")), 0.5)

    S = SC["bananas"]
    put(s_ding(), A("bananas", wt(S, "L11", "saw")), 0.5)
    put(s_fanfare(), A("bananas", wt(S, "L11", "Bananas")), 0.6)
    put(s_slide_up(), A("bananas", ls(S, "L12")), 0.5)
    put(s_ding(), A("bananas", wt(S, "L12", "recipe")), 0.7)
    put(s_pop(), A("bananas", wt(S, "L12", "need")), 0.6)

    S = SC["mash"]
    for w in ("bananas", "eggs", "oats"):
        put(s_pop(), A("mash", wt(S, "L13", w)), 0.6)
    for k in range(8):
        put(s_swish(), A("mash", wt(S, "L13", "super") + 0.12 * k), 0.35)
    for w in ("Three", "two", "one"):
        put(s_tick(), A("mash", wt(S, "L14", w)), 0.9)
    put(s_ding(), A("mash", wt(S, "L14", "done")), 0.9)
    put(s_cheer(2.0), A("mash", wt(S, "L14", "done")), 0.35)

    S = SC["taste"]
    put(s_bonk(), A("taste", wt(S, "L15", "bite")), 0.5)
    put(s_slide_up(), A("taste", wt(S, "L15", "wide") - 0.1), 0.6)
    put(s_ding(), A("taste", wt(S, "L16", "ten", which=1)), 0.8)
    for k in range(5):
        put(s_tick(), A("taste", wt(S, "L16", "winner") + 0.2 * k), 0.5)
    put(s_fanfare(), A("taste", wt(S, "L16", "Sunny")), 0.9)
    put(s_cheer(3.0), A("taste", wt(S, "L16", "Sunny")), 0.45)

    S = SC["win"]
    t = wt(S, "L17", "five")
    for k in range(12):
        put(s_coin(), A("win", t + 0.08 * k), 0.4)
    put(s_kaching(), A("win", wt(S, "L17", "dollars")), 0.9)
    put(s_cheer(2.0), A("win", wt(S, "L17", "trophy")), 0.35)
    for k in range(6):
        put(s_pop() * 0.6, A("win", wt(S, "L18", "clapped") + 0.15 * k), 0.4)

    S = SC["shopopen"]
    put(s_scratch(), A("shopopen", wt(S, "L19", "rent")), 0.4)
    for k in range(3):
        put(s_thud(), A("shopopen", wt(S, "L19", "tables") - 0.1 + 0.1 * k), 0.5)
    put(s_fanfare(), A("shopopen", wt(S, "L20", "restaurant")), 0.6)
    put(s_cheer(2.5), A("shopopen", wt(S, "L20", "line")), 0.35)

    S = SC["tvchef"]
    put(s_ding(), A("tvchef", wt(S, "L21", "TV")), 0.7)
    put(s_slide_up(), A("tvchef", wt(S, "L21", "TV")), 0.5)
    put(s_boom(), A("tvchef", wt(S, "L22", "show")), 0.5)

    S = SC["choose"]
    put(s_ding(), A("choose", wt(S, "L23", "help")), 0.5)
    put(s_whoosh(0.5), A("choose", ls(S, "L24") - 0.1), 0.9)
    put(s_pop(), A("choose", ls(S, "L24") + 0.25), 0.7)
    put(s_whoosh(0.5), A("choose", ls(S, "L25") - 0.1), 0.9)
    put(s_pop(), A("choose", ls(S, "L25") + 0.25), 0.7)

    S = SC["vote"]
    put(s_pop(), A("vote", wt(S, "L26", "A")), 0.7)
    put(s_pop(), A("vote", wt(S, "L26", "B")), 0.7)
    put(s_ding(), A("vote", wt(S, "L26", "Comment")), 0.6)
    put(s_fanfare(), A("vote", wt(S, "L26", "winner")), 0.5)

    S = SC["end"]
    put(s_pop(), A("end", wt(S, "L27", "Subscribe") - 0.1), 0.8)
    put(s_ding(), A("end", wt(S, "L27", "follow")), 0.7)
    put(s_cheer(2.5), A("end", wt(S, "L27", "Subscribe")), 0.3)

    st = master(vo, mix)
    sf.write(HERE + "/out/audio.wav", st[: int(TOTAL * SR)], SR)
    print("audio ok", round(TOTAL, 2))


if __name__ == "__main__":
    main()
