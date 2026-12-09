import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "engine"))
from kit import *
import kit

kit.load_timing(HERE + "/vo/timing.json")

SPEC = [
    ("hook", [("W0", 0.6), ("W1", 0.6)], 1.0),
    ("c4", [("W2", 0.3)], 1.8),
    ("c3", [("W3", 0.3)], 1.8),
    ("c2", [("W4", 0.3)], 1.6),
    ("build", [("W5", 0.5)], 1.4),
    ("reveal", [("W6", 0.4), ("W7", 1.4)], 2.2),
    ("choice", [("W8", 0.3), ("W9", 0.8)], 2.4),
]
SHOTS = build(SPEC)
TOTAL = sum(s["dur"] for s in SHOTS)

GOLD = (250, 204, 21)
CYAN = (80, 230, 255)
SAND = (150, 110, 75)
STONE = (214, 168, 84)

# ---------------------------------------------------------------- sky
_SK = {}


def night_sky(kind="night"):
    if kind in _SK:
        return _SK[kind]
    if kind == "day":
        im = gradient((60, 150, 255), (255, 214, 150), h=RH, w=RW)
    else:
        im = gradient((10, 8, 40), (190, 60, 150), h=RH, w=RW)
        d = ImageDraw.Draw(im)
        r = random.Random(7)
        for _ in range(420):
            x, y = r.uniform(0, RW), r.uniform(0, RH * 0.6)
            s = r.choice((2, 2, 3, 4, 6))
            d.ellipse((x - s, y - s, x + s, y + s), fill=(255, 255, 255, r.randint(120, 255)))
        mx, my = RW * 0.78, RH * 0.13
        im.alpha_composite(glow(400, (255, 220, 180)).resize((1400, 1400)), (int(mx - 700), int(my - 700)))
        d.ellipse((mx - 170, my - 170, mx + 170, my + 170), fill=(255, 244, 220, 255))
    _SK[kind] = im
    return im


def render_frame(sc, kind="night", ground=SAND):
    img = sc.render(night_sky(kind), ground_col=ground, grid=6.0)
    return img.resize((W, H), Image.LANCZOS)


# ---------------------------------------------------------------- world pieces
def pyramid(sc, x, z, base, levels, step_h, y0=0.0, col=STONE, trim=CYAN, cap=GOLD):
    for i in range(levels):
        w = base / 2 * (1 - i / levels)
        y = y0 + i * step_h
        sc.box((x, y + step_h / 2, z), (w, step_h / 2, w), col=col)
        sc.box((x, y + step_h + 0.08, z), (w, 0.08, w), col=lerpc(trim, col, 0.35), emissive=True, outline=False)
    w = base / 2 / levels
    sc.box((x, y0 + levels * step_h + w * 0.6, z), (w * 0.7, w * 0.6, w * 0.7), col=cap, emissive=True)
    return (x, y0 + levels * step_h, z)


def obelisk(sc, x, z, h, w=1.6):
    sc.box((x, h / 2, z), (w, h / 2, w), col=(70, 60, 95))
    for k in range(1, int(h // 7) + 1):
        sc.box((x, k * 7, z), (w + 0.05, 0.25, w + 0.05), col=CYAN, emissive=True, outline=False)
    sc.box((x, h + 1.2, z), (w * 0.6, 1.2, w * 0.6), col=GOLD, emissive=True)


def palm(sc, x, z):
    sc.box((x, 3, z), (0.5, 3, 0.5), col=(120, 85, 50))
    sc.box((x, 6.4, z), (2.4, 0.6, 2.4), col=(40, 150, 80))
    sc.box((x, 7.1, z), (1.4, 0.4, 1.4), col=(60, 180, 90))


def nile(sc):
    sc.box((0, 0.06, -100), (9, 0.06, 260), col=(30, 120, 255), emissive=True, outline=False)
    for z in range(-320, 140, 18):
        for x in (-10.5, 10.5):
            sc.box((x, 0.4, z), (0.35, 0.4, 0.35), col=CYAN, emissive=True, outline=False)


CITY_PYR = [(-46, -70, 44, 11, 2.4), (44, -95, 52, 13, 2.4), (-6, -170, 70, 16, 2.6), (-90, -150, 40, 10, 2.4), (95, -175, 46, 12, 2.4)]
OBEL = [(-22, -30, 34), (24, -40, 40), (-30, -110, 46), (30, -130, 38), (-70, -60, 30), (70, -55, 36), (-60, -220, 52), (60, -240, 58)]
PALMS = [(x, z) for z in range(-200, 60, 22) for x in (-15, 15)]


def city(sc, skip_pyr=(), lift=None):
    nile(sc)
    cp = sc.cam.pos
    for i, (x, z, b, n, sh) in enumerate(CITY_PYR):
        if i in skip_pyr:
            continue
        y0 = lift(i) if lift else 0.0
        pyramid(sc, x, z, b, n, sh, y0=y0)
    for x, z, h in OBEL:
        obelisk(sc, x, z, h)
    for x, z in PALMS:
        if abs(z - cp[2]) < 150:
            palm(sc, x, z)


def chariot(sc, p, yaw=0.0, t=0.0, rider=True):
    x, y, z = p
    R = Ry(yaw)

    def b(off, half, col, em=False):
        sc.box(np.array(p) + R @ np.array(off), half, R, col=col, emissive=em, outline=not em)

    b((0, 0.9, 0), (1.6, 0.55, 2.4), GOLD)
    b((0, 1.7, 1.9), (1.5, 0.9, 0.3), (230, 170, 40))
    b((0, 0.3, 0), (1.9, 0.12, 2.0), CYAN, True)
    b((0, 0.9, -2.6), (1.0, 0.35, 0.25), (255, 140, 40), True)
    b((1.9, 1.0, -0.4), (0.25, 0.25, 1.5), (40, 70, 160))
    b((-1.9, 1.0, -0.4), (0.25, 0.25, 1.5), (40, 70, 160))
    info = None
    if rider:
        info = character(sc, tuple(np.array(p) + R @ np.array([0, 1.4, -0.4])), yaw=yaw, s=0.55, skin=(198, 134, 66),
                         shirt=(245, 245, 240), pants=(245, 245, 240), hair=GOLD, visor=(40, 220, 255), expr="grin",
                         armL=(1.2, 0.1), armR=(1.2, 0.1), ground=-500)
    return np.array(p) + R @ np.array([0, 0.9, -2.9]), info


def sphinx(sc, x, z, s, head_yaw=0.0, eye=(255, 50, 60)):
    C = (198, 160, 92)

    def b(c, h, col=C, em=False, R=None):
        sc.box((x + c[0] * s, c[1] * s, z + c[2] * s), (h[0] * s, h[1] * s, h[2] * s), R, col=col, emissive=em, outline=not em)

    b((0, 3, -2), (3.2, 3, 7))
    b((0, 6.1, -2), (3.25, 0.12, 7.05), CYAN, True)
    for px in (-2.0, 2.0):
        b((px, 0.9, 7.5), (1.1, 0.9, 3.2))
        b((px, 1.82, 7.5), (1.12, 0.06, 3.22), CYAN, True)
    b((0, 6.0, 3.6), (2.7, 3.0, 2.0))
    b((0, 6.0, 5.65), (0.8, 0.8, 0.08), CYAN, True)
    Rh = Ry(head_yaw)
    hc = np.array([x, 9.8 * s, z + 4.4 * s])
    sc.box(hc + Rh @ (np.array([0, 0.2, -0.5]) * s), np.array([2.9, 2.6, 1.6]) * s, Rh, col=(40, 70, 170))
    for k in range(5):
        sc.box(hc + Rh @ (np.array([0, -1.9 + k * 0.95, -0.45]) * s), np.array([2.95, 0.16, 1.62]) * s, Rh, col=GOLD, emissive=False)
    sc.box(hc, np.array([2.0, 2.2, 2.0]) * s, Rh, col=C)
    eyes = []
    for ex in (-0.8, 0.8):
        ep = hc + Rh @ (np.array([ex, 0.35, 2.02]) * s)
        sc.box(ep, np.array([0.5, 0.22, 0.04]) * s, Rh, col=eye, emissive=True, outline=False)
        eyes.append(ep)
    sc.box(hc + Rh @ (np.array([0, -1.0, 2.02]) * s), np.array([0.9, 0.12, 0.04]) * s, Rh, col=CYAN, emissive=True, outline=False)
    return eyes, hc


def exhaust(f, x, y, size_px, t, length=None):
    """rocket exhaust pointing DOWN from (x, y): glow + downward flame particles."""
    L = length if length and length > 0 else size_px * 1.2
    aura(f, x, y + size_px * 0.05, size_px * 0.45, (255, 150, 50), t, 0.9)
    d = ImageDraw.Draw(f)
    rnd = random.Random(11)
    for i in range(26):
        ph = (t * 3.2 + rnd.random()) % 1
        px = x + rnd.uniform(-0.18, 0.18) * size_px * (1 + ph)
        py = y + ph * min(L, size_px * 1.6)
        r = size_px * (0.13 - 0.06 * ph) * rnd.uniform(0.7, 1.2)
        col = lerpc((255, 245, 170), (239, 68, 68), ph)
        if r > 1:
            d.ellipse((px - r, py - r, px + r, py + r), fill=col + (int(255 * (1 - ph * 0.7)),))


def label(f, t, t0, num, txt, col=(202, 138, 4)):
    paste(f, toast(num, txt, col), 540, 1560, scale=pop(t, t0 - 0.05) * 1.05)


def shake(f, fi, amt):
    r = random.Random(fi)
    return f.transform(f.size, Image.AFFINE, (1, 0, r.uniform(-amt, amt), 0, 1, r.uniform(-amt, amt)), resample=Image.BILINEAR)


# ================================================================= SHOTS
def sh_hook(t, S, fi):
    t1 = ls(S, "W1")
    if t < t1 - 0.2:
        p = ease_in_out(prog(t, 0, t1 - 0.2))
        cam = Cam((lerp(10, -4, p), lerp(70, 22, p), lerp(150, 30, p)), (0, lerp(5, 14, p), -90), 55)
        sc = Scene(cam)
        city(sc)
        for k in range(3):
            zc = -40 - k * 30 + (t * 40) % 30
            chariot(sc, (-12 + k * 12, 14 + 3 * k, zc), yaw=math.pi, t=t, rider=False)
        f = render_frame(sc)
        paste(f, text_fit("WHAT IF ANCIENT EGYPT", 104, 1010), 540, 330, scale=pop(t, wt(S, "W0", "What")))
        paste(f, text_fit("NEVER ENDED?", 150, 1000, fill=GOLD), 540, 480, scale=pop(t, wt(S, "W0", "never")))
        yp = pop(t, wt(S, "W0", "three"), 0.35)
        paste(f, text("YEAR 3026", 190, fill=(110, 235, 255)), 540, 1500, scale=yp * (1 + 0.03 * math.sin(t * 8)))
        if yp:
            for k in range(6):
                sparkle(f, 540 + 420 * math.cos(k + t * 2), 1500 + 120 * math.sin(k * 2 + t * 3), 28 * abs(math.sin(t * 4 + k)))
        flash(f, 1 - prog(t, 0, 0.4), (0, 0, 0))
        return f, None
    tt = t - t1
    p = ease_in_out(prog(t, t1 - 0.2, S["dur"]))
    cam = Cam((lerp(16, 6, p), lerp(9, 7.5, p), lerp(22, 15, p)), (0, 7.5, -10), 52)
    sc = Scene(cam)
    city(sc)
    sc.box((0, 1.5, 0), (5, 1.5, 5), col=GOLD)
    sc.box((0, 3.06, 0), (5.02, 0.06, 5.02), col=CYAN, emissive=True, outline=False)
    ph = character(sc, (0, 3.1, 0), yaw=0.35, s=1.25, skin=(198, 134, 66), shirt=(245, 245, 240), pants=(245, 245, 240),
                   hair=GOLD, visor=(40, 220, 255), expr="smile", armL=(0.9, -0.6), armR=(0.9, -0.6), ground=3.1)
    sc_aura(sc, ph["chest"], 6, GOLD, t, strength=0.6)
    for k in range(3):
        zc = 40 - ((t * 45 + k * 35) % 120)
        chariot(sc, (-30 + k * 9, 12 + 2 * k, zc), yaw=math.pi, t=t, rider=False)
    f = render_frame(sc)
    flash(f, 1 - prog(t, t1 - 0.2, t1 + 0.05))
    return f, 470


def sh_c4(t, S, fi):
    t_n = ls(S, "W2")
    t_snd = wt(S, "W2", "faster")
    z0 = -110 + t * 26
    lead = min(z0, 18)
    cam = Cam((16, 9, 42), (0, 8, lerp(-60, lead - 4, prog(t, 0, S["dur"]))), 50)
    sc = Scene(cam)
    city(sc)
    infos = []
    for k, (dx, dz, dy) in enumerate(((-3, 0, 7), (4, 6, 8.5), (0, -9, 10))):
        boost = 1 + (2.2 * ease_out(prog(t, t_snd, t_snd + 0.8)) if k == 0 else 0)
        zz = z0 - 4 + dz - (t - t_snd) * 30 * (boost - 1) if t > t_snd and k == 0 else z0 - 4 + dz
        bob = 0.4 * math.sin(t * 5 + k)
        back, info = chariot(sc, (dx, dy + bob, zz), yaw=math.pi, t=t)
        infos.append((back, info, k))
    f = render_frame(sc)
    for back, info, k in infos:
        s = cam.screen(back)
        if s:
            kk = cam.px_per_unit(s[2])
            fire(f, s[0], s[1] + kk * 0.3, kk * 0.9, t, seed=k)
            aura(f, s[0], s[1], kk * 1.6, (255, 150, 60), t, 0.7)
            speed_lines(f, s[0], s[1] - kk * 1.5, kk * 1.3, 1, t + k, (255, 230, 200), 6)
    if t > t_snd:
        s = cam.screen(infos[0][0])
        if s:
            pr = prog(t, t_snd, t_snd + 0.7)
            ring2d(f, s[0], s[1], 60 + 800 * ease_out(pr), 30 * (1 - pr) + 3, (255, 255, 255), 1 - pr)
            ring2d(f, s[0], s[1], 30 + 500 * ease_out(pr), 18 * (1 - pr) + 3, (110, 235, 255), 1 - pr)
        if t < t_snd + 0.35:
            f = shake(f, fi, 14)
        flash(f, 0.6 * (1 - prog(t, t_snd, t_snd + 0.2)))
    label(f, t, t_n, "#4", "FLYING CHARIOTS")
    flash(f, 1 - prog(t, 0, 0.15))
    return f, 470


def sh_c3(t, S, fi):
    t_n = ls(S, "W3")
    t_robot = wt(S, "W3", "robot")
    t_guard = wt(S, "W3", "guards")
    t_day = wt(S, "W3", "day")
    t_night = wt(S, "W3", "night")
    p = ease_in_out(prog(t, 0, S["dur"]))
    cam = Cam((lerp(-14, -24, p), lerp(4, 6, p), lerp(34, 22, p)), (-46, lerp(12, 16, p), -22), 55)
    kind = "day" if t_day - 0.05 < t < t_night - 0.05 else "night"
    sc = Scene(cam)
    city(sc)
    hy = 0.0
    if t > t_guard:
        hy = 0.45 * math.sin((t - t_guard) * 2.2)
    eyes, hc = sphinx(sc, -46, -28, 2.0, head_yaw=0.35 + hy, eye=(255, 50, 60) if t > t_robot else (90, 40, 40))
    f = render_frame(sc, kind, SAND if kind == "night" else (214, 176, 120))
    if t > t_robot:
        for ep in eyes:
            s = cam.screen(ep)
            if s:
                aura(f, s[0], s[1], cam.px_per_unit(s[2]) * 1.4, (255, 60, 60), t, 0.9)
    if t > t_guard:
        s0 = cam.screen(eyes[0] * 0.5 + eyes[1] * 0.5)
        sweep = math.sin((t - t_guard) * 2.2)
        tgt = cam.screen((-30 + 14 * sweep, 0, 14))
        if s0 and tgt:
            d = ImageDraw.Draw(f)
            d.line((s0[0], s0[1], tgt[0], tgt[1]), fill=(255, 60, 60, 120), width=26)
            d.line((s0[0], s0[1], tgt[0], tgt[1]), fill=(255, 200, 200, 255), width=8)
            ring2d(f, tgt[0], tgt[1], 40 + 10 * math.sin(t * 20), 6, (255, 80, 80), 0.9)
    if t_robot < t < t_robot + 0.3:
        flash(f, 0.4 * (1 - prog(t, t_robot, t_robot + 0.3)), (255, 80, 80))
    label(f, t, t_n, "#3", "ROBOT SPHINX", (190, 30, 60))
    flash(f, 1 - prog(t, 0, 0.15))
    return f, 470


def sh_c2(t, S, fi):
    t_n = ls(S, "W4")
    t_br = wt(S, "W4", "breaks")
    t_50 = wt(S, "W4", "Fifty")
    PZ, PB, PN, PH = -150, 110, 34, 3.6
    top = PN * PH
    p = ease_in_out(prog(t, 0.2, t_50 - 0.3))
    cam = Cam((lerp(55, 120, p), lerp(4, 150, p), lerp(-60, 10, p)), (0, lerp(30, top * 0.85, p), PZ), 56)
    sc = Scene(cam)
    nile(sc)
    for x, z, h in OBEL[:4]:
        obelisk(sc, x, z, h)
    pyramid(sc, 0, PZ, PB, PN, PH)
    f = render_frame(sc)
    # cloud layer at y ~ 70
    cs = cam.screen((0, 72, PZ))
    if cs:
        band = int(cs[1])
        a = 0.85
        for k in range(9):
            cx = (k * 160 + t * 40) % (W + 400) - 200
            paste(f, cloud(380, (235, 200, 245)), cx, band + 30 * math.sin(k), alpha=a)
        if t > t_br:
            for k in range(6):
                pr = prog(t, t_br, t_br + 1.2)
                paste(f, cloud(300, (255, 230, 250)), 540 + (k - 2.5) * 170 * (1 + 2 * pr), band - 40, alpha=a * (1 - pr))
    if t > t_50 - 0.1:
        rr = random.Random(5)
        for k in range(60):
            lx, ly = rr.uniform(-1, 1), rr.uniform(0.05, 0.9)
            w_at = PB / 2 * (1 - ly)
            s = cam.screen((lx * w_at, ly * top, PZ + w_at + 0.2))
            if s and (rr.random() < prog(t, t_50, t_50 + 1.0)):
                sparkle(f, s[0], s[1], 8 + 6 * abs(math.sin(t * 6 + k)), (255, 240, 170))
        paste(f, text("50,000", 170, fill=GOLD), 540, 1110, scale=pop(t, t_50) * (1 + 0.03 * math.sin(t * 8)))
        paste(f, text("PEOPLE LIVE INSIDE", 84), 540, 1250, scale=pop(t, t_50 + 0.2))
    label(f, t, t_n, "#2", "SKY PYRAMID", (37, 99, 235))
    flash(f, 1 - prog(t, 0, 0.15))
    return f, 470


def sh_build(t, S, fi):
    p = prog(t, 0, S["dur"])
    cam = Cam((0, 5, lerp(60, 40, p)), (0, 14, -80), 52)
    sc = Scene(cam)
    city(sc)
    f = render_frame(sc)
    dark = Image.new("RGBA", (W, H), (5, 0, 20, int(150 + 60 * p)))
    f.alpha_composite(dark)
    f.alpha_composite(vignette(0.7))
    t1 = wt(S, "W5", "one")
    s1 = pop(t, wt(S, "W5", "number"), 0.3)
    if s1:
        g = random.Random(int(t * 12))
        jx = g.uniform(-8, 8) if t > t1 else 0
        paste(f, text("#1", 300, fill=GOLD), 540 + jx, 900, scale=s1 * (1 + 0.04 * math.sin(t * 10)))
        paste(f, text("???", 160, fill=(255, 255, 255)), 540 - jx, 1150, scale=pop(t, t1))
    if t > t1:
        f = shake(f, fi, 3 + 6 * prog(t, t1, S["dur"]))
    return f, 470


def sh_reveal(t, S, fi):
    t_rk = wt(S, "W6", "rocket")
    t_mid = ls(S, "W7")
    t_launch = wt(S, "W7", "launched")
    t_stars = wt(S, "W7", "stars")

    def lift(i):
        start = t_rk + 0.3 if i == 0 else t_launch - 0.2 + 0.12 * i
        if t < start:
            return 0.0
        u = t - start
        return 3 * u * u + 2 * u

    up = ease_in_out(prog(t, t_launch, S["dur"]))
    ly = lift(0)
    ly2 = min(ly, 170)
    cam = Cam((lerp(10, 40, up), 0.75 * ly2 + 9, lerp(22, 75, up)), (-46, ly2 + 10, -70), 58)
    sc = Scene(cam)
    city(sc, lift=lift)
    f = render_frame(sc)
    for i, (x, z, b, n, sh) in enumerate(CITY_PYR):
        y0 = lift(i)
        if y0 <= 0:
            if t > t_rk - 0.1 and i == 0:
                s = cam.screen((x, 0.5, z + b / 2))
                if s:
                    dust(f, s[0], s[1], cam.px_per_unit(s[2]) * 6, (t - t_rk) % 1)
            continue
        base = cam.screen((x, y0, z))
        if base:
            k = cam.px_per_unit(base[2])
            gnd = cam.screen((x, 0.3, z))
            colb = (gnd[1] if gnd else H + 200) - base[1]
            if colb > 10:
                beam(f, base[0], base[1] + colb, base[1], k * b * 0.8, (255, 170, 60), 0.95)
                beam(f, base[0], base[1] + colb * 0.7, base[1], k * b * 0.35, (255, 245, 200), 1.0)
            exhaust(f, base[0], base[1], k * b, t, colb)
            for q in range(4):
                sm = cam.screen((x + (q - 1.5) * b * 0.3, max(0.5, y0 - 6 - q * 3), z))
                if sm:
                    rr = k * b * 0.18 * (1 + q * 0.3)
                    paste(f, glow(120, (200, 190, 210)), sm[0], sm[1], scale=rr / 120 * 2, alpha=0.8)
    if t > t_rk:
        label(f, t, t_rk, "#1", "PYRAMID ROCKETS", (220, 38, 38))
    if t_rk < t < t_rk + 0.5 or t > t_launch - 0.2:
        f = shake(f, fi, 10 if t < t_launch else 16 * (1 - 0.6 * up))
    flash(f, 0.9 * (1 - prog(t, t_rk, t_rk + 0.25)) if t > t_rk else 0)
    flash(f, 0.5 * (1 - prog(t, t_launch, t_launch + 0.3)) if t > t_launch else 0, (255, 200, 120))
    if t > t_stars:
        for k in range(10):
            sparkle(f, random.Random(k).uniform(80, 1000), random.Random(k + 50).uniform(150, 800), 20 * abs(math.sin(t * 5 + k)))
    return f, 470


def sh_choice(t, S, fi):
    tA = wt(S, "W8", "flying")
    tB = wt(S, "W8", "pyramid")
    tC = wt(S, "W9", "Comment")
    tF = wt(S, "W9", "follow")
    # top: chariot
    camA = Cam((10, 6.5, 17), (0, 3.4, -2), 46)
    sa = Scene(camA)
    city(sa)
    back, _ = chariot(sa, (0, 2.5 + 0.4 * math.sin(t * 3), -2), yaw=math.pi * 0.85 + 0.1 * math.sin(t), t=t)
    A = render_frame(sa)
    s = camA.screen(back)
    if s:
        fire(A, s[0], s[1], camA.px_per_unit(s[2]) * 0.9, t, seed=3)
    # bottom: rocket pyramid
    camB = Cam((30, 22, 62), (0, 17, -20), 52)
    sb = Scene(camB)
    y0 = 14 + 2 * math.sin(t * 2)
    pyramid(sb, 0, -20, 30, 9, 2.4, y0=y0)
    B = sb.render(night_sky(), ground_col=SAND, grid=6.0).resize((W, H), Image.LANCZOS)
    bs = camB.screen((0, y0, -20))
    if bs:
        k = camB.px_per_unit(bs[2])
        exhaust(B, bs[0], bs[1], k * 30, t, k * 14)
    f = Image.new("RGBA", (W, H))
    f.alpha_composite(A.crop((0, 480, W, 480 + H // 2)), (0, 0))
    f.alpha_composite(B.crop((0, 380, W, 380 + H // 2)), (0, H // 2))
    d = ImageDraw.Draw(f)
    d.rectangle((0, H // 2 - 8, W, H // 2 + 8), fill=(20, 20, 35, 255))
    d.rounded_rectangle((20, H // 2 - 75, W - 20, H // 2 + 75), radius=30, fill=(15, 10, 35, 230))
    for (yy, num, tt0, col) in ((760, "1", tA, (37, 99, 235)), (H - 200, "2", tB, (220, 38, 38))):
        sp = pop(t, tt0 - 0.05)
        if sp:
            d2 = ImageDraw.Draw(f)
            r = 95 * sp
            d2.ellipse((110 - r, yy - r, 110 + r, yy + r), fill=col + (255,), outline=(20, 20, 35, 255), width=8)
            paste(f, text(num, 130), 110, yy + 4, scale=sp)
    paste(f, text("FLYING CHARIOT", 76), 600, 790, scale=pop(t, tA))
    paste(f, text("PYRAMID ROCKET", 76), 600, H - 170, scale=pop(t, tB))
    paste(f, text_fit("WHICH ONE WOULD YOU CHOOSE?", 92, 1040, fill=GOLD), 540, H // 2, scale=pop(t, wt(S, "W8", "which")))
    if t > tC:
        paste(f, toast("COMMENT 1 OR 2", "FOLLOW FOR MORE WHAT IFs", (147, 51, 234)), 540, H // 2 + 200, scale=pop(t, tC) * (1 + 0.03 * math.sin(t * 9)))
    flash(f, 1 - prog(t, 0, 0.15))
    return f, 230


SHOT_FN = dict(hook=sh_hook, c4=sh_c4, c3=sh_c3, c2=sh_c2, build=sh_build, reveal=sh_reveal, choice=sh_choice)
