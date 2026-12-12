import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "engine"))
import numpy as np
import soundfile as sf
from sfx import *
from audiomix import load_voice, master
from shots import SHOTS, TOTAL, SC, BYLINE, CHAPTERS, wt, ls, le
import scene

N = int((TOTAL + 0.5) * SR)


def W_(lid, word, which=0):
    S = BYLINE[lid]
    return S["start"] + wt(S, lid, word, which)


def gain(keys):
    ts = np.arange(N) / SR
    k = sorted(keys)
    return np.interp(ts, [a for a, _ in k], [g for _, g in k])


def s_knock():
    d = 0.12
    return lowpass(noise(d), 500) * dec(int(d * SR), 30) * 3


def s_squeak():
    d = 0.25
    return osc(lambda t: 2200 + 900 * np.sin(2 * np.pi * 9 * t), d) * env(int(d * SR), 0.01, 0.05) * 0.3


def s_beep():
    return osc(1600, 0.12, "square") * env(int(0.12 * SR), 0.005, 0.03) * 0.15


def s_rumble(d=1.5):
    n = lowpass(noise(d), 160)
    return n * np.minimum(1, np.linspace(0, 3, len(n))) * dec(len(n), 1.2) * 4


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
            put(load_voice(HERE + f"/vo/{lid}.wav"), s["start"] + st, 1.0, vo)

    # ---- music: happy bed, sad/tense bed during each problem, quiet on chapter cards
    sad_spans = [(W_("a3", "laughed"), W_("a4", "give")), (W_("e2", "waited"), W_("e7", "idea")),
                 (W_("g4", "stopped"), W_("g8", "Melted")), (W_("h1", "Until"), W_("h12", "idea")),
                 (W_("i2", "storm"), W_("i10", "knock")), (W_("j2", "inspector"), W_("j10", "wait")),
                 (W_("l1", "crying"), W_("l7", "Ten")), (W_("k5", "But"), W_("k8", "Grumble"))]
    hk = [(0, 1.0)]
    sk = [(0, 0.0)]
    for a, b in sad_spans:
        hk += [(a - 0.2, 1.0), (a + 0.4, 0.0), (b - 0.1, 0.0), (b + 0.5, 1.0)]
        sk += [(a - 0.2, 0.0), (a + 0.4, 1.0), (b - 0.1, 1.0), (b + 0.4, 0.0)]
    for s in SHOTS:
        if s["name"] in CHAPTERS:
            a, b = s["start"], s["start"] + s["dur"]
            hk += [(a - 0.05, None), (a + 0.3, 0.35), (b - 0.3, 0.35), (b + 0.05, None)]
    # resolve None (keep the neighbour value)
    hk.sort()
    out = []
    for i, (tt, v) in enumerate(hk):
        if v is None:
            prev = [x for x in out if x[1] is not None]
            v = prev[-1][1] if prev else 1.0
        out.append((tt, v))
    hk = out + [(TOTAL - 0.3, 1.1), (TOTAL + 0.5, 0.0)]
    sk += [(TOTAL + 1, 0)]
    music = happy_track(N) * gain(hk) * 0.75 + sad_track(N) * gain(sk) * 1.3
    mix += music * 0.5

    # ---- transitions + chapter stings
    for s in SHOTS[1:]:
        if s["name"] in CHAPTERS:
            put(s_whoosh(0.6), s["start"] - 0.1, 0.6)
            put(s_fanfare(), s["start"] + 0.35, 0.55)
        else:
            put(s_whoosh(0.35), s["start"] - 0.12, 0.35)

    # ---- money: ka-ching up, trombone down
    prev = 0
    for lid, word, val, which, ramp in scene.MONEY:
        at = W_(lid, word, which)
        if val > prev:
            put(s_kaching(), at, 0.55)
            if val - prev >= 1000:
                put(s_cheer(2.0), at, 0.3)
        elif val < prev:
            put(s_coin() * 0.6, at, 0.4) if prev - val < 300 else put(s_trombone(), at, 0.3)
        prev = val

    # ---- specific moments
    lf = os.path.join(HERE, "..", "..", "engine", "laughs")
    for lid, off, g in (("H1", 0.2, 0.5), ("H2", 0.5, 0.45), ("H3", 0.9, 0.45)):
        put(load_voice(os.path.join(lf, f"{lid}.wav")), W_("a3", "laughed") + off, g)
    put(s_pop(), W_("a1", "zero"), 0.6)
    put(s_powerup(), W_("a2", "supermarket"), 0.6) if "s_powerup" in globals() else put(s_slide_up(), W_("a2", "supermarket"), 0.5)
    put(s_ding(), W_("a5", "apple"), 0.5)
    for k in range(4):
        put(s_squeak(), W_("b2b", "squeaked") + 0.3 * k, 0.5)
    put(s_cricket(), W_("b4", "nobody"), 0.8)
    put(s_whoosh(0.6), W_("b5", "jogger"), 0.6)
    put(s_cheer(2.0), W_("b6", "soccer"), 0.35)
    put(s_ding(), W_("c1", "idea"), 0.5)
    put(s_boing(), W_("c7", "not"), 0.5)
    put(s_buzzer(), W_("e4", "Nobody"), 0.35)
    for k in range(3):
        put(s_cricket(), W_("e3", "waited") + 0.5 * k, 0.8)
    put(s_ding(), W_("e7", "idea"), 0.6)
    put(s_cheer(2.0), W_("e10", "fifty"), 0.35)
    for k in range(3):
        put(s_beep(), W_("f3", "Beep", k), 0.7)
    put(s_boom(), W_("f7", "Crash"), 0.7)
    put(s_thud(), W_("f7", "Crash"), 0.8)
    for k in range(8):
        put(s_clank(), W_("f7", "Crash") + 0.15 + 0.18 * k, 0.35)
    put(s_scratch(), W_("g4", "noise"), 0.6)
    put(s_fall(), W_("g4", "stopped"), 0.5) if "s_fall" in globals() else None
    put(s_ding(), W_("g8", "equals"), 0.6)
    put(s_rumble(2.5), W_("h2", "Bulldozers"), 0.8)
    for k in range(4):
        put(s_boom() * 0.5, W_("h6", "fireworks") + 0.5 * k, 0.4)
    put(s_ding(), W_("h12", "idea"), 0.6)
    put(s_boom(), W_("i3", "Thunder"), 1.0)
    put(s_boom() * 0.6, W_("i3", "Lightning"), 0.7)
    put(s_scratch(), W_("i4", "gasped"), 0.5)
    for k in range(3):
        put(s_knock(), W_("i10", "knock") + 0.25 * k, 0.9)
    put(s_cheer(2.5), W_("i16", "Grand"), 0.35)
    put(s_scratch(), W_("j2", "inspector"), 0.5)
    for lid in ("j4", "j5", "j6"):
        put(s_ding(), BYLINE[lid]["start"] + le(BYLINE[lid], lid) - 0.4, 0.45)
    put(s_squeak(), W_("j8", "mouse"), 0.8)
    for lid, off, g in (("H2", 0.0, 0.5), ("H1", 0.4, 0.45)):
        put(load_voice(os.path.join(lf, f"{lid}.wav")), W_("j11", "laughed") + off, g)
    put(s_fanfare(), W_("j12", "Perfect"), 0.7)
    put(s_cheer(2.0), W_("l9", "clapped"), 0.35)
    for k in range(2):
        put(s_beep() * 0.8, W_("k1", "rang") + 0.25 * k, 0.6)
    put(s_fanfare(), W_("k3", "Yes"), 0.5)
    for k in range(3):
        put(s_tick(), W_("k6", "Click", k), 0.9)
    put(s_buzzer(), W_("k6", "Dead"), 0.4)
    put(s_whoosh(1.0), W_("k8", "truck"), 0.7)
    put(s_fanfare(), W_("k11", "medal"), 0.7)
    put(s_cheer(2.5), W_("k11", "happy"), 0.35)
    for k, w in enumerate(("Hammers", "saws", "paint")):
        put(s_clank(), W_("m3b", w), 0.5)
    for w in ("Three", "Two", "One"):
        put(s_tick(), W_("m5", w), 0.9)
    put(s_fanfare(), W_("m6", "Welcome"), 0.8)
    put(s_cheer(3.0), W_("m6", "Welcome"), 0.45)
    put(s_ding(), W_("m10", "apple"), 0.5)
    put(s_pop(), W_("m11", "sell"), 0.6)
    put(s_ding(), W_("m12", "Subscribe"), 0.6)

    st = master(vo, mix)
    sf.write(HERE + "/out/audio.wav", st[: int(TOTAL * SR)], SR)
    print("audio ok", round(TOTAL, 2))


if __name__ == "__main__":
    main()
