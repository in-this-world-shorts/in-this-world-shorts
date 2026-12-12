"""Shared helpers for the horizontal (1920x1080) supermarket film."""
import os, sys
os.environ["ITW_W"], os.environ["ITW_H"] = "1920", "1080"
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "engine"))
import math, random
from functools import lru_cache
from PIL import Image, ImageDraw
import kit
from kit import build, wt, ls, le, FPS, T
from gfx import *
from fx2 import fire, bubble_at, speed_lines, dust, stars_spin, lightning, chat_bubble
from props import sub_button, bell, door, bulb, trophy, GOLD, RED
from props_sm import *

assert W == 1920 and H == 1080
CAP = 985
FEET = 890
HOR = 700

MIA = dict(skin=SKIN[1], shirt=(236, 72, 153), pants=(49, 46, 129), hair=((120, 60, 20), "long"), acc=("blush",))
SAM = dict(skin=SKIN[3], shirt=(34, 197, 94), pants=(30, 41, 59), hair=((20, 20, 20), "short"), acc=("cap",))
JOE = dict(skin=SKIN[4], shirt=(59, 130, 246), pants=(30, 64, 175), hair=((200, 200, 200), "short"), acc=("cap", "stripe"))
ROSE = dict(skin=SKIN[4], shirt=(168, 85, 247), pants=(88, 28, 135), hair=((220, 220, 230), "long"))
GRUM = dict(skin=SKIN[1], shirt=(30, 30, 45), pants=(30, 30, 45), acc=("suit", "shades", "chain"), hair=((20, 20, 20), "short"))
INSP = dict(skin=SKIN[2], shirt=(100, 116, 139), pants=(71, 85, 105), acc=("suit",), hair=((60, 40, 20), "short"))
MAYOR = dict(skin=SKIN[3], shirt=(30, 41, 59), pants=(30, 41, 59), acc=("suit", "crown"), hair=((200, 200, 200), "short"))
LEE = dict(skin=SKIN[1], shirt=(249, 115, 22), pants=(60, 60, 70), hair=((20, 20, 20), "short"))
MAX = dict(skin=SKIN[0], shirt=(250, 204, 21), pants=(59, 130, 246), hair=((200, 140, 40), "short"))
MOM = dict(skin=SKIN[0], shirt=(20, 184, 166), pants=(30, 41, 59), hair=((200, 140, 40), "long"))
CROWD = [
    dict(skin=SKIN[0], shirt=(250, 204, 21), pants=(30, 64, 175)),
    dict(skin=SKIN[3], shirt=(168, 85, 247), pants=(40, 40, 50), hair=((20, 20, 20), "short")),
    dict(skin=SKIN[4], shirt=(239, 68, 68), pants=(60, 60, 70), hair=((250, 200, 60), "long")),
    dict(skin=SKIN[1], shirt=(20, 184, 166), pants=(30, 30, 45), acc=("cap",)),
    dict(skin=SKIN[2], shirt=(249, 115, 22), pants=(30, 64, 175), hair=((40, 25, 15), "short")),
    dict(skin=SKIN[0], shirt=(59, 130, 246), pants=(120, 60, 30), hair=((120, 60, 20), "long")),
    dict(skin=SKIN[3], shirt=(236, 72, 153), pants=(30, 30, 45), hair=((20, 20, 20), "long")),
    dict(skin=SKIN[4], shirt=(132, 204, 22), pants=(60, 60, 70), acc=("cap",)),
]


def crowd(i):
    return CROWD[i % len(CROWD)]


def person(f, who, x, fy=FEET, s=0.5, **kw):
    p = dict(who)
    p.update(kw)
    return avatar(f, x, fy, s * 1.3, **p)


def walk(t, speed=9, amp=22):
    return amp * math.sin(t * speed)


def wave(t, speed=10, base=150, amp=20):
    return base + amp * math.sin(t * speed)


def ptext(f, s, x, y, t, t0, size=120, col=(255, 255, 255), rot=0, wob=0.0, until=None, maxw=None):
    if t < t0 or (until is not None and t > until):
        return
    spr = text_fit(s, size, maxw) if maxw else text(s, size, fill=col)
    if maxw and col != (255, 255, 255):
        spr = text_fit(s, size, maxw, fill=col)
    paste(f, spr, x, y, scale=pop(t, t0) * (1 + wob * math.sin(t * 9)), rot=rot)


def pbadge(f, s, x, y, t, t0, size=60, col=(34, 197, 94), rot=0, until=None):
    if t < t0 or (until is not None and t > until):
        return
    paste(f, badge(s, size, bg=col), x, y, scale=pop(t, t0), rot=rot)


def say(f, s, x, y, t, t0, size=46, until=None):
    if t < t0 or (until is not None and t > until):
        return
    bubble_at(f, s, x, y, pop(t, t0), size=size)


def float_text(f, s, x, y, t, t0, col=(34, 197, 94), size=90, dur=1.1):
    if t0 <= t < t0 + dur:
        p = (t - t0) / dur
        paste(f, text(s, size, fill=col), x, y - 180 * ease_out(p), scale=pop(t, t0, 0.2), alpha=1 - prog(p, 0.7, 1))


def darken(f, a, col=(10, 12, 35)):
    if a > 0:
        f.alpha_composite(Image.new("RGBA", f.size, col + (int(255 * min(1, a)),)))
    return f


def shake_off(t, t0, amp=18, dur=0.4):
    if not (t0 <= t < t0 + dur):
        return 0, 0
    k = (1 - (t - t0) / dur) * amp
    return k * math.sin(t * 91), k * math.cos(t * 77)


def post(f, z=1.0, cx=W / 2, cy=H / 2, sx=0, sy=0):
    if z <= 1.001 and not sx and not sy:
        return f
    w, h = W / z, H / z
    x0, y0 = cx - w / 2 - sx / z, cy - h / 2 - sy / z
    x0 = max(0, min(W - w, x0))
    y0 = max(0, min(H - h, y0))
    out = Image.new("RGBA", (W, H), (20, 20, 30, 255))
    out.alpha_composite(f.transform((W, H), Image.EXTENT, (x0, y0, x0 + w, y0 + h), Image.BILINEAR))
    return out


def heart(f, x, y, s, col=(239, 68, 68), a=255):
    if s < 2:
        return
    ov = Image.new("RGBA", f.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    pts = []
    for k in range(40):
        u = k / 40 * 2 * math.pi
        hx = 16 * math.sin(u) ** 3
        hy = 13 * math.cos(u) - 5 * math.cos(2 * u) - 2 * math.cos(3 * u) - math.cos(4 * u)
        pts.append((x + hx * s / 32, y - hy * s / 32))
    d.polygon(pts, fill=(25, 25, 40, a))
    d.polygon([(x + (px - x) * 0.82, y + (py - y) * 0.82) for px, py in pts], fill=col + (a,))
    f.alpha_composite(ov)


def hearts(f, x, y, t, t0, n=4, k=1.0):
    if t < t0:
        return
    for i in range(n):
        u = ((t - t0) * 0.9 + i / n) % 1
        heart(f, x + (i - n / 2 + 0.5) * 80 * k + 20 * math.sin(t * 4 + i), y - u * 240 * k, 56 * k * (1 - 0.4 * u), a=int(255 * (1 - u)))


def rain(f, t, n=140, wind=0.25, a=150):
    ov = Image.new("RGBA", f.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    rnd = random.Random(3)
    for i in range(n):
        x0 = rnd.uniform(-300, W + 300)
        sp = rnd.uniform(1400, 2000)
        y = (rnd.uniform(0, H) + t * sp) % (H + 200) - 100
        x = x0 + y * wind
        L = rnd.uniform(40, 80)
        d.line([(x, y), (x + L * wind, y + L)], fill=(200, 215, 255, a), width=4)
    f.alpha_composite(ov)


def clock_badge(f, s, x, y, sc=1.0, col=(30, 41, 59)):
    paste(f, badge(s, 64, bg=col), x, y, scale=sc)


# ---------------------------------------------------------------- backgrounds
@lru_cache(maxsize=16)
def _bg(kind):
    if kind == "street":
        return town(ground=(186, 190, 200), horizon=HOR, seed=4)
    if kind == "street_sunset":
        return town(sky_top=(255, 120, 80), sky_bot=(255, 210, 120), ground=(186, 180, 190), horizon=HOR, seed=4, sun=False)
    if kind == "street_night":
        return town(sky_top=(15, 20, 60), sky_bot=(60, 50, 120), ground=(90, 90, 120), horizon=HOR, seed=4, sun=False, night=1.0)
    if kind == "street_storm":
        return town(sky_top=(30, 34, 60), sky_bot=(80, 86, 116), ground=(100, 104, 120), horizon=HOR, seed=4, sun=False, night=0.8)
    if kind == "street_dawn":
        return town(sky_top=(70, 60, 140), sky_bot=(255, 170, 130), ground=(150, 150, 170), horizon=HOR, seed=4, sun=False, night=0.4)
    if kind == "park":
        im = town(ground=(92, 201, 70), horizon=HOR, seed=9)
        for x in (120, 520, 1500, 1800):
            im.alpha_composite(apple_tree().resize((300, 380)), (x - 150, HOR - 360))
        return im
    if kind == "park_sunset":
        return town(sky_top=(255, 120, 80), sky_bot=(255, 210, 120), ground=(92, 170, 70), horizon=HOR, seed=9, sun=False)
    if kind == "garden":
        im = town(ground=(92, 201, 70), horizon=HOR, seed=11, buildings=False)
        d = ImageDraw.Draw(im)
        for x in range(0, W, 60):
            d.rectangle((x, HOR - 120, x + 30, HOR), fill=(255, 255, 255, 255), outline=INK, width=4)
        d.rectangle((0, HOR - 95, W, HOR - 75), fill=(255, 255, 255, 255), outline=INK, width=4)
        return im
    if kind == "farm":
        im = town(ground=(132, 204, 22), horizon=HOR, seed=5, buildings=False)
        im.alpha_composite(barn().resize((520, 460)), (1250, HOR - 440))
        d = ImageDraw.Draw(im)
        for x in range(0, 1240, 70):
            d.rectangle((x, HOR - 90, x + 22, HOR + 10), fill=(255, 255, 255, 255), outline=INK, width=4)
        d.rectangle((0, HOR - 70, 1240, HOR - 52), fill=(255, 255, 255, 255), outline=INK, width=4)
        return im
    if kind in ("alley", "alley_night"):
        im = Image.new("RGBA", (W, H), (120, 60, 50, 255))
        d = ImageDraw.Draw(im)
        for row, y in enumerate(range(0, HOR + 40, 46)):
            off = 0 if row % 2 else 60
            for x in range(-120 + off, W, 120):
                d.rectangle((x, y, x + 116, y + 42), fill=(150, 70, 55, 255), outline=(100, 45, 40, 255), width=4)
        d.rectangle((0, HOR + 40, W, H), fill=(110, 110, 120, 255))
        d.line((0, HOR + 40, W, HOR + 40), fill=INK, width=6)
        if kind == "alley_night":
            im.alpha_composite(Image.new("RGBA", (W, H), (10, 15, 50, 150)))
        return im
    if kind.startswith("shop"):
        return _shop_bg(kind)
    if kind == "mart_inside":
        im = gradient((255, 250, 240), (240, 235, 225))
        d = ImageDraw.Draw(im)
        for x in range(0, W, 160):
            d.rectangle((x, 0, x + 6, 120), fill=(220, 210, 200, 255))
        for k in range(8):
            d.rectangle((60 + k * 240, 40, 220 + k * 240, 70), fill=(255, 255, 230, 255), outline=INK, width=3)
        d.rectangle((0, HOR + 60, W, H), fill=(230, 235, 240, 255))
        for x in range(0, W, 120):
            for y in range(HOR + 60, H, 120):
                if (x // 120 + y // 120) % 2:
                    d.rectangle((x, y, x + 120, y + 120), fill=(210, 218, 228, 255))
        for k, items in enumerate((("bread", "cheese"), ("can", "cereal"), ("milk", "juice"), ("tomato", "carrot"), ("candy", "icecream"))):
            sh = shelf(items, 300, 4, wood=False)
            im.alpha_composite(sh, (80 + k * 370, HOR + 60 - sh.height))
        return im
    if kind == "gold":
        return radial_gradient((255, 214, 90), (236, 110, 30), cx=W / 2, cy=H * 0.5)
    if kind == "pink":
        return radial_gradient((255, 170, 210), (150, 60, 200), cx=W / 2, cy=H * 0.5)
    if kind == "red":
        return radial_gradient((255, 120, 90), (120, 20, 40), cx=W / 2, cy=H * 0.5)
    if kind == "blue":
        return radial_gradient((120, 170, 255), (30, 40, 110), cx=W / 2, cy=H * 0.5)
    if kind == "dark":
        return radial_gradient((70, 70, 110), (12, 12, 30), cx=W / 2, cy=H * 0.5)
    if kind == "green":
        return radial_gradient((150, 240, 160), (20, 120, 70), cx=W / 2, cy=H * 0.5)
    raise KeyError(kind)


def _shop_bg(kind):
    state = kind.split("_")[1] if "_" in kind else "full"
    wall = {"dusty": (150, 135, 120), "empty": (255, 236, 214), "wet": (200, 205, 220)}.get(state, (255, 236, 214))
    im = Image.new("RGBA", (W, H), wall + (255,))
    d = ImageDraw.Draw(im)
    for x in range(0, W, 90):
        d.rectangle((x, 0, x + 44, HOR + 60), fill=lerpc(wall, (255, 255, 255), 0.15) + (255,))
    floor = (150, 100, 60) if state != "dusty" else (110, 90, 70)
    d.rectangle((0, HOR + 60, W, H), fill=floor + (255,))
    for y in range(HOR + 60, H, 50):
        d.line((0, y, W, y), fill=lerpc(floor, (0, 0, 0), 0.25) + (255,), width=4)
    d.line((0, HOR + 60, W, HOR + 60), fill=INK, width=6)
    # window
    d.rounded_rectangle((760, 120, 1160, 420), radius=10, fill=(150, 220, 255, 255) if state != "dusty" else (110, 120, 130, 255), outline=INK, width=8)
    d.line((960, 120, 960, 420), fill=INK, width=6)
    d.line((760, 270, 1160, 270), fill=INK, width=6)
    if state in ("full", "wet", "half"):
        sets = [("can", "cereal", "bread"), ("milk", "cheese", "juice"), ("tomato", "carrot", "egg"), ("candy", "bread", "can")]
        for k, x in enumerate((60, 380, 1260, 1580)):
            sh = shelf(sets[k], 290, 3, empty=(state == "half" and k % 2 == 1), wet=(state == "wet"))
            im.alpha_composite(sh, (x, HOR + 60 - sh.height))
    if state == "empty":
        for x in (60, 380, 1260, 1580):
            sh = shelf(("can",), 290, 3, empty=True)
            im.alpha_composite(sh, (x, HOR + 60 - sh.height))
    if state == "dusty":
        for x0, y0, fl in ((0, 0, 1), (W, 0, -1), (760, 120, 1)):
            for r in (50, 100, 150, 200):
                d.arc((x0 - r, y0 - r, x0 + r, y0 + r), 0 if fl > 0 else 90, 90 if fl > 0 else 180, fill=(235, 235, 235, 255), width=4)
            for a in range(0, 91, 22):
                aa = math.radians(a if fl > 0 else 180 - a)
                d.line((x0, y0, x0 + 210 * math.cos(aa), y0 + 210 * math.sin(aa)), fill=(235, 235, 235, 255), width=3)
        for k in range(6):
            d.rounded_rectangle((200 + k * 280, HOR + 20, 330 + k * 280, HOR + 110), radius=8, fill=(170, 130, 90, 255), outline=INK, width=5)
        im.alpha_composite(Image.new("RGBA", (W, H), (20, 15, 10, 70)))
    if state == "wet":
        im.alpha_composite(Image.new("RGBA", (W, H), (40, 70, 140, 50)))
    return im


def bg(kind):
    return _bg(kind).copy()


# ---------------------------------------------------------------- HUD (money + day)
MONEY = []   # (line, word, value, which, ramp)


def money_events(S_by_line):
    ev = [(0.0, 0)]
    for lid, word, val, which, ramp in MONEY:
        S = S_by_line[lid]
        a = S["start"] + wt(S, lid, word, which)
        ev.append((a, None))
        ev.append((a + ramp, val))
    out = []
    cur = 0
    for tt, v in ev:
        if v is None:
            out.append((tt, cur))
        else:
            out.append((tt, v))
            cur = v
    return out


_KEYS = []


def money_at(gt):
    v = _KEYS[0][1]
    for (a, va), (b, vb) in zip(_KEYS, _KEYS[1:]):
        if a <= gt <= b:
            return va + (vb - va) * prog(gt, a, b)
        if gt > b:
            v = vb
    return v


def fmt_money(v):
    return "$" + format(int(round(v)), ",")


def hud(f, S, t, day=None):
    gt = S["start"] + t
    v = money_at(gt)
    d = v - money_at(gt - 0.15)
    bump = 1.12 + 0.05 * math.sin(gt * 40) if abs(d) > 0.01 else 1.0
    col = (239, 68, 68) if d < -0.01 else (34, 197, 94)
    paste(f, badge(fmt_money(v), 60, bg=col), 36, 34, anchor="tl", scale=bump)
    if day:
        b = badge(day if isinstance(day, str) else f"DAY {day}", 56, bg=(59, 130, 246))
        paste(f, b, W - 36 - b.width, 34, anchor="tl")
