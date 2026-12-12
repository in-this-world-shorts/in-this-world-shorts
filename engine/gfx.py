"""Drawing toolkit for the blocky-avatar Short (1080x1920)."""
import math, random
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

import os as _osz
W, H = int(_osz.environ.get("ITW_W", 1080)), int(_osz.environ.get("ITW_H", 1920))  # vertical default; ITW_W/ITW_H for 16:9
import os as _os
FONT = _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "fonts", "Anton-Regular.ttf")
INK = (27, 27, 47, 255)


# ---------------------------------------------------------------- easing
def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def prog(t, a, b):
    return clamp((t - a) / (b - a)) if b > a else float(t >= a)


def ease_out(x):
    return 1 - (1 - x) ** 3


def ease_in_out(x):
    return 3 * x * x - 2 * x * x * x


def ease_back(x, s=1.9):
    x = clamp(x)
    return 1 + (s + 1) * (x - 1) ** 3 + s * (x - 1) ** 2


def ease_bounce(x):
    x = clamp(x)
    n, d = 7.5625, 2.75
    if x < 1 / d:
        return n * x * x
    if x < 2 / d:
        x -= 1.5 / d
        return n * x * x + 0.75
    if x < 2.5 / d:
        x -= 2.25 / d
        return n * x * x + 0.9375
    x -= 2.625 / d
    return n * x * x + 0.984375


def lerp(a, b, x):
    return a + (b - a) * x


def lerpc(c1, c2, x):
    return tuple(int(lerp(a, b, x)) for a, b in zip(c1, c2))


def pop(t, t0, dur=0.28):
    """scale for a pop-in starting at t0 (0 before)."""
    if t < t0:
        return 0.0
    return ease_back(prog(t, t0, t0 + dur))


# ---------------------------------------------------------------- compositing
def paste(frame, spr, x, y, anchor="c", scale=1.0, rot=0.0, alpha=1.0):
    if spr is None or scale <= 0.01 or alpha <= 0.01:
        return
    if abs(scale - 1) > 0.01:
        spr = spr.resize((max(1, int(spr.width * scale)), max(1, int(spr.height * scale))), Image.BILINEAR)
    if abs(rot) > 0.3:
        spr = spr.rotate(rot, resample=Image.BICUBIC, expand=True)
    if alpha < 0.99:
        a = spr.getchannel("A").point(lambda v: int(v * alpha))
        spr = spr.copy()
        spr.putalpha(a)
    w, h = spr.size
    if anchor == "c":
        x0, y0 = x - w / 2, y - h / 2
    elif anchor == "b":  # bottom-centre
        x0, y0 = x - w / 2, y - h
    else:
        x0, y0 = x, y
    x0, y0 = int(round(x0)), int(round(y0))
    if x0 >= W or y0 >= H or x0 + w <= 0 or y0 + h <= 0:
        return
    cx0, cy0 = max(0, -x0), max(0, -y0)
    cx1, cy1 = min(w, W - x0), min(h, H - y0)
    if cx0 or cy0 or cx1 < w or cy1 < h:
        spr = spr.crop((cx0, cy0, cx1, cy1))
    frame.alpha_composite(spr, (x0 + cx0, y0 + cy0))


# ---------------------------------------------------------------- text
@lru_cache(maxsize=512)
def text(s, size, fill=(255, 255, 255), stroke=None, sw=None, shadow=True):
    font = ImageFont.truetype(FONT, size)
    sw = sw if sw is not None else max(4, size // 11)
    stroke = stroke or (20, 20, 35)
    bbox = font.getbbox(s, stroke_width=sw)
    pad = sw + 14
    w, h = bbox[2] - bbox[0] + pad * 2, bbox[3] - bbox[1] + pad * 2
    im = Image.new("RGBA", (w, h + 10), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    org = (pad - bbox[0], pad - bbox[1])
    if shadow:
        d.text((org[0], org[1] + max(5, size // 18)), s, font=font, fill=(0, 0, 0, 150), stroke_width=sw, stroke_fill=(0, 0, 0, 150))
    d.text(org, s, font=font, fill=fill, stroke_width=sw, stroke_fill=stroke)
    return im


def text_fit(s, size, maxw, **kw):
    im = text(s, size, **kw)
    while im.width > maxw and size > 40:
        size -= 6
        im = text(s, size, **kw)
    return im


@lru_cache(maxsize=64)
def badge(s, size=64, bg=(34, 197, 94), fg=(255, 255, 255)):
    t = text(s, size, fill=fg, sw=max(3, size // 14), shadow=False)
    w, h = t.width + 30, t.height + 6
    im = Image.new("RGBA", (w + 16, h + 22), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((8, 14, w + 8, h + 14), radius=h // 2, fill=(0, 0, 0, 110))
    d.rounded_rectangle((8, 6, w + 8, h + 6), radius=h // 2, fill=bg + (255,), outline=INK, width=6)
    d.rounded_rectangle((22, 14, w - 6, h // 2), radius=h // 4, fill=(255, 255, 255, 60))
    im.alpha_composite(t, (8 + (w - t.width) // 2, 6 + (h - t.height) // 2 + 2))
    return im


def money(v):
    return "$" + f"{int(round(v)):,}"


# ---------------------------------------------------------------- shapes
def _rot(pts, cx, cy, ang):
    a = math.radians(ang)
    ca, sa = math.cos(a), math.sin(a)
    return [(cx + (x - cx) * ca - (y - cy) * sa, cy + (x - cx) * sa + (y - cy) * ca) for x, y in pts]


@lru_cache(maxsize=64)
def coin(r=40, spin=0):
    """spin 0..11: horizontal squash for a spinning coin."""
    ss = 3
    R = r * ss
    sx = abs(math.cos(spin / 12 * math.pi))
    sx = max(sx, 0.12)
    im = Image.new("RGBA", (2 * R + 12 * ss, 2 * R + 12 * ss), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c = R + 6 * ss
    rx = R * sx
    d.ellipse((c - rx, c - R, c + rx, c + R), fill=(196, 120, 10, 255), outline=INK, width=3 * ss)
    rx2 = (R - 9 * ss) * sx
    d.ellipse((c - rx2, c - R + 9 * ss, c + rx2, c + R - 9 * ss), fill=(255, 205, 40, 255))
    if sx > 0.45:
        f = ImageFont.truetype(FONT, int(R * 1.15))
        t = Image.new("RGBA", (int(R * 1.4), int(R * 1.6)), (0, 0, 0, 0))
        ImageDraw.Draw(t).text((t.width / 2, t.height / 2), "$", font=f, fill=(214, 140, 10, 255), anchor="mm")
        t = t.resize((max(1, int(t.width * sx)), t.height), Image.BILINEAR)
        im.alpha_composite(t, (int(c - t.width / 2), int(c - t.height / 2)))
    d.ellipse((c - rx * 0.55, c - R * 0.75, c - rx * 0.2, c - R * 0.45), fill=(255, 255, 255, 140))
    return im.resize((im.width // ss, im.height // ss), Image.LANCZOS)


@lru_cache(maxsize=8)
def bill(w=120):
    h = int(w * 0.5)
    ss = 2
    im = Image.new("RGBA", ((w + 8) * ss, (h + 8) * ss), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((4 * ss, 4 * ss, (w + 4) * ss, (h + 4) * ss), radius=6 * ss, fill=(110, 200, 90, 255), outline=(30, 90, 40, 255), width=3 * ss)
    d.rectangle((12 * ss, 12 * ss, (w - 4) * ss, (h - 4) * ss), outline=(60, 140, 60, 255), width=2 * ss)
    cx, cy = (w / 2 + 4) * ss, (h / 2 + 4) * ss
    d.ellipse((cx - h * 0.32 * ss, cy - h * 0.32 * ss, cx + h * 0.32 * ss, cy + h * 0.32 * ss), fill=(160, 230, 140, 255))
    f = ImageFont.truetype(FONT, int(h * 0.55 * ss))
    d.text((cx, cy), "$", font=f, fill=(30, 110, 40, 255), anchor="mm")
    return im.resize((w + 8, h + 8), Image.LANCZOS)


@lru_cache(maxsize=16)
def rays(size=2200, n=16, col=(255, 230, 120), alpha=90):
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c = size / 2
    for i in range(n):
        a0 = i * 2 * math.pi / n
        a1 = a0 + math.pi / n
        d.polygon([(c, c), (c + c * 1.5 * math.cos(a0), c + c * 1.5 * math.sin(a0)), (c + c * 1.5 * math.cos(a1), c + c * 1.5 * math.sin(a1))], fill=col + (alpha,))
    # radial fade
    y, x = np.mgrid[0:size, 0:size]
    r = np.sqrt((x - c) ** 2 + (y - c) ** 2) / c
    a = np.array(im.getchannel("A"), dtype=np.float32) * np.clip(1.15 - r, 0, 1)
    im.putalpha(Image.fromarray(a.astype(np.uint8)))
    return im.resize((size // 2, size // 2), Image.BILINEAR)


@lru_cache(maxsize=40)
def rays_rot(step, n=16, col=(255, 230, 120), alpha=90):
    base = rays(2200, n, col, alpha)
    return base.rotate(step * (360 / n) / 30, resample=Image.BILINEAR)


def draw_rays(frame, t, cx, cy, speed=12, col=(255, 230, 120), alpha=90, scale=2.0):
    n = 16
    step = int((t * speed) / (360 / n) * 30) % 30
    r = rays_rot(step, n, col, alpha)
    paste(frame, r, cx, cy, scale=scale)


def gradient(top, bot, h=H, w=W):
    a = np.linspace(0, 1, h)[:, None, None]
    arr = (np.array(top)[None, None, :] * (1 - a) + np.array(bot)[None, None, :] * a)
    arr = np.repeat(arr, w, axis=1).astype(np.uint8)
    return Image.fromarray(arr, "RGB").convert("RGBA")


def radial_gradient(inner, outer, cx=W / 2, cy=H * 0.42):
    y, x = np.mgrid[0:H, 0:W]
    r = np.clip(np.sqrt((x - cx) ** 2 + (y - cy) ** 2) / (H * 0.75), 0, 1)[..., None]
    arr = np.array(inner)[None, None] * (1 - r) + np.array(outer)[None, None] * r
    return Image.fromarray(arr.astype(np.uint8), "RGB").convert("RGBA")


@lru_cache(maxsize=8)
def cloud(w=260, col=(255, 255, 255)):
    h = int(w * 0.45)
    im = Image.new("RGBA", (w + 20, h + 20), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    blocks = [(0.0, 0.45, 1.0, 1.0), (0.12, 0.2, 0.55, 0.75), (0.4, 0.0, 0.8, 0.7), (0.65, 0.25, 0.95, 0.8)]
    for x0, y0, x1, y1 in blocks:
        d.rounded_rectangle((10 + x0 * w, 10 + y0 * h, 10 + x1 * w, 10 + y1 * h), radius=18, fill=col + (255,))
    return im


def town(sky_top=(70, 170, 255), sky_bot=(190, 235, 255), ground=(92, 201, 70), horizon=1180, seed=3, sun=True, buildings=True, night=0.0):
    rnd = random.Random(seed)
    im = gradient(sky_top, sky_bot)
    d = ImageDraw.Draw(im)
    if sun and night < 0.5:
        d.ellipse((800, 180, 980, 360), fill=(255, 236, 120, 255), outline=(255, 200, 60, 255), width=10)
    for cx, cy, w in [(170, 300, 260), (620, 220, 200), (900, 520, 220), (330, 620, 170)]:
        im.alpha_composite(cloud(w, (255, 255, 255) if night < 0.5 else (120, 130, 170)), (cx - w // 2, cy))
    if buildings:
        x = -40
        pal = [(255, 107, 107), (255, 179, 71), (99, 179, 237), (167, 139, 250), (52, 211, 153), (244, 114, 182), (250, 204, 21)]
        while x < W + 40:
            bw = rnd.randint(130, 220)
            bh = rnd.randint(170, 330)
            col = pal[rnd.randrange(len(pal))]
            if night:
                col = lerpc(col, (40, 40, 80), night * 0.6)
            y0 = horizon - bh
            d.rectangle((x, y0, x + bw, horizon), fill=col + (255,), outline=INK, width=6)
            # roof
            if rnd.random() < 0.5:
                d.polygon([(x - 10, y0), (x + bw / 2, y0 - 70), (x + bw + 10, y0)], fill=lerpc(col, (60, 40, 40), 0.35) + (255,), outline=INK, width=6)
            else:
                d.rectangle((x - 8, y0 - 20, x + bw + 8, y0), fill=lerpc(col, (40, 40, 40), 0.3) + (255,), outline=INK, width=6)
            for wy in range(y0 + 30, horizon - 50, 70):
                for wx in range(x + 22, x + bw - 40, 52):
                    lit = night > 0.3 and rnd.random() < 0.7
                    d.rectangle((wx, wy, wx + 30, wy + 36), fill=(255, 230, 120, 255) if lit else (200, 235, 255, 255), outline=INK, width=4)
            x += bw + rnd.randint(6, 30)
    # ground with mowing stripes
    g2 = lerpc(ground, (255, 255, 255), 0.12)
    d.rectangle((0, horizon, W, H), fill=ground + (255,))
    for i, y in enumerate(range(horizon, H, 90)):
        if i % 2:
            d.rectangle((0, y, W, y + 90), fill=g2 + (255,))
    d.line((0, horizon, W, horizon), fill=INK, width=6)
    return im


# ---------------------------------------------------------------- avatar
SKIN = [(255, 212, 59), (241, 194, 150), (198, 134, 66), (141, 85, 36), (255, 224, 189)]


def _arm_poly(px, py, w, L, ang):
    pts = [(px - w / 2, py), (px + w / 2, py), (px + w / 2, py + L), (px - w / 2, py + L)]
    return _rot(pts, px, py, ang)


@lru_cache(maxsize=600)
def _avatar(skin, shirt, pants, face, acc, aL, aR, legs, hair, scale_q):
    """Returns (RGBA sprite, meta). Unit canvas 520x720, feet at (260,570)."""
    ss = 2
    k = ss
    im = Image.new("RGBA", (520 * k, 720 * k), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    ow = 6 * k

    def R(x0, y0, x1, y1, fill, r=10):
        d.rounded_rectangle((x0 * k, y0 * k, x1 * k, y1 * k), radius=r * k, fill=fill + (255,), outline=INK, width=ow)

    def P(pts, fill):
        d.polygon([(x * k, y * k) for x, y in pts], fill=fill + (255,), outline=INK)
        d.line([(x * k, y * k) for x, y in pts + [pts[0]]], fill=INK, width=ow, joint="curve")

    # shadow
    d.ellipse((150 * k, 555 * k, 370 * k, 590 * k), fill=(0, 0, 0, 60))
    # legs
    la, ra = legs, -legs
    P(_arm_poly(219, 382, 76, 185, la), pants)
    P(_arm_poly(301, 382, 76, 185, ra), pants)
    # shoes
    for lx, ang in ((219, la), (301, ra)):
        fx, fy = _rot([(lx, 567)], lx, 382, ang)[0]
        d.rounded_rectangle(((fx - 40) * k, (fy - 22) * k, (fx + 40) * k, (fy + 4) * k), radius=8 * k, fill=(40, 40, 55, 255))
    # torso
    R(172, 200, 348, 392, shirt, 12)
    if "suit" in acc:
        P([(214, 204), (260, 300), (306, 204)], (255, 255, 255))
        P([(252, 214), (268, 214), (274, 300), (260, 318), (246, 300)], (220, 38, 38))
    if "chain" in acc:
        for i in range(11):
            a = math.pi * (0.15 + 0.7 * i / 10)
            cx, cy = 260 - 62 * math.cos(a), 205 + 60 * math.sin(a)
            d.ellipse(((cx - 9) * k, (cy - 9) * k, (cx + 9) * k, (cy + 9) * k), fill=(255, 200, 40, 255), outline=(150, 90, 0, 255), width=2 * k)
        d.ellipse((238 * k, 255 * k, 282 * k, 299 * k), fill=(255, 200, 40, 255), outline=INK, width=4 * k)
        f = ImageFont.truetype(FONT, 34 * k)
        d.text((260 * k, 277 * k), "$", font=f, fill=(170, 100, 0, 255), anchor="mm")
    if "apron" in acc:
        R(196, 250, 324, 392, (255, 255, 255), 10)
        d.rounded_rectangle((236 * k, 300 * k, 284 * k, 336 * k), radius=8 * k, fill=(250, 204, 21, 255), outline=INK, width=4 * k)
    if "stripe" in acc:
        d.rectangle((175 * k, 300 * k, 345 * k, 330 * k), fill=lerpc(shirt, (255, 255, 255), 0.5) + (255,))
    # arms (shoulder pivots)
    meta = {}
    for side, ang in (("L", aL), ("R", aR)):
        px = 136 if side == "L" else 384
        a = ang if side == "L" else -ang
        pts = _arm_poly(px, 210, 66, 178, a)
        P(pts[:2] + [pts[2], pts[3]], shirt)
        # hand (skin block at end)
        hp = _arm_poly(px, 210 + 128, 62, 50, 0)
        hp = _rot(hp, px, 210, a)
        P(hp, skin)
        hx, hy = _rot([(px, 210 + 170)], px, 210, a)[0]
        meta["hand" + side] = (hx, hy)
    # head
    R(182, 52, 338, 206, skin, 30)
    if hair:
        hc, style = hair
        d.rounded_rectangle((180 * k, 42 * k, 340 * k, 92 * k), radius=26 * k, fill=hc + (255,), outline=INK, width=ow)
        d.rectangle((188 * k, 78 * k, 332 * k, 96 * k), fill=hc + (255,))
        if style == "long":
            for x0 in (174, 316):
                d.rounded_rectangle((x0 * k, 60 * k, (x0 + 30) * k, 230 * k), radius=12 * k, fill=hc + (255,), outline=INK, width=ow)
    # face
    def eye(x, y):
        d.ellipse(((x - 11) * k, (y - 16) * k, (x + 11) * k, (y + 16) * k), fill=INK)
        d.ellipse(((x - 4) * k, (y - 11) * k, (x + 3) * k, (y - 3) * k), fill=(255, 255, 255, 255))

    ex, ey = (228, 292), 122
    if face in ("laugh", "happy"):
        for x in ex:
            d.arc(((x - 16) * k, (ey - 10) * k, (x + 16) * k, (ey + 16) * k), 200, 340, fill=INK, width=7 * k)
    elif face == "dead":
        for x in ex:
            d.line(((x - 12) * k, (ey - 12) * k, (x + 12) * k, (ey + 12) * k), fill=INK, width=7 * k)
            d.line(((x + 12) * k, (ey - 12) * k, (x - 12) * k, (ey + 12) * k), fill=INK, width=7 * k)
    else:
        for x in ex:
            eye(x, ey)
    if face == "sad":
        d.line((210 * k, 102 * k, 242 * k, 90 * k), fill=INK, width=7 * k)
        d.line((278 * k, 90 * k, 310 * k, 102 * k), fill=INK, width=7 * k)
    if face in ("smile",):
        d.arc((225 * k, 130 * k, 295 * k, 182 * k), 20, 160, fill=INK, width=8 * k)
    elif face in ("grin", "laugh", "happy"):
        d.chord((222 * k, 128 * k, 298 * k, 192 * k), 0, 180, fill=INK)
        d.chord((240 * k, 165 * k, 280 * k, 192 * k), 0, 180, fill=(239, 68, 68, 255))
        d.rectangle((230 * k, 158 * k, 290 * k, 166 * k), fill=(255, 255, 255, 255))
    elif face == "sad":
        d.arc((232 * k, 162 * k, 288 * k, 200 * k), 205, 335, fill=INK, width=8 * k)
    elif face == "shock":
        d.ellipse((244 * k, 150 * k, 276 * k, 190 * k), fill=INK)
    elif face == "flat":
        d.line((238 * k, 170 * k, 282 * k, 170 * k), fill=INK, width=8 * k)
    elif face == "dead":
        d.arc((232 * k, 165 * k, 288 * k, 200 * k), 205, 335, fill=INK, width=8 * k)
    if face in ("sad", "shock"):
        pass
    if "shades" in acc:
        for x0 in (204, 266):
            d.rounded_rectangle((x0 * k, 104 * k, (x0 + 50) * k, 140 * k), radius=10 * k, fill=(20, 20, 30, 255))
            d.line(((x0 + 10) * k, 130 * k, (x0 + 26) * k, 112 * k), fill=(255, 255, 255, 170), width=5 * k)
        d.line((252 * k, 114 * k, 268 * k, 114 * k), fill=(20, 20, 30, 255), width=6 * k)
    if "crown" in acc:
        P([(200, 62), (200, 6), (230, 34), (260, -4 + 10), (290, 34), (320, 6), (320, 62)], (255, 200, 40))
        for gx, gc in ((230, (239, 68, 68)), (260, (59, 130, 246)), (290, (34, 197, 94))):
            d.ellipse(((gx - 8) * k, 40 * k, (gx + 8) * k, 56 * k), fill=gc + (255,), outline=INK, width=3 * k)
    if "chefhat" in acc:
        R(196, 40, 324, 74, (255, 255, 255), 8)
        for cx, cy, r in ((218, 22, 22), (260, 22, 24), (302, 22, 22)):
            d.ellipse(((cx - r) * k, (cy - r + 2) * k, (cx + r) * k, (cy + r) * k), fill=(255, 255, 255, 255), outline=INK, width=ow)
        d.rectangle((202 * k, 24 * k, 318 * k, 44 * k), fill=(255, 255, 255, 255))
    if "cap" in acc:
        P([(178, 74), (180, 36), (340, 36), (342, 74)], (239, 68, 68))
        P([(300, 66), (380, 66), (380, 80), (300, 80)], (200, 40, 40))
    if "tear" in acc:
        d.ellipse((290 * k, 140 * k, 308 * k, 166 * k), fill=(96, 190, 255, 255), outline=INK, width=3 * k)
    if "blush" in acc:
        for x in (208, 312):
            d.ellipse(((x - 14) * k, 150 * k, (x + 14) * k, 166 * k), fill=(255, 120, 140, 150))
    out = im.resize((int(520 * scale_q), int(720 * scale_q)), Image.LANCZOS)
    meta = {kk: (v[0] * scale_q, v[1] * scale_q) for kk, v in meta.items()}
    meta["feet"] = (260 * scale_q, 570 * scale_q)
    return out, meta


def avatar(frame, x, feet_y, scale=0.6, skin=SKIN[0], shirt=(59, 130, 246), pants=(30, 64, 175), face="smile", acc=(), aL=8, aR=8, legs=0, hair=None, rot=0.0, alpha=1.0, gray=False, sq=1.0):
    """Draw avatar with feet at (x, feet_y). Returns dict of world-space hand points."""
    sq_scale = round(scale * 50) / 50
    spr, meta = _avatar(tuple(skin), tuple(shirt), tuple(pants), face, tuple(sorted(acc)), int(round(aL / 4) * 4), int(round(aR / 4) * 4), int(round(legs / 4) * 4), hair, sq_scale)
    if gray:
        g = spr.convert("LA").convert("RGBA")
        g.putalpha(spr.getchannel("A"))
        spr = g
    if abs(sq - 1) > 0.01:  # squash & stretch
        spr = spr.resize((int(spr.width / sq ** 0.5), int(spr.height * sq)), Image.BILINEAR)
    fx, fy = meta["feet"]
    fx, fy = fx * spr.width / (520 * sq_scale), fy * spr.height / (720 * sq_scale)
    x0, y0 = x - fx, feet_y - fy
    if abs(rot) > 0.3 or alpha < 0.99:
        # rotate around feet: paste via helper using bottom anchor approximation
        paste(frame, spr, x, feet_y + (spr.height - fy), anchor="b", rot=rot, alpha=alpha)
    else:
        paste(frame, spr, x0, y0, anchor="tl")
    out = {}
    for kk in ("handL", "handR"):
        hx, hy = meta[kk]
        out[kk] = (x0 + hx * spr.width / (520 * sq_scale), y0 + hy * spr.height / (720 * sq_scale))
    out["head"] = (x, y0 + 130 * sq_scale * spr.height / (720 * sq_scale))
    out["top"] = (x, y0 + 30 * sq_scale)
    return out


# ---------------------------------------------------------------- props
def particles(frame, t, n, seed, sprite_fn, area=(0, -200, W, H), speed=(500, 900), spin=True):
    rnd = random.Random(seed)
    x0, y0, x1, y1 = area
    for i in range(n):
        sx = rnd.uniform(x0, x1)
        sp = rnd.uniform(*speed)
        ph = rnd.uniform(0, 1)
        sway = rnd.uniform(20, 60)
        span = (y1 - y0) + 300
        y = y0 - 150 + ((ph * span + t * sp) % span)
        x = sx + math.sin(t * 2 + i) * sway
        spr = sprite_fn(i, t, rnd)
        paste(frame, spr, x, y, rot=(t * 120 + i * 37) % 360 if spin == "rot" else 0)


def confetti(frame, t, n=70, seed=5):
    rnd = random.Random(seed)
    d = ImageDraw.Draw(frame)
    cols = [(239, 68, 68), (250, 204, 21), (59, 130, 246), (34, 197, 94), (236, 72, 153), (168, 85, 247)]
    for i in range(n):
        sx = rnd.uniform(0, W)
        sp = rnd.uniform(250, 520)
        ph = rnd.uniform(0, 1)
        y = -40 + ((ph * (H + 80) + t * sp) % (H + 80))
        x = sx + math.sin(t * 3 + i) * 40
        a = t * 5 + i
        w, h = 22, 12 * abs(math.cos(a)) + 3
        c = cols[i % len(cols)]
        pts = _rot([(x - w / 2, y - h / 2), (x + w / 2, y - h / 2), (x + w / 2, y + h / 2), (x - w / 2, y + h / 2)], x, y, a * 40)
        d.polygon(pts, fill=c + (255,))


def flash(frame, a, col=(255, 255, 255)):
    if a <= 0:
        return
    ov = Image.new("RGBA", (W, H), col + (int(255 * clamp(a)),))
    frame.alpha_composite(ov)


def vignette_spot(cx, cy, r, strength=0.7):
    y, x = np.mgrid[0:H, 0:W]
    dist = np.sqrt((x - cx) ** 2 + (y - cy) ** 2)
    a = np.clip((dist - r) / 260, 0, 1) * 255 * strength
    im = Image.new("RGBA", (W, H), (10, 10, 25, 0))
    im.putalpha(Image.fromarray(a.astype(np.uint8)))
    return im


def sparkle(frame, x, y, s, col=(255, 255, 210)):
    if s <= 0.05:
        return
    d = ImageDraw.Draw(frame)
    pts = []
    for i in range(8):
        r = s if i % 2 == 0 else s * 0.28
        a = i * math.pi / 4
        pts.append((x + r * math.cos(a), y + r * math.sin(a)))
    d.polygon(pts, fill=col + (255,))


def red_x(frame, x, y, s, w=26):
    if s <= 0.02:
        return
    d = ImageDraw.Draw(frame)
    L = 90 * s
    for dx in (1, -1):
        d.line((x - L, y - L * dx, x + L, y + L * dx), fill=INK, width=int((w + 14) * s))
    for dx in (1, -1):
        d.line((x - L, y - L * dx, x + L, y + L * dx), fill=(239, 68, 68, 255), width=int(w * s))
