"""Shared kit for In This World episodes: timing, synced captions, cast, world, cameras, auras."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import json, math, random
import numpy as np
from PIL import Image, ImageDraw
from engine3d import *
from fx2 import *

FPS = 30
T = {}


def load_timing(path):
    T.clear()
    T.update(json.load(open(path)))

def build(SPEC):
    """SPEC: [(shot_name, [(line_id, gap_before_s)], tail_s)] -> shots with exact line times."""
    out, t0 = [], 0.0
    for name, items, post in SPEC:
        t, lines = 0.0, {}
        for lid, gap in items:
            t += gap
            lines[lid] = (t, T[lid]["dur"])
            t += T[lid]["dur"]
        dur = round((t + post) * FPS) / FPS
        out.append(dict(name=name, start=t0, dur=dur, lines=lines))
        t0 += dur
    return out




def wt(S, lid, needle, which=0, end=False):
    st = S["lines"][lid][0]
    hits = [(a, b) for w, a, b in T[lid]["words"] if needle.lower() in w.lower()]
    a, b = hits[min(which, len(hits) - 1)]
    return st + (b if end else a)


def ls(S, lid):
    return S["lines"][lid][0]


def le(S, lid):
    return S["lines"][lid][0] + S["lines"][lid][1]


# ---------------------------------------------------------------- synced subtitles
def subtitles(frame, S, t, y=470):
    for lid, (st, dur) in S["lines"].items():
        words = T[lid]["words"]
        if not (st + words[0][1] - 0.05 <= t < st + dur + 0.3):
            continue
        chunks, cur = [], []
        for i, (w, a, b) in enumerate(words):
            cur.append(i)
            if len(cur) == 3 or w[-1] in ".,!?" or (len(cur) == 2 and len(w) > 7):
                chunks.append(cur)
                cur = []
        if cur:
            chunks.append(cur)
        tl = t - st
        ci = 0
        for k, ch in enumerate(chunks):
            if tl >= words[ch[0]][1] - 0.03:
                ci = k
        ch = chunks[ci]
        cur_w = ch[0]
        for i in ch:
            if tl >= words[i][1] - 0.03:
                cur_w = i
        size = 116
        while True:
            sprs = [text(words[i][0].upper().rstrip(","), size, fill=(250, 204, 21) if i == cur_w else (255, 255, 255)) for i in ch]
            tw = sum(s.width for s in sprs) - 28 * (len(sprs) - 1)
            if tw < 1000 or size < 60:
                break
            size -= 8
        c0 = words[ch[0]][1]
        sc = 0.78 + 0.22 * ease_back(prog(tl, c0 - 0.03, c0 + 0.13))
        x = W / 2 - tw * sc / 2
        for i, s in zip(ch, sprs):
            bump = 1.0 + (0.1 * (1 - prog(tl, words[i][1], words[i][1] + 0.12)) if i == cur_w else 0)
            paste(frame, s, x + s.width * sc / 2, y, scale=sc * bump)
            x += (s.width - 28) * sc
        return


# ---------------------------------------------------------------- cast
CAST = {
    "zoomy": dict(skin=(241, 194, 150), shirt=(37, 99, 235), pants=(30, 58, 138), hair=(250, 204, 21)),
    "sky": dict(skin=(198, 134, 66), shirt=(168, 85, 247), pants=(88, 28, 135), hair=(35, 25, 20), cape=(239, 68, 68)),
    "blaze": dict(skin=(255, 224, 189), shirt=(249, 115, 22), pants=(124, 45, 18), visor=(20, 20, 30)),
    "titan": dict(skin=(141, 85, 36), shirt=(34, 197, 94), pants=(20, 83, 45), cap=(22, 101, 52)),
    "noob": dict(skin=(255, 214, 160), shirt=(156, 163, 175), pants=(75, 85, 99)),
}
AURA = {"zoomy": (96, 165, 250), "sky": (192, 132, 252), "blaze": (251, 146, 60), "titan": (74, 222, 128)}
NAMES = {"zoomy": "Zoomy", "sky": "SkyKid", "blaze": "Blaze", "titan": "Titan", "noob": "Noob"}
PADS = {"zoomy": -9, "sky": -3, "blaze": 3, "titan": 9, "noob": 15}


def person(sc, who, pos, **kw):
    p = dict(CAST[who])
    p.update(kw)
    return character(sc, pos, **p)


# ---------------------------------------------------------------- world
_rnd = random.Random(4)
TREES = [(_rnd.uniform(-95, 115), _rnd.uniform(-90, -22)) for _ in range(34)]
BUILD = [(-80, -110, 10, 22, (239, 68, 68)), (-40, -120, 12, 30, (59, 130, 246)), (10, -125, 14, 18, (250, 204, 21)), (55, -115, 10, 34, (168, 85, 247)), (100, -110, 12, 24, (236, 72, 153))]
OBBY = [(60, 3.0, 0, 3.0, (226, 232, 240)), (68, 3.0, 0, 2.2, (239, 68, 68)), (75, 4.2, 0, 2.0, (250, 204, 21)), (82, 5.4, 0, 2.0, (34, 197, 94)), (89, 6.6, 0, 2.0, (59, 130, 246))]
TOWER_X, TOWER_Z, TOWER_H = -60, 0, 36


def world(sc, near=None, pads=True, obby=True, tower=True, glowpad=None):
    cp = sc.cam.pos
    for x, z in TREES:
        if abs(x - cp[0]) > 140:
            continue
        sc.box((x, 2, z), (0.7, 2, 0.7), col=(133, 77, 14))
        sc.box((x, 5.5, z), (2.6, 2.2, 2.6), col=(34, 160, 70))
    for x, z, w, h, col in BUILD:
        sc.box((x, h / 2, z), (w / 2, h / 2, w / 2), col=col)
    if pads:
        for who, x in PADS.items():
            sc.box((x, 0.15, 0), (2.2, 0.15, 2.2), col=(226, 232, 240))
            col = AURA.get(who, (200, 200, 200))
            sc.box((x, 0.32, 0), (1.4, 0.03, 1.4), col=col, emissive=True, outline=False)
    if obby:
        for x, top, z, hw, col in OBBY:
            sc.box((x, top - 0.5, z), (hw, 0.5, hw), col=col)
            if x == 60:
                sc.box((x, (top - 1) / 2, z), (hw * 0.8, (top - 1) / 2, hw * 0.8), col=(148, 163, 184))
    if tower:
        cols = [(148, 163, 184), (100, 116, 139), (148, 163, 184), (100, 116, 139)]
        seg = TOWER_H / 4
        for i in range(4):
            sc.box((TOWER_X, seg * i + seg / 2, TOWER_Z), (4, seg / 2, 4), col=cols[i])
        sc.box((TOWER_X, TOWER_H + 0.3, TOWER_Z), (4.6, 0.3, 4.6), col=(250, 204, 21))


def sc_aura(sc, P, r_units, col, t, rainbow=False, strength=1.0):
    cam = sc.cam
    pc = cam.cam(P)
    if pc[2] < NEAR:
        return
    sp = cam.proj_c(pc)
    r = cam.f / pc[2] * r_units

    def fn(img, d):
        cols = [RAINBOW[int(t * 8) % 6], RAINBOW[(int(t * 8) + 3) % 6]] if rainbow else [col]
        for i, c in enumerate(cols[::-1]):
            rr = min(1700.0, r * (1.15 if (rainbow and i == 0) else 1.0) * (1 + 0.08 * math.sin(t * 8)))
            rq = int(min(400, max(20, round(rr / 40) * 40)))
            g = glow(rq, c)
            k = rr / rq
            g = g.resize((max(2, int(g.width * k)), max(2, int(g.height * k))), Image.BILINEAR)
            if strength < 1:
                a = g.getchannel("A").point(lambda v: int(v * strength))
                g.putalpha(a)
            x0, y0 = int(sp[0] - g.width / 2), int(sp[1] - g.height / 2)
            cx0, cy0 = max(0, -x0), max(0, -y0)
            cx1, cy1 = min(g.width, img.width - x0), min(g.height, img.height - y0)
            if cx1 > cx0 and cy1 > cy0:
                img.alpha_composite(g.crop((cx0, cy0, cx1, cy1)), (x0 + cx0, y0 + cy0))

    sc.flats.append(fn)


SKY_CACHE = {}


def sky(kind="day"):
    if kind not in SKY_CACHE:
        if kind == "day":
            im = gradient((70, 160, 255), (200, 236, 255), h=RH, w=RW)
            cc = (255, 255, 255)
        elif kind == "dim":
            im = gradient((60, 80, 130), (140, 160, 200), h=RH, w=RW)
            cc = (150, 160, 190)
        else:  # epic / epic_rays
            im = gradient((120, 60, 220), (255, 170, 90), h=RH, w=RW)
            cc = (255, 220, 240)
            if kind == "epic_rays":
                ov = Image.new("RGBA", (RW, RH), (0, 0, 0, 0))
                dd = ImageDraw.Draw(ov)
                cx, cy = RW / 2, RH * 0.4
                for i in range(16):
                    a0 = i * 2 * math.pi / 16
                    a1 = a0 + math.pi / 16
                    dd.polygon([(cx, cy), (cx + 5000 * math.cos(a0), cy + 5000 * math.sin(a0)), (cx + 5000 * math.cos(a1), cy + 5000 * math.sin(a1))], fill=(255, 240, 200, 55))
                im.alpha_composite(ov)
        for cx, cy, w in [(300, 380, 520), (1500, 250, 440), (1900, 900, 420), (500, 1200, 380), (1200, 700, 360)]:
            im.alpha_composite(cloud(w, cc), (cx - w // 2, cy))
        SKY_CACHE[kind] = im
    return SKY_CACHE[kind]


def camkf(t, keys):
    """keys: [(t, pos, target, fov)] eased."""
    if t <= keys[0][0]:
        k = keys[0]
        return Cam(k[1], k[2], k[3])
    for a, b in zip(keys, keys[1:]):
        if t <= b[0]:
            f = ease_in_out(prog(t, a[0], b[0]))
            pos = [lerp(x, y, f) for x, y in zip(a[1], b[1])]
            tgt = [lerp(x, y, f) for x, y in zip(a[2], b[2])]
            return Cam(pos, tgt, lerp(a[3], b[3], f))
    k = keys[-1]
    return Cam(k[1], k[2], k[3])


def shaken(cam_args, amt, fi):
    r = random.Random(fi)
    return [c + r.uniform(-amt, amt) for c in cam_args]


def scr(cam, P):
    s = cam.screen(P)
    return s


def tag(frame, cam, info, who, extra_y=0):
    s = cam.screen(info["top"] + np.array([0, 0.9 + extra_y, 0]))
    if s and 0 < s[0] < W and 0 < s[1] < H:
        sz = clamp(cam.px_per_unit(s[2]) / 22, 0.45, 1.3)
        paste(frame, name_tag(NAMES[who]), s[0], s[1], scale=sz)


def finish(sc, skyk="day", ground=(96, 190, 80)):
    img = sc.render(sky(skyk), ground_col=ground)
    return img.resize((W, H), Image.LANCZOS)


def idle(t, ph=0):
    b = math.sin(t * 3 + ph)
    return dict(armL=(0.05 * b, 0.08), armR=(-0.05 * b, 0.08))


def run_pose(t, speed=12, amp=0.9):
    s = math.sin(t * speed)
    return dict(armL=(amp * s, 0.1), armR=(-amp * s, 0.1), legL=-amp * s, legR=amp * s)




_VIG = {}


def vignette(strength):
    """dark edges overlay (RGBA, output size)."""
    if strength not in _VIG:
        y, x = np.mgrid[0:H, 0:W]
        d = np.sqrt(((x - W / 2) / (W * 0.62)) ** 2 + ((y - H * 0.58) / (H * 0.55)) ** 2)
        a = np.clip(d - 0.55, 0, 1) * 255 * strength * 1.6
        im = Image.new("RGBA", (W, H), (5, 5, 20, 0))
        im.putalpha(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)))
        _VIG[strength] = im
    return _VIG[strength]
