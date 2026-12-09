import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "engine"))
import math, random
from functools import lru_cache
from PIL import Image, ImageDraw
import kit
from kit import build, wt, ls, le, subtitles, FPS
from gfx import *
from fx2 import fire, aura, bubble_at, speed_lines, dust, stars_spin
from props import *

kit.load_timing(HERE + "/vo/timing.json")

SPEC = [
    ("intro", [("L0", 0.3), ("L0b", 0.3)], 0.5),
    ("pan", [("L1", 0.25)], 0.5),
    ("box", [("L2", 0.2)], 0.7),
    ("day1", [("L3", 0.3), ("L4", 0.3)], 0.6),
    ("pigeon", [("L5", 0.2)], 1.2),
    ("kid", [("L6", 0.2), ("L7", 0.3)], 1.1),
    ("line", [("L8", 0.2), ("L9", 0.3)], 0.8),
    ("money", [("L10", 0.2)], 0.9),
    ("upgrade", [("L11", 0.2)], 1.0),
    ("day2", [("L12", 0.3), ("L13", 0.3)], 0.8),
    ("hundred", [("L14", 0.2)], 1.0),
    ("truck", [("L15", 0.3), ("L16", 0.4)], 0.8),
    ("boss", [("L17", 0.2), ("L18", 0.4), ("L19", 0.6)], 1.0),
    ("choose", [("L20", 0.3), ("L21", 0.4), ("L22", 0.4)], 0.8),
    ("vote", [("L23", 0.3)], 1.6),
    ("end", [("L24", 0.3)], 1.3),
]
SHOTS = build(SPEC)
TOTAL = sum(s["dur"] for s in SHOTS)
SC = {s["name"]: s for s in SHOTS}

CAP = 470
FEET = 1660
HERO = dict(skin=SKIN[2], shirt=(236, 72, 153), pants=(49, 46, 129), acc=("chefhat", "apron"), hair=((60, 35, 20), "long"))
KID = dict(skin=SKIN[1], shirt=(34, 197, 94), pants=(30, 64, 175), acc=("cap",))
BOSS = dict(skin=SKIN[4], shirt=(30, 30, 45), pants=(30, 30, 45), acc=("suit", "shades", "chain"), hair=((20, 20, 20), "short"))
HELPER = dict(skin=SKIN[3], shirt=(59, 130, 246), pants=(30, 30, 45), acc=("chefhat", "apron"))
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
@lru_cache(maxsize=8)
def bg(kind="day"):
    if kind == "day":
        return town(ground=(186, 190, 200), horizon=1240, seed=4)
    if kind == "sunset":
        return town(sky_top=(255, 120, 80), sky_bot=(255, 210, 120), ground=(186, 180, 190), horizon=1240, seed=4, sun=False)
    if kind == "dusk":
        return town(sky_top=(60, 50, 120), sky_bot=(200, 110, 150), ground=(150, 150, 170), horizon=1240, seed=4, night=0.6)
    if kind == "gold":
        return radial_gradient((255, 214, 90), (236, 110, 30))
    if kind == "pink":
        return radial_gradient((255, 170, 210), (150, 60, 200))
    if kind == "red":
        return radial_gradient((255, 120, 90), (120, 20, 40))


def frame_of(kind):
    return bg(kind).copy()


def post(f, z=1.0, cx=540, cy=960, sx=0, sy=0):
    """camera punch-in + shake."""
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


# ---------------------------------------------------------------- HUD
def _keys():
    S = SC["money"]
    m0, m1 = G("money", wt(S, "L10", "made")), G("money", wt(S, "L10", "dollars", end=True))
    U = SC["upgrade"]
    k = [(0, 0), (m0, 0), (m1, 50)]
    for word, v in (("table", 35), ("stove", 15), ("sign", 0)):
        a = G("upgrade", wt(U, "L11", word))
        k += [(a, k[-1][1]), (a + 0.3, v)]
    Hh = SC["hundred"]
    a, b = G("hundred", wt(Hh, "L14", "made")), G("hundred", wt(Hh, "L14", "dollars", end=True))
    k += [(a, 0), (b, 100)]
    return k


KEYS = None


def money_at(gt):
    global KEYS
    if KEYS is None:
        KEYS = _keys()
    v = 0
    for (a, va), (b, vb) in zip(KEYS, KEYS[1:]):
        if a <= gt <= b:
            return va + (vb - va) * prog(gt, a, b)
        if gt > b:
            v = vb
    return v


def hud(f, S, t, day=None):
    gt = S["start"] + t
    v = money_at(gt)
    bump = 1.0
    if abs(money_at(gt) - money_at(gt - 0.15)) > 0.01:
        bump = 1.12 + 0.05 * math.sin(gt * 40)
    b = badge(money(v), 64, bg=(34, 197, 94) if v > 0 else (100, 116, 139))
    paste(f, b, 40, 90, anchor="tl", scale=bump)
    if day:
        paste(f, badge(f"DAY {day}", 60, bg=(59, 130, 246)), W - 40 - badge(f"DAY {day}", 60).width, 90, anchor="tl")


def float_text(f, s, x, y, t, t0, col=(255, 255, 255), size=80, dur=1.0):
    if t0 <= t < t0 + dur:
        p = (t - t0) / dur
        paste(f, text(s, size, fill=col), x, y - 160 * ease_out(p), scale=pop(t, t0, 0.2), alpha=1 - prog(p, 0.7, 1))


# ---------------------------------------------------------------- shots
def sh_intro(t, S, fi):
    f = frame_of("gold")
    draw_rays(f, t, 540, 900, speed=14, alpha=70)
    t_zero = wt(S, "L0", "zero")
    # coins falling at "zero" -> they all bounce off and vanish
    fy = FEET + 10
    face = "grin" if t < t_zero else ("shock" if t < le(S, "L0") + 0.3 else "grin")
    arms = 8 if t < t_zero else 60 + 10 * math.sin(t * 8)
    info = person(f, HERO, 540, fy + 60, 0.9, face=face, aL=arms, aR=arms, sq=1 + 0.04 * math.sin(t * 6))
    if t >= t_zero:
        for h in ("handL", "handR"):
            x, y = info[h]
            paste(f, text("$0", 60, fill=(239, 68, 68)), x + (-40 if h == "handL" else 40), y + 40, scale=pop(t, t_zero + 0.1))
    paste(f, text_fit("I STARTED A", 120, 1000), 540, 680, scale=pop(t, wt(S, "L0", "started")))
    paste(f, text_fit("RESTAURANT", 190, 1040, fill=GOLD), 540, 840, scale=pop(t, wt(S, "L0", "restaurant")) * (1 + 0.03 * math.sin(t * 9)))
    p0 = pop(t, t_zero, 0.35)
    if p0:
        paste(f, text_fit("WITH $0!", 210, 1040, fill=(239, 68, 68)), 540, 1050, scale=p0, rot=-4 + 3 * math.sin(t * 7))
        for k in range(6):
            sparkle(f, 540 + 450 * math.cos(k + t * 2), 1000 + 140 * math.sin(k * 2 + t * 3), 30 * abs(math.sin(t * 4 + k)))
    flash(f, 1 - prog(t, 0, 0.3), (0, 0, 0))
    sx, sy = shake(t, t_zero, 22)
    f = post(f, 1.0, 540, 960, sx, sy)
    return f, (CAP if t > le(S, "L0") + 0.3 else None)


def sh_pan(t, S, fi):
    f = frame_of("pink")
    draw_rays(f, t, 540, 1200, speed=8, col=(255, 230, 240), alpha=50)
    t_pan, t_rec = wt(S, "L1", "pan"), wt(S, "L1", "recipe")
    info = person(f, HERO, 400, FEET, 1.0, face="grin", aL=8, aR=-70 if t > t_pan - 0.2 else 8)
    pp = pop(t, t_pan - 0.15)
    if pp:
        hx, hy = info["handR"]
        paste(f, pan(cake=False), hx + 60, hy - 30, scale=pp * 0.9, rot=8 * math.sin(t * 4))
        float_text(f, "OLD PAN", hx + 60, hy - 120, t, t_pan, (255, 255, 255), 70, 1.2)
    pr = pop(t, t_rec - 0.2, 0.35)
    if pr:
        paste(f, recipe(), 830, 1150 + 14 * math.sin(t * 3), scale=pr * 1.2, rot=-8 + 4 * math.sin(t * 2))
        for k in range(5):
            sparkle(f, 830 + 190 * math.cos(k * 1.3 + t * 2), 1150 + 220 * math.sin(k * 2.1 + t * 2.5), 26 * abs(math.sin(t * 5 + k)))
        paste(f, text_fit("GRANDMA'S", 110, 600, fill=GOLD), 830, 880, scale=pop(t, wt(S, "L1", "grandma")))
    return post(f, 1.0 + 0.04 * prog(t, 0, S["dur"])), CAP


def sh_box(t, S, fi):
    f = frame_of("day")
    t_box = wt(S, "L2", "cardboard")
    info = person(f, HERO, 760, FEET - 20, 0.85, face="grin" if t > t_box + 0.4 else "shock", aL=30, aR=30)
    y_land = FEET + 10
    p = prog(t, t_box - 0.35, t_box + 0.05)
    y = lerp(-300, y_land, ease_bounce(p) if p < 1 else 1)
    if t > t_box - 0.35:
        sq = 1.0 + (0.12 * (1 - prog(t, t_box + 0.05, t_box + 0.3)) if t > t_box + 0.05 else 0)
        spr = box_stand(sign=True)
        paste(f, spr.resize((int(spr.width * sq), int(spr.height / sq))), 380, y, anchor="b", scale=1.15)
        if t > t_box + 0.05:
            dust(f, 380, y_land, 1.3, prog(t, t_box + 0.05, t_box + 0.8))
    paste(f, text_fit("TINY!", 170, 800, fill=GOLD), 380, 900, scale=pop(t, wt(S, "L2", "tiny")), rot=6)
    sx, sy = shake(t, t_box + 0.05, 20)
    return post(f, 1.0, 540, 960, sx, sy), CAP


def stand_scene(f, t, hero_face="grin", aL=8, aR=8, cakes=True, hx=540):
    info = person(f, HERO, hx, FEET - 130, 0.85, face=hero_face, aL=aL, aR=aR)
    paste(f, box_stand(), 540, FEET + 20, anchor="b", scale=1.15)
    return info


def sh_day1(t, S, fi):
    t4 = ls(S, "L4")
    night = prog(t, t4, le(S, "L4"))
    f = frame_of("day") if night < 0.5 else frame_of("sunset")
    if 0.0 < night < 1:
        f2 = frame_of("sunset")
        f = Image.blend(frame_of("day"), f2, night)
    t_fl = wt(S, "L3", "flipped")
    t_nob = wt(S, "L4", "Nobody")
    face = "grin" if t < t4 else ("flat" if t < t_nob else "sad")
    info = stand_scene(f, t, face, aL=8, aR=-60 if t < t4 else 8)
    if t < t4 + 0.3:
        hx, hy = info["handR"]
        paste(f, pan(cake=False), hx + 50, hy - 10, scale=0.75)
        p = prog(t, t_fl, t_fl + 0.9)
        if t < t_fl:
            paste(f, pancake(130), hx + 40, hy - 30)
        elif p < 1:
            paste(f, pancake(130), hx + 40, hy - 30 - 420 * math.sin(math.pi * p), rot=p * 720)
        else:
            paste(f, pancake(130), hx + 40, hy - 30)
            sparkle(f, hx + 40, hy - 70, 30 * (1 - prog(t, t_fl + 0.9, t_fl + 1.3)))
    else:
        paste(f, stack(1, 150), 380, FEET - 300, anchor="b")
    paste(f, text_fit("DAY 1", 200, 900, fill=GOLD), 540, 830, scale=pop(t, ls(S, "L3")) * (1 - prog(t, t4 - 0.3, t4)))
    if t > t4:
        # clock spinning
        cx, cy = 540, 780
        d = ImageDraw.Draw(f)
        sc = pop(t, t4)
        r = 120 * sc
        if r > 2:
            d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(255, 255, 255, 255), outline=INK, width=10)
            for a, L, w in ((t * 9, 0.8, 10), (t * 1.2, 0.55, 14)):
                d.line((cx, cy, cx + r * L * math.sin(a), cy - r * L * math.cos(a)), fill=INK, width=w)
        paste(f, badge("0 CUSTOMERS", 66, bg=(239, 68, 68)), 540, 960, scale=pop(t, t_nob))
    return f, CAP


def sh_pigeon(t, S, fi):
    f = frame_of("sunset")
    t_pig, t_stole = wt(S, "L5", "pigeon"), wt(S, "L5", "stole")
    face = "flat" if t < t_stole else "shock"
    info = stand_scene(f, t, face, aL=8 if t < t_stole else 60, aR=8 if t < t_stole else 60)
    cake_x, cake_y = 380, FEET - 300
    # pigeon path: from right, grab at t_stole, leave up-left
    if t < t_stole:
        p = ease_out(prog(t, t_pig - 0.3, t_stole))
        px, py = lerp(1250, cake_x + 30, p), lerp(700, cake_y - 60, p)
        has = False
    else:
        p = prog(t, t_stole, t_stole + 1.4)
        px, py = lerp(cake_x + 30, -250, ease_in_out(p)), lerp(cake_y - 60, 500, p) - 120 * math.sin(math.pi * p)
        has = True
    if not has:
        paste(f, stack(1, 150), cake_x, cake_y, anchor="b")
    paste(f, pigeon(int(t * 10) % 2), px, py, scale=1.3)
    if has:
        paste(f, pancake(110), px - 10, py + 75, rot=10 * math.sin(t * 8))
        speed_lines(f, px + 120, py, 1.2, direction=1, t=t)
    if t > t_stole:
        bubble_at(f, "HEY!!", 760, info["top"][1] - 40, pop(t, t_stole + 0.2), 60)
    return post(f, 1.0 + 0.08 * prog(t, t_stole, t_stole + 0.3), 540, 1200), CAP


def sh_kid(t, S, fi):
    f = frame_of("sunset")
    t_until, t_bite, t_eyes = wt(S, "L6", "until"), wt(S, "L7", "bite"), wt(S, "L7", "eyes")
    face = "sad" if t < t_until else ("shock" if t < t_until + 0.8 else "grin")
    info = stand_scene(f, t, face, aL=8, aR=8 if t < t_bite - 0.6 else -50, hx=640)
    # kid walks in from left
    p = ease_out(prog(t, t_until - 0.2, t_until + 1.0))
    kx = lerp(-200, 210, p)
    moving = 0 < p < 1
    kface = "smile" if t < t_eyes else ("shock" if t < t_eyes + 0.7 else "grin")
    kinfo = person(f, KID, kx, FEET + 40, 0.8, face=kface, legs=walk(t) if moving else 0, aL=8, aR=-70 if t > t_bite - 0.3 else 8)
    if t > t_bite - 0.3:
        hx, hy = kinfo["handR"]
        paste(f, pancake(110), hx + 10, hy - 20, rot=-20, scale=0.7 if t > t_bite + 0.1 else 1.0)
    if t > t_eyes:
        hx, hy = kinfo["head"]
        for k in range(6):
            sparkle(f, hx + 170 * math.cos(k * 1.05 + t * 3), hy + 150 * math.sin(k * 1.05 + t * 3), 30 * abs(math.sin(t * 6 + k)))
    z = 1.0
    cx, cy = 540, 1100
    if t > t_eyes - 0.05:
        z = lerp(1.0, 1.6, ease_out(prog(t, t_eyes - 0.05, t_eyes + 0.25)))
        cx, cy = kinfo["head"][0] + 100, kinfo["head"][1] + 120
    f = post(f, z, cx, cy)
    if t > t_eyes:
        paste(f, text_fit("WOW!!", 190, 800, fill=GOLD), 540, 760, scale=pop(t, wt(S, "L7", "huge")), rot=-8)
    return f, CAP


def sh_line(t, S, fi):
    p_sun = prog(t, ls(S, "L9"), le(S, "L9"))
    f = Image.blend(frame_of("sunset"), frame_of("dusk"), 0.0 if p_sun <= 0 else min(1, p_sun) * 0.6)
    t_fr, t_par = wt(S, "L8", "friends"), wt(S, "L8", "parents")
    t_line = wt(S, "L9", "line")
    # queue grows back toward horizon (far = small)
    n_show = 0
    if t > t_fr - 0.1:
        n_show = 3
    if t > t_par - 0.1:
        n_show = 6
    if t > t_line - 0.1:
        n_show = 6 + int(14 * ease_out(prog(t, t_line - 0.1, t_line + 1.4)))
    slots = []
    for i in range(20):
        dpt = i / 19
        x = lerp(220, 1000, dpt ** 0.8) + (i % 2) * 30
        y = lerp(FEET + 60, 1290, dpt ** 0.7)
        s = lerp(0.72, 0.18, dpt ** 0.7)
        slots.append((x, y, s))
    for i in reversed(range(min(20, n_show))):
        x, y, s = slots[i]
        appear = pop(t, (t_fr if i < 3 else t_par if i < 6 else t_line + (i - 6) * 0.1) - 0.1)
        who = KID if i == 0 else CROWD[i % len(CROWD)]
        person(f, who, x, y, s * appear, face="grin", aL=8 + 12 * math.sin(t * 5 + i), aR=8 - 12 * math.sin(t * 5 + i), sq=1 + 0.05 * math.sin(t * 8 + i))
    person(f, HERO, 120, FEET + 40, 0.62, face="shock" if t > t_line else "grin", aL=60, aR=60)
    if t > t_line:
        paste(f, text_fit("HUGE LINE!", 170, 1000, fill=GOLD), 540, 860, scale=pop(t, wt(S, "L9", "around")))
    z = lerp(1.15, 1.0, ease_in_out(prog(t, t_line - 0.2, t_line + 1.2)))
    return post(f, z, 540, 1250), CAP


def sh_money(t, S, fi):
    f = frame_of("gold")
    draw_rays(f, t, 540, 1000, speed=20, alpha=90)
    t_made = wt(S, "L10", "made")
    if t > t_made:
        particles(f, t - t_made, 22, 7, lambda i, tt, r: coin(34 + (i % 3) * 8, tt * 3 + i), area=(0, -200, W, H), speed=(600, 1000))
    v = money_at(G("money", t))
    paste(f, text_fit(money(v), 330, 1000, fill=(74, 222, 128)), 540, 790, scale=pop(t, t_made - 0.1) * (1 + 0.05 * math.sin(t * 12)))
    paste(f, text_fit("FIFTY!", 150, 800, fill=GOLD), 540, 1020, scale=pop(t, wt(S, "L10", "Fifty", which=1)), rot=-6)
    jump = abs(math.sin(t * 7)) * 60 if t > t_made else 0
    person(f, HERO, 540, FEET + 110 - jump, 0.85, face="laugh", aL=150, aR=150)
    return f, CAP


def sh_upgrade(t, S, fi):
    f = frame_of("sunset")
    tw_ = {w: wt(S, "L11", w) for w in ("table", "stove", "sign")}
    p_sign = pop(t, tw_["sign"] - 0.05, 0.4)
    if p_sign:
        paste(f, big_sign(), 540, 1250 - 40 * (1 - p_sign), anchor="b", scale=p_sign * 1.15)
    p_st = pop(t, tw_["stove"] - 0.05)
    if p_st:
        paste(f, stove(), 800, FEET, anchor="b", scale=p_st * 0.95)
        if t > tw_["stove"]:
            fire(f, 720, FEET - 300, 50, t, seed=2)
    info = person(f, HERO, 560, FEET - 70, 0.8, face="grin", aL=40 + 20 * math.sin(t * 6), aR=40 - 20 * math.sin(t * 6))
    p_tb = pop(t, tw_["table"] - 0.05)
    if p_tb:
        paste(f, table(), 290, FEET + 40, anchor="b", scale=p_tb * 1.0)
        paste(f, stack(4, 150), 290, FEET - 170, anchor="b", scale=p_tb * 0.9)
    else:
        paste(f, box_stand(), 300, FEET + 20, anchor="b", scale=1.0)
    for w, price, x in (("table", "-$15", 290), ("stove", "-$20", 800), ("sign", "-$15", 540)):
        float_text(f, price, x, 1150, t, tw_[w] + 0.05, (239, 68, 68), 90, 1.0)
        if tw_[w] - 0.05 < t < tw_[w] + 0.4:
            for k in range(5):
                sparkle(f, x + 160 * math.cos(k * 1.3), 1350 + 150 * math.sin(k * 2), 30 * (1 - prog(t, tw_[w], tw_[w] + 0.4)))
    paste(f, text_fit("UPGRADE!", 170, 900, fill=GOLD), 540, 760, scale=pop(t, 0.1) * (1 - prog(t, tw_["table"] - 0.2, tw_["table"])))
    return f, CAP


def shop_scene(f, t, hero_face, crowd=8, cheer=False, firepan=False, hero_y=None):
    paste(f, big_sign(), 540, 1250, anchor="b", scale=1.15)
    paste(f, stove(), 820, FEET - 110, anchor="b", scale=0.8)
    info = person(f, HERO, 600, FEET - 120, 0.8, face=hero_face, aL=40 + 30 * math.sin(t * 10), aR=-70)
    paste(f, table(), 330, FEET - 20, anchor="b", scale=1.0)
    paste(f, stack(5, 150), 330, FEET - 230, anchor="b", scale=0.9)
    hx, hy = info["handR"]
    paste(f, pan(cake=True), hx + 60, hy - 20, scale=0.7, rot=6 * math.sin(t * 9))
    if firepan:
        fire(f, hx + 60, hy - 50, 60, t, seed=4)
    for i in range(crowd):
        x = 80 + i * 130 + (i % 2) * 20
        arm = (140 + 20 * math.sin(t * 9 + i)) if cheer else 8 + 10 * math.sin(t * 4 + i)
        person(f, CROWD[i % len(CROWD)], x, FEET + 260, 0.62, face="laugh" if cheer else "grin", aL=arm, aR=arm, sq=1 + 0.04 * math.sin(t * 8 + i))
    return info


def sh_day2(t, S, fi):
    f = frame_of("day")
    t13 = ls(S, "L13")
    t_fire = wt(S, "L13", "fire")
    shop_scene(f, t, "grin" if t < t13 else "laugh", crowd=8, cheer=t > wt(S, "L13", "cheering") - 0.1, firepan=t > t_fire - 0.1)
    if t > wt(S, "L13", "Pancakes") - 0.1:
        particles(f, t, 10, 3, lambda i, tt, r: pancake(90 + (i % 3) * 20), area=(0, -200, W, 1300), speed=(500, 800), spin="rot")
    paste(f, text_fit("DAY 2", 200, 900, fill=GOLD), 540, 820, scale=pop(t, ls(S, "L12")) * (1 - prog(t, t13 - 0.3, t13)))
    if t > t_fire:
        paste(f, text_fit("ON FIRE!", 160, 900, fill=(249, 115, 22)), 540, 820, scale=pop(t, t_fire), rot=-5)
    sx, sy = shake(t, t_fire, 14, 0.6)
    return post(f, 1.0, 540, 960, sx, sy), CAP


def sh_hundred(t, S, fi):
    f = frame_of("gold")
    draw_rays(f, t, 540, 1000, speed=24, alpha=100)
    t_made = wt(S, "L14", "made")
    if t > t_made:
        particles(f, t - t_made, 26, 11, lambda i, tt, r: coin(36 + (i % 3) * 8, tt * 3 + i), speed=(700, 1100))
    v = money_at(G("hundred", t))
    paste(f, text_fit(money(v), 330, 1000, fill=(74, 222, 128)), 540, 790, scale=pop(t, t_made - 0.1) * (1 + 0.05 * math.sin(t * 12)))
    paste(f, text_fit("IN ONE DAY!", 130, 900, fill=GOLD), 540, 1010, scale=pop(t, wt(S, "L14", "one", which=1)))
    jump = abs(math.sin(t * 7)) * 70
    person(f, HERO, 540, FEET + 110 - jump, 0.85, face="laugh", aL=150, aR=150, rot=8 * math.sin(t * 7))
    if t > t_made:
        confetti(f, t - t_made, 60)
    return f, CAP


def sh_truck(t, S, fi):
    f = frame_of("dusk")
    t_tr, t_park = wt(S, "L15", "truck"), wt(S, "L15", "parked")
    t_mega = wt(S, "L16", "Mega")
    # truck across the street (background)
    p = ease_out(prog(t, t_tr - 0.4, t_park + 0.5))
    tx = lerp(1700, 560, p)
    rock = 6 * math.sin(t * 30) * (1 - prog(t, t_park + 0.5, t_park + 0.9)) if 0 < p else 0
    if p > 0:
        paste(f, mega_truck(), tx, 1330 + rock, anchor="b", scale=0.95)
        if p < 1:
            dust(f, tx + 400, 1320, 1.6, (t * 2) % 1)
    if t > t_mega:
        g = pop(t, t_mega)
        for k in range(8):
            sparkle(f, 560 + 470 * math.cos(k * 0.8 + t), 1080 + 230 * math.sin(k * 1.4 + t), 26 * g, (255, 220, 120))
        paste(f, text_fit("MEGA BURGER", 170, 1000, fill=(239, 68, 68)), 540, 760, scale=g, rot=-3)
        paste(f, badge("BIGGEST IN TOWN", 56, bg=(220, 38, 38)), 540, 900, scale=pop(t, wt(S, "L16", "biggest")))
    # my little stand in the foreground
    paste(f, big_sign(), 300, FEET - 60, anchor="b", scale=0.55)
    person(f, HERO, 760, FEET + 80, 0.75, face="shock" if t > t_park else "grin", aL=8, aR=8)
    paste(f, table(), 300, FEET + 60, anchor="b", scale=0.8)
    paste(f, stack(3, 120), 300, FEET - 110, anchor="b", scale=0.8)
    sx, sy = shake(t, t_park, 16, 0.9)
    return post(f, 1.0, 540, 960, sx, sy), CAP


def sh_boss(t, S, fi):
    t18, t19 = ls(S, "L18"), ls(S, "L19")
    if t < t19 - 0.15:
        f = frame_of("dusk")
        paste(f, mega_truck(), 430, 1330, anchor="b", scale=0.95)
        t_l = wt(S, "L17", "laughed")
        laughing = t > t_l
        bob = 18 * abs(math.sin(t * 14)) if laughing else 0
        binfo = person(f, BOSS, 700, FEET + 40 - bob, 1.15, face="laugh" if laughing else "smile", aL=20 if not laughing else 70, aR=20 if not laughing else 70, rot=(5 * math.sin(t * 14)) if laughing else 0)
        paste(f, big_sign(), 230, FEET - 200, anchor="b", scale=0.4)
        person(f, HERO, 200, FEET + 120, 0.55, face="sad" if t > t_l else "flat")
        if laughing:
            for k, (s_, x, y) in enumerate((("HA!", 900, 1180), ("HA HA!", 300, 1000), ("HA!", 860, 900))):
                paste(f, text(s_, 90, fill=GOLD), x + 10 * math.sin(t * 12 + k), y, scale=pop(t, t_l + 0.15 * k), rot=-10 + 20 * (k % 2))
        if t > t18 - 0.1:
            bubble_at(f, "WON'T LAST ONE WEEK!", 600, binfo["top"][1] - 140, pop(t, t18 - 0.1), 58)
        hud(f, S, t, 2)
        return post(f, lerp(1.0, 1.12, ease_in_out(prog(t, t18 - 0.2, t18 + 0.6))), 600, 1150), CAP
    # "Oh, it's on." determined close-up
    f = frame_of("red")
    draw_rays(f, t, 540, 1100, speed=30, col=(255, 160, 80), alpha=90)
    aura(f, 540, 1350, 520, (249, 115, 22), t, 1.0)
    info = person(f, HERO, 540, FEET + 300, 1.6, face="flat", aL=20, aR=20)
    for x in (230, 850):
        fire(f, x, 1500, 120, t, seed=x)
    paste(f, text_fit("IT'S ON!", 230, 1000, fill=GOLD), 540, 820, scale=pop(t, wt(S, "L19", "on"), 0.3), rot=-4)
    flash(f, 1 - prog(t, t19 - 0.15, t19 + 0.1), (255, 255, 255))
    sx, sy = shake(t, wt(S, "L19", "on"), 20)
    return post(f, 1.0, 540, 960, sx, sy), CAP


def helper_card(col):
    c = choice_card("A", "HIRE A", "HELPER", col).copy()
    avatar(c, 240, 560, 0.62, face="grin", aL=60, aR=60, **HELPER)
    paste(c, badge("x2 SPEED", 42, bg=(34, 197, 94)), 240, 190 + 60)
    return c


def truck_card(col):
    c = choice_card("B", "BUY A", "FOOD TRUCK", col).copy()
    paste(c, food_truck(), 240, 420, scale=0.68)
    return c


A_COL, B_COL = (37, 99, 235), (234, 88, 12)
CARD_A = None
CARD_B = None


def cards():
    global CARD_A, CARD_B
    if CARD_A is None:
        CARD_A, CARD_B = helper_card(A_COL), truck_card(B_COL)
    return CARD_A, CARD_B


def sh_choose(t, S, fi):
    f = frame_of("pink")
    draw_rays(f, t, 540, 1150, speed=10, col=(255, 230, 250), alpha=50)
    ca, cb = cards()
    t21, t22 = ls(S, "L21"), ls(S, "L22")
    if t < t21 - 0.1:
        person(f, HERO, 540, FEET, 1.0, face="smile", aL=8, aR=-150 + 10 * math.sin(t * 3))
        for k in range(3):
            paste(f, text("?", 130 + 30 * k, fill=GOLD), 780 + 90 * k, 1150 - 80 * k + 15 * math.sin(t * 4 + k), scale=pop(t, 0.3 + 0.25 * k), rot=10 * math.sin(t * 3 + k))
        paste(f, text_fit("YOU CHOOSE!", 160, 1000, fill=GOLD), 540, 780, scale=pop(t, wt(S, "L20", "help")))
        return f, CAP
    pa = ease_back(prog(t, t21 - 0.1, t21 + 0.35))
    pb = ease_back(prog(t, t22 - 0.1, t22 + 0.35))
    foc_a = t < t22 - 0.1
    paste(f, ca, lerp(-300, 285, pa), 1180, scale=0.98 * (1.04 if foc_a else 0.94) + 0.02 * math.sin(t * 5))
    if pb:
        paste(f, cb, lerp(1380, 795, pb), 1180, scale=0.98 * (1.04 if not foc_a else 0.94) + 0.02 * math.sin(t * 5 + 1))
    if pa and pb:
        paste(f, text("OR", 130, fill=(255, 255, 255)), 540, 1180, scale=pop(t, t22 + 0.2))
    return f, CAP


def sh_vote(t, S, fi):
    f = frame_of("pink")
    draw_rays(f, t, 540, 1150, speed=16, col=(255, 230, 250), alpha=60)
    ca, cb = cards()
    pulse = 0.04 * math.sin(t * 6)
    t_a, t_b = wt(S, "L23", "A"), wt(S, "L23", "B", which=0)
    paste(f, ca, 285, 1180, scale=0.96 + (pulse if t < t_b else 0) + 0.06 * pop(t, t_a) * (1 if t < t_b else 0))
    paste(f, cb, 795, 1180, scale=0.96 + (pulse if t >= t_b else 0) + 0.06 * pop(t, t_b) * (1 if t >= t_b else 0))
    t_c = wt(S, "L23", "Comment")
    p = pop(t, t_c)
    if p:
        paste(f, text_fit("COMMENT A OR B!", 150, 1040, fill=GOLD), 540, 720, scale=p * (1 + 0.04 * math.sin(t * 8)))
    t_w = wt(S, "L23", "winner")
    if t > t_w:
        paste(f, badge("WINNER = PART 2", 62, bg=(34, 197, 94)), 540, 1690, scale=pop(t, t_w))
    return f, CAP


def sh_end(t, S, fi):
    f = frame_of("gold")
    draw_rays(f, t, 540, 1100, speed=14, alpha=80)
    wave = 150 + 25 * math.sin(t * 10)
    person(f, HERO, 540, FEET + 60, 1.0, face="grin", aL=8, aR=wave)
    t_s, t_f = wt(S, "L24", "Subscribe"), wt(S, "L24", "follow")
    paste(f, sub_button(), 540, 760, scale=pop(t, t_s - 0.1) * (1 + 0.04 * math.sin(t * 7)))
    pb = pop(t, t_f)
    if pb:
        paste(f, bell(), 900, 740, scale=pb, rot=18 * math.sin(t * 18))
    paste(f, text_fit("PART 2 TOMORROW!", 140, 1000, fill=(255, 255, 255)), 540, 960, scale=pop(t, wt(S, "L24", "part")))
    if t > t_s:
        confetti(f, t - t_s, 50)
    return f, CAP


DAY = {"day1": 1, "pigeon": 1, "kid": 1, "line": 1, "money": 1, "upgrade": 1, "day2": 2, "hundred": 2, "truck": 2, "boss": 2}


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
