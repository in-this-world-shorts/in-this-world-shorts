"""Cartoon props for the restaurant series (2D, thick ink outlines)."""
import math
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont
from gfx import INK, FONT, lerpc, W, H

SS = 2
GOLD = (250, 204, 21)
RED = (239, 68, 68)
CARD = (205, 150, 90)
CAKE = (236, 170, 80)


def _canvas(w, h):
    im = Image.new("RGBA", (w * SS, h * SS), (0, 0, 0, 0))
    return im, ImageDraw.Draw(im)


def _fin(im):
    return im.resize((im.width // SS, im.height // SS), Image.LANCZOS)


def _R(d, box, fill, r=10, ow=6):
    d.rounded_rectangle(tuple(v * SS for v in box), radius=r * SS, fill=fill + (255,), outline=INK, width=ow * SS)


def _E(d, box, fill, ow=6):
    d.ellipse(tuple(v * SS for v in box), fill=fill + (255,), outline=INK, width=ow * SS)


def _P(d, pts, fill, ow=6):
    p = [(x * SS, y * SS) for x, y in pts]
    d.polygon(p, fill=fill + (255,))
    d.line(p + [p[0]], fill=INK, width=ow * SS, joint="curve")


def _T(d, xy, s, size, fill=(255, 255, 255), sw=4, rot=None):
    f = ImageFont.truetype(FONT, size * SS)
    d.text((xy[0] * SS, xy[1] * SS), s, font=f, fill=fill + (255,), anchor="mm", stroke_width=sw * SS, stroke_fill=INK)


@lru_cache(maxsize=4)
def box_stand(sign=True):
    im, d = _canvas(460, 330)
    _P(d, [(30, 70), (430, 70), (420, 320), (40, 320)], CARD)
    _P(d, [(30, 70), (0, 20), (200, 20), (230, 70)], lerpc(CARD, (255, 255, 255), 0.2), 5)
    _P(d, [(230, 70), (260, 20), (460, 20), (430, 70)], lerpc(CARD, (0, 0, 0), 0.12), 5)
    d.line((230 * SS, 72 * SS, 230 * SS, 318 * SS), fill=INK, width=4 * SS)
    if sign:
        _P(d, [(70, 130), (390, 115), (395, 245), (75, 255)], (255, 250, 235), 5)
        _T(d, (232, 185), "PANCAKES", 70, (239, 68, 68), 3)
        for x, y in ((80, 122), (380, 112)):
            d.rectangle(((x - 18) * SS, (y - 6) * SS, (x + 18) * SS, (y + 6) * SS), fill=(200, 200, 200, 230))
    return _fin(im)


@lru_cache(maxsize=4)
def pancake(w=160):
    h = int(w * 0.32)
    im, d = _canvas(w + 12, h + 12)
    _E(d, (6, 6, w + 6, h + 6), CAKE, 5)
    d.ellipse((w * 0.25 * SS, 12 * SS, w * 0.8 * SS, h * 0.55 * SS), fill=(250, 200, 120, 255))
    return _fin(im)


@lru_cache(maxsize=4)
def stack(n=4, w=200, butter=True):
    hh = 36
    im, d = _canvas(w + 30, n * hh + 120)
    base = n * hh + 100
    _E(d, (0, base - 30, w + 30, base + 16), (240, 240, 245), 5)
    for i in range(n):
        y = base - 16 - i * hh
        _E(d, (14, y - 40, w + 16, y), CAKE, 5)
    top = base - 16 - (n - 1) * hh - 40
    # syrup + butter
    _P(d, [(40, top + 12), (w - 10, top + 10), (w - 20, top + 34), (w * 0.6, top + 30), (w * 0.55, top + 60), (w * 0.45, top + 30), (50, top + 32)], (160, 80, 20), 4)
    if butter:
        _R(d, (w / 2 - 22, top - 14, w / 2 + 30, top + 18), (255, 230, 110), 6, 4)
    return _fin(im)


@lru_cache(maxsize=4)
def pan(cake=True):
    im, d = _canvas(420, 140)
    _R(d, (250, 52, 415, 80), (60, 45, 40), 12)
    _P(d, [(10, 40), (260, 40), (240, 110), (30, 110)], (70, 75, 85))
    d.line((24 * SS, 50 * SS, 246 * SS, 50 * SS), fill=(140, 145, 160, 255), width=5 * SS)
    if cake:
        _E(d, (40, 18, 230, 58), CAKE, 5)
    return _fin(im)


@lru_cache(maxsize=4)
def pigeon(flap=0):
    im, d = _canvas(220, 170)
    _E(d, (50, 60, 180, 140), (150, 160, 180))
    _E(d, (140, 40, 200, 100), (130, 140, 165))
    _P(d, [(196, 66), (218, 74), (196, 82)], (250, 180, 40), 4)
    d.ellipse((168 * SS, 58 * SS, 182 * SS, 72 * SS), fill=INK)
    d.ellipse((172 * SS, 60 * SS, 177 * SS, 65 * SS), fill=(255, 255, 255, 255))
    _P(d, [(50, 90), (8, 70), (20, 110)], (110, 120, 140), 5)
    if flap == 0:
        _P(d, [(90, 90), (150, 92), (70, 10)], (120, 130, 155), 5)
    else:
        _P(d, [(90, 90), (150, 92), (80, 160)], (120, 130, 155), 5)
    for x in (100, 130):
        d.line((x * SS, 138 * SS, x * SS, 160 * SS), fill=(250, 150, 40, 255), width=5 * SS)
    return _fin(im)


@lru_cache(maxsize=2)
def table():
    im, d = _canvas(420, 260)
    _R(d, (0, 0, 420, 50), (255, 255, 255), 10)
    for i in range(6):
        d.rectangle(((10 + i * 70) * SS, 8 * SS, (45 + i * 70) * SS, 42 * SS), fill=(239, 68, 68, 255))
    _R(d, (30, 46, 60, 255), (150, 90, 50), 4)
    _R(d, (360, 46, 390, 255), (150, 90, 50), 4)
    return _fin(im)


@lru_cache(maxsize=2)
def stove():
    im, d = _canvas(340, 300)
    _R(d, (0, 40, 340, 300), (226, 232, 240), 14)
    _R(d, (30, 120, 310, 270), (60, 70, 85), 10)
    _R(d, (50, 140, 290, 250), (150, 200, 230), 8, 4)
    for x in (85, 255):
        _E(d, (x - 50, 20, x + 50, 60), (50, 50, 60), 5)
    for x in (40, 90, 250, 300):
        _E(d, (x - 12, 78, x + 12, 102), RED, 4)
    return _fin(im)


@lru_cache(maxsize=2)
def big_sign():
    im, d = _canvas(820, 250)
    for x in (120, 700):
        _R(d, (x - 14, 150, x + 14, 250), (120, 80, 50), 4)
    _R(d, (0, 0, 820, 175), (236, 72, 153), 30, 8)
    _R(d, (18, 18, 802, 157), (255, 120, 180), 22, 4)
    _T(d, (410, 88), "SUNNY PANCAKES", 104, GOLD, 7)
    for i in range(14):
        x = 40 + i * 57
        _E(d, (x - 10, 160, x + 10, 180), (255, 240, 140), 3)
    return _fin(im)


@lru_cache(maxsize=2)
def mega_truck():
    im, d = _canvas(1000, 560)
    _R(d, (0, 60, 720, 470), (220, 38, 38), 24, 8)
    _R(d, (20, 80, 700, 150), GOLD, 16, 5)
    _T(d, (360, 116), "MEGA BURGER", 70, (220, 38, 38), 5)
    # big burger logo
    _E(d, (240, 170, 480, 290), (232, 160, 60))
    _R(d, (230, 280, 490, 310), (60, 190, 80), 10, 5)
    _R(d, (236, 304, 484, 340), (120, 60, 30), 12, 5)
    _R(d, (240, 334, 480, 380), (232, 160, 60), 16, 5)
    # cab
    _P(d, [(720, 170), (880, 170), (990, 300), (990, 470), (720, 470)], (200, 30, 30))
    _P(d, [(745, 195), (870, 195), (950, 300), (745, 300)], (150, 220, 255), 5)
    _R(d, (960, 380, 998, 410), (255, 240, 150), 6, 4)
    for x in (160, 560, 840):
        _E(d, (x - 70, 400, x + 70, 540), (30, 30, 40), 6)
        _E(d, (x - 28, 442, x + 28, 498), (200, 200, 210), 4)
    return _fin(im)


@lru_cache(maxsize=2)
def food_truck():
    im, d = _canvas(640, 400)
    _R(d, (0, 30, 470, 320), (250, 204, 21), 24, 8)
    _R(d, (40, 90, 330, 210), (150, 220, 255), 10, 5)
    for i in range(7):
        _P(d, [(30 + i * 46, 70), (76 + i * 46, 70), (76 + i * 46, 110), (53 + i * 46, 125), (30 + i * 46, 110)], (236, 72, 153) if i % 2 == 0 else (255, 255, 255), 4)
    _T(d, (235, 260), "SUNNY PANCAKES", 44, (236, 72, 153), 4)
    _P(d, [(470, 120), (570, 120), (636, 220), (636, 320), (470, 320)], (245, 180, 10))
    _P(d, [(490, 140), (562, 140), (610, 220), (490, 220)], (150, 220, 255), 5)
    for x in (110, 520):
        _E(d, (x - 50, 270, x + 50, 370), (30, 30, 40), 6)
        _E(d, (x - 20, 300, x + 20, 340), (200, 200, 210), 4)
    # pancake on roof
    _E(d, (150, -10, 330, 40), CAKE, 5)
    return _fin(im)


@lru_cache(maxsize=2)
def recipe():
    im, d = _canvas(260, 300)
    _P(d, [(20, 20), (240, 10), (250, 280), (14, 290)], (255, 246, 220), 6)
    _T(d, (130, 60), "SECRET", 40, RED, 3)
    _T(d, (130, 108), "RECIPE", 40, RED, 3)
    for y in (160, 195, 230, 262):
        d.line((44 * SS, y * SS, 216 * SS, (y - 4) * SS), fill=(120, 110, 100, 255), width=6 * SS)
    _E(d, (180, 230, 236, 286), RED, 4)
    return _fin(im)


@lru_cache(maxsize=4)
def choice_card(letter, title1, title2, col):
    im, d = _canvas(500, 820)
    _R(d, (10, 20, 490, 810), (0, 0, 0), 40, 0)
    _R(d, (0, 0, 480, 790), col, 40, 10)
    _R(d, (24, 24, 456, 766), lerpc(col, (255, 255, 255), 0.25), 30, 0)
    _E(d, (170, 30, 310, 170), (255, 255, 255), 8)
    _T(d, (240, 100), letter, 110, col, 6)
    _T(d, (240, 640, ), title1, 66, (255, 255, 255), 6)
    _T(d, (240, 716), title2, 66, GOLD, 6)
    return _fin(im)


@lru_cache(maxsize=2)
def sub_button():
    im, d = _canvas(640, 170)
    _R(d, (8, 16, 632, 166), (0, 0, 0), 80, 0)
    _R(d, (0, 0, 624, 150), RED, 75, 8)
    _T(d, (312, 77), "SUBSCRIBE", 92, (255, 255, 255), 6)
    return _fin(im)


@lru_cache(maxsize=2)
def bell():
    im, d = _canvas(160, 170)
    _P(d, [(80, 10), (130, 50), (140, 120), (155, 135), (5, 135), (20, 120), (30, 50)], GOLD)
    _E(d, (60, 128, 100, 166), GOLD, 5)
    return _fin(im)


# ---------------------------------------------------------------- Part 2 props
@lru_cache(maxsize=2)
def camp_stove():
    im, d = _canvas(360, 260)
    _R(d, (10, 90, 350, 250), (34, 139, 84), 18)
    _R(d, (30, 110, 330, 150), (22, 101, 52), 10, 4)
    _R(d, (0, 60, 360, 100), (90, 95, 110), 10, 5)
    for x in (100, 260):
        _E(d, (x - 60, 40, x + 60, 80), (50, 50, 60), 5)
    _R(d, (140, 170, 220, 235), (250, 204, 21), 10, 4)
    _T(d, (180, 203), "GAS", 34, (34, 139, 84), 2)
    for x in (40, 320):
        _R(d, (x - 12, 240, x + 12, 260), (60, 60, 70), 4, 3)
    return _fin(im)


@lru_cache(maxsize=2)
def bulb():
    im, d = _canvas(200, 280)
    _E(d, (10, 0, 190, 180), (255, 236, 120), 7)
    d.arc((60 * SS, 60 * SS, 140 * SS, 140 * SS), 200, 340, fill=(250, 170, 40, 255), width=7 * SS)
    _R(d, (60, 170, 140, 210), (180, 185, 200), 6, 5)
    _R(d, (66, 206, 134, 240), (150, 155, 170), 6, 5)
    _R(d, (80, 236, 120, 270), (90, 95, 110), 8, 5)
    return _fin(im)


@lru_cache(maxsize=2)
def plate():
    im, d = _canvas(180, 50)
    _E(d, (0, 0, 180, 46), (245, 245, 250), 5)
    _E(d, (36, 8, 144, 34), (230, 230, 238), 3)
    return _fin(im)


@lru_cache(maxsize=2)
def letter(open_=False):
    if open_:
        im, d = _canvas(560, 420)
        _R(d, (0, 0, 560, 420), (255, 246, 210), 16, 7)
        _R(d, (16, 16, 544, 404), (255, 236, 160), 12, 3)
        _T(d, (280, 95), "BIG FOOD", 72, RED, 5)
        _T(d, (280, 180), "FESTIVAL", 72, RED, 5)
        _T(d, (280, 270), "THIS WEEKEND!", 46, (37, 99, 235), 4)
        for x in (150, 410):
            _P(d, [(x, 315), (x + 16, 345), (x + 50, 350), (x + 24, 372), (x + 32, 405), (x, 388), (x - 32, 405), (x - 24, 372), (x - 50, 350), (x - 16, 345)], GOLD, 3)
        return _fin(im)
    im, d = _canvas(360, 240)
    _R(d, (0, 0, 360, 240), (250, 204, 21), 14, 7)
    d.line((6 * SS, 8 * SS, 180 * SS, 130 * SS, 354 * SS, 8 * SS), fill=INK, width=6 * SS, joint="curve")
    _E(d, (150, 100, 210, 160), RED, 5)
    return _fin(im)


@lru_cache(maxsize=2)
def door():
    im, d = _canvas(420, 760)
    _R(d, (0, 0, 420, 760), (120, 72, 40), 10, 8)
    for y0 in (40, 400):
        _R(d, (50, y0, 370, y0 + 300), (140, 88, 50), 10, 5)
    _E(d, (320, 380, 360, 420), GOLD, 5)
    _R(d, (90, 700, 330, 716), (40, 30, 30), 4, 3)
    return _fin(im)


@lru_cache(maxsize=2)
def trophy():
    im, d = _canvas(300, 360)
    _P(d, [(60, 20), (240, 20), (220, 160), (180, 200), (120, 200), (80, 160)], GOLD)
    d.arc((0 * SS, 40 * SS, 100 * SS, 150 * SS), 90, 270, fill=INK, width=14 * SS)
    d.arc((200 * SS, 40 * SS, 300 * SS, 150 * SS), 270, 90, fill=INK, width=14 * SS)
    _R(d, (130, 196, 170, 270), GOLD, 4, 5)
    _R(d, (70, 266, 230, 340), (120, 72, 40), 10, 6)
    _R(d, (100, 286, 200, 320), GOLD, 6, 4)
    _P(d, [(150, 50), (165, 85), (200, 88), (172, 110), (182, 145), (150, 125), (118, 145), (128, 110), (100, 88), (135, 85)], (255, 250, 220), 4)
    return _fin(im)


@lru_cache(maxsize=2)
def shop():
    im, d = _canvas(460, 420)
    _P(d, [(0, 120), (230, 10), (460, 120)], (236, 72, 153))
    _R(d, (30, 120, 430, 410), (255, 240, 220), 10)
    for i in range(8):
        _P(d, [(30 + i * 50, 120), (80 + i * 50, 120), (80 + i * 50, 160), (55 + i * 50, 175), (30 + i * 50, 160)], (236, 72, 153) if i % 2 == 0 else (255, 255, 255), 4)
    _R(d, (60, 200, 220, 330), (150, 220, 255), 8, 5)
    _R(d, (260, 200, 400, 410), (150, 90, 50), 8, 5)
    _E(d, (370, 300, 390, 320), GOLD, 3)
    _T(d, (140, 370), "OPEN", 44, (34, 197, 94), 4)
    return _fin(im)
