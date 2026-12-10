import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "engine"))
import math, random
from functools import lru_cache
from PIL import Image, ImageDraw
import kit
from kit import build, wt, ls, le, subtitles, FPS
from gfx import *
from fx2 import fire, aura, bubble_at, speed_lines, dust, stars_spin, lightning
from props import *

kit.load_timing(HERE + "/vo/timing.json")

SPEC = [
    ("recap", [("L0", 0.3), ("L0b", 0.35)], 0.7),
    ("meet", [("L1", 0.25)], 1.0),
    ("day3", [("L2", 0.3), ("L3", 0.35)], 0.9),
    ("steal", [("L4", 0.25)], 1.0),
    ("twohund", [("L5", 0.25)], 1.1),
    ("boss", [("L6", 0.25)], 1.0),
    ("busy", [("L7", 0.3)], 0.8),
    ("zap", [("L8", 0.15)], 1.4),
    ("cold", [("L9", 0.3), ("L10", 0.4)], 0.9),
    ("refund", [("L11", 0.3), ("L12", 0.4)], 1.5),
    ("idea", [("L13", 0.35), ("L14", 0.3)], 0.9),
    ("street", [("L15", 0.3), ("L16", 0.35)], 1.0),
    ("show", [("L17", 0.3), ("L18", 0.35)], 1.4),
    ("threehund", [("L19", 0.25)], 1.6),
    ("letter", [("L20", 0.35), ("L21", 0.4)], 1.4),
    ("choose", [("L22", 0.3), ("L23", 0.4), ("L24", 0.45)], 0.9),
    ("vote", [("L25", 0.3)], 1.7),
    ("end", [("L26", 0.3)], 1.4),
]
SHOTS = build(SPEC)
TOTAL = sum(s["dur"] for s in SHOTS)
SC = {s["name"]: s for s in SHOTS}

CAP = 470
FEET = 1660
HERO = dict(skin=SKIN[2], shirt=(236, 72, 153), pants=(49, 46, 129), acc=("chefhat", "apron"), hair=((60, 35, 20), "long"))
LEO = dict(skin=SKIN[3], shirt=(59, 130, 246), pants=(30, 30, 45), acc=("chefhat", "apron"))
BOSS = dict(skin=SKIN[4], shirt=(30, 30, 45), pants=(30, 30, 45), acc=("suit", "shades", "chain"), hair=((20, 20, 20), "short"))
MEGA = dict(skin=SKIN[1], shirt=(220, 38, 38), pants=(250, 204, 21), acc=("cap",))
CROWD = [
    dict(skin=SKIN[0], shirt=(250, 204, 21), pants=(30, 64, 175)),
    dict(skin=SKIN[3], shirt=(168, 85, 247), pants=(40, 40, 50), hair=((20, 20, 20), "short")),
    dict(skin=SKIN[4], shirt=(239, 68, 68), pants=(60, 60, 70), hair=((250, 200, 60), "long")),
    dict(skin=SKIN[1], shirt=(20, 184, 166), pants=(30, 30, 45), acc=("cap",)),
    dict(skin=SKIN[2], shirt=(249, 115, 22), pants=(30, 64, 175), hair=((40, 25, 15), "short")),
    dict(skin=SKIN[0], shirt=(59, 130, 246), pants=(120, 60, 30), hair=((120, 60, 20), "long")),
]


def G(name, local):
    return SC[name]["start"] + local


# ---------------------------------------------------------------- backgrounds
@lru_cache(maxsize=10)
def bg(kind="day"):
    if kind == "day":
        return town(ground=(186, 190, 200), horizon=1240, seed=4)
    if kind == "sunset":
        return town(sky_top=(255, 120, 80), sky_bot=(255, 210, 120), ground=(186, 180, 190), horizon=1240, seed=4, sun=False)
    if kind == "dusk":
        return town(sky_top=(60, 50, 120), sky_bot=(200, 110, 150), ground=(150, 150, 170), horizon=1240, seed=4, night=0.6)
    if kind == "night":
        return town(sky_top=(15, 20, 60), sky_bot=(60, 50, 120), ground=(90, 90, 120), horizon=1240, seed=4, sun=False, night=1.0)
    if kind == "gold":
        return radial_gradient((255, 214, 90), (236, 110, 30))
    if kind == "pink":
        return radial_gradient((255, 170, 210), (150, 60, 200))
    if kind == "red":
        return radial_gradient((255, 120, 90), (120, 20, 40))
    if kind == "blue":
        return radial_gradient((120, 170, 255), (30, 40, 110))
    if kind == "dark":
        return radial_gradient((70, 70, 110), (12, 12, 30))


def frame_of(kind):
    return bg(kind).copy()


def darken(f, a, col=(10, 12, 35)):
    if a <= 0:
        return f
    ov = Image.new("RGBA", f.size, col + (int(255 * min(1, a)),))
    f.alpha_composite(ov)
    return f


def post(f, z=1.0, cx=540, cy=960, sx=0, sy=0):
    if z <= 1.001 and not sx and not sy:
        return f
    w, h = W / z, H / z
    x0, y0 = cx - w / 2 - sx / z, cy - h / 2 - sy / z
    x0 = max(0, min(W - w, x0))
    y0 = max(0, min(H - h, y0))
    out = Image.new("RGBA", (W, H), (20, 20, 30, 255))
    im = f.transform((W, H), Image.EXTENT, (x0, y0, x0 + w, y0 + h), Image.BILINEAR)
    out.alpha_composite(im)
    return out


def shake(t, t0, amp=18, dur=0.4):
    if not (t0 <= t < t0 + dur):
        return 0, 0
    k = (1 - (t - t0) / dur) * amp
    return k * math.sin(t * 91), k * math.cos(t * 77)


def person(f, who, x, fy=FEET, s=0.85, **kw):
    if s < 0.04:
        return {"handL": (x, fy), "handR": (x, fy), "head": (x, fy), "top": (x, fy)}
    p = dict(who)
    p.update(kw)
    return avatar(f, x, fy, s, **p)


def walk(t, speed=9):
    return 22 * math.sin(t * speed)


def leo_tag(f, info, sc=1.0):
    paste(f, badge("LEO", 46, bg=(37, 99, 235)), info["top"][0], info["top"][1] - 50, scale=sc)


# ---------------------------------------------------------------- HUD (money + day)
def _keys():
    k = [(0, 100)]
    S = SC["twohund"]
    k += [(G("twohund", wt(S, "L5", "had")), 100), (G("twohund", wt(S, "L5", "dollars", end=True)), 200)]
    S = SC["refund"]
    a = G("refund", wt(S, "L11", "fifty"))
    k += [(a, 200), (a + 0.6, 150)]
    S = SC["threehund"]
    k += [(G("threehund", wt(S, "L19", "with")), 150), (G("threehund", wt(S, "L19", "dollars", end=True)), 300)]
    return k


KEYS = None


def money_at(gt):
    global KEYS
    if KEYS is None:
        KEYS = _keys()
    v = KEYS[0][1]
    for (a, va), (b, vb) in zip(KEYS, KEYS[1:]):
        if a <= gt <= b:
            return va + (vb - va) * prog(gt, a, b)
        if gt > b:
            v = vb
    return v


def hud(f, S, t, day=None):
    gt = S["start"] + t
    v = money_at(gt)
    d = money_at(gt) - money_at(gt - 0.15)
    bump = 1.12 + 0.05 * math.sin(gt * 40) if abs(d) > 0.01 else 1.0
    col = (239, 68, 68) if d < -0.01 else (34, 197, 94)
    paste(f, badge(money(v), 64, bg=col), 40, 90, anchor="tl", scale=bump)
    if day:
        b = badge(f"DAY {day}", 60, bg=(59, 130, 246))
        paste(f, b, W - 40 - b.width, 90, anchor="tl")


def float_text(f, s, x, y, t, t0, col=(255, 255, 255), size=80, dur=1.0):
    if t0 <= t < t0 + dur:
        p = (t - t0) / dur
        paste(f, text(s, size, fill=col), x, y - 160 * ease_out(p), scale=pop(t, t0, 0.2), alpha=1 - prog(p, 0.7, 1))


def shop_scene(f, t, hero_face="grin", leo_face="grin", crowd=8, cheer=False, firepan=True, stove_on=True, fast=True, crowd_fn=None):
    paste(f, big_sign(), 540, 1250, anchor="b", scale=1.15)
    paste(f, stove(), 820, FEET - 110, anchor="b", scale=0.8)
    if stove_on:
        fire(f, 760, FEET - 330, 40, t, seed=7)
    sp = 16 if fast else 6
    info = person(f, HERO, 560, FEET - 120, 0.78, face=hero_face, aL=40 + 30 * math.sin(t * sp), aR=-70)
    linfo = person(f, LEO, 880, FEET - 100, 0.74, face=leo_face, aL=-70 + 15 * math.sin(t * sp + 1), aR=-70 + 15 * math.sin(t * sp))
    paste(f, table(), 300, FEET - 20, anchor="b", scale=1.0)
    paste(f, stack(5, 150), 300, FEET - 230, anchor="b", scale=0.9)
    hx, hy = info["handR"]
    paste(f, pan(cake=True), hx + 60, hy - 20, scale=0.62, rot=6 * math.sin(t * sp))
    if firepan and stove_on:
        fire(f, hx + 60, hy - 50, 45, t, seed=4)
    for h, ph in (("handL", 0.0), ("handR", 0.5)):
        x, y = linfo[h]
        paste(f, pan(cake=False), x + (-50 if h == "handL" else 50), y - 10, scale=0.5)
        if stove_on:
            p = ((t * (2.2 if fast else 1.0)) + ph) % 1
            paste(f, pancake(90), x + (-50 if h == "handL" else 50), y - 30 - 260 * math.sin(math.pi * p), rot=p * 540)
    for i in range(crowd):
        x = 80 + i * 130 + (i % 2) * 20
        if crowd_fn:
            x, face, vis = crowd_fn(i, x)
            if not vis:
                continue
        else:
            face = "laugh" if cheer else "grin"
        arm = (140 + 20 * math.sin(t * 9 + i)) if cheer else 8 + 10 * math.sin(t * 4 + i)
        person(f, CROWD[i % len(CROWD)], x, FEET + 260, 0.62, face=face, aL=arm, aR=arm, sq=1 + 0.04 * math.sin(t * 8 + i))
    return info, linfo


# ---------------------------------------------------------------- shots
def sh_recap(t, S, fi):
    f = frame_of("pink")
    draw_rays(f, t, 540, 1150, speed=12, col=(255, 230, 250), alpha=60)
    t_a = wt(S, "L0", "A!")
    t_h = wt(S, "L0b", "hired")
    paste(f, text_fit("LAST TIME...", 120, 1000), 540, 700, scale=pop(t, 0.2) * (1 - prog(t, t_h - 0.2, t_h)))
    if t < t_h - 0.1:
        c = cards()["old"]
        paste(f, c, 540, 1270, scale=pop(t, 0.35, 0.35) * (1.0 + 0.03 * math.sin(t * 6)))
        if t > t_a:
            paste(f, badge("YOU VOTED A!", 80, bg=(34, 197, 94)), 540, 1760, scale=pop(t, t_a), rot=-6)
            confetti(f, t - t_a, 50)
        sx, sy = shake(t, t_a, 16)
        return post(f, 1.0, 540, 960, sx, sy), CAP
    # hero welcomes Leo who runs in
    p = ease_out(prog(t, t_h - 0.1, t_h + 0.9))
    lx = lerp(1300, 760, p)
    person(f, HERO, 330, FEET + 40, 0.95, face="laugh", aL=150 + 15 * math.sin(t * 9), aR=150 - 15 * math.sin(t * 9))
    linfo = person(f, LEO, lx, FEET + 40, 0.95, face="grin", legs=walk(t, 12) if p < 1 else 0, aL=8 if p < 1 else 130, aR=8)
    if p < 1:
        speed_lines(f, lx + 180, FEET - 300, 1.4, direction=1, t=t)
    paste(f, text_fit("NEW HELPER!", 160, 1000, fill=GOLD), 540, 760, scale=pop(t, wt(S, "L0b", "helper")), rot=-4)
    return f, CAP


def sh_meet(t, S, fi):
    f = frame_of("blue")
    draw_rays(f, t, 540, 1200, speed=10, col=(200, 220, 255), alpha=60)
    t_leo, t_two = wt(S, "L1", "Leo"), wt(S, "L1", "two")
    linfo = person(f, LEO, 540, FEET + 160, 1.25, face="grin", aL=-100, aR=-100)
    leo_tag(f, linfo, pop(t, t_leo))
    for h, ph in (("handL", 0.0), ("handR", 0.0)):
        x, y = linfo[h]
        dx = -190 if h == "handL" else 190
        paste(f, pan(cake=False), x + dx, y - 10, scale=0.75, rot=(-1 if h == "handL" else 1) * 6)
        if t > t_two - 0.2:
            p = ((t - t_two + 0.2) * 1.3) % 1
            paste(f, pancake(130), x + dx, y - 40 - 520 * math.sin(math.pi * p), rot=p * 720 * (-1 if h == "handL" else 1))
        else:
            paste(f, pancake(130), x + dx, y - 40)
    paste(f, text_fit("MEET LEO!", 180, 1000, fill=GOLD), 540, 780, scale=pop(t, t_leo) * (1 - prog(t, t_two - 0.3, t_two)))
    if t > wt(S, "L1", "same"):
        paste(f, badge("x2 PANCAKES!", 80, bg=(34, 197, 94)), 540, 780, scale=pop(t, wt(S, "L1", "same")), rot=-4)
        for k in range(6):
            sparkle(f, 540 + 420 * math.cos(k + t * 2), 1100 + 300 * math.sin(k * 2 + t * 2), 30 * abs(math.sin(t * 5 + k)))
    return post(f, 1.0 + 0.05 * prog(t, 0, S["dur"]), 540, 1100), CAP


def sh_day3(t, S, fi):
    f = frame_of("day")
    t3 = ls(S, "L3")
    shop_scene(f, t, "grin" if t < t3 else "laugh", "grin", crowd=8, cheer=t > wt(S, "L3", "quick") - 0.2)
    if t > wt(S, "L3", "Pancakes") - 0.1:
        particles(f, t, 12, 3, lambda i, tt, r: pancake(90 + (i % 3) * 20), area=(0, -200, W, 1300), speed=(600, 900), spin="rot")
    paste(f, text_fit("DAY 3", 200, 900, fill=GOLD), 540, 820, scale=pop(t, ls(S, "L2")) * (1 - prog(t, wt(S, "L2", "With") - 0.2, wt(S, "L2", "With"))))
    tw = wt(S, "L2", "twice")
    if tw < t < t3 + 0.2:
        paste(f, badge("x2 SPEED!", 96, bg=(34, 197, 94)), 540, 820, scale=pop(t, tw) * (1 + 0.05 * math.sin(t * 10)), rot=-5)
        speed_lines(f, 540, 1300, 2.0, direction=-1, t=t)
    if t > wt(S, "L3", "line"):
        paste(f, text_fit("SUPER QUICK!", 150, 1000, fill=GOLD), 540, 820, scale=pop(t, wt(S, "L3", "quick")), rot=4)
    return f, CAP


def sh_steal(t, S, fi):
    f = frame_of("day")
    paste(f, mega_truck(), 760, 1330, anchor="b", scale=0.8)
    paste(f, big_sign(), 300, FEET - 120, anchor="b", scale=0.55)
    paste(f, table(), 300, FEET + 10, anchor="b", scale=0.8)
    paste(f, stack(4, 120), 300, FEET - 160, anchor="b", scale=0.8)
    person(f, HERO, 150, FEET + 40, 0.62, face="shock" if t > wt(S, "L4", "Mega") else "grin", aL=60, aR=60)
    t0 = wt(S, "L4", "came") - 0.5
    for i in range(4):
        p = ease_in_out(prog(t, t0 + 0.35 * i, t0 + 0.35 * i + 1.6))
        x = lerp(820 + 60 * i, 420 + 110 * i, p)
        y = lerp(1420, FEET + 230, p)
        s = lerp(0.35, 0.6, p)
        person(f, MEGA, x, y, s, face="grin" if p < 1 else "laugh", legs=walk(t + i, 11) if 0 < p < 1 else 0, aL=8, aR=8 if p < 1 else 140)
    if t > wt(S, "L4", "try"):
        paste(f, text_fit("THEY SWITCHED!", 140, 1000, fill=GOLD), 540, 800, scale=pop(t, wt(S, "L4", "try")), rot=-4)
    return f, CAP


def sh_twohund(t, S, fi):
    f = frame_of("gold")
    draw_rays(f, t, 540, 1000, speed=20, alpha=90)
    t_had = wt(S, "L5", "had")
    if t > t_had:
        particles(f, t - t_had, 24, 7, lambda i, tt, r: coin(34 + (i % 3) * 8, tt * 3 + i), area=(0, -200, W, H), speed=(600, 1000))
    v = money_at(G("twohund", t))
    paste(f, text_fit(money(v), 330, 1000, fill=(74, 222, 128)), 540, 790, scale=pop(t, t_had - 0.1) * (1 + 0.05 * math.sin(t * 12)))
    jump = abs(math.sin(t * 7)) * 60 if t > t_had else 0
    person(f, HERO, 380, FEET + 110 - jump, 0.8, face="laugh", aL=150, aR=150)
    person(f, LEO, 720, FEET + 110 - abs(math.sin(t * 7 + 1)) * 60 * (t > t_had), 0.78, face="laugh", aL=150, aR=150)
    if t > t_had:
        paste(f, text_fit("BY LUNCH!", 130, 900, fill=GOLD), 540, 1010, scale=pop(t, wt(S, "L5", "dollars")), rot=-5)
    return f, CAP


def sh_boss(t, S, fi):
    f = frame_of("day")
    paste(f, mega_truck(), 430, 1330, anchor="b", scale=0.95)
    t_not = wt(S, "L6", "not")
    face = "smile" if t < wt(S, "L6", "boss") else ("flat" if t < t_not else "sad")
    binfo = person(f, BOSS, 620, FEET + 120, 1.25, face=face, aL=20, aR=20)
    if t > t_not:
        hx, hy = binfo["head"]
        d = ImageDraw.Draw(f)
        for k in range(2):
            y = hy - 60 + ((t * 120 + 60 * k) % 120)
            d.ellipse((hx + 120, y, hx + 150, y + 40), fill=(96, 190, 255, 255), outline=INK, width=4)
        paste(f, text_fit("NOT LAUGHING!", 140, 1000, fill=(239, 68, 68)), 540, 800, scale=pop(t, wt(S, "L6", "laughing")), rot=-4)
    z = lerp(1.0, 1.15, ease_in_out(prog(t, 0.2, S["dur"])))
    return post(f, z, 620, 1100), CAP


def sh_busy(t, S, fi):
    f = frame_of("day")
    shop_scene(f, t, "laugh", "laugh", crowd=8, cheer=True)
    paste(f, badge("BUSIEST HOUR!", 80, bg=(234, 88, 12)), 540, 820, scale=pop(t, wt(S, "L7", "busiest")))
    z = lerp(1.0, 1.12, ease_in_out(prog(t, 0, S["dur"])))
    return post(f, z, 600, 1300), CAP


def sh_zap(t, S, fi):
    t_zap = wt(S, "L8", "Zap")
    t_out = wt(S, "L8", "out")
    on = t < t_zap
    f = frame_of("day")
    shop_scene(f, t, "grin" if on else "shock", "grin" if on else "shock", crowd=8, cheer=on, stove_on=on, fast=on)
    if not on:
        # flicker then blackout
        flick = 0.25 if (int(t * 18) % 2 == 0 and t < t_out) else 0.0
        darken(f, 0.55 + flick if t > t_out else 0.25 + flick)
        if t < t_out + 0.6:
            for k in range(3):
                lightning(f, 820 + 40 * k, 1250, 700 + 150 * k, 1450 + 80 * k, t, seed=k + int(t * 12))
        paste(f, text_fit("ZAP!", 260, 1000, fill=GOLD), 540, 800, scale=pop(t, t_zap, 0.2), rot=-8 + 4 * math.sin(t * 20))
        if t > t_out:
            paste(f, badge("POWER OUT!", 90, bg=(239, 68, 68)), 540, 1000, scale=pop(t, t_out))
        flash(f, 1 - prog(t, t_zap, t_zap + 0.15), (255, 255, 230))
    sx, sy = shake(t, t_zap, 30, 0.7)
    return post(f, 1.0, 540, 960, sx, sy), CAP


def sh_cold(t, S, fi):
    f = frame_of("day")
    t10 = ls(S, "L10")
    t_one = wt(S, "L10", "one")

    def crowd_fn(i, x):
        # leaving one by one: each walks off to the right / left
        t0 = t10 + 0.3 + 0.32 * i
        p = ease_in_out(prog(t, t0, t0 + 1.0))
        dirn = 1 if i >= 4 else -1
        return x + dirn * 900 * p, ("sad" if t > t10 else "flat"), p < 1

    shop_scene(f, t, "sad", "sad", crowd=8, stove_on=False, fast=False, crowd_fn=crowd_fn)
    darken(f, 0.5)
    if t < t10:
        paste(f, badge("STOVE: COLD", 80, bg=(59, 130, 246)), 540, 820, scale=pop(t, wt(S, "L9", "cold")))
        red_x(f, 820, FEET - 330, 1.1 * pop(t, wt(S, "L9", "No")))
    else:
        paste(f, text_fit("ONE BY ONE...", 140, 1000), 540, 820, scale=pop(t, t_one))
    return f, CAP


def sh_refund(t, S, fi):
    f = frame_of("red")
    t_f = wt(S, "L11", "fifty")
    t12 = ls(S, "L12")
    v = money_at(G("refund", t))
    paste(f, text_fit(money(v), 300, 1000, fill=(255, 255, 255)), 540, 790, scale=1 + 0.08 * pop(t, t_f) * (1 if t < t_f + 0.7 else 0))
    if t > t_f:
        float_text(f, "-$50", 540, 1230, t, t_f, (255, 220, 220), 130, 1.3)
        for k in range(6):
            x = 300 + 90 * k
            y = 1000 + ((t - t_f) * 700 + 80 * k) % 700
            paste(f, bill(110), x, y, rot=30 * math.sin(t * 3 + k), alpha=0.9)
    sad = t > t12
    info = person(f, HERO, 540, FEET + 120, 0.95, face="sad" if sad else "flat", aL=8, aR=8, acc=("chefhat", "apron", "tear") if sad else ("chefhat", "apron"))
    if sad:
        hx, hy = info["head"]
        d = ImageDraw.Draw(f)
        for k in range(2):
            y = hy + ((t * 260 + 70 * k) % 200)
            d.ellipse((hx + 70, y, hx + 96, y + 36), fill=(96, 190, 255, 255), outline=INK, width=4)
            d.ellipse((hx - 96, y + 30, hx - 70, y + 66), fill=(96, 190, 255, 255), outline=INK, width=4)
    return f, CAP


def sh_idea(t, S, fi):
    t14 = ls(S, "L14")
    t_st = wt(S, "L14", "stove")
    lit = t > wt(S, "L13", "idea") - 0.1
    f = frame_of("dark" if not lit else "blue")
    if lit:
        draw_rays(f, t, 640, 900, speed=14, col=(255, 240, 160), alpha=70)
    person(f, HERO, 240, FEET + 100, 0.75, face="sad" if t < t14 else ("shock" if t < t_st else "grin"), aL=8, aR=8)
    linfo = person(f, LEO, 660, FEET + 120, 1.05, face="flat" if not lit else "grin", aL=8, aR=-150 if lit else 8)
    leo_tag(f, linfo)
    if lit:
        hx, hy = linfo["top"]
        aura(f, hx, hy - 200, 200, (255, 230, 120), t, 0.8)
        paste(f, bulb(), hx, hy - 210 + 10 * math.sin(t * 5), scale=pop(t, wt(S, "L13", "idea") - 0.1, 0.35) * 0.9)
    if t > t14 - 0.1:
        bubble_at(f, "NO PROBLEM!", 640, 1000, pop(t, wt(S, "L14", "problem")), 56)
    if t > t_st - 0.15:
        p = pop(t, t_st - 0.15, 0.35)
        paste(f, camp_stove(), 300, 1240, anchor="b", scale=p * 1.0)
        for k in range(6):
            sparkle(f, 300 + 200 * math.cos(k * 1.1 + t * 2), 1130 + 120 * math.sin(k * 2 + t * 3), 28 * abs(math.sin(t * 5 + k)))
        paste(f, badge("NO POWER NEEDED", 52, bg=(34, 139, 84)), 300, 1290, scale=p)
    return f, CAP


def sh_street(t, S, fi):
    f = frame_of("day")
    t16 = ls(S, "L16")
    t_set = wt(S, "L15", "set")
    paste(f, big_sign(), 540, 1200, anchor="b", scale=0.8)
    p = pop(t, t_set - 0.1, 0.35)
    paste(f, camp_stove(), 640, FEET - 40, anchor="b", scale=p * 1.0)
    if t > t_set + 0.3:
        fire(f, 580, FEET - 290, 45, t, seed=3)
        fire(f, 700, FEET - 290, 45, t, seed=5)
    linfo = person(f, LEO, 820, FEET + 60, 0.85, face="laugh" if t > t16 else "grin", aL=8, aR=-110 + 20 * math.sin(t * 10))
    leo_tag(f, linfo)
    hinfo = person(f, HERO, 260, FEET + 60, 0.85, face="laugh" if t > t16 else "grin", aL=-80, aR=-80)
    hx, hy = hinfo["handR"]
    plx, ply = hx + 130, hy + 40
    paste(f, plate(), plx, ply, scale=0.9)
    if t > t16:
        lx, ly = linfo["handR"]
        paste(f, pan(cake=False), lx - 40, ly - 10, scale=0.55, rot=180)
        n_caught = 0
        for k in range(6):
            t0 = wt(S, "L16", "flipped") + 0.45 * k
            q = prog(t, t0, t0 + 1.0)
            if t < t0:
                continue
            if q < 1:
                x = lerp(lx - 60, plx, q)
                y = lerp(ly - 30, ply - 20, q) - 900 * math.sin(math.pi * q)
                paste(f, pancake(110), x, y, rot=q * 900)
            else:
                n_caught += 1
        if n_caught:
            paste(f, stack(min(6, n_caught), 140, butter=n_caught > 3), plx, ply + 20, anchor="b", scale=0.8)
        paste(f, text_fit("SKY HIGH!", 150, 900, fill=GOLD), 540, 800, scale=pop(t, wt(S, "L16", "sky")), rot=-5)
    else:
        paste(f, text_fit("STREET KITCHEN!", 130, 1000, fill=GOLD), 540, 800, scale=pop(t, wt(S, "L15", "street")))
    return f, CAP


def sh_show(t, S, fi):
    f = frame_of("sunset")
    t_cr = wt(S, "L17", "crowd")
    t18 = ls(S, "L18")
    camp = camp_stove()
    paste(f, camp, 540, FEET - 260, anchor="b", scale=0.75)
    fire(f, 490, FEET - 450, 35, t, seed=3)
    linfo = person(f, LEO, 700, FEET - 240, 0.62, face="laugh", aL=8, aR=-110 + 20 * math.sin(t * 10))
    person(f, HERO, 380, FEET - 240, 0.62, face="laugh", aL=-80, aR=150)
    q = (t * 1.1) % 1
    paste(f, pancake(90), 640 - 200 * q, FEET - 520 - 500 * math.sin(math.pi * q), rot=q * 720)
    n = 0 if t < t_cr - 0.1 else int(16 * ease_out(prog(t, t_cr - 0.1, t_cr + 1.0)))
    if t > t18:
        n = 16 + int(10 * ease_out(prog(t, wt(S, "L18", "friends") - 0.2, wt(S, "L18", "friends") + 0.8)))
    for i in reversed(range(n)):
        row = i // 9
        col = i % 9
        x = 70 + col * 118 + (row % 2) * 55
        y = FEET + 260 - row * 100
        s = 0.6 - row * 0.08
        arm = 140 + 20 * math.sin(t * 9 + i)
        person(f, CROWD[i % len(CROWD)] if i % 5 else MEGA, x, y + 10 * abs(math.sin(t * 6 + i)), s * pop(t, t_cr + 0.04 * i), face="laugh", aL=arm, aR=arm)
    if t > t_cr:
        paste(f, text_fit("WHAT A SHOW!", 160, 1000, fill=GOLD), 540, 790, scale=pop(t, t_cr), rot=-4)
    if t > wt(S, "L18", "friends"):
        paste(f, badge("+ THEIR FRIENDS!", 70, bg=(34, 197, 94)), 540, 960, scale=pop(t, wt(S, "L18", "friends")))
    return f, CAP


def sh_threehund(t, S, fi):
    f = frame_of("gold")
    draw_rays(f, t, 540, 1000, speed=24, alpha=100)
    t_w = wt(S, "L19", "three")
    if t > t_w:
        particles(f, t - t_w, 28, 11, lambda i, tt, r: coin(36 + (i % 3) * 8, tt * 3 + i), speed=(700, 1100))
    v = money_at(G("threehund", t))
    paste(f, text_fit(money(v), 330, 1000, fill=(74, 222, 128)), 540, 790, scale=pop(t, t_w - 0.1) * (1 + 0.05 * math.sin(t * 12)))
    paste(f, text_fit("BEST DAY EVER!", 130, 1000, fill=GOLD), 540, 1010, scale=pop(t, wt(S, "L19", "best")), rot=-4)
    for k, (who, x) in enumerate(((HERO, 380), (LEO, 720))):
        jump = abs(math.sin(t * 7 + k)) * 70
        person(f, who, x, FEET + 110 - jump, 0.8, face="laugh", aL=150, aR=150, rot=8 * math.sin(t * 7 + k))
    if t > t_w:
        confetti(f, t - t_w, 70)
    return f, CAP


def sh_letter(t, S, fi):
    t21 = ls(S, "L21")
    t_sl = wt(S, "L20", "slid")
    if t < t21 - 0.1:
        f = frame_of("night")
        darken(f, 0.25)
        paste(f, door(), 540, FEET - 40, anchor="b", scale=1.15)
        d = ImageDraw.Draw(f)
        d.rectangle((0, FEET - 40, W, H), fill=(70, 55, 60, 255))
        d.rectangle((0, FEET - 50, W, FEET - 36), fill=(255, 220, 140, 255))
        if t > t_sl - 0.2:
            p = ease_out(prog(t, t_sl - 0.2, t_sl + 0.7))
            ly = FEET + lerp(-10, 120, p)
            aura(f, 540, ly, 220, (255, 220, 80), t, 0.8 * p)
            paste(f, letter(), 540, ly, scale=lerp(0.7, 1.0, p), rot=-6 * p)
            for k in range(5):
                sparkle(f, 540 + 200 * math.cos(k * 1.3 + t * 2), ly + 100 * math.sin(k * 2 + t * 3), 26 * p)
        paste(f, text_fit("THAT NIGHT...", 130, 1000), 540, 780, scale=pop(t, wt(S, "L20", "night")))
        return f, CAP
    f = frame_of("gold")
    draw_rays(f, t, 540, 1150, speed=18, alpha=100)
    paste(f, letter(True), 540, 1120, scale=pop(t, t21 - 0.1, 0.35) * (1.45 + 0.03 * math.sin(t * 6)), rot=-3)
    for k in range(8):
        sparkle(f, 540 + 470 * math.cos(k * 0.8 + t), 1120 + 380 * math.sin(k * 1.4 + t), 30 * abs(math.sin(t * 4 + k)))
    person(f, HERO, 200, FEET + 140, 0.6, face="shock", aL=150, aR=150)
    person(f, LEO, 880, FEET + 140, 0.6, face="shock", aL=150, aR=150)
    flash(f, 1 - prog(t, t21 - 0.1, t21 + 0.15))
    return f, CAP


# ---------------------------------------------------------------- vote
A_COL, B_COL = (37, 99, 235), (234, 88, 12)
_CARDS = {}


def cards():
    if not _CARDS:
        a0 = choice_card("A", "HIRE A", "HELPER", A_COL).copy()
        avatar(a0, 240, 560, 0.62, face="grin", aL=60, aR=60, **LEO)
        paste(a0, badge("x2 SPEED", 42, bg=(34, 197, 94)), 240, 250)
        a = choice_card("A", "COOKING", "CONTEST", A_COL).copy()
        paste(a, trophy(), 240, 400, scale=1.15)
        paste(a, badge("WIN THE TROPHY", 36, bg=(34, 197, 94)), 240, 555)
        b = choice_card("B", "OPEN A", "REAL SHOP", B_COL).copy()
        paste(b, shop(), 240, 400, scale=0.88)
        paste(b, badge("MY 1ST RESTAURANT", 32, bg=(34, 197, 94)), 240, 560)
        _CARDS.update(old=a0, a=a, b=b)
    return _CARDS


def _cards0():
    return [cards()["old"]]


def sh_choose(t, S, fi):
    f = frame_of("pink")
    draw_rays(f, t, 540, 1150, speed=10, col=(255, 230, 250), alpha=50)
    C = cards()
    t23, t24 = ls(S, "L23"), ls(S, "L24")
    if t < t23 - 0.1:
        person(f, HERO, 400, FEET, 0.95, face="smile", aL=8, aR=-150 + 10 * math.sin(t * 3))
        person(f, LEO, 760, FEET, 0.8, face="smile", aL=8, aR=8)
        paste(f, text_fit("YOU CHOOSE!", 160, 1000, fill=GOLD), 540, 780, scale=pop(t, wt(S, "L22", "help")))
        return f, CAP
    pa = ease_back(prog(t, t23 - 0.1, t23 + 0.35))
    pb = ease_back(prog(t, t24 - 0.1, t24 + 0.35))
    foc_a = t < t24 - 0.1
    paste(f, C["a"], lerp(-300, 285, pa), 1180, scale=0.98 * (1.04 if foc_a else 0.94) + 0.02 * math.sin(t * 5))
    if pb:
        paste(f, C["b"], lerp(1380, 795, pb), 1180, scale=0.98 * (1.04 if not foc_a else 0.94) + 0.02 * math.sin(t * 5 + 1))
    if pa and pb:
        paste(f, text("OR", 130, fill=(255, 255, 255)), 540, 1180, scale=pop(t, t24 + 0.2))
    return f, CAP


def sh_vote(t, S, fi):
    f = frame_of("pink")
    draw_rays(f, t, 540, 1150, speed=16, col=(255, 230, 250), alpha=60)
    C = cards()
    pulse = 0.04 * math.sin(t * 6)
    t_a, t_b = wt(S, "L25", "A"), wt(S, "L25", "B", which=0)
    paste(f, C["a"], 285, 1180, scale=0.96 + (pulse if t < t_b else 0) + 0.06 * pop(t, t_a) * (1 if t < t_b else 0))
    paste(f, C["b"], 795, 1180, scale=0.96 + (pulse if t >= t_b else 0) + 0.06 * pop(t, t_b) * (1 if t >= t_b else 0))
    p = pop(t, wt(S, "L25", "Comment"))
    if p:
        paste(f, text_fit("COMMENT A OR B!", 150, 1040, fill=GOLD), 540, 720, scale=p * (1 + 0.04 * math.sin(t * 8)))
    t_w = wt(S, "L25", "winner")
    if t > t_w:
        paste(f, badge("WINNER = PART 3", 62, bg=(34, 197, 94)), 540, 1690, scale=pop(t, t_w))
    return f, CAP


def sh_end(t, S, fi):
    f = frame_of("gold")
    draw_rays(f, t, 540, 1100, speed=14, alpha=80)
    wave = 150 + 25 * math.sin(t * 10)
    person(f, HERO, 380, FEET + 60, 0.9, face="grin", aL=8, aR=wave)
    person(f, LEO, 720, FEET + 60, 0.85, face="grin", aL=wave, aR=8)
    t_s, t_f = wt(S, "L26", "Subscribe"), wt(S, "L26", "follow")
    paste(f, sub_button(), 540, 760, scale=pop(t, t_s - 0.1) * (1 + 0.04 * math.sin(t * 7)))
    pb = pop(t, t_f)
    if pb:
        paste(f, bell(), 900, 740, scale=pb, rot=18 * math.sin(t * 18))
    paste(f, text_fit("PART 3 TOMORROW!", 140, 1000, fill=(255, 255, 255)), 540, 960, scale=pop(t, wt(S, "L26", "part")))
    if t > t_s:
        confetti(f, t - t_s, 50)
    return f, CAP


DAY = {k: 3 for k in ("day3", "steal", "boss", "busy", "zap", "cold", "idea", "street", "show")}


def _wrap(fn, name):
    def g(t, S, fi):
        f, y = fn(t, S, fi)
        if name in DAY:
            hud(f, S, t, DAY[name])
        return f, y
    return g


SHOT_FN = {s["name"]: _wrap(globals()["sh_" + s["name"]], s["name"]) for s in SHOTS}

if __name__ == "__main__":
    for s in SHOTS:
        print(s["name"], round(s["start"], 2), round(s["dur"], 2))
    print("TOTAL", round(TOTAL, 2))
