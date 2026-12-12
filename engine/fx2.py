import os, sys, math, random
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gfx import (text, text_fit, badge, coin, sparkle, confetti, flash, paste, pop, prog, ease_out, ease_back, ease_in_out,
                 lerp, lerpc, clamp, gradient, cloud, draw_rays, FONT, INK)

import os as _osz
W, H = int(_osz.environ.get("ITW_W", 1080)), int(_osz.environ.get("ITW_H", 1920))  # vertical default; ITW_W/ITW_H for 16:9
POP = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts", "Poppins-Bold.ttf")


@lru_cache(maxsize=24)
def glow(r, col):
    s = r * 2
    y, x = np.mgrid[0:s, 0:s]
    d = np.sqrt((x - r) ** 2 + (y - r) ** 2) / r
    a = np.clip(1 - d, 0, 1) ** 1.25 * 235
    im = np.zeros((s, s, 4), np.uint8)
    im[..., 0], im[..., 1], im[..., 2] = col
    im[..., 3] = a.astype(np.uint8)
    return Image.fromarray(im, "RGBA")


def aura(frame, x, y, r, col, t, strength=1.0):
    r = int(max(8, min(900, r)))
    rq = int(round(r / 10) * 10) or 10
    k = 1 + 0.08 * math.sin(t * 8)
    paste(frame, glow(rq, col), x, y, scale=k * r / rq, alpha=0.85 * strength)


RAINBOW = [(239, 68, 68), (249, 115, 22), (250, 204, 21), (34, 197, 94), (59, 130, 246), (168, 85, 247)]


def rainbow_aura(frame, x, y, r, t):
    col = RAINBOW[int(t * 8) % 6]
    col2 = RAINBOW[(int(t * 8) + 3) % 6]
    aura(frame, x, y, r * 1.15, col2, t, 0.7)
    aura(frame, x, y, r, col, t, 1.0)


def fire(frame, x, y, s, t, seed=0):
    """flames rising from (x,y); s = pixel scale."""
    if s < 2:
        return
    d = ImageDraw.Draw(frame)
    rnd = random.Random(seed)
    for i in range(14):
        ph = (t * 2.6 + rnd.random()) % 1
        r = s * (0.55 - 0.45 * ph) * rnd.uniform(0.7, 1.2)
        fx = x + rnd.uniform(-0.35, 0.35) * s + math.sin(t * 9 + i) * s * 0.12
        fy = y - ph * s * 1.8
        col = lerpc((255, 240, 120), (239, 68, 68), ph)
        if r > 1:
            d.ellipse((fx - r, fy - r, fx + r, fy + r), fill=col + (int(255 * (1 - ph * 0.6)),))


def fire_blast(frame, x0, y0, x1, y1, t, s):
    d = ImageDraw.Draw(frame)
    rnd = random.Random(3)
    for i in range(18):
        ph = (t * 3 + i / 18) % 1
        px, py = lerp(x0, x1, ph), lerp(y0, y1, ph) + math.sin(t * 12 + i) * s * 0.2
        r = s * (0.25 + 0.6 * ph) * rnd.uniform(0.7, 1.1)
        col = lerpc((255, 245, 150), (239, 68, 68), ph)
        d.ellipse((px - r, py - r, px + r, py + r), fill=col + (int(240 * (1 - ph * 0.8)),))


def speed_lines(frame, x, y, s, direction=-1, t=0, col=(255, 255, 255), n=7):
    d = ImageDraw.Draw(frame)
    rnd = random.Random(int(t * 20))
    for i in range(n):
        yy = y + rnd.uniform(-1.6, 1.6) * s
        L = rnd.uniform(1.5, 4) * s
        x0 = x + direction * rnd.uniform(0.6, 1.4) * s
        d.line((x0, yy, x0 + direction * L, yy), fill=col + (220,), width=max(3, int(s * 0.12)))


def lightning(frame, x0, y0, x1, y1, t, col=(255, 255, 140), w=8, seed=0):
    rnd = random.Random(int(t * 24) + seed)
    pts = [(x0, y0)]
    n = 7
    for i in range(1, n):
        f = i / n
        pts.append((lerp(x0, x1, f) + rnd.uniform(-1, 1) * 40, lerp(y0, y1, f) + rnd.uniform(-1, 1) * 40))
    pts.append((x1, y1))
    d = ImageDraw.Draw(frame)
    d.line(pts, fill=(255, 255, 255, 120), width=w * 3, joint="curve")
    d.line(pts, fill=col + (255,), width=w, joint="curve")


def ring2d(frame, x, y, r, w, col, a):
    if a <= 0.02 or r < 2:
        return
    d = ImageDraw.Draw(frame)
    d.ellipse((x - r, y - r, x + r, y + r), outline=col + (int(255 * a),), width=max(2, int(w)))


def beam(frame, x, y_bottom, y_top, w, col, a):
    if a <= 0.02:
        return
    h = int(max(4, y_bottom - y_top))
    w = int(max(4, w))
    g = np.zeros((h, w, 4), np.uint8)
    xx = np.linspace(-1, 1, w)[None, :]
    yy = np.linspace(0, 1, h)[:, None]
    alpha = (1 - np.abs(xx) ** 2) * (0.35 + 0.65 * yy) * 200 * a
    g[..., 0], g[..., 1], g[..., 2] = col
    g[..., 3] = np.clip(alpha, 0, 255).astype(np.uint8)
    paste(frame, Image.fromarray(g, "RGBA"), x - w / 2, y_top, anchor="tl")


@lru_cache(maxsize=64)
def name_tag(s):
    return text(s, 40, fill=(255, 255, 255), sw=4, shadow=False)


@lru_cache(maxsize=64)
def chat_bubble(s, size=46):
    f = ImageFont.truetype(POP, size)
    bb = f.getbbox(s)
    w, h = bb[2] - bb[0] + 48, bb[3] - bb[1] + 34
    im = Image.new("RGBA", (w + 8, h + 30), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((4, 4, w + 4, h + 4), radius=18, fill=(255, 255, 255, 245), outline=(40, 40, 60, 255), width=3)
    cx = (w + 8) / 2
    d.polygon([(cx - 14, h + 2), (cx + 14, h + 2), (cx, h + 24)], fill=(255, 255, 255, 245))
    d.line([(cx - 14, h + 4), (cx, h + 24), (cx + 14, h + 4)], fill=(40, 40, 60, 255), width=3)
    d.text((4 + w / 2, 4 + h / 2), s, font=f, fill=(25, 25, 40), anchor="mm")
    return im


@lru_cache(maxsize=16)
def toast(s, sub=None, col=(59, 130, 246)):
    t1 = text(s, 76, fill=(255, 255, 255), sw=6, shadow=False)
    t2 = text(sub, 54, fill=(255, 230, 90), sw=5, shadow=False) if sub else None
    w = max(t1.width, t2.width if t2 else 0) + 80
    h = t1.height + (t2.height - 10 if t2 else 0) + 30
    im = Image.new("RGBA", (w + 12, h + 16), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((6, 10, w + 6, h + 10), radius=30, fill=(0, 0, 0, 90))
    d.rounded_rectangle((6, 4, w + 6, h + 4), radius=30, fill=col + (240,), outline=(20, 20, 35, 255), width=7)
    im.alpha_composite(t1, (6 + (w - t1.width) // 2, 14))
    if t2:
        im.alpha_composite(t2, (6 + (w - t2.width) // 2, 14 + t1.height - 16))
    return im


def player_list(frame, rows, x=30, y=120, alpha=1.0, highlight=None):
    """rows: list of (name, power, color)."""
    f1 = ImageFont.truetype(POP, 30)
    f2 = ImageFont.truetype(POP, 26)
    w, rh = 360, 46
    h = 56 + rh * len(rows)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h - 1), radius=16, fill=(15, 18, 35, 185))
    d.text((18, 12), "PLAYERS", font=f1, fill=(255, 255, 255))
    d.text((w - 18, 14), "POWER", font=f2, fill=(180, 190, 210), anchor="ra")
    for i, (nm, pw, col) in enumerate(rows):
        yy = 56 + i * rh
        if highlight == i:
            d.rounded_rectangle((6, yy - 2, w - 6, yy + rh - 6), radius=10, fill=(250, 204, 21, 90))
        d.rectangle((18, yy + 8, 40, yy + 30), fill=col + (255,))
        d.text((52, yy + 3), nm, font=f2, fill=(255, 255, 255))
        d.text((w - 18, yy + 3), pw, font=f2, fill=(255, 230, 120) if pw != "NONE" else (255, 120, 120), anchor="ra")
    paste(frame, im, x, y, anchor="tl", alpha=alpha)


def bubble_at(frame, s, x, y, sc=1.0, size=46):
    paste(frame, chat_bubble(s, size), x, y, anchor="b", scale=sc)


def dust(frame, x, y, s, p):
    if not 0 < p < 1:
        return
    d = ImageDraw.Draw(frame)
    for i in range(8):
        a = i * math.pi / 4
        r = s * (0.3 + 1.2 * p)
        px, py = x + math.cos(a) * r * 1.6, y + math.sin(a) * r * 0.35
        rr = s * 0.35 * (1 - p)
        d.ellipse((px - rr, py - rr, px + rr, py + rr), fill=(235, 230, 215, int(220 * (1 - p))))


def stars_spin(frame, x, y, t, r=70):
    for i in range(4):
        a = t * 7 + i * math.pi / 2
        sparkle(frame, x + r * math.cos(a), y + r * 0.35 * math.sin(a), 24, (255, 230, 60))
