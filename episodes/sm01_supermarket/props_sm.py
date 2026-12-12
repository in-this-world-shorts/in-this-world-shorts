"""Supermarket-from-zero props (2D, thick ink outlines, same look as the restaurant series)."""
import math, random
from functools import lru_cache
from PIL import Image, ImageDraw
from gfx import INK, lerpc, text, W, H
from props import _canvas, _fin, _R, _E, _P, _T, SS, GOLD, RED

GREEN = (34, 197, 94)
BLUE = (59, 130, 246)
PINK = (236, 72, 153)
WOOD = (180, 120, 70)
DWOOD = (120, 72, 40)


@lru_cache(maxsize=4)
def apple(r=40):
    im, d = _canvas(2 * r + 20, 2 * r + 30)
    _E(d, (8, 18, 2 * r + 12, 2 * r + 24), (230, 40, 40), 5)
    _E(d, (r * 0.5, r * 0.6, r * 0.85, r * 1.1), (255, 140, 140), 0)
    d.line(((r + 10) * SS, 22 * SS, (r + 14) * SS, 2 * SS), fill=INK, width=6 * SS)
    _P(d, [(r + 14, 10), (r + 40, 0), (r + 30, 18)], GREEN, 4)
    return _fin(im)


@lru_cache(maxsize=2)
def basket(full=True):
    im, d = _canvas(300, 220)
    if full:
        for i, (x, y) in enumerate([(40, 40), (100, 20), (160, 30), (220, 45), (70, 70), (130, 60), (190, 70)]):
            im.alpha_composite(apple(40).resize((100 * SS, 110 * SS)), (x * SS, y * SS))
    _P(d, [(10, 100), (290, 100), (260, 215), (40, 215)], (200, 140, 70))
    for y in (130, 160, 190):
        d.line((22 * SS, y * SS, 278 * SS, y * SS), fill=(150, 95, 45, 255), width=5 * SS)
    d.arc((60 * SS, 0, 240 * SS, 200 * SS), 180, 360, fill=INK, width=10 * SS)
    return _fin(im)


@lru_cache(maxsize=2)
def wagon(full=True):
    im, d = _canvas(520, 300)
    if full:
        for k in range(9):
            x = 70 + (k % 5) * 75 + (k // 5) * 35
            y = 40 + (k // 5) * -30 + (k % 2) * 8
            im.alpha_composite(apple(40).resize((100 * SS, 110 * SS)), (x * SS, (y + 30) * SS))
    _R(d, (40, 120, 460, 230), (220, 38, 38), 14, 8)
    _R(d, (60, 140, 440, 160), (255, 255, 255), 6, 0)
    d.line((460 * SS, 150 * SS, 520 * SS, 90 * SS), fill=INK, width=12 * SS)
    for x in (120, 380):
        _E(d, (x - 50, 200, x + 50, 300), (40, 40, 50), 7)
        _E(d, (x - 18, 232, x + 18, 268), (200, 200, 210), 4)
    return _fin(im)


@lru_cache(maxsize=2)
def apple_tree():
    im, d = _canvas(600, 760)
    _R(d, (250, 380, 350, 760), DWOOD, 20, 8)
    for cx, cy, r in [(300, 230, 230), (150, 330, 150), (450, 330, 150), (300, 90, 120)]:
        _E(d, (cx - r, cy - r, cx + r, cy + r), (34, 160, 70), 8)
    rnd = random.Random(2)
    for _ in range(18):
        x, y = rnd.uniform(90, 510), rnd.uniform(60, 420)
        im.alpha_composite(apple(26).resize((72 * SS, 82 * SS)), (int(x * SS), int(y * SS)))
    return _fin(im)


def veg(kind):
    return _veg(kind)


@lru_cache(maxsize=8)
def _veg(kind):
    im, d = _canvas(120, 120)
    if kind == "carrot":
        _P(d, [(30, 30), (90, 30), (60, 115)], (249, 115, 22), 5)
        _P(d, [(45, 30), (35, 0), (60, 20), (85, 0), (75, 30)], GREEN, 4)
    elif kind == "tomato":
        _E(d, (10, 20, 110, 115), (239, 68, 68), 5)
        _P(d, [(40, 25), (60, 8), (80, 25), (60, 35)], GREEN, 4)
    elif kind == "egg":
        _E(d, (25, 5, 95, 115), (255, 248, 235), 5)
    elif kind == "milk":
        _R(d, (25, 30, 95, 118), (255, 255, 255), 6, 5)
        _P(d, [(25, 30), (60, 0), (95, 30)], (147, 197, 253), 5)
        _R(d, (35, 60, 85, 90), BLUE, 4, 0)
    elif kind == "bread":
        _R(d, (5, 30, 115, 110), (217, 150, 70), 30, 5)
        for x in (35, 60, 85):
            d.line(((x - 8) * SS, 45 * SS, (x + 8) * SS, 65 * SS), fill=INK, width=4 * SS)
    elif kind == "cheese":
        _P(d, [(5, 100), (115, 100), (115, 50), (5, 75)], (250, 204, 21), 5)
        for cx, cy in ((40, 85), (85, 70)):
            _E(d, (cx - 9, cy - 7, cx + 9, cy + 7), (220, 170, 20), 0)
    elif kind == "candy":
        _E(d, (30, 30, 90, 90), PINK, 5)
        _P(d, [(30, 60), (5, 40), (5, 80)], PINK, 4)
        _P(d, [(90, 60), (115, 40), (115, 80)], PINK, 4)
    elif kind == "can":
        _R(d, (20, 10, 100, 115), (220, 38, 38), 8, 5)
        _R(d, (20, 45, 100, 80), (255, 255, 255), 0, 3)
        _T(d, (60, 62), "SOUP", 20, RED, 0)
    elif kind == "cereal":
        _R(d, (20, 0, 100, 118), (250, 204, 21), 4, 5)
        _E(d, (35, 40, 85, 90), (249, 115, 22), 3)
    elif kind == "juice":
        _R(d, (30, 20, 90, 118), (249, 115, 22), 6, 5)
        _R(d, (50, 0, 70, 22), (255, 255, 255), 2, 4)
    elif kind == "sandwich":
        _P(d, [(5, 100), (115, 100), (60, 20)], (240, 200, 130), 5)
        d.line((14 * SS, 88 * SS, 106 * SS, 88 * SS), fill=(34, 197, 94, 255), width=8 * SS)
    elif kind == "icecream":
        _P(d, [(35, 55), (85, 55), (60, 118)], (217, 150, 70), 5)
        _E(d, (28, 10, 92, 70), (255, 170, 200), 5)
    return _fin(im)


@lru_cache(maxsize=2)
def crate(kind="carrot"):
    im, d = _canvas(260, 200)
    for k in range(5):
        v = _veg(kind).resize((110 * SS, 110 * SS))
        im.alpha_composite(v, ((15 + k * 42) * SS, (10 + (k % 2) * 12) * SS))
    _R(d, (0, 80, 260, 200), WOOD, 8, 7)
    for y in (110, 150):
        d.line((10 * SS, y * SS, 250 * SS, y * SS), fill=(140, 90, 50, 255), width=5 * SS)
    return _fin(im)


def shelf(items=("can", "milk", "bread", "cheese"), w=520, levels=3, wood=True, empty=False, wet=False):
    return _shelf(tuple(items), w, levels, wood, empty, wet)


@lru_cache(maxsize=24)
def _shelf(items, w, levels, wood, empty, wet):
    h = 120 * levels + 40
    im, d = _canvas(w, h)
    col = WOOD if wood else (226, 232, 240)
    _R(d, (0, 0, w, h), lerpc(col, (60, 40, 30), 0.35), 8, 7)
    for lv in range(levels):
        y = 30 + lv * 120
        if not empty:
            kind = items[lv % len(items)]
            n = max(1, (w - 40) // 70)
            for k in range(n):
                v = _veg(kind).resize((74 * SS, 74 * SS))
                if wet:
                    v = v.rotate(-25 + 50 * ((k * 7) % 3) / 2, expand=False)
                im.alpha_composite(v, ((20 + k * 70) * SS, (y + 30) * SS))
        _R(d, (8, y + 104, w - 8, y + 120), col, 4, 5)
    if wet:
        ov = Image.new("RGBA", im.size, (90, 140, 220, 70))
        im.alpha_composite(ov)
    return _fin(im)


@lru_cache(maxsize=4)
def store_sign(s="MIA'S MARKET", col=PINK, w=620):
    im, d = _canvas(w, 150)
    _R(d, (8, 14, w - 2, 148), (0, 0, 0), 26, 0)
    _R(d, (0, 0, w - 10, 136), col, 26, 8)
    _R(d, (14, 14, w - 24, 122), lerpc(col, (255, 255, 255), 0.25), 18, 0)
    _T(d, ((w - 10) // 2, 68), s, 76, (255, 255, 255), 6)
    return _fin(im)


@lru_cache(maxsize=4)
def small_shop(clean=True, sign=True):
    im, d = _canvas(560, 520)
    _R(d, (20, 90, 540, 520), (250, 230, 205) if clean else (170, 150, 130), 8, 8)
    for i in range(10):
        _P(d, [(20 + i * 52, 90), (72 + i * 52, 90), (72 + i * 52, 140), (46 + i * 52, 160), (20 + i * 52, 140)],
           (PINK if i % 2 == 0 else (255, 255, 255)) if clean else ((130, 120, 110) if i % 2 == 0 else (160, 150, 140)), 4)
    _R(d, (60, 220, 260, 400), (150, 220, 255) if clean else (110, 120, 130), 8, 6)
    _R(d, (310, 230, 500, 520), DWOOD, 8, 6)
    _E(d, (470, 370, 490, 390), GOLD, 3)
    if clean:
        for k, kind in enumerate(("tomato", "carrot", "milk")):
            im.alpha_composite(_veg(kind).resize((70 * SS, 70 * SS)), ((80 + k * 60) * SS, 320 * SS))
    else:
        for x0, y0 in ((60, 220), (430, 100)):
            for r in (30, 60, 90):
                d.arc(((x0 - r) * SS, (y0 - r) * SS, (x0 + r) * SS, (y0 + r) * SS), 0, 90, fill=(230, 230, 230, 255), width=3 * SS)
            for a in range(0, 91, 30):
                d.line((x0 * SS, y0 * SS, (x0 + 95 * math.cos(math.radians(a))) * SS, (y0 + 95 * math.sin(math.radians(a))) * SS), fill=(230, 230, 230, 255), width=3 * SS)
    if sign:
        _R(d, (90, 0, 470, 80), PINK, 18, 7)
        _T(d, (280, 40), "MIA'S MARKET", 46, (255, 255, 255), 4)
    return _fin(im)


@lru_cache(maxsize=2)
def arrow_sign():
    im, d = _canvas(620, 420)
    _R(d, (290, 200, 330, 420), DWOOD, 6, 6)
    _P(d, [(10, 40), (470, 40), (470, 0), (610, 110), (470, 220), (470, 180), (10, 180)], GOLD, 8)
    _T(d, (250, 85), "MIA'S MARKET", 50, RED, 4)
    _T(d, (250, 140), "THIS WAY!", 44, (255, 255, 255), 4)
    return _fin(im)


@lru_cache(maxsize=2)
def register():
    im, d = _canvas(300, 260)
    _R(d, (10, 120, 290, 250), (75, 85, 99), 12, 7)
    _R(d, (30, 30, 270, 130), (100, 116, 139), 12, 7)
    _R(d, (50, 50, 250, 100), (134, 239, 172), 6, 5)
    _T(d, (150, 76), "$ $ $", 34, (20, 83, 45), 0)
    for r in range(2):
        for c in range(5):
            _R(d, (40 + c * 46, 150 + r * 42, 76 + c * 46, 182 + r * 42), (226, 232, 240), 6, 3)
    return _fin(im)


@lru_cache(maxsize=4)
def freezer(broken=False):
    im, d = _canvas(520, 360)
    _R(d, (0, 80, 520, 360), (226, 232, 240), 18, 8)
    _R(d, (20, 40, 500, 110), (191, 219, 254) if not broken else (254, 202, 202), 12, 7)
    for k in range(6):
        im.alpha_composite(_veg("icecream").resize((80 * SS, 80 * SS)), ((40 + k * 75) * SS, 0))
    _T(d, (260, 220), "ICE CREAM", 64, BLUE if not broken else RED, 5)
    _E(d, (440, 290, 480, 330), (34, 197, 94) if not broken else (239, 68, 68), 4)
    return _fin(im)


@lru_cache(maxsize=2)
def blender():
    im, d = _canvas(200, 320)
    _P(d, [(40, 20), (160, 20), (145, 210), (55, 210)], (220, 240, 255), 6)
    _P(d, [(48, 110), (152, 110), (145, 208), (55, 208)], (255, 190, 210), 0)
    _R(d, (30, 0, 170, 30), (60, 60, 70), 8, 5)
    _R(d, (35, 205, 165, 315), (239, 68, 68), 14, 7)
    _E(d, (80, 240, 120, 280), (255, 255, 255), 4)
    return _fin(im)


@lru_cache(maxsize=2)
def milkshake():
    im, d = _canvas(130, 220)
    d.line((80 * SS, 0, 70 * SS, 80 * SS), fill=RED + (255,), width=10 * SS)
    _E(d, (15, 40, 115, 100), (255, 255, 255), 5)
    _P(d, [(15, 70), (115, 70), (100, 215), (30, 215)], (255, 170, 200), 6)
    _E(d, (55, 22, 85, 52), RED, 4)
    return _fin(im)


@lru_cache(maxsize=2)
def bulldozer():
    im, d = _canvas(620, 380)
    _R(d, (120, 120, 470, 280), (250, 204, 21), 14, 8)
    _R(d, (250, 30, 420, 130), (250, 204, 21), 10, 8)
    _R(d, (270, 50, 400, 120), (150, 220, 255), 6, 5)
    _P(d, [(0, 170), (120, 190), (120, 300), (10, 330)], (100, 100, 110))
    _R(d, (100, 270, 600, 370), (55, 65, 81), 50, 8)
    for x in (170, 290, 410, 530):
        _E(d, (x - 40, 280, x + 40, 360), (120, 130, 140), 5)
    return _fin(im)


@lru_cache(maxsize=2)
def megamart(built=1.0):
    im, d = _canvas(1100, 620)
    _R(d, (0, 120, 1100, 620), (30, 64, 175), 10, 9)
    _R(d, (0, 120, 1100, 220), (239, 68, 68), 10, 9)
    _T(d, (550, 172), "MEGA MART", 96, (255, 255, 255), 7)
    for i in range(6):
        _R(d, (40 + i * 175, 280, 190 + i * 175, 420), (150, 220, 255), 6, 6)
    _R(d, (430, 440, 670, 620), (148, 163, 184), 6, 7)
    d.line((550 * SS, 440 * SS, 550 * SS, 620 * SS), fill=INK, width=6 * SS)
    _T(d, (550, 60), "EVERYTHING CHEAPER!", 54, GOLD, 5)
    return _fin(im)


@lru_cache(maxsize=2)
def construction():
    im, d = _canvas(1100, 620)
    for x in range(40, 1100, 170):
        _R(d, (x, 120, x + 24, 620), (250, 140, 40), 2, 5)
    for y in range(160, 620, 140):
        _R(d, (20, y, 1080, y + 20), (250, 140, 40), 2, 5)
    _R(d, (380, 0, 720, 70), (250, 204, 21), 10, 6)
    _T(d, (550, 36), "COMING SOON: MEGA MART", 34, INK[:3], 0)
    return _fin(im)


@lru_cache(maxsize=2)
def bike():
    im, d = _canvas(420, 260)
    for x in (80, 330):
        d.ellipse(((x - 75) * SS, 110 * SS, (x + 75) * SS, 260 * SS), outline=INK, width=12 * SS)
    d.line((80 * SS, 185 * SS, 200 * SS, 185 * SS, 290 * SS, 90 * SS, 150 * SS, 90 * SS, 80 * SS, 185 * SS), fill=(34, 197, 94, 255), width=14 * SS, joint="curve")
    d.line((290 * SS, 90 * SS, 330 * SS, 185 * SS), fill=(34, 197, 94, 255), width=14 * SS)
    d.line((290 * SS, 90 * SS, 300 * SS, 40 * SS), fill=INK, width=10 * SS)
    _R(d, (300, 10, 410, 90), WOOD, 8, 6)
    im.alpha_composite(_veg("bread").resize((60 * SS, 60 * SS)), (320 * SS, 0))
    im.alpha_composite(_veg("milk").resize((50 * SS, 50 * SS)), (360 * SS, 0))
    return _fin(im)


@lru_cache(maxsize=2)
def ladder():
    im, d = _canvas(160, 520)
    for x in (20, 130):
        _R(d, (x, 0, x + 18, 520), (226, 232, 240), 4, 5)
    for y in range(40, 520, 70):
        _R(d, (20, y, 148, y + 14), (226, 232, 240), 3, 4)
    return _fin(im)


@lru_cache(maxsize=2)
def bucket():
    im, d = _canvas(140, 140)
    _P(d, [(10, 30), (130, 30), (112, 135), (28, 135)], BLUE, 6)
    d.arc((20 * SS, 0, 120 * SS, 70 * SS), 180, 360, fill=INK, width=6 * SS)
    _E(d, (10, 18, 130, 44), (147, 197, 253), 5)
    return _fin(im)


@lru_cache(maxsize=2)
def clipboard():
    im, d = _canvas(160, 210)
    _R(d, (0, 10, 160, 210), DWOOD, 10, 6)
    _R(d, (16, 30, 144, 196), (255, 255, 255), 4, 4)
    _R(d, (55, 0, 105, 26), (148, 163, 184), 5, 4)
    for k in range(4):
        d.line((30 * SS, (60 + k * 32) * SS, 130 * SS, (60 + k * 32) * SS), fill=(150, 150, 160, 255), width=4 * SS)
    return _fin(im)


@lru_cache(maxsize=4)
def robot_mouse(eyes_red=True):
    im, d = _canvas(220, 140)
    _P(d, [(20, 120), (40, 50), (120, 20), (190, 80), (200, 120)], (156, 163, 175), 6)
    _E(d, (95, 0, 140, 45), (156, 163, 175), 5)
    _E(d, (160, 55, 180, 75), (239, 68, 68) if eyes_red else INK[:3], 0)
    d.line((20 * SS, 110 * SS, 0, 60 * SS), fill=INK, width=6 * SS)
    for x in (60, 150):
        _E(d, (x - 16, 108, x + 16, 140), (60, 60, 70), 4)
    _R(d, (70, 70, 110, 90), (250, 204, 21), 4, 3)
    return _fin(im)


@lru_cache(maxsize=2)
def teddy():
    im, d = _canvas(160, 190)
    for cx in (40, 120):
        _E(d, (cx - 22, 0, cx + 22, 44), (161, 98, 7), 5)
    _E(d, (25, 10, 135, 110), (180, 115, 30), 6)
    _E(d, (20, 90, 140, 190), (180, 115, 30), 6)
    _E(d, (60, 55, 100, 90), (230, 190, 130), 4)
    for cx in (58, 102):
        _E(d, (cx - 6, 38, cx + 6, 50), INK[:3], 0)
    return _fin(im)


@lru_cache(maxsize=2)
def microphone():
    im, d = _canvas(90, 240)
    _E(d, (10, 0, 80, 70), (100, 116, 139), 6)
    _R(d, (32, 60, 58, 240), (40, 40, 50), 8, 5)
    return _fin(im)


@lru_cache(maxsize=2)
def phone():
    im, d = _canvas(130, 230)
    _R(d, (0, 0, 130, 230), (30, 30, 40), 20, 6)
    _R(d, (12, 20, 118, 190), (134, 239, 172), 8, 0)
    _T(d, (65, 70), "MAYOR", 26, (20, 83, 45), 0)
    _E(d, (40, 110, 90, 160), (34, 197, 94), 4)
    return _fin(im)


@lru_cache(maxsize=4)
def van(lights=True):
    im, d = _canvas(700, 380)
    _R(d, (0, 60, 520, 310), (255, 255, 255), 20, 8)
    _P(d, [(520, 120), (620, 120), (700, 220), (700, 310), (520, 310)], (255, 255, 255))
    _P(d, [(540, 140), (612, 140), (670, 220), (540, 220)], (150, 220, 255), 5)
    _R(d, (30, 110, 490, 200), PINK, 10, 6)
    _T(d, (260, 156), "MIA'S MARKET", 56, (255, 255, 255), 5)
    _R(d, (672, 240, 700, 270), (255, 240, 150) if lights else (120, 120, 120), 4, 4)
    for x in (130, 580):
        _E(d, (x - 60, 260, x + 60, 380), (30, 30, 40), 7)
        _E(d, (x - 24, 296, x + 24, 344), (200, 200, 210), 4)
    return _fin(im)


@lru_cache(maxsize=2)
def grumble_truck():
    im, d = _canvas(820, 420)
    _R(d, (0, 40, 600, 340), (30, 64, 175), 20, 8)
    _R(d, (0, 40, 600, 110), (239, 68, 68), 20, 8)
    _T(d, (300, 220), "MEGA MART", 80, (255, 255, 255), 6)
    _P(d, [(600, 120), (720, 120), (820, 240), (820, 340), (600, 340)], (239, 68, 68))
    _P(d, [(620, 140), (712, 140), (790, 240), (620, 240)], (150, 220, 255), 5)
    for x in (130, 460, 700):
        _E(d, (x - 66, 280, x + 66, 412), (30, 30, 40), 7)
        _E(d, (x - 26, 320, x + 26, 372), (200, 200, 210), 4)
    return _fin(im)


@lru_cache(maxsize=2)
def medal():
    im, d = _canvas(220, 320)
    _P(d, [(40, 0), (100, 0), (120, 140), (70, 140)], BLUE, 5)
    _P(d, [(120, 0), (180, 0), (150, 140), (100, 140)], RED, 5)
    _E(d, (20, 110, 200, 290), GOLD, 8)
    _E(d, (55, 145, 165, 255), (253, 224, 71), 4)
    _T(d, (110, 200), "#1", 56, (180, 120, 10), 3)
    return _fin(im)


@lru_cache(maxsize=4)
def supermarket(ribbon=True):
    im, d = _canvas(1500, 760)
    _R(d, (0, 160, 1500, 760), (255, 250, 240), 12, 9)
    _R(d, (0, 160, 1500, 260), PINK, 12, 9)
    _T(d, (750, 212), "MIA'S SUPERMARKET", 100, (255, 255, 255), 7)
    for i in range(12):
        _P(d, [(i * 125, 260), (i * 125 + 125, 260), (i * 125 + 125, 310), (i * 125 + 62, 335), (i * 125, 310)], PINK if i % 2 == 0 else (255, 255, 255), 5)
    for i in range(4):
        _R(d, (60 + i * 360 if i < 2 else 220 + i * 360, 380, 300 + i * 360 if i < 2 else 460 + i * 360, 560), (150, 220, 255), 6, 6)
    _R(d, (600, 400, 900, 760), (150, 220, 255), 6, 7)
    d.line((750 * SS, 400 * SS, 750 * SS, 760 * SS), fill=INK, width=6 * SS)
    _R(d, (680, 40, 820, 160), (255, 250, 240), 8, 7)
    im.alpha_composite(apple(40).resize((110 * SS, 120 * SS)), (695 * SS, 40 * SS))
    if ribbon:
        d.line((560 * SS, 580 * SS, 940 * SS, 580 * SS), fill=(239, 68, 68, 255), width=24 * SS)
        _P(d, [(735, 560), (765, 560), (780, 620), (750, 600), (720, 620)], RED, 4)
    return _fin(im)


@lru_cache(maxsize=2)
def cart():
    im, d = _canvas(300, 240)
    _P(d, [(20, 20), (290, 40), (260, 160), (60, 160)], (203, 213, 225), 7)
    for x in range(60, 270, 40):
        d.line((x * SS, 30 * SS, (x - 8) * SS, 160 * SS), fill=INK, width=4 * SS)
    d.line((0, 0, 20 * SS, 20 * SS), fill=INK, width=10 * SS)
    for x in (90, 240):
        _E(d, (x - 20, 190, x + 20, 230), (40, 40, 50), 5)
    return _fin(im)


@lru_cache(maxsize=2)
def balloon(col=RED):
    im, d = _canvas(110, 260)
    _E(d, (5, 0, 105, 125), col, 6)
    d.line((55 * SS, 125 * SS, 50 * SS, 260 * SS), fill=INK, width=3 * SS)
    return _fin(im)


@lru_cache(maxsize=2)
def barn():
    im, d = _canvas(520, 460)
    _P(d, [(0, 160), (260, 0), (520, 160)], (130, 40, 30))
    _R(d, (30, 150, 490, 460), (200, 40, 40), 6, 8)
    _R(d, (170, 250, 350, 460), (255, 255, 255), 4, 7)
    d.line((170 * SS, 250 * SS, 350 * SS, 460 * SS), fill=INK, width=6 * SS)
    d.line((350 * SS, 250 * SS, 170 * SS, 460 * SS), fill=INK, width=6 * SS)
    return _fin(im)
