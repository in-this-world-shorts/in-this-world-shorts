import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "engine"))
MODELS = os.path.expanduser("~/models")
from kit import *
import kit

kit.load_timing(HERE + "/vo/timing.json")

SPEC = [
    ("intro", [("L0", 0.5)], 1.0),
    ("hatch", [("L1", 0.3)], 0.6),
    ("dragons", [("L1b", 0.2), ("L1c", 0.3)], 0.8),
    ("noob", [("L2", 0.6), ("L2b", 0.3)], 0.6),
    ("care", [("L3", 0.3), ("L3b", 0.3)], 0.8),
    ("laugh", [("L4", 0.2)], 1.0),
    ("hug", [("L5", 0.4), ("L5b", 0.3)], 0.6),
    ("glow", [("L6", 0.3), ("L6b", 0.2)], 0.8),
    ("reveal", [("L7", 0.2), ("L7b", 0.3)], 0.6),
    ("ride", [("L8", 0.3)], 1.0),
    ("outro", [("L9", 0.3)], 1.3),
]

SHOTS = build(SPEC)
TOTAL = sum(s["dur"] for s in SHOTS)

# ----------------------------------------------------------------- dragons & eggs
DRAG = {
    "zoomy": dict(col=(96, 165, 250), col2=(250, 204, 21), s=0.85),
    "blaze": dict(col=(249, 115, 22), col2=(127, 29, 29), s=0.85),
    "sky": dict(col=(192, 132, 252), col2=(88, 28, 135), s=0.85),
    "titan": dict(col=(34, 197, 94), col2=(20, 83, 45), s=2.3),
}
DNAME = {"zoomy": "LIGHTNING", "blaze": "FIRE", "sky": "CLOUD", "titan": "GIANT", "noob": "RAINBOW"}


def shake(f, fi, amt=14):
    r = random.Random(fi)
    return f.transform(f.size, Image.AFFINE, (1, 0, r.uniform(-amt, amt), 0, 1, r.uniform(-amt, amt)), resample=Image.BILINEAR)


def dragon(sc, pos, yaw=0.0, s=1.0, col=(96, 165, 250), col2=(250, 204, 21), flap=0.3, expr="grin", t=0.0, rainbow=False, ground=0.0, pitch=0.0, walk=0.0):
    p = np.asarray(pos, float)
    Rc = Ry(yaw) @ Rx(pitch)

    def W_(v):
        return p + Rc @ (np.asarray(v, float) * s)

    rc = lambda i: RAINBOW[i % 6]
    # legs
    for i, (sx, sz) in enumerate(((-0.8, 1.0), (0.8, 1.0), (-0.8, -1.0), (0.8, -1.0))):
        Rl = Rx(math.sin(walk + i * math.pi) * 0.5) if walk else np.eye(3)
        piv = np.array([sx, 1.2, sz])
        sc.box(W_(piv + Rl @ np.array([0, -0.6, 0])), np.array([0.36, 0.6, 0.36]) * s, Rc @ Rl, rc(i + 2) if rainbow else col)
    body = (250, 250, 255) if rainbow else col
    sc.box(W_((0, 2.0, 0)), np.array([1.15, 0.85, 1.6]) * s, Rc, body)
    sc.box(W_((0, 3.1, 1.45)), np.array([0.5, 0.75, 0.5]) * s, Rc, rc(4) if rainbow else col)
    sc.box(W_((0, 4.1, 1.75)), np.array([0.85, 0.75, 0.8]) * s, Rc, body, decal=make_decal(sc.cam, expr))
    for sx in (-0.5, 0.5):
        sc.box(W_((sx, 5.05, 1.5)), np.array([0.14, 0.32, 0.14]) * s, Rc, (250, 204, 21) if rainbow else col2)
    for i, z in enumerate((0.9, 0.0, -0.9)):
        sc.box(W_((0, 2.95, z)), np.array([0.12, 0.22, 0.26]) * s, Rc, rc(i) if rainbow else col2)
    # wings
    for side in (-1, 1):
        piv = np.array([1.05 * side, 2.6, 0.0])
        Ra = Rz(side * flap)
        for k in range(3 if rainbow else 1):
            if rainbow:
                c = piv + Ra @ np.array([side * 1.6, 0.0, 0.6 - k * 0.6])
                sc.box(W_(c), np.array([1.6, 0.07, 0.3]) * s, Rc @ Ra, rc(k * 2 + (side > 0)))
            else:
                c = piv + Ra @ np.array([side * 1.6, 0.0, 0.0])
                sc.box(W_(c), np.array([1.6, 0.07, 0.9]) * s, Rc @ Ra, col2)
        tip = piv + Ra @ np.array([side * 3.2, 0, 0])
        Ra2 = Ra @ Rz(-side * 0.5 * flap)
        sc.box(W_(tip + Ra2 @ np.array([side * 0.8, 0, -0.2])), np.array([0.8, 0.07, 0.6]) * s, Rc @ Ra2, rc(5) if rainbow else col)
    # tail
    wag = math.sin(t * 4)
    for i, (z, y, hh, c2) in enumerate(((-1.9, 1.7, (0.5, 0.45, 0.55), False), (-3.0, 1.45, (0.38, 0.35, 0.55), False), (-3.85, 1.5, (0.45, 0.45, 0.25), True))):
        x = wag * 0.25 * (i + 1)
        cc = rc(i + 1) if rainbow else (col2 if c2 else col)
        sc.box(W_((x, y, z)), np.array(hh) * s, Rc, cc)
    hgt = max(0.0, p[1] - ground)
    sc.shadow(p[0], p[2], 2.2 * s * max(0.5, 1 - hgt / 30), y=ground, alpha=int(60 * max(0.3, 1 - hgt / 25)))
    return dict(head=W_((0, 4.1, 1.75)), mouth=W_((0, 3.75, 2.6)), top=W_((0, 5.4, 1.5)), chest=W_((0, 2.4, 0.3)),
                seat=W_((0, 2.85, -0.3)), wingL=W_((-3.5, 2.6 + 2.5 * math.sin(flap), 0)), wingR=W_((3.5, 2.6 + 2.5 * math.sin(flap), 0)))


def egg(sc, pos, s=1.0, col=(255, 250, 235), spot=(96, 165, 250), crack=0.0, tilt=0.0):
    p = np.asarray(pos, float)
    Rb = Rz(tilt)

    def W_(v, R=Rb):
        return p + R @ (np.asarray(v, float) * s)

    sc.box(W_((0, 0.55, 0)), np.array([0.75, 0.55, 0.75]) * s, Rb, col)
    sc.box(W_((-0.3, 0.6, 0.76)), np.array([0.2, 0.2, 0.02]) * s, Rb, spot, outline=False)
    sc.box(W_((0.4, 0.35, 0.76)), np.array([0.14, 0.14, 0.02]) * s, Rb, spot, outline=False)
    lift = np.array([0.8 * crack, 2.2 * crack, 0.4 * crack])
    Rt = Rb @ Rz(-1.2 * crack)
    base = np.array([0, 1.1, 0])
    sc.box(W_(base + lift) + Rt @ (np.array([0, 0.4, 0]) * s), np.array([0.85, 0.4, 0.85]) * s, Rt, col)
    sc.box(W_(base + lift) + Rt @ (np.array([0.3, 0.45, 0.86]) * s), np.array([0.18, 0.18, 0.02]) * s, Rt, spot, outline=False)
    sc.box(W_(base + lift) + Rt @ (np.array([0, 1.05, 0]) * s), np.array([0.6, 0.28, 0.6]) * s, Rt, col)
    sc.shadow(p[0], p[2], 1.0 * s, alpha=55)
    return dict(c=W_((0, 1.1, 0)), top=W_((0, 2.2, 0)))


def rider(sc, who, seat, yaw, s=1.0, **kw):
    """Sit a character on a dragon seat point."""
    pos = np.array(seat, float) - np.array([0, 2.0 * s, 0])
    kw.setdefault("legL", 1.3)
    kw.setdefault("legR", 1.3)
    return person(sc, who, pos, yaw=yaw, s=s, ground=0.0, **kw)


def ice_blast(frame, x0, y0, x1, y1, t, s):
    d = ImageDraw.Draw(frame)
    rnd = random.Random(5)
    for i in range(18):
        ph = (t * 3 + i / 18) % 1
        px, py = lerp(x0, x1, ph), lerp(y0, y1, ph) + math.sin(t * 12 + i) * s * 0.2
        r = s * (0.2 + 0.5 * ph) * rnd.uniform(0.7, 1.1)
        col = lerpc((240, 252, 255), (96, 165, 250), ph)
        d.ellipse((px - r, py - r, px + r, py + r), fill=col + (int(240 * (1 - ph * 0.7)),))
    for i in range(6):
        ph = (t * 2 + i / 6) % 1
        sparkle(frame, lerp(x0, x1, ph) + rnd.uniform(-1, 1) * s, lerp(y0, y1, ph) + rnd.uniform(-1, 1) * s, s * 0.5, (220, 245, 255))


def heart(frame, x, y, s, col=(239, 68, 98), a=1.0):
    if s < 2 or a <= 0.02:
        return
    d = ImageDraw.Draw(frame)
    c = col + (int(255 * a),)
    o = (40, 20, 40, int(255 * a))
    for dx in (-0.5, 0.5):
        d.ellipse((x + dx * s - s * 0.55, y - s * 0.75, x + dx * s + s * 0.55, y + s * 0.35), fill=c, outline=o, width=4)
    d.polygon([(x - s * 1.02, y - 0.05 * s), (x + s * 1.02, y - 0.05 * s), (x, y + s * 1.15)], fill=c)
    d.line([(x - s * 1.02, y - 0.05 * s), (x, y + s * 1.15), (x + s * 1.02, y - 0.05 * s)], fill=o, width=4)
    for dx in (-0.5, 0.5):
        d.ellipse((x + dx * s - s * 0.5, y - s * 0.7, x + dx * s + s * 0.5, y + s * 0.3), fill=c)


def music_note(frame, x, y, s, col=(255, 255, 255)):
    d = ImageDraw.Draw(frame)
    o = (25, 25, 40, 255)
    d.ellipse((x - s * 0.5, y - s * 0.35, x + s * 0.3, y + s * 0.3), fill=col + (255,), outline=o, width=4)
    d.rectangle((x + s * 0.18, y - s * 1.5, x + s * 0.34, y), fill=o)
    d.polygon([(x + s * 0.3, y - s * 1.5), (x + s * 0.9, y - s * 1.1), (x + s * 0.9, y - s * 0.8), (x + s * 0.3, y - s * 1.15)], fill=o)


def cracks(frame, x, y, s, n, seed=1):
    d = ImageDraw.Draw(frame)
    rnd = random.Random(seed)
    for k in range(n):
        a = rnd.uniform(0, 2 * math.pi)
        pts = [(x + rnd.uniform(-0.3, 0.3) * s, y + rnd.uniform(-0.3, 0.3) * s)]
        for j in range(4):
            a += rnd.uniform(-0.8, 0.8)
            pts.append((pts[-1][0] + math.cos(a) * s * 0.25, pts[-1][1] + math.sin(a) * s * 0.25))
        d.line(pts, fill=(255, 255, 230, 255), width=max(4, int(s * 0.06)), joint="curve")


def house(sc, pos, s=1.0):
    p = np.asarray(pos, float)
    sc.box(p + np.array([0, 3, 0]) * s, np.array([4, 3, 4]) * s, None, (254, 215, 170))
    sc.box(p + np.array([0, 2, 4.02]) * s, np.array([0.9, 2, 0.05]) * s, None, (146, 64, 14))
    for sx in (-2.4, 2.4):
        sc.box(p + np.array([sx, 3.8, 4.02]) * s, np.array([0.8, 0.8, 0.05]) * s, None, (125, 211, 252))
    for side in (-1, 1):
        R = Rz(side * 0.62)
        sc.box(p + np.array([side * 2.2, 7.4, 0]) * s, np.array([2.9, 0.3, 4.4]) * s, R, (220, 38, 38))


def night_sky():
    if "night" not in kit.SKY_CACHE:
        im = gradient((12, 16, 52), (60, 50, 130), h=RH, w=RW)
        d = ImageDraw.Draw(im)
        rnd = random.Random(9)
        for i in range(160):
            x, y, r = rnd.uniform(0, RW), rnd.uniform(0, RH * 0.7), rnd.choice((2, 3, 4, 5))
            d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 255, 230))
        d.ellipse((RW * 0.68, RH * 0.08, RW * 0.68 + 300, RH * 0.08 + 300), fill=(255, 248, 210))
        d.ellipse((RW * 0.68 + 90, RH * 0.08 - 20, RW * 0.68 + 390, RH * 0.08 + 280), fill=(30, 30, 80))
        kit.SKY_CACHE["night"] = im
    return "night"


KIDS = ("zoomy", "sky", "blaze", "titan")


# ================================================================= SHOTS
def sh_intro(t, S, fi):
    a = 0.4 + 0.25 * t
    cam = Cam((30 * math.sin(a), 2.5, 30 * math.cos(a)), (0, 10.5, 0), 58)
    sc = Scene(cam)
    world(sc, obby=False, tower=False, pads=False)
    infos = []
    for i, who in enumerate(("zoomy", "blaze", "sky")):
        ang = t * 0.9 + i * 2 * math.pi / 3
        r = 9
        x, z = r * math.cos(ang), r * math.sin(ang)
        y = 6 + 1.0 * math.sin(t * 2 + i)
        yaw = math.atan2(-math.sin(ang), math.cos(ang))  # tangent
        dd = DRAG[who]
        dr = dragon(sc, (x, y, z), yaw=yaw + math.pi, s=dd["s"] * 1.3, col=dd["col"], col2=dd["col2"], flap=0.5 * math.sin(t * 9 + i), t=t, expr="grin", ground=0)
        ri = rider(sc, who, dr["seat"], yaw + math.pi, s=0.8, expr="laugh", armL=(0, 2.6), armR=(0, 2.6))
        infos.append((who, ri, dr))
    f = finish(sc)
    for who, ri, dr in infos:
        if who == "blaze":
            m = cam.screen(dr["mouth"])
            if m:
                k = cam.px_per_unit(m[2])
                fire(f, m[0], m[1], k * 1.2, t, seed=3)
        tag(f, cam, ri, who)
    paste(f, text_fit("IN THIS WORLD...", 150, 1000), 540, 470, scale=pop(t, ls(S, "L0") - 0.05))
    paste(f, text_fit("EVERYONE GETS A", 110, 1000), 540, 650, scale=pop(t, wt(S, "L0", "everyone")))
    pb = pop(t, wt(S, "L0", "pet"), 0.35)
    paste(f, text_fit("PET DRAGON!", 200, 1040, fill=(250, 204, 21)), 540, 840, scale=pb * (1 + 0.04 * math.sin(t * 9)))
    if pb:
        for k in range(6):
            sparkle(f, 540 + 440 * math.cos(k + t * 2), 840 + 130 * math.sin(k * 2 + t * 3), 30 * abs(math.sin(t * 4 + k)))
    flash(f, 1 - prog(t, 0, 0.35), (0, 0, 0))
    return f, None


def sh_hatch(t, S, fi):
    t_egg = wt(S, "L1", "egg")
    t_land = wt(S, "L1", "sky", end=True)
    t_crack = wt(S, "L1", "crack")
    t_drag = wt(S, "L1", "dragon")
    ex, ez = 2.4, 0
    if t < t_egg:
        ey = 40
    else:
        ey = max(0.0, lerp(40, 0, prog(t, t_egg, t_land) ** 1.6))
    landed = t >= t_land
    tilt = 0.25 * math.sin((t - t_land) * 18) * max(0, 1 - (t - t_land) / 0.8) if landed else 0
    if t_land + 0.4 < t < t_crack:
        tilt = 0.15 * math.sin(t * 22)
    crack = ease_out(prog(t, t_crack, t_crack + 0.5))
    if not landed:
        cam = Cam((-1.5, 3.2, 13), (1, lerp(9, 3.4, prog(t, t_egg, t_land)), 0), 56)
    else:
        f_ = ease_in_out(prog(t, t_crack, t_drag + 0.5))
        cam = Cam((lerp(-1.5, -0.5, f_), lerp(3.2, 4.5, f_), lerp(13, 14, f_)), (1, 3.4, 0), 54)
    sc = Scene(cam)
    world(sc, obby=False, tower=False, pads=False)
    zexpr = "smile" if t < t_land else ("shock" if t < t_crack + 0.2 else "laugh")
    zarms = dict(armL=(0, 2.6), armR=(0, 2.6)) if t > t_drag else idle(t)
    zi = person(sc, "zoomy", (-2.6, abs(math.sin(t * 9)) * 0.5 if t > t_drag else 0, 0.5), yaw=0.5, expr=zexpr, **zarms)
    ei = egg(sc, (ex, ey, ez), s=1.1, spot=AURA["zoomy"], crack=crack, tilt=tilt)
    dr = None
    if t > t_drag - 0.15:
        ds = 0.85 * ease_back(prog(t, t_drag - 0.15, t_drag + 0.35), 1.6)
        if ds > 0.05:
            dr = dragon(sc, (ex, 0.2 + 0.6 * math.sin(prog(t, t_drag - 0.15, t_drag + 0.35) * math.pi), ez + 0.6), yaw=-0.45, s=ds, col=DRAG["zoomy"]["col"], col2=DRAG["zoomy"]["col2"],
                        flap=0.5 * math.sin(t * 10), expr="laugh", t=t)
    f = finish(sc)
    tag(f, cam, zi, "zoomy")
    if not landed and t > t_egg:
        s = cam.screen(ei["c"])
        if s:
            for k in range(6):
                sparkle(f, s[0] + random.Random(k).uniform(-60, 60), s[1] - 120 - k * 60, 26 - 3 * k, (255, 240, 160))
    if landed and t < t_land + 0.6:
        s = cam.screen((ex, 0, ez))
        if s:
            dust(f, s[0], s[1], cam.px_per_unit(s[2]) * 1.6, prog(t, t_land, t_land + 0.6))
    if t_crack - 0.05 < t < t_crack + 0.5:
        s = cam.screen(ei["c"])
        if s:
            pr = prog(t, t_crack, t_crack + 0.5)
            ring2d(f, s[0], s[1], 60 + 500 * pr, 22 * (1 - pr) + 3, (255, 255, 255), 1 - pr)
            paste(f, text("CRACK!", 120, fill=(250, 204, 21)), s[0], s[1] - 330, scale=pop(t, t_crack - 0.03), rot=8)
    if dr:
        s = cam.screen(dr["chest"])
        if s:
            for k in range(8):
                sparkle(f, s[0] + 260 * math.cos(k * 0.8 + t * 3), s[1] + 200 * math.sin(k * 1.3 + t * 2), 22 * abs(math.sin(t * 5 + k)))
        paste(f, toast("NEW PET!", "DRAGON", (37, 99, 235)), 540, 1560, scale=pop(t, t_drag))
    if t_land < t < t_land + 0.25 or t_crack < t < t_crack + 0.3:
        f = shake(f, fi, 12)
    flash(f, 0.8 * (1 - prog(t, t_crack, t_crack + 0.2)) if t > t_crack else 0)
    flash(f, 1 - prog(t, 0, 0.15))
    return f, 470


def sh_dragons(t, S, fi):
    t_bl = wt(S, "L1b", "Blaze")
    t_light = wt(S, "L1b", "lightning")
    t_fire = wt(S, "L1b", "fire")
    t_ti = ls(S, "L1c")
    t_house = wt(S, "L1c", "house")
    if t < t_bl - 0.1:
        cam = Cam((5, 4.8, 15), (0.5, 3.8, 0), 54)
        sc = Scene(cam)
        world(sc, obby=False, tower=False, pads=False)
        zi = person(sc, "zoomy", (-2.4, 0, 0.5), yaw=0.35, expr="laugh", armL=(0, 2.5), armR=(0.3, 0.2))
        d = DRAG["zoomy"]
        dr = dragon(sc, (2.4, 0.8 + 0.4 * math.sin(t * 4), 0), yaw=-0.4, s=d["s"], col=d["col"], col2=d["col2"], flap=0.5 * math.sin(t * 10), expr="grin", t=t)
        sc_aura(sc, dr["chest"], 4.0, AURA["zoomy"], t)
        f = finish(sc)
        if t > t_light - 0.05:
            s = cam.screen(dr["chest"])
            if s:
                k = cam.px_per_unit(s[2])
                for j in range(3):
                    lightning(f, s[0] + k * (j - 1) * 2.5, s[1] - k * 6, s[0] + k * (j - 1) * 1.5, s[1] - k * 0.5, t, seed=j, w=6)
            paste(f, toast("LIGHTNING DRAGON", None, (37, 99, 235)), 540, 1560, scale=pop(t, t_light - 0.05))
        tag(f, cam, zi, "zoomy")
        if t_light < t < t_light + 0.3:
            f = shake(f, fi, 10)
        flash(f, 0.4 * (1 - prog(t, t_light, t_light + 0.2)) if t > t_light else 0, (200, 230, 255))
        flash(f, 1 - prog(t, 0, 0.15))
        return f, 470
    if t < t_ti - 0.1:
        tt = t - t_bl
        cam = Cam((-1, 4.6, 16), (0.5, 3.6, 0), 54)
        sc = Scene(cam)
        world(sc, obby=False, tower=False, pads=False)
        bi = person(sc, "blaze", (-3.0, 0, 0.5), yaw=0.35, expr="laugh", armL=(0, 2.5), armR=(0.3, 0.2))
        d = DRAG["blaze"]
        dr = dragon(sc, (1.2, 0.8 + 0.4 * math.sin(t * 4), 0), yaw=0.9, s=d["s"], col=d["col"], col2=d["col2"], flap=0.5 * math.sin(t * 10), expr="determined", t=t)
        f = finish(sc)
        m = cam.screen(dr["mouth"])
        if m and t > t_fire - 0.05:
            k = cam.px_per_unit(m[2])
            fire_blast(f, m[0], m[1], m[0] + k * 9, m[1] - k * 3, t, k * 1.0)
            paste(f, toast("FIRE DRAGON", None, (234, 88, 12)), 540, 1560, scale=pop(t, t_fire - 0.05))
        tag(f, cam, bi, "blaze")
        if t_fire < t < t_fire + 0.3:
            f = shake(f, fi, 10)
        flash(f, 1 - prog(t, t_bl - 0.1, t_bl + 0.05))
        return f, 470
    # titan + giant dragon + house for scale
    f_ = ease_in_out(prog(t, t_ti, t_house + 0.4))
    cam = Cam((lerp(4, 6, f_), lerp(5, 6, f_), lerp(16, 42, f_)), (lerp(1, 3, f_), lerp(4, 9, f_), 0), 56)
    sc = Scene(cam)
    world(sc, obby=False, tower=False, pads=False)
    house(sc, (13, 0, -3), 1.0)
    ti = person(sc, "titan", (-4.5, 0, 3), yaw=0.4, expr="laugh", armL=(0, 2.5), armR=(0, 2.5))
    d = DRAG["titan"]
    dr = dragon(sc, (3, 0, -2), yaw=-0.25, s=d["s"], col=d["col"], col2=d["col2"], flap=0.35 * math.sin(t * 5), expr="grin", t=t)
    f = finish(sc)
    tag(f, cam, ti, "titan")
    if t > t_house - 0.05:
        paste(f, toast("GIANT DRAGON", None, (22, 163, 74)), 540, 1560, scale=pop(t, t_house - 0.05))
        s = cam.screen((3, 0, -2))
        if s:
            dust(f, s[0], s[1], cam.px_per_unit(s[2]) * 4, prog(t, t_house, t_house + 0.7))
    if t_house < t < t_house + 0.4:
        f = shake(f, fi, 16)
    flash(f, 1 - prog(t, t_ti - 0.1, t_ti + 0.05))
    return f, 470


def gray(img):
    return img.convert("L").convert("RGBA")


def sh_noob(t, S, fi):
    t_ex = wt(S, "L2", "except")
    t_nb = wt(S, "L2", "Noob")
    t_no = ls(S, "L2b")
    t_nothing = wt(S, "L2b", "Nothing")
    if t < t_ex - 0.05:
        cam = Cam((0, 7, 30), (0, 4, 0), 52)
        sc = Scene(cam)
        world(sc, obby=False, tower=False, pads=False)
        for i, who in enumerate(KIDS):
            x = (-12, -4, 4, 12)[i]
            person(sc, who, (x, 0, 3), expr="grin", **idle(0.6, i))
            d = DRAG[who]
            dragon(sc, (x + 2.2, 0, -1), yaw=-0.3, s=d["s"] * (0.5 if who == "titan" else 1), col=d["col"], col2=d["col2"], flap=0.3, t=0)
        f = gray(finish(sc))
        f.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, 60)))
        return f, 470
    z = lerp(15, 10.5, ease_in_out(prog(t, t_nb + 0.3, S["dur"])))
    cam = Cam((1.5, 3.8, z), (0.6, 2.6, 0), 52)
    sc = Scene(cam)
    world(sc, obby=False, tower=False, pads=False)
    expr = "sad" if t > t_no else "flat"
    info = person(sc, "noob", (-1.2, 0, 0), expr=expr, yaw=0.25, **idle(t)) if t > t_nb - 0.1 else None
    egg(sc, (2.2, 0, 0.5), s=0.9, col=(190, 190, 195), spot=(110, 110, 120), tilt=0.06 * math.sin(t * 10) if t_no < t < t_no + 0.6 else 0)
    f = finish(sc, "dim", (80, 150, 70))
    if info:
        tag(f, cam, info, "noob")
        big = 1 + 0.4 * ease_back(prog(t, t_nothing, t_nothing + 0.25)) if t > t_nothing else 1
        jit = 6 * math.sin(t * 60) if t > t_no else 0
        paste(f, toast("DRAGON:", "NONE", (220, 38, 38)), 540 + jit, 1560, scale=pop(t, t_no) * big)
        s2 = cam.screen((2.2, 2.8, 0.5))
        if s2 and t > t_no + 0.3:
            paste(f, text("?", 120, fill=(255, 255, 255)), s2[0], s2[1] - 60 + 10 * math.sin(t * 5), scale=pop(t, t_no + 0.3))
    if t_nothing < t < t_nothing + 0.35:
        f = shake(f, fi, 12)
    f.alpha_composite(vignette(0.55))
    return f, 470


def sh_care(t, S, fi):
    t_warm = wt(S, "L3", "kept")
    t_sang = wt(S, "L3", "sang") - 0.15
    t_read = wt(S, "L3", "even") - 0.1
    t_still = ls(S, "L3b")
    EGG = (2.0, 0, 0.6)
    eggc = (190, 190, 195)
    if t < t_sang:
        cam = Cam((-2, 4.2, 13), (0.8, 2.6, 0), 52)
        sc = Scene(cam)
        world(sc, obby=False, tower=False, pads=False)
        ni = person(sc, "noob", (-1.4, 0, 0.3), yaw=1.0, expr="smile", armL=(1.2, 0.1), armR=(1.2, 0.1))
        ei = egg(sc, EGG, s=0.9, col=eggc, spot=(110, 110, 120))
        # blanket drops on the egg
        by = lerp(4.0, 1.95, ease_out(prog(t, t_warm + 0.1, t_warm + 0.5)))
        sc.box((EGG[0], by, EGG[2]), (1.05, 0.12, 1.05), col=(239, 68, 68))
        sc.box((EGG[0] - 0.95, by - 0.6, EGG[2]), (0.1, 0.6, 1.0), col=(239, 68, 68))
        sc.box((EGG[0] + 0.95, by - 0.6, EGG[2]), (0.1, 0.6, 1.0), col=(239, 68, 68))
        f = finish(sc)
        tag(f, cam, ni, "noob")
        s = cam.screen(ei["top"])
        if s and t > t_warm + 0.5:
            for k in range(3):
                pp = (t * 1.5 + k / 3) % 1
                heart(f, s[0] + (k - 1) * 70, s[1] - 110 - pp * 140, 22, a=1 - pp)
        paste(f, toast("KEEP WARM", None, (234, 88, 12)), 540, 1560, scale=pop(t, wt(S, "L3", "warm")))
        flash(f, 1 - prog(t, 0, 0.15))
        return f, 470
    if t < t_read:
        cam = Cam((3, 4.5, 12), (0, 3.0, 0), 52)
        sc = Scene(cam)
        world(sc, obby=False, tower=False, pads=False)
        sway = 0.25 * math.sin(t * 6)
        ni = person(sc, "noob", (-1.2, 0, 0.3), yaw=0.6, expr="laugh", armL=(0.4, 1.4 + sway), armR=(0.4, 1.4 - sway), head_tilt=sway * 0.6)
        egg(sc, EGG, s=0.9, col=eggc, spot=(110, 110, 120))
        f = finish(sc)
        tag(f, cam, ni, "noob")
        s = cam.screen(ni["head"])
        if s:
            for k in range(4):
                pp = (t * 0.9 + k / 4) % 1
                music_note(f, s[0] + 120 + pp * 260 + 30 * math.sin(t * 5 + k), s[1] - 80 - pp * 260, 34, (250, 204, 21) if k % 2 else (255, 255, 255))
        paste(f, toast("SING A SONG", None, (168, 85, 247)), 540, 1560, scale=pop(t, t_sang + 0.1))
        flash(f, 1 - prog(t, t_sang, t_sang + 0.12))
        return f, 470
    if t < t_still - 0.05:
        cam = Cam((0.5, 4.4, 14), (0.2, 2.8, 0), 52)
        sc = Scene(cam)
        world(sc, obby=False, tower=False, pads=False)
        ni = person(sc, "noob", (-1.8, 0, 0.6), yaw=0.75, expr="smile", armL=(0.85, 0.05), armR=(0.85, 0.05))
        # open book in hands
        hc = (ni["handL"] + ni["handR"]) / 2 + np.array([0, 0.1, 0])
        R = Ry(0.75) @ Rx(-0.5)
        for side in (-1, 1):
            sc.box(hc + R @ np.array([side * 0.55, 0, 0]), (0.55, 0.7, 0.05), R @ Ry(side * 0.25), (255, 250, 235))
        sc.box(hc + R @ np.array([0, 0, -0.08]), (1.15, 0.75, 0.04), R, (59, 130, 246))
        egg(sc, EGG, s=0.9, col=eggc, spot=(110, 110, 120))
        sc.box((EGG[0], 0.1, EGG[2] + 0.2), (1.6, 0.1, 1.4), col=(147, 197, 253))  # little bed
        f = finish(sc, "dim", (80, 150, 70))
        tag(f, cam, ni, "noob")
        s = cam.screen((EGG[0], 2.6, EGG[2]))
        if s:
            for k in range(3):
                pp = (t * 0.8 + k / 3) % 1
                paste(f, text("z", 50 + k * 14, fill=(255, 255, 255)), s[0] + 40 + pp * 120, s[1] - pp * 200, alpha=1 - pp)
        paste(f, toast("BEDTIME STORY", None, (37, 99, 235)), 540, 1560, scale=pop(t, wt(S, "L3", "bedtime")))
        flash(f, 1 - prog(t, t_read, t_read + 0.12))
        return f, 470
    # still nothing
    z = lerp(15, 12.5, prog(t, t_still, S["dur"]))
    cam = Cam((0.4, 3.4, z), (0.2, 3.0, 0), 50)
    sc = Scene(cam)
    world(sc, obby=False, tower=False, pads=False)
    ni = person(sc, "noob", (-1.8, 0, 0.3), yaw=0.6, expr="flat", **idle(t))
    egg(sc, EGG, s=0.9, col=eggc, spot=(110, 110, 120))
    f = finish(sc, "dim", (80, 150, 70))
    s = cam.screen((EGG[0], 2.4, EGG[2]))
    if s:
        bubble_at(f, "...", s[0], s[1] - 20, pop(t, t_still + 0.2), 60)
    f.alpha_composite(vignette(0.5))
    return f, 470


def sh_laugh(t, S, fi):
    a = -0.12 + 0.06 * t
    cam = Cam((22 * math.sin(a), 8, 22 * math.cos(a)), (0, 4.8, -2), 52)
    sc = Scene(cam)
    world(sc, obby=False, tower=False, pads=False)
    ni = person(sc, "noob", (-1, 0, 2), yaw=0.2, expr="sad", armL=(1.2, 0.1), armR=(1.2, 0.1))
    egg(sc, (1.4, 0, 2.6), s=0.8, col=(190, 190, 195), spot=(110, 110, 120))
    ring = []
    for i, who in enumerate(KIDS):
        ang = math.pi * (0.85 - 0.233 * i)
        px, pz = 7.0 * math.cos(ang), 2 - 5.5 * math.sin(ang)
        yaw = math.atan2(-1 - px, 2 - pz)
        b = abs(math.sin(t * 9 + i)) * 0.5
        arm = 0.3 + 0.25 * math.sin(t * 10 + i)
        ring.append((who, person(sc, who, (px, b, pz), yaw=yaw, expr="laugh", armL=(0.6, arm), armR=(0.6, arm))))
        d = DRAG[who]
        ds = d["s"] * (0.4 if who == "titan" else 0.75)
        dragon(sc, (px * 1.5, 0, pz - 5), yaw=yaw, s=ds, col=d["col"], col2=d["col2"], flap=0.4 * math.sin(t * 8 + i), expr="laugh", t=t)
    f = finish(sc)
    msgs = ["LOL", "pet rock XD", "haha", "it's a rock!"]
    for i, (who, inf) in enumerate(ring):
        tag(f, cam, inf, who)
        s = cam.screen(inf["top"] + np.array([0, 1.8, 0]))
        if s:
            bubble_at(f, msgs[i], min(900, max(180, s[0])), s[1], pop(t, ls(S, "L4") + 0.15 * i))
    tag(f, cam, ni, "noob")
    paste(f, text("HA HA HA!", 120, fill=(250, 204, 21)), 540, 1560, scale=pop(t, wt(S, "L4", "laughed")) * (1 + 0.05 * math.sin(t * 14)), rot=-6)
    if t > wt(S, "L4", "rock"):
        paste(f, toast("PET:", "A ROCK?!", (100, 116, 139)), 540, 1760, scale=pop(t, wt(S, "L4", "rock")))
    flash(f, 1 - prog(t, 0, 0.15))
    return f, 470


def sh_hug(t, S, fi):
    night_sky()
    t_hug = wt(S, "L5", "hugged")
    t_fr = wt(S, "L5b", "friend")
    z = lerp(16, 12, ease_in_out(prog(t, 0, S["dur"])))
    cam = Cam((1.2, 4.0, z), (0.3, 3.9, 0), 50)
    sc = Scene(cam)
    world(sc, obby=False, tower=False, pads=False)
    hug = ease_in_out(prog(t, t_hug - 0.2, t_hug + 0.3))
    ni = person(sc, "noob", (-0.6, 0, -0.2), yaw=0.3, expr="closed" if hug > 0.5 else "smile", armL=(1.15 * hug, 0.3 * hug), armR=(1.15 * hug, 0.3 * hug), head_tilt=0.15 * hug)
    egg(sc, (-0.5, 0, 1.5), s=0.85, col=(190, 190, 195), spot=(110, 110, 120))
    f = finish(sc, "night", (40, 80, 60))
    tag(f, cam, ni, "noob")
    s = cam.screen((0.2, 3.6, 0.8))
    if s and t > t_hug:
        for k in range(4):
            pp = (t * 0.6 + k / 4) % 1
            heart(f, s[0] + (k - 1.5) * 90 + 20 * math.sin(t * 3 + k), s[1] - pp * 260, 26 + 6 * (k % 2), a=(1 - pp) * min(1, (t - t_hug) * 2))
    if t > t_fr:
        heart(f, 540, 1560, 70 * pop(t, t_fr) * (1 + 0.06 * math.sin(t * 10)))
    f.alpha_composite(vignette(0.6))
    flash(f, 1 - prog(t, 0, 0.3), (0, 0, 0))
    return f, 470


def sh_glow(t, S, fi):
    night_sky()
    t_glow = wt(S, "L6", "glow")
    t_egg = wt(S, "L6", "egg")
    t_cr = ls(S, "L6b") + T["L6b"]["words"][0][1]
    z = lerp(15, 12.5, prog(t, 0, t_cr))
    cam = Cam((-0.2, 3.6, z), (0.0, 3.4, 0), 50)
    if t > t_cr:
        cam = Cam((-0.5, 4.0, 15), (0.2, 3.6, 0), 54)
    sc = Scene(cam)
    world(sc, obby=False, tower=False, pads=False)
    shk = 0.08 * math.sin(t * 40) * prog(t, t_egg, t_cr) if t < t_cr else 0
    ni = person(sc, "noob", (-2.2, 0, 0.2), yaw=0.6, expr="shock" if t > t_glow else "smile", armL=(0.4, 0.4), armR=(0.4, 0.4))
    crack = ease_out(prog(t, t_cr, t_cr + 0.4))
    ei = egg(sc, (1.2, 0, 0.8), s=0.95, col=(190, 190, 195), spot=(110, 110, 120), tilt=shk, crack=crack)
    gl = prog(t, t_egg, t_glow + 0.4)
    if gl > 0:
        sc_aura(sc, ei["c"], 2.0 + 3.0 * gl, None, t, rainbow=True, strength=min(1, gl * 1.5))
    f = finish(sc, "night", (40, 80, 60))
    tag(f, cam, ni, "noob")
    s = cam.screen(ei["c"])
    if s and t_glow < t < t_cr:
        k = cam.px_per_unit(s[2])
        cracks(f, s[0], s[1], k * 0.9, 1 + int(6 * prog(t, t_glow, t_cr)), seed=2)
    if s and t > t_cr:
        pr = prog(t, t_cr, t_cr + 0.6)
        for j in range(3):
            ring2d(f, s[0], s[1], 60 + 800 * ease_out(prog(t, t_cr + j * 0.12, t_cr + 0.6 + j * 0.12)), 26 * (1 - pr) + 3, RAINBOW[(j * 2) % 6], 1 - pr)
        paste(f, text("CRACK!", 170, fill=(250, 204, 21)), 540, 1500, scale=pop(t, t_cr - 0.03) * (1 + 0.05 * math.sin(t * 12)), rot=-6)
        for k2 in range(10):
            sparkle(f, s[0] + 400 * math.cos(k2 * 0.63 + t), s[1] + 400 * math.sin(k2 * 0.63 + t) * pr, 30 * (1 - pr * 0.5))
    if t > t_cr and t < t_cr + 0.45:
        f = shake(f, fi, 18)
    flash(f, 1.0 * (1 - prog(t, t_cr, t_cr + 0.35)) if t > t_cr else 0)
    return f, 470


def rainbow_drag(sc, pos, yaw, s, t, flap=None, expr="grin", pitch=0.0):
    return dragon(sc, pos, yaw=yaw, s=s, flap=0.45 * math.sin(t * 7) if flap is None else flap, t=t, rainbow=True, expr=expr, pitch=pitch)


def sh_reveal(t, S, fi):
    t_out = ls(S, "L7")
    t_rb = wt(S, "L7", "rainbow")
    W7 = {w: wt(S, "L7b", w) for w in ("Fire", "Lightning", "Ice", "all")}
    grow = ease_back(prog(t, t_out, t_out + 1.2), 1.3)
    ds = 0.3 + 2.3 * grow
    if t < W7["Fire"] - 0.1:
        f_ = ease_in_out(prog(t, 0, t_rb + 0.6))
        cam = Cam((lerp(-1, 6, f_), lerp(4, 6, f_), lerp(26, 38, f_)), (1, lerp(5, 8, f_), 0), 56)
        skyk = "epic_rays" if t > t_rb else "night"
    else:
        a = 0.15 * (t - W7["Fire"])
        cam = Cam((8 + 6 * math.sin(a), 6, 36), (1, 8, 0), 58)
        skyk = "epic_rays" if t > W7["all"] else "epic"
    night_sky()
    sc = Scene(cam)
    world(sc, obby=False, tower=False, pads=False)
    ni = person(sc, "noob", (-6, 0, 6), yaw=0.5, expr="shock" if t < t_rb + 0.3 else "laugh", armL=(0, 2.6) if t > t_rb else (0.3, 0.4), armR=(0, 2.6) if t > t_rb else (0.3, 0.4))
    dr = rainbow_drag(sc, (1.5, 0.0, -1), -0.3 if t < W7["Fire"] else -0.15, ds, t, expr="grin" if t < W7["Fire"] else "determined")
    if t > t_rb:
        sc_aura(sc, dr["chest"], 6.5 * ds / 2.6, None, t, rainbow=True, strength=0.8)
    f = finish(sc, skyk, (96, 190, 80) if skyk != "night" else (40, 80, 60))
    m = cam.screen(dr["mouth"])
    k = cam.px_per_unit(m[2]) if m else 0
    if m:
        if W7["Fire"] - 0.05 < t < W7["Lightning"] - 0.05:
            fire_blast(f, m[0], m[1], m[0] + k * 14, m[1] - k * 6, t, k * 1.6)
        if W7["Lightning"] - 0.05 < t < W7["Ice"] - 0.05:
            for j in range(3):
                lightning(f, m[0], m[1], m[0] + k * (10 + 2 * j), m[1] - k * (8 - 4 * j), t, seed=j, w=9)
        if W7["Ice"] - 0.05 < t < W7["all"] - 0.05:
            ice_blast(f, m[0], m[1], m[0] + k * 14, m[1] - k * 6, t, k * 1.6)
        if t > W7["all"] - 0.05:
            fire_blast(f, m[0], m[1], m[0] + k * 14, m[1] - k * 9, t, k * 1.4)
            ice_blast(f, m[0], m[1], m[0] + k * 14, m[1] - k * 2, t + 0.3, k * 1.4)
            lightning(f, m[0], m[1], m[0] + k * 15, m[1] - k * 5, t, w=8)
    tag(f, cam, ni, "noob")
    if t > t_rb and t < W7["Fire"] - 0.1:
        paste(f, toast("RAINBOW DRAGON", "LEGENDARY!", (202, 138, 4)), 540, 1560, scale=pop(t, t_rb))
    lab = None
    for w_, (lbl, col) in zip(("Fire", "Lightning", "Ice", "all"), (("+ FIRE", (234, 88, 12)), ("+ LIGHTNING", (37, 99, 235)), ("+ ICE", (14, 165, 233)), ("ALL POWERS!", (202, 138, 4)))):
        if t >= W7[w_] - 0.05:
            lab = (lbl, col, W7[w_])
    if lab:
        paste(f, toast(lab[0], None, lab[1]), 540, 1560, scale=pop(t, lab[2] - 0.05))
    if t_out < t < t_out + 0.5:
        s = cam.screen((1.5, 0, -1))
        if s:
            dust(f, s[0], s[1], cam.px_per_unit(s[2]) * 4, prog(t, t_out, t_out + 0.9))
    if t_out + 0.2 < t < t_out + 0.6 or t_rb < t < t_rb + 0.3 or any(w_ < t < w_ + 0.25 for w_ in W7.values()):
        f = shake(f, fi, 14)
    if t > t_rb:
        flash(f, 0.6 * (1 - prog(t, t_rb, t_rb + 0.25)))
    for w_ in W7.values():
        flash(f, 0.4 * (1 - prog(t, w_, w_ + 0.18)) if t > w_ else 0)
    flash(f, 1 - prog(t, 0, 0.25))
    return f, 470


def sh_ride(t, S, fi):
    a = -0.3 + 0.14 * t
    cx = lerp(-10, 6, prog(t, 0, S["dur"]))
    cam = Cam((cx + 26 * math.sin(a), 4, 26 * math.cos(a)), (cx, 7.5, 0), 58)
    sc = Scene(cam)
    world(sc, obby=False, tower=False, pads=False)
    dpos = (cx, 3.5 + 0.6 * math.sin(t * 2.5), 0)
    dr = rainbow_drag(sc, dpos, math.pi / 2 - 0.7, 1.5, t, flap=0.55 * math.sin(t * 6), expr="laugh")
    ni = rider(sc, "noob", dr["seat"], math.pi / 2 - 0.7, s=0.9, expr="laugh", armL=(0, 2.7), armR=(0.5, 0.3), cape=(239, 68, 68))
    sc_aura(sc, dr["chest"], 6.0, None, t, rainbow=True, strength=0.6)
    kids = []
    for i, who in enumerate(KIDS):
        px, pz = cx - 11 + i * 7, -9
        yaw = math.atan2(dpos[0] - px, dpos[2] - pz)
        b = abs(math.sin(t * 8 + i)) * 0.6
        kids.append((who, person(sc, who, (px, b, pz), yaw=yaw, expr="laugh", armL=(0, 2.7), armR=(0, 2.7))))
    f = finish(sc, "epic_rays")
    s = cam.screen(dr["chest"])
    if s:
        k = cam.px_per_unit(s[2])
        speed_lines(f, s[0], s[1], k * 3, -1, t, (255, 255, 255), 8)
        for k2 in range(6):
            sparkle(f, s[0] - k * (6 + 2 * k2) + 40 * math.sin(t * 6 + k2), s[1] + 40 * math.cos(t * 5 + k2 * 2), 20, RAINBOW[k2])
    tag(f, cam, ni, "noob")
    msgs = ["SO COOL!", "can I ride?!", "WOW", "W Noob"]
    for i, (who, inf) in enumerate(kids):
        ss = cam.screen(inf["top"] + np.array([0, 1.8, 0]))
        if ss and 0 < ss[0] < W:
            bubble_at(f, msgs[i], min(900, max(180, ss[0])), ss[1], pop(t, 0.4 + 0.25 * i))
    player_list(f, [("Noob", "RAINBOW", (156, 163, 175)), ("Zoomy", "LIGHTNING", AURA["zoomy"]), ("SkyKid", "CLOUD", AURA["sky"]), ("Blaze", "FIRE", AURA["blaze"]), ("Titan", "GIANT", AURA["titan"])],
                x=W - 390, y=170, alpha=pop(t, 0.3), highlight=0)
    paste(f, text_fit("#1 COOLEST DRAGON!", 110, 1020, fill=(250, 204, 21)), 540, 1600, scale=pop(t, wt(S, "L8", "coolest")) * (1 + 0.04 * math.sin(t * 9)))
    confetti(f, t)
    flash(f, 1 - prog(t, 0, 0.2))
    return f, 470


def sh_outro(t, S, fi):
    cam = Cam((1.5, 6, 24), (0.5, 5.5, 0), 54)
    sc = Scene(cam)
    world(sc, obby=False, tower=False, pads=False)
    dr = rainbow_drag(sc, (3.2, 0, -1.5), -0.35, 1.6, t, expr="laugh")
    ni = person(sc, "noob", (-2.6, 0, 2.5), yaw=0.3, expr="grin", cape=(239, 68, 68), armL=(0, 0.1), armR=(0, 2.6 + 0.35 * math.sin(t * 8)))
    sc_aura(sc, dr["chest"], 5.0, None, t, rainbow=True, strength=0.6)
    f = finish(sc, "epic_rays")
    paste(f, text_fit("WHAT COLOR WOULD", 120, 1000), 540, 330, scale=pop(t, ls(S, "L9")))
    paste(f, text_fit("YOUR DRAGON BE?", 132, 1020, fill=(250, 204, 21)), 540, 500, scale=pop(t, wt(S, "L9", "your")) * (1 + 0.04 * math.sin(t * 9)))
    cb = pop(t, wt(S, "L9", "Comment"))
    paste(f, text("COMMENT BELOW!", 112), 540, 1650, scale=cb)
    if cb:
        d = ImageDraw.Draw(f)
        for k, x in enumerate((250, 830)):
            y = 1780 + 18 * math.sin(t * 10 + k)
            d.polygon([(x - 40, y - 30), (x + 40, y - 30), (x, y + 30)], fill=(250, 204, 21, 255))
            d.line([(x - 40, y - 30), (x + 40, y - 30), (x, y + 30), (x - 40, y - 30)], fill=INK, width=6)
    tag(f, cam, ni, "noob")
    confetti(f, t, 40, 8)
    flash(f, 1 - prog(t, 0, 0.18))
    return f, None


SHOT_FN = dict(intro=sh_intro, hatch=sh_hatch, dragons=sh_dragons, noob=sh_noob, care=sh_care, laugh=sh_laugh, hug=sh_hug, glow=sh_glow,
               reveal=sh_reveal, ride=sh_ride, outro=sh_outro)
