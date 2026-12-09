import math
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont
from gfx import INK, FONT, lerpc, _rot, W, H

SS = 2


def _canvas(w, h):
    im = Image.new("RGBA", (w * SS, h * SS), (0, 0, 0, 0))
    return im, ImageDraw.Draw(im)


def _fin(im):
    return im.resize((im.width // SS, im.height // SS), Image.LANCZOS)


def _R(d, box, fill, r=10, ow=6):
    d.rounded_rectangle(tuple(v * SS for v in box), radius=r * SS, fill=fill + (255,), outline=INK, width=ow * SS)


def _P(d, pts, fill, ow=6):
    p = [(x * SS, y * SS) for x, y in pts]
    d.polygon(p, fill=fill + (255,))
    d.line(p + [p[0]], fill=INK, width=ow * SS, joint="curve")


def _T(d, xy, s, size, fill=(255, 255, 255), sw=4):
    f = ImageFont.truetype(FONT, size * SS)
    d.text((xy[0] * SS, xy[1] * SS), s, font=f, fill=fill + (255,), anchor="mm", stroke_width=sw * SS, stroke_fill=INK)


@lru_cache(maxsize=2)
def mansion():
    im, d = _canvas(420, 360)
    _P(d, [(20, 140), (210, 20), (400, 140)], (250, 190, 30))
    _R(d, (40, 135, 380, 350), (255, 248, 230), 6)
    for x in (70, 150, 250, 330):
        _R(d, (x - 10, 140, x + 10, 350), (240, 230, 210), 2, 4)
    _R(d, (180, 250, 240, 350), (160, 90, 40), 6)
    for x in (100, 290):
        for y in (170, 260):
            _R(d, (x, y, x + 50, y + 50), (120, 200, 255), 4, 5)
    d.ellipse((190 * SS, 60 * SS, 230 * SS, 100 * SS), fill=(255, 255, 255, 255), outline=INK, width=4 * SS)
    _T(d, (210, 81), "$", 30, (250, 170, 0), 2)
    return _fin(im)


@lru_cache(maxsize=4)
def car(body=(239, 68, 68), sporty=True):
    im, d = _canvas(440, 200)
    if sporty:
        _P(d, [(20, 150), (30, 100), (140, 90), (200, 40), (320, 40), (380, 95), (425, 110), (430, 150)], body)
        _P(d, [(215, 52), (310, 52), (355, 92), (175, 92)], (150, 220, 255), 5)
    else:
        _R(d, (20, 80, 420, 160), body, 14)
        _R(d, (90, 30, 330, 92), body, 14)
        _R(d, (115, 44, 205, 90), (150, 220, 255), 6, 5)
        _R(d, (220, 44, 305, 90), (150, 220, 255), 6, 5)
    for x in (100, 340):
        d.ellipse(((x - 38) * SS, 112 * SS, (x + 38) * SS, 188 * SS), fill=(30, 30, 40, 255), outline=INK, width=5 * SS)
        d.ellipse(((x - 16) * SS, 134 * SS, (x + 16) * SS, 166 * SS), fill=(200, 200, 210, 255))
    d.ellipse((400 * SS, 112 * SS, 428 * SS, 132 * SS), fill=(255, 240, 150, 255), outline=INK, width=3 * SS)
    return _fin(im)


@lru_cache(maxsize=2)
def burger(w=260):
    im, d = _canvas(w, int(w * 0.8))
    s = w / 260
    _P(d, [(20 * s, 100 * s), (40 * s, 30 * s), (130 * s, 8 * s), (220 * s, 30 * s), (240 * s, 100 * s)], (232, 160, 60))
    for i in range(6):
        x = (60 + i * 28) * s
        d.ellipse(((x - 4) * SS, (40 + (i % 2) * 14) * s * SS, (x + 4) * SS, (50 + (i % 2) * 14) * s * SS), fill=(255, 245, 210, 255))
    _R(d, (14 * s, 98 * s, 246 * s, 118 * s), (60, 190, 80), 8, 5)
    _R(d, (24 * s, 112 * s, 236 * s, 140 * s), (250, 200, 40), 6, 5)
    _R(d, (18 * s, 134 * s, 242 * s, 166 * s), (120, 60, 30), 10, 5)
    _R(d, (24 * s, 162 * s, 236 * s, 200 * s), (232, 160, 60), 14, 5)
    return _fin(im)


@lru_cache(maxsize=2)
def stand_front(kind="burger"):
    """counter + awning, 480 wide. Returns (awning_sprite, counter_sprite)."""
    aw, d = _canvas(500, 150)
    stripes = [(239, 68, 68), (255, 255, 255)] if kind == "burger" else [(250, 204, 21), (255, 255, 255)]
    for i in range(10):
        _P(d, [(10 + i * 48, 20), (58 + i * 48, 20), (58 + i * 48, 110), (34 + i * 48, 135), (10 + i * 48, 110)], stripes[i % 2], 5)
    ct, d2 = _canvas(500, 330)
    _R(d2, (20, 10, 480, 320), (170, 110, 60) if kind == "burger" else (250, 230, 140), 8)
    _R(d2, (0, 0, 500, 40), (130, 80, 40) if kind == "burger" else (230, 190, 60), 8)
    label = "BURGERS" if kind == "burger" else "LEMONADE"
    _T(d2, (250, 175), label, 92 if kind == "burger" else 80, (255, 220, 60) if kind == "burger" else (255, 255, 255), 6)
    return _fin(aw), _fin(ct)


@lru_cache(maxsize=2)
def house_icon():
    im, d = _canvas(220, 200)
    _P(d, [(10, 95), (110, 10), (210, 95)], (239, 68, 68))
    _R(d, (35, 90, 185, 190), (255, 230, 180), 4)
    _R(d, (90, 125, 130, 190), (150, 90, 40), 4, 5)
    return _fin(im)


@lru_cache(maxsize=2)
def crown_sprite():
    im, d = _canvas(140, 90)
    _P(d, [(10, 80), (10, 10), (40, 40), (70, 6), (100, 40), (130, 10), (130, 80)], (255, 200, 40))
    for gx, gc in ((40, (239, 68, 68)), (70, (59, 130, 246)), (100, (34, 197, 94))):
        d.ellipse(((gx - 8) * SS, 54 * SS, (gx + 8) * SS, 70 * SS), fill=gc + (255,), outline=INK, width=3 * SS)
    return _fin(im)


@lru_cache(maxsize=2)
def shades_sprite():
    im, d = _canvas(130, 50)
    for x0 in (6, 70):
        d.rounded_rectangle((x0 * SS, 8 * SS, (x0 + 52) * SS, 44 * SS), radius=10 * SS, fill=(20, 20, 30, 255))
    d.line((58 * SS, 18 * SS, 70 * SS, 18 * SS), fill=(20, 20, 30, 255), width=6 * SS)
    return _fin(im)


@lru_cache(maxsize=2)
def bulb():
    im, d = _canvas(150, 190)
    d.ellipse((20 * SS, 10 * SS, 130 * SS, 120 * SS), fill=(255, 235, 80, 255), outline=INK, width=6 * SS)
    _R(d, (50, 112, 100, 160), (180, 180, 190), 6, 5)
    d.ellipse((45 * SS, 30 * SS, 75 * SS, 60 * SS), fill=(255, 255, 255, 200))
    return _fin(im)


@lru_cache(maxsize=2)
def cup():
    im, d = _canvas(80, 110)
    _P(d, [(10, 20), (70, 20), (62, 105), (18, 105)], (255, 240, 120), 5)
    d.ellipse((30 * SS, 2 * SS, 52 * SS, 24 * SS), fill=(250, 220, 60, 255), outline=INK, width=4 * SS)
    return _fin(im)


@lru_cache(maxsize=4)
def bubble(s, size=90, fill=(255, 255, 255), tcol=(239, 68, 68), tail="l"):
    f = ImageFont.truetype(FONT, size)
    bb = f.getbbox(s)
    w, h = bb[2] - bb[0] + 70, bb[3] - bb[1] + 50
    im, d = _canvas(w + 20, h + 60)
    _R(d, (10, 10, w + 10, h + 10), fill, 30)
    tx = 50 if tail == "l" else w - 30
    _P(d, [(tx - 20, h + 2), (tx + 20, h + 2), (tx - (10 if tail == "l" else -40), h + 50)], fill)
    d.rectangle(((tx - 16) * SS, (h - 4) * SS, (tx + 16) * SS, (h + 6) * SS), fill=fill + (255,))
    _T(d, (10 + w / 2, 10 + h / 2), s, size, tcol, 4)
    return _fin(im)


def broom(d, hx, hy, ang):
    """handle from hand pointing down at angle ang (deg from vertical)."""
    a = math.radians(ang)
    ex, ey = hx + 260 * math.sin(a), hy + 260 * math.cos(a)
    sx, sy = hx - 60 * math.sin(a), hy - 60 * math.cos(a)
    d.line((sx, sy, ex, ey), fill=INK, width=20)
    d.line((sx, sy, ex, ey), fill=(160, 100, 50, 255), width=12)
    pts = _rot([(ex - 45, ey), (ex + 45, ey), (ex + 60, ey + 80), (ex - 60, ey + 80)], ex, ey, -ang)
    d.polygon(pts, fill=(240, 200, 90, 255), outline=INK)
    d.line(pts + [pts[0]], fill=INK, width=6)
    return ex, ey + 70


def wrench(d, hx, hy, ang):
    a = math.radians(ang)
    ex, ey = hx + 120 * math.sin(a), hy - 120 * math.cos(a)
    d.line((hx, hy, ex, ey), fill=INK, width=26)
    d.line((hx, hy, ex, ey), fill=(190, 195, 205, 255), width=16)
    d.ellipse((ex - 26, ey - 26, ex + 26, ey + 26), fill=(190, 195, 205, 255), outline=INK, width=6)
    d.ellipse((ex - 9, ey - 9, ex + 9, ey + 9), fill=(255, 255, 255, 0))
    return ex, ey


def clock(frame, cx, cy, r, t):
    d = ImageDraw.Draw(frame)
    d.ellipse((cx - r - 14, cy - r - 14, cx + r + 14, cy + r + 14), fill=(250, 204, 21, 255), outline=INK, width=10)
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(255, 255, 255, 255), outline=INK, width=6)
    for i in range(12):
        a = i * math.pi / 6
        d.line((cx + (r - 34) * math.cos(a), cy + (r - 34) * math.sin(a), cx + (r - 12) * math.cos(a), cy + (r - 12) * math.sin(a)), fill=INK, width=10)
    for L, speed, wdt in ((r * 0.55, 1.5, 18), (r * 0.8, 18, 12)):
        a = t * speed * 2 * math.pi - math.pi / 2
        d.line((cx, cy, cx + L * math.cos(a), cy + L * math.sin(a)), fill=INK, width=wdt)
    d.ellipse((cx - 18, cy - 18, cx + 18, cy + 18), fill=(239, 68, 68, 255), outline=INK, width=5)
