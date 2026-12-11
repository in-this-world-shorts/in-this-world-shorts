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
    ("recap", [("L0", 0.3), ("L0b", 0.35)], 0.6),
    ("festival", [("L1", 0.3), ("L2", 0.35)], 0.7),
    ("rival", [("L3", 0.25)], 0.8),
    ("bell", [("L4", 0.3)], 0.7),
    ("cook", [("L5", 0.25), ("L6", 0.3)], 0.7),
    ("wind", [("L7", 0.3), ("L8", 0.2)], 0.8),
    ("gone", [("L9", 0.3), ("L10", 0.35)], 1.0),
    ("bananas", [("L11", 0.3), ("L12", 0.3)], 0.7),
    ("mash", [("L13", 0.25), ("L14", 0.3)], 0.8),
    ("taste", [("L15", 0.3), ("L16", 0.3)], 0.8),
    ("win", [("L17", 0.25), ("L18", 0.3)], 1.0),
    ("shopopen", [("L19", 0.3), ("L20", 0.35)], 1.0),
    ("tvchef", [("L21", 0.3), ("L22", 0.3)], 1.0),
    ("choose", [("L23", 0.3), ("L24", 0.4), ("L25", 0.45)], 0.9),
    ("vote", [("L26", 0.3)], 1.6),
    ("end", [("L27", 0.3)], 1.4),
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


JUDGE = dict(skin=SKIN[1], shirt=(255, 255, 255), pants=(40, 40, 60), acc=("chefhat",), hair=((200, 200, 200), "short"))
STAR = dict(skin=SKIN[3], shirt=(168, 85, 247), pants=(30, 30, 45), acc=("shades", "chain"), hair=((250, 200, 60), "long"))
MBOSS = dict(BOSS)


# ---------------------------------------------------------------- HUD (money + day)
def _keys():
    k = [(0, 300)]
    S = SC["gone"]
    a = G("gone", wt(S, "L9", "Fifty"))
    k += [(a, 300), (a + 0.6, 250)]
    S = SC["win"]
    k += [(G("win", wt(S, "L17", "five")), 250), (G("win", wt(S, "L17", "dollars", end=True)), 750)]
    S = SC["shopopen"]
    a = G("shopopen", wt(S, "L19", "rent"))
    k += [(a, 750), (a + 0.6, 350)]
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


# ---------------------------------------------------------------- festival props
@lru_cache(maxsize=4)
def fest_bg(kind="day"):
    f = bg(kind).copy()
    d = ImageDraw.Draw(f)
    cols = [(239, 68, 68), (59, 130, 246), (34, 197, 94), (250, 204, 21), (168, 85, 247), (236, 72, 153)]
    for i in range(6):
        x = 20 + i * 180
        c = cols[i % 6]
        d.rectangle((x, 1080, x + 160, 1240), fill=(255, 250, 240, 255), outline=INK, width=5)
        for k in range(4):
            d.polygon([(x - 10 + k * 45, 1080), (x + 35 + k * 45, 1080), (x + 12 + k * 45, 1000)], fill=(c if k % 2 == 0 else (255, 255, 255)) + (255,), outline=INK)
        d.rectangle((x + 30, 1140, x + 130, 1240), fill=lerpc(c, (0, 0, 0), 0.3) + (255,))
    # bunting
    for row, y0 in enumerate((330, 600)):
        pts = [(x, y0 + 60 * math.sin(x / W * math.pi)) for x in range(-20, W + 40, 60)]
        d.line(pts, fill=INK, width=4)
        for i, (x, y) in enumerate(pts[:-1]):
            d.polygon([(x + 5, y), (x + 55, y + 4), (x + 30, y + 60)], fill=cols[(i + row) % 6] + (255,), outline=INK)
    return f


def fbg(kind="day"):
    return fest_bg(kind).copy()


@lru_cache(maxsize=2)
def flour_bag():
    im = Image.new("RGBA", (260, 320), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((20, 60, 240, 310), radius=30, fill=(250, 245, 230, 255), outline=INK, width=8)
    d.polygon([(40, 70), (220, 70), (180, 20), (80, 20)], fill=(250, 245, 230, 255), outline=INK)
    d.line((80, 20, 180, 20), fill=INK, width=8)
    paste(im, text("FLOUR", 62, fill=(59, 130, 246)), 130, 190)
    return im


@lru_cache(maxsize=2)
def banana():
    im = Image.new("RGBA", (220, 140), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.chord((10, -120, 210, 120), 20, 160, fill=(253, 224, 71, 255), outline=INK, width=7)
    d.ellipse((12, 30, 32, 52), fill=(90, 60, 20, 255))
    d.ellipse((188, 30, 208, 52), fill=(90, 60, 20, 255))
    return im


@lru_cache(maxsize=2)
def fruit_stand():
    im = Image.new("RGBA", (520, 460), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for i in range(6):
        d.polygon([(i * 86, 60), (i * 86 + 86, 60), (i * 86 + 86, 120), (i * 86, 120)], fill=((34, 197, 94) if i % 2 else (255, 255, 255)) + (255,), outline=INK)
    d.rectangle((20, 120, 40, 440), fill=(120, 80, 50, 255), outline=INK, width=4)
    d.rectangle((480, 120, 500, 440), fill=(120, 80, 50, 255), outline=INK, width=4)
    d.rounded_rectangle((0, 300, 520, 450), radius=12, fill=(180, 120, 70, 255), outline=INK, width=7)
    paste(im, text("FRUIT", 64, fill=GOLD), 260, 30)
    for k in range(6):
        paste(im, banana(), 80 + k * 72, 290 - 30 * (k % 2), scale=0.55, rot=-20 + 12 * k)
    for k in range(4):
        x = 330 + k * 40
        d.ellipse((x - 26, 250, x + 26, 300), fill=(239, 68, 68, 255), outline=INK, width=4)
    return im


@lru_cache(maxsize=2)
def bowl():
    im = Image.new("RGBA", (300, 170), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.chord((10, -110, 290, 160), 0, 180, fill=(147, 197, 253, 255), outline=INK, width=8)
    d.ellipse((24, 10, 276, 50), fill=(253, 230, 138, 255), outline=INK, width=6)
    return im


def timer(f, secs, x=540, y=1010, red=False, sc=1.0):
    m, s_ = int(secs) // 60, int(secs) % 60
    paste(f, badge(f"{m:02d}:{s_:02d}", 80, bg=(220, 38, 38) if red else (30, 41, 59)), x, y, scale=sc)


@lru_cache(maxsize=2)
def tv_camera():
    im = Image.new("RGBA", (300, 380), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((20, 40, 230, 170), radius=16, fill=(55, 65, 81, 255), outline=INK, width=7)
    d.rectangle((230, 70, 290, 140), fill=(30, 30, 40, 255), outline=INK, width=6)
    d.ellipse((50, 0, 110, 60), fill=(75, 85, 99, 255), outline=INK, width=5)
    d.ellipse((130, 0, 190, 60), fill=(75, 85, 99, 255), outline=INK, width=5)
    d.ellipse((40, 85, 70, 115), fill=(239, 68, 68, 255))
    for a in (-1, 0, 1):
        d.line((125, 170, 125 + a * 90, 375), fill=INK, width=10)
    return im


def station(f, t, x=540, y=FEET - 100, fire_on=True, sc=1.0):
    paste(f, table(), x - 220 * sc, y + 80, anchor="b", scale=0.9 * sc)
    paste(f, stove(), x + 170 * sc, y + 80, anchor="b", scale=0.75 * sc)
    if fire_on:
        fire(f, x + 120 * sc, y - 140 * sc, 38 * sc, t, seed=7)


# ---------------------------------------------------------------- shots
def sh_recap(t, S, fi):
    f = frame_of("pink")
    draw_rays(f, t, 540, 1150, speed=12, col=(255, 230, 250), alpha=60)
    t_a = wt(S, "L0", "A")
    t_b = wt(S, "L0", "B!")
    t_tie = wt(S, "L0", "tie")
    t_both = wt(S, "L0b", "both")
    C = cards()
    if t < t_both - 0.25:
        paste(f, text_fit("LAST TIME...", 120, 1000), 540, 700, scale=pop(t, 0.2))
        pa = pop(t, t_a - 0.1, 0.3)
        pb = pop(t, t_b - 0.1, 0.3)
        wob = 6 * math.sin(t * 9)
        paste(f, C["olda"], 285, 1220, scale=0.95 * pa, rot=wob if t > t_tie else 0)
        paste(f, C["oldb"], 795, 1220, scale=0.95 * pb, rot=-wob if t > t_tie else 0)
        if t > t_tie:
            paste(f, badge("IT'S A TIE!", 90, bg=(234, 88, 12)), 540, 1720, scale=pop(t, t_tie), rot=-5)
        sx, sy = shake(t, t_tie, 16)
        return post(f, 1.0, 540, 960, sx, sy), CAP
    p = ease_back(prog(t, t_both - 0.25, t_both + 0.2))
    person(f, HERO, 330, FEET + 40, 0.95, face="laugh", aL=150 + 15 * math.sin(t * 9), aR=150 - 15 * math.sin(t * 9))
    li = person(f, LEO, 760, FEET + 40, 0.95, face="laugh", aL=150, aR=150 - 15 * math.sin(t * 9))
    leo_tag(f, li)
    paste(f, text_fit("A + B = BOTH!", 170, 1000, fill=GOLD), 540, 760, scale=p, rot=-4)
    confetti(f, t - t_both, 60)
    return f, CAP


def sh_festival(t, S, fi):
    t2 = ls(S, "L2")
    if t < t2 - 0.1:
        f = fbg()
        paste(f, text_fit("BIG FOOD", 170, 1000, fill=GOLD), 540, 760, scale=pop(t, wt(S, "L1", "Big")))
        paste(f, text_fit("FESTIVAL!", 200, 1000, fill=(236, 72, 153)), 540, 950, scale=pop(t, wt(S, "L1", "Festival")) * (1 + 0.04 * math.sin(t * 9)))
        for i in range(8):
            x = 90 + i * 125
            person(f, CROWD[i % len(CROWD)], x, FEET + 230 + 10 * abs(math.sin(t * 6 + i)), 0.55, face="laugh", aL=140 + 20 * math.sin(t * 8 + i), aR=140)
        person(f, HERO, 400, FEET - 20, 0.75, face="shock" if t < wt(S, "L1", "Festival") else "laugh", aL=150, aR=150)
        li = person(f, LEO, 700, FEET - 20, 0.72, face="laugh", aL=150, aR=150)
        leo_tag(f, li)
        return f, CAP
    f = frame_of("gold")
    draw_rays(f, t, 540, 1150, speed=14, alpha=90)
    t_f, t_one, t_pr = wt(S, "L2", "Fifty"), wt(S, "L2", "One"), wt(S, "L2", "prize")
    if t < t_one - 0.1:
        n = int(50 * ease_out(prog(t, t_f, t_f + 0.6)))
        for i in range(min(n, 24)):
            row, col = i // 6, i % 6
            person(f, dict(CROWD[i % len(CROWD)], acc=("chefhat", "apron")), 120 + col * 168 + (row % 2) * 60, 1250 + row * 160, 0.42, face="determined", aL=60, aR=60)
        paste(f, text_fit(f"{n} COOKS", 170, 1000), 540, 760, scale=pop(t, t_f))
        return f, CAP
    paste(f, trophy(), 540, 1250, scale=pop(t, t_one - 0.1, 0.35) * (1.6 + 0.04 * math.sin(t * 6)))
    for k in range(8):
        sparkle(f, 540 + 380 * math.cos(k * 0.8 + t), 1250 + 320 * math.sin(k * 1.3 + t), 30 * abs(math.sin(t * 4 + k)))
    paste(f, text_fit("1 GOLDEN TROPHY", 130, 1000, fill=(255, 255, 255)), 540, 760, scale=pop(t, wt(S, "L2", "golden")))
    if t > t_pr:
        paste(f, badge("PRIZE: $500", 100, bg=(34, 197, 94)), 540, 1700, scale=pop(t, t_pr) * (1 + 0.04 * math.sin(t * 9)))
        particles(f, t - t_pr, 16, 3, lambda i, tt, r: coin(32 + (i % 3) * 8, tt * 3 + i), speed=(600, 900))
    flash(f, 1 - prog(t, t2 - 0.1, t2 + 0.1))
    return f, CAP


def sh_rival(t, S, fi):
    f = fbg()
    t_b = wt(S, "L3", "Mega")
    t_boss = wt(S, "L3", "boss")
    station(f, t, 260, FEET - 120, sc=0.7)
    paste(f, mega_truck(), 760, 1330, anchor="b", scale=0.7)
    hero_face = "flat" if t < t_b else "shock"
    person(f, HERO, 220, FEET + 80, 0.7, face=hero_face, aL=40, aR=40)
    p = ease_out(prog(t, t_b - 0.3, t_b + 0.5))
    bx = lerp(1250, 760, p)
    binfo = person(f, BOSS, bx, FEET + 140, 1.0, face="grin", legs=walk(t, 11) if p < 1 else 0, aL=8, aR=150 if p >= 1 else 8)
    if t > t_boss:
        paste(f, text_fit("MEGA BURGER BOSS!", 120, 1000, fill=(239, 68, 68)), 540, 800, scale=pop(t, t_boss), rot=-4)
        bubble_at(f, "I'LL WIN!", binfo["top"][0] - 40, binfo["top"][1] - 20, pop(t, t_boss + 0.3), 52)
    else:
        paste(f, text_fit("GUESS WHO?", 140, 1000), 540, 800, scale=pop(t, 0.1))
    return f, CAP


def sh_bell(t, S, fi):
    f = fbg()
    t_ring = wt(S, "L4", "Cooks") - 0.1
    t_hour = wt(S, "L4", "hour")
    jinfo = person(f, JUDGE, 540, FEET + 150, 1.15, face="grin", aL=8, aR=150 + (20 * math.sin(t * 40) if t_ring < t < t_ring + 0.8 else 0))
    hx, hy = jinfo["handR"]
    d = ImageDraw.Draw(f)
    d.polygon([(hx - 50, hy - 20), (hx + 50, hy - 20), (hx + 30, hy - 110), (hx - 30, hy - 110)], fill=GOLD + (255,), outline=INK)
    d.ellipse((hx - 14, hy - 30, hx + 14, hy - 2), fill=INK + (0,) if False else (120, 80, 20, 255))
    if t > t_ring:
        for k in range(3):
            r = 60 + 90 * ((t - t_ring) * 2 + k / 3) % 270
        for k in range(3):
            pr = ((t - t_ring) * 1.5 + k / 3) % 1
            ring_r = 60 + 200 * pr
            d.arc((hx - ring_r, hy - 60 - ring_r, hx + ring_r, hy - 60 + ring_r), 200, 340, fill=(255, 255, 255, int(255 * (1 - pr))), width=8)
        paste(f, text("DING!", 120, fill=GOLD), 300, 1000, scale=pop(t, t_ring), rot=-10)
    paste(f, badge("JUDGE", 56, bg=(30, 41, 59)), jinfo["top"][0], jinfo["top"][1] - 50)
    if t > t_hour - 0.1:
        timer(f, 3600 - max(0, t - t_hour) * 40, 540, 800, sc=pop(t, t_hour - 0.1) * 1.3)
    return f, CAP


def sh_cook(t, S, fi):
    f = fbg()
    t6 = ls(S, "L6")
    cheer = t > wt(S, "L6", "loved") - 0.1
    station(f, t, 540, FEET - 120)
    info = person(f, HERO, 360, FEET - 60, 0.78, face="laugh", aL=40 + 30 * math.sin(t * 14), aR=-70)
    paste(f, bowl(), info["handR"][0] + 70, info["handR"][1] - 10, scale=0.55, rot=8 * math.sin(t * 14))
    linfo = person(f, LEO, 820, FEET - 40, 0.74, face="laugh", aL=-70 + 15 * math.sin(t * 14 + 1), aR=-70 + 15 * math.sin(t * 14))
    leo_tag(f, linfo)
    for h, ph in (("handL", 0.0), ("handR", 0.5)):
        x, y = linfo[h]
        dx = -50 if h == "handL" else 50
        paste(f, pan(cake=False), x + dx, y - 10, scale=0.5)
        p = (t * 2.2 + ph) % 1
        paste(f, pancake(90), x + dx, y - 30 - 260 * math.sin(math.pi * p), rot=p * 540)
    paste(f, flour_bag(), 160, FEET - 140, anchor="b", scale=0.6)
    for i in range(8):
        x = 80 + i * 130 + (i % 2) * 20
        arm = (140 + 20 * math.sin(t * 9 + i)) if cheer else 8 + 10 * math.sin(t * 4 + i)
        person(f, CROWD[i % len(CROWD)], x, FEET + 260, 0.62, face="laugh" if cheer else "grin", aL=arm, aR=arm)
    if t < t6:
        d = ImageDraw.Draw(f)
        for k in range(3):
            pp = (t * 0.8 + k / 3) % 1
            x = 640 + k * 60 + 30 * math.sin(t * 3 + k)
            d.arc((x - 30, 900 - pp * 260, x + 30, 980 - pp * 260), 90, 270, fill=(255, 255, 255, int(220 * (1 - pp))), width=8)
        paste(f, text_fit("SMELLS AMAZING!", 130, 1000, fill=GOLD), 540, 800, scale=pop(t, wt(S, "L5", "smelled")), rot=-3)
    else:
        paste(f, badge("1ST PLACE!", 90, bg=(34, 197, 94)), 540, 800, scale=pop(t, wt(S, "L6", "winning")) * (1 + 0.04 * math.sin(t * 9)))
    timer(f, 3000 - t * 60, 540, 1000)
    return f, CAP


def sh_wind(t, S, fi):
    t_g = wt(S, "L7", "gust")
    t_wh = ls(S, "L8")
    t_fl = wt(S, "L8", "flew")
    windy = t > t_g - 0.2
    f = fbg()
    station(f, t, 540, FEET - 120, fire_on=not windy)
    face = "grin" if not windy else "shock"
    info = person(f, HERO, 360, FEET - 60, 0.78, face=face, aL=150 if t > t_wh else 40, aR=150 if t > t_wh else -70)
    linfo = person(f, LEO, 820, FEET - 40, 0.74, face=face, aL=150 if t > t_wh else -70, aR=150 if t > t_wh else -70)
    leo_tag(f, linfo)
    # flour bag: sits, then wobbles, then flies off up-right spinning, leaving a white cloud trail
    fp = prog(t, t_wh, t_fl + 0.8)
    if fp <= 0:
        wob = 8 * math.sin(t * 30) if windy else 0
        paste(f, flour_bag(), 160, FEET - 140, anchor="b", scale=0.6, rot=wob)
    else:
        q = ease_in_out(fp)
        bx, by = lerp(160, 1250, q), lerp(FEET - 240, 300, q) - 300 * math.sin(math.pi * q)
        d = ImageDraw.Draw(f)
        for k in range(14):
            qq = max(0, q - k * 0.03)
            cx, cy = lerp(160, 1250, qq), lerp(FEET - 240, 300, qq) - 300 * math.sin(math.pi * qq)
            r = 40 + 8 * k
            d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(255, 255, 255, max(0, 200 - 14 * k)))
        paste(f, flour_bag(), bx, by, scale=0.6, rot=fp * 900)
    if windy:
        for k in range(8):
            ph = (t * 1.8 + k / 8) % 1
            y = 700 + k * 120
            x = -300 + ph * (W + 600)
            ImageDraw.Draw(f).line([(x - 220 + j * 40, y + 15 * math.sin(j + t * 8)) for j in range(7)], fill=(255, 255, 255, 200), width=8, joint="curve")
        for i in range(6):
            pp = (t * 1.2 + i / 6) % 1
            paste(f, Image.new("RGBA", (40, 50), (255, 255, 255, 0)), 0, 0)
    if t > t_wh - 0.05:
        paste(f, text_fit("WHOOSH!", 220, 1000, fill=(255, 255, 255)), 540, 800, scale=pop(t, t_wh - 0.05), rot=-8 + 3 * math.sin(t * 20))
    elif windy:
        paste(f, badge("GIANT GUST!", 90, bg=(14, 165, 233)), 540, 800, scale=pop(t, t_g - 0.2))
    sx, sy = shake(t, t_g, 18, 0.6)
    sx2, sy2 = shake(t, t_wh, 24, 0.6)
    return post(f, 1.0, 540, 960, sx + sx2, sy + sy2), CAP


def sh_gone(t, S, fi):
    t10 = ls(S, "L10")
    t_ten = wt(S, "L9", "ten")
    if t < t10 - 0.1:
        f = frame_of("red")
        v = money_at(G("gone", t))
        paste(f, text_fit(money(v), 280, 1000, fill=(255, 255, 255)), 540, 780)
        float_text(f, "-$50", 540, 1050, t, wt(S, "L9", "Fifty"), (255, 220, 220), 130, 1.3)
        paste(f, flour_bag(), 540, 1300, scale=0.8, alpha=0.35)
        red_x(f, 540, 1300, 1.3 * pop(t, wt(S, "L9", "gone")))
        if t > t_ten - 0.1:
            timer(f, 600 - max(0, t - t_ten) * 3, 540, 1700, red=True, sc=pop(t, t_ten - 0.1) * 1.4 * (1 + 0.05 * math.sin(t * 14)))
        return f, CAP
    f = frame_of("dark")
    sad = t > wt(S, "L10", "wanted") - 0.1
    info = person(f, HERO, 540, FEET + 120, 1.0, face="sad", aL=8, aR=8, acc=("chefhat", "apron", "tear") if sad else ("chefhat", "apron"))
    if sad:
        hx, hy = info["head"]
        d = ImageDraw.Draw(f)
        for k in range(2):
            y = hy + ((t * 260 + 70 * k) % 200)
            d.ellipse((hx + 70, y, hx + 96, y + 36), fill=(96, 190, 255, 255), outline=INK, width=4)
            d.ellipse((hx - 96, y + 30, hx - 70, y + 66), fill=(96, 190, 255, 255), outline=INK, width=4)
    li = person(f, LEO, 880, FEET + 140, 0.7, face="sad", aL=8, aR=8)
    paste(f, badge("NO FLOUR = NO PANCAKES", 56, bg=(100, 116, 139)), 540, 800, scale=pop(t, wt(S, "L10", "pancakes")))
    return f, CAP


def sh_bananas(t, S, fi):
    t_saw = wt(S, "L11", "saw")
    t_ban = wt(S, "L11", "Bananas")
    t12 = ls(S, "L12")
    if t < t12 - 0.1:
        f = fbg()
        paste(f, fruit_stand(), 720, FEET - 20, anchor="b", scale=pop(t, t_saw - 0.1, 0.3) * 1.15)
        info = person(f, HERO, 240, FEET + 80, 0.8, face="sad" if t < t_saw else ("shock" if t < t_ban else "laugh"), aL=8, aR=150 if t > t_ban else 8)
        if t > t_ban:
            paste(f, text_fit("BANANAS!", 200, 1000, fill=GOLD), 540, 800, scale=pop(t, t_ban) * (1 + 0.05 * math.sin(t * 10)), rot=-5)
            for k in range(6):
                sparkle(f, 720 + 300 * math.cos(k + t * 2), 1300 + 200 * math.sin(k * 2 + t * 3), 30 * abs(math.sin(t * 5 + k)))
        sx, sy = shake(t, t_ban, 14)
        return post(f, 1.0, 540, 960, sx, sy), CAP
    f = frame_of("blue")
    draw_rays(f, t, 540, 1150, speed=12, col=(255, 240, 160), alpha=70)
    info = person(f, HERO, 360, FEET + 120, 1.0, face="laugh", aL=8, aR=-150)
    hx, hy = info["top"]
    aura(f, hx, hy - 200, 200, (255, 230, 120), t, 0.8)
    paste(f, bulb(), hx, hy - 210 + 10 * math.sin(t * 5), scale=pop(t, t12 - 0.1, 0.35) * 0.9)
    # recipe card
    card = Image.new("RGBA", (460, 380), (0, 0, 0, 0))
    d = ImageDraw.Draw(card)
    d.rounded_rectangle((6, 6, 454, 374), radius=20, fill=(255, 246, 210, 255), outline=INK, width=8)
    paste(card, text("GRANDMA'S", 56, fill=(236, 72, 153)), 230, 70)
    paste(card, text("SECRET", 56, fill=(236, 72, 153)), 230, 130)
    paste(card, banana(), 230, 250, scale=0.9)
    paste(f, card, 780, 1250, scale=pop(t, wt(S, "L12", "recipe") - 0.1, 0.35), rot=4)
    if t > wt(S, "L12", "need"):
        paste(f, badge("NO FLOUR NEEDED!", 70, bg=(34, 197, 94)), 540, 800, scale=pop(t, wt(S, "L12", "need")))
    return f, CAP


def sh_mash(t, S, fi):
    t14 = ls(S, "L14")
    marks = [wt(S, "L14", w) for w in ("Three", "two", "one")]
    t_done = wt(S, "L14", "done")
    f = fbg()
    station(f, t, 540, FEET - 120)
    sp = 20 if t < t_done else 6
    info = person(f, HERO, 360, FEET - 60, 0.78, face="determined" if t < t_done else "laugh", aL=40 + 40 * math.sin(t * sp), aR=-70 if t < t_done else 150)
    paste(f, bowl(), info["handR"][0] + 70, info["handR"][1] - 10, scale=0.6, rot=10 * math.sin(t * sp))
    linfo = person(f, LEO, 820, FEET - 40, 0.74, face="determined" if t < t_done else "laugh", aL=-70 + 15 * math.sin(t * sp), aR=-70 + 15 * math.sin(t * sp + 1) if t < t_done else 150)
    leo_tag(f, linfo)
    if t < t14:
        for k, (w, col) in enumerate((("bananas", (253, 224, 71)), ("eggs", (255, 255, 255)), ("oats", (214, 180, 120)))):
            tw = wt(S, "L13", w)
            if t > tw - 0.1:
                paste(f, badge(f"+ {w.upper()}", 70, bg=(234, 88, 12)), 540, 780 + 0 * k, scale=pop(t, tw - 0.1)) if t < wt(S, "L13", ("eggs", "oats", "super")[k]) - 0.1 else None
        if t > wt(S, "L13", "super"):
            paste(f, text_fit("SUPER FAST!", 160, 1000, fill=GOLD), 540, 800, scale=pop(t, wt(S, "L13", "super")), rot=-4)
            speed_lines(f, 540, 1300, 2.0, direction=-1, t=t)
        timer(f, 480 - t * 30, 540, 1000, red=True)
    else:
        secs = 3
        for k, m in enumerate(marks):
            if t >= m - 0.05:
                secs = 3 - k
        if t < t_done - 0.1:
            paste(f, text(str(secs), 300, fill=(255, 255, 255)), 540, 860, scale=pop(t, marks[3 - secs] - 0.05, 0.2))
            timer(f, secs, 540, 1080, red=True)
        else:
            paste(f, text_fit("DONE!", 260, 1000, fill=GOLD), 540, 840, scale=pop(t, t_done - 0.1) * (1 + 0.05 * math.sin(t * 10)), rot=-6)
            paste(f, stack(5, 170, butter=True), 540, 1220, anchor="b", scale=pop(t, t_done))
            for k in range(3):
                paste(f, banana(), 440 + k * 100, 1060, scale=0.35, rot=-20 + 20 * k)
            confetti(f, t - t_done, 40)
    return f, CAP


def sh_taste(t, S, fi):
    t_bite = wt(S, "L15", "bite")
    t_wide = wt(S, "L15", "wide")
    t16 = ls(S, "L16")
    t_ten = wt(S, "L16", "ten", which=1)
    t_win = wt(S, "L16", "Sunny")
    if t < t16 - 0.1:
        f = fbg()
        face = "flat" if t < t_wide - 0.1 else "shock"
        jinfo = person(f, JUDGE, 540, FEET + 260, 1.45, face=face, aL=8, aR=110 if t > t_bite - 0.3 else 8)
        hx, hy = jinfo["handR"]
        if t > t_bite - 0.3:
            paste(f, pancake(120), hx + 10, hy - 40, scale=1.0)
        if t > t_wide - 0.1:
            hx2, hy2 = jinfo["head"]
            for k in range(8):
                sparkle(f, hx2 + 280 * math.cos(k * 0.8 + t * 3), hy2 + 200 * math.sin(k * 1.3 + t * 2), 30 * abs(math.sin(t * 5 + k)))
        if t > t_bite:
            paste(f, text("CHOMP!", 110, fill=(255, 255, 255)), 300, 1000, scale=pop(t, t_bite), rot=-8)
        paste(f, badge("JUDGE", 56, bg=(30, 41, 59)), jinfo["top"][0], jinfo["top"][1] - 50)
        darken(f, 0.25 * (1 - prog(t, t_wide - 0.2, t_wide + 0.1)))
        z = lerp(1.0, 1.18, ease_in_out(prog(t, 0, t_wide)))
        return post(f, z, 540, 1050), CAP
    f = frame_of("gold")
    draw_rays(f, t, 540, 1100, speed=20, alpha=100)
    jinfo = person(f, JUDGE, 800, FEET + 120, 0.85, face="laugh", aL=8, aR=150)
    paste(f, badge("10/10", 120, bg=(34, 197, 94)), 540, 800, scale=pop(t, t_ten - 0.05) * (1 + 0.05 * math.sin(t * 9)))
    if t > t_win - 0.1:
        paste(f, big_sign(), 420, 1220, anchor="b", scale=pop(t, t_win - 0.1, 0.35) * 0.95)
        person(f, HERO, 260, FEET + 120, 0.8, face="laugh", aL=150, aR=150)
        confetti(f, t - t_win, 70)
    else:
        paste(f, text_fit("THE WINNER IS...", 120, 1000), 540, 1100, scale=pop(t, wt(S, "L16", "winner")))
    return f, CAP


def sh_win(t, S, fi):
    t18 = ls(S, "L18")
    if t < t18 - 0.1:
        f = frame_of("gold")
        draw_rays(f, t, 540, 1050, speed=24, alpha=100)
        t_tr = wt(S, "L17", "trophy")
        t_five = wt(S, "L17", "five")
        info = person(f, HERO, 400, FEET + 120 - abs(math.sin(t * 7)) * 50, 0.85, face="laugh", aL=150, aR=150)
        li = person(f, LEO, 760, FEET + 120 - abs(math.sin(t * 7 + 1)) * 50, 0.8, face="laugh", aL=150, aR=150)
        leo_tag(f, li)
        hx = (info["handL"][0] + info["handR"][0]) / 2
        hy = min(info["handL"][1], info["handR"][1])
        paste(f, trophy(), hx, hy - 230, scale=pop(t, wt(S, "L17", "golden") - 0.1, 0.35) * 0.9)
        v = money_at(G("win", t))
        paste(f, text_fit(money(v), 260, 1000, fill=(74, 222, 128)), 540, 790, scale=pop(t, t_five - 0.1) if t > t_five - 0.1 else 0)
        if t > t_five:
            particles(f, t - t_five, 24, 7, lambda i, tt, r: coin(34 + (i % 3) * 8, tt * 3 + i), speed=(600, 1000))
            float_text(f, "+$500", 540, 1080, t, t_five, (255, 255, 255), 120, 1.4)
        confetti(f, t, 50)
        return f, CAP
    f = fbg()
    binfo = person(f, BOSS, 540, FEET + 160, 1.1, face="smile", aL=110 + 30 * math.sin(t * 16), aR=110 - 30 * math.sin(t * 16))
    hx, hy = (binfo["handL"][0] + binfo["handR"][0]) / 2, (binfo["handL"][1] + binfo["handR"][1]) / 2
    if t > wt(S, "L18", "clapped") - 0.1:
        paste(f, text("CLAP CLAP!", 110, fill=GOLD), 540, 800, scale=pop(t, wt(S, "L18", "clapped") - 0.1), rot=-5)
        for k in range(4):
            sparkle(f, hx + 120 * math.cos(k * 1.6 + t * 6), hy - 80 + 60 * math.sin(k * 2 + t * 5), 26)
    return f, CAP


def sh_shopopen(t, S, fi):
    t20 = ls(S, "L20")
    t_rent = wt(S, "L19", "rent")
    t_tab = wt(S, "L19", "tables")
    if t < t20 - 0.1:
        f = frame_of("day")
        paste(f, shop(), 540, 1250, anchor="b", scale=pop(t, t_rent - 0.2, 0.35) * 1.6)
        person(f, HERO, 300, FEET + 140, 0.8, face="laugh", aL=150, aR=8)
        li = person(f, LEO, 800, FEET + 140, 0.75, face="laugh", aL=8, aR=150)
        leo_tag(f, li)
        if t > t_rent:
            float_text(f, "-$400 RENT", 540, 800, t, t_rent + 0.05, (255, 230, 230), 100, 1.6)
        if t > t_tab - 0.1:
            for k in range(3):
                paste(f, table(), 260 + k * 280, FEET + 260, anchor="b", scale=0.55 * pop(t, t_tab - 0.1 + 0.1 * k))
            paste(f, badge("REAL TABLES!", 80, bg=(34, 197, 94)), 540, 800, scale=pop(t, t_tab))
        return f, CAP
    f = frame_of("day")
    t_line = wt(S, "L20", "line")
    paste(f, shop(), 820, 1300, anchor="b", scale=1.05)
    paste(f, text_fit("MY 1ST RESTAURANT!", 120, 1000, fill=GOLD), 540, 800, scale=pop(t, wt(S, "L20", "restaurant")), rot=-3)
    n = int(14 * ease_out(prog(t, t_line - 0.2, t_line + 1.0)))
    for i in reversed(range(n)):
        x = 690 - i * 95
        y = FEET + 170 - (i % 2) * 20
        person(f, CROWD[i % len(CROWD)] if i % 4 else MEGA, x, y, 0.55, face="grin", aL=8 + 8 * math.sin(t * 5 + i), aR=8)
    if t > wt(S, "L20", "block"):
        paste(f, badge("LINE AROUND THE BLOCK!", 58, bg=(234, 88, 12)), 540, 1000, scale=pop(t, wt(S, "L20", "block")))
    return f, CAP


def sh_tvchef(t, S, fi):
    t_tv = wt(S, "L21", "TV")
    t22 = ls(S, "L22")
    if t < t22 - 0.1:
        f = frame_of("dusk")
        paste(f, shop(), 540, 1260, anchor="b", scale=1.3)
        p = ease_out(prog(t, t_tv - 0.6, t_tv + 0.4))
        sx = lerp(1300, 760, p)
        person(f, HERO, 280, FEET + 120, 0.8, face="grin" if t < t_tv else "shock", aL=8, aR=8)
        sinfo = person(f, STAR, sx, FEET + 140, 0.95, face="grin", legs=walk(t, 10) if p < 1 else 0, aL=8, aR=150 if p >= 1 else 8)
        if t > t_tv:
            paste(f, badge("FAMOUS TV CHEF!", 80, bg=(168, 85, 247)), 540, 800, scale=pop(t, t_tv))
            for k in range(5):
                sparkle(f, sx + 200 * math.cos(k * 1.3 + t * 3), 1200 + 260 * math.sin(k * 2 + t * 2), 30 * abs(math.sin(t * 5 + k)), (255, 230, 255))
        else:
            paste(f, text_fit("OPENING NIGHT", 130, 1000), 540, 800, scale=pop(t, wt(S, "L21", "opening")))
        return f, CAP
    f = frame_of("pink")
    draw_rays(f, t, 540, 1100, speed=14, col=(255, 230, 250), alpha=70)
    paste(f, tv_camera(), 860, FEET - 60, anchor="b", scale=1.0)
    sinfo = person(f, STAR, 420, FEET + 160, 1.15, face="laugh", aL=8, aR=150)
    bubble_at(f, "I WANT YOU ON MY SHOW!", 540, 1180, pop(t, t22), 52)
    paste(f, text_fit("ON TV?!", 220, 1000, fill=GOLD), 540, 800, scale=pop(t, wt(S, "L22", "show")) * (1 + 0.05 * math.sin(t * 10)), rot=-6)
    if int(t * 3) % 2 == 0:
        ImageDraw.Draw(f).ellipse((810, FEET - 290, 834, FEET - 266), fill=(239, 68, 68, 255))
    return f, CAP


# ---------------------------------------------------------------- vote
A_COL, B_COL = (37, 99, 235), (234, 88, 12)
_CARDS = {}


def cards():
    if not _CARDS:
        oa = choice_card("A", "COOKING", "CONTEST", A_COL).copy()
        paste(oa, trophy(), 240, 400, scale=1.15)
        ob = choice_card("B", "OPEN A", "REAL SHOP", B_COL).copy()
        paste(ob, shop(), 240, 400, scale=0.88)
        a = choice_card("A", "TV COOKING", "SHOW", A_COL).copy()
        paste(a, tv_camera(), 240, 410, scale=0.85)
        paste(a, badge("GET FAMOUS", 40, bg=(34, 197, 94)), 240, 560)
        b = choice_card("B", "BUY A", "FOOD TRUCK", B_COL).copy()
        paste(b, food_truck(), 240, 400, scale=0.62)
        paste(b, badge("WHOLE CITY", 40, bg=(34, 197, 94)), 240, 560)
        _CARDS.update(olda=oa, oldb=ob, a=a, b=b)
    return _CARDS


def sh_choose(t, S, fi):
    f = frame_of("pink")
    draw_rays(f, t, 540, 1150, speed=10, col=(255, 230, 250), alpha=50)
    C = cards()
    t24, t25 = ls(S, "L24"), ls(S, "L25")
    if t < t24 - 0.1:
        person(f, HERO, 400, FEET, 0.95, face="smile", aL=8, aR=-150 + 10 * math.sin(t * 3))
        li = person(f, LEO, 760, FEET, 0.8, face="smile", aL=8, aR=8)
        leo_tag(f, li)
        paste(f, text_fit("YOU CHOOSE!", 160, 1000, fill=GOLD), 540, 780, scale=pop(t, wt(S, "L23", "help")))
        return f, CAP
    pa = ease_back(prog(t, t24 - 0.1, t24 + 0.35))
    pb = ease_back(prog(t, t25 - 0.1, t25 + 0.35))
    foc_a = t < t25 - 0.1
    paste(f, C["a"], lerp(-300, 285, pa), 1180, scale=0.98 * (1.04 if foc_a else 0.94) + 0.02 * math.sin(t * 5))
    if pb:
        paste(f, C["b"], lerp(1380, 795, pb), 1180, scale=0.98 * (1.04 if not foc_a else 0.94) + 0.02 * math.sin(t * 5 + 1))
    if pa and pb:
        paste(f, text("OR", 130, fill=(255, 255, 255)), 540, 1180, scale=pop(t, t25 + 0.2))
    return f, CAP


def sh_vote(t, S, fi):
    f = frame_of("pink")
    draw_rays(f, t, 540, 1150, speed=16, col=(255, 230, 250), alpha=60)
    C = cards()
    pulse = 0.04 * math.sin(t * 6)
    t_a, t_b = wt(S, "L26", "A"), wt(S, "L26", "B", which=0)
    paste(f, C["a"], 285, 1180, scale=0.96 + (pulse if t < t_b else 0) + 0.06 * pop(t, t_a) * (1 if t < t_b else 0))
    paste(f, C["b"], 795, 1180, scale=0.96 + (pulse if t >= t_b else 0) + 0.06 * pop(t, t_b) * (1 if t >= t_b else 0))
    p = pop(t, wt(S, "L26", "Comment"))
    if p:
        paste(f, text_fit("COMMENT A OR B!", 150, 1040, fill=GOLD), 540, 720, scale=p * (1 + 0.04 * math.sin(t * 8)))
    t_w = wt(S, "L26", "winner")
    if t > t_w:
        paste(f, badge("WINNER = PART 4", 62, bg=(34, 197, 94)), 540, 1690, scale=pop(t, t_w))
    return f, CAP


def sh_end(t, S, fi):
    f = frame_of("gold")
    draw_rays(f, t, 540, 1100, speed=14, alpha=80)
    wave = 150 + 25 * math.sin(t * 10)
    person(f, HERO, 380, FEET + 60, 0.9, face="grin", aL=8, aR=wave)
    person(f, LEO, 720, FEET + 60, 0.85, face="grin", aL=wave, aR=8)
    t_s, t_f = wt(S, "L27", "Subscribe"), wt(S, "L27", "follow")
    paste(f, sub_button(), 540, 760, scale=pop(t, t_s - 0.1) * (1 + 0.04 * math.sin(t * 7)))
    pb = pop(t, t_f)
    if pb:
        paste(f, bell(), 900, 740, scale=pb, rot=18 * math.sin(t * 18))
    paste(f, text_fit("PART 4 TOMORROW!", 140, 1000, fill=(255, 255, 255)), 540, 960, scale=pop(t, wt(S, "L27", "part")))
    if t > t_s:
        confetti(f, t - t_s, 50)
    return f, CAP


DAY = {k: 4 for k in ("festival", "rival", "bell", "cook", "wind", "gone", "bananas", "mash", "taste", "win")}
DAY.update(shopopen=5, tvchef=5)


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
