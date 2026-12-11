import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "engine"))
MODELS = os.path.expanduser("~/models")
from kit import *
import kit

kit.load_timing(HERE + "/vo/timing.json")

SPEC = [
    ("intro", [("L0", 0.4)], 0.6),
    ("school", [("L1", 0.15)], 0.35),
    ("tricks", [("L1b", 0.15), ("L1c", 0.15)], 0.4),
    ("noob", [("L2", 0.3), ("L2b", 0.2)], 0.4),
    ("tries", [("L3", 0.15), ("L3b", 0.2)], 0.4),
    ("laugh", [("L4", 0.15)], 0.5),
    ("climb", [("L5", 0.2), ("L5b", 0.15)], 0.4),
    ("storm", [("L6", 0.25), ("L6b", 0.15), ("L6c", 0.15)], 0.35),
    ("rescue", [("L7", 0.2), ("L7b", 0.15)], 0.4),
    ("rope", [("L8", 0.15)], 0.5),
    ("fly", [("L9", 0.2)], 0.6),
    ("outro", [("L10", 0.2)], 1.0),
]

SHOTS = build(SPEC)
TOTAL = sum(s["dur"] for s in SHOTS)

KIDS = ("zoomy", "sky", "blaze", "titan")
TOWER = (0.0, 0.0, -4.0)   # tower base centre
TH = 26.0                  # tower height
TW = 3.6                   # tower half width


def shake(f, fi, amt=14):
    r = random.Random(fi)
    return f.transform(f.size, Image.AFFINE, (1, 0, r.uniform(-amt, amt), 0, 1, r.uniform(-amt, amt)), resample=Image.BILINEAR)


def flyer(sc, who, pos, yaw, t, lean=1.05, ph=0.0, expr="laugh", s=1.0, **kw):
    w = math.sin(t * 7 + ph)
    kw.setdefault("armL", (2.85 + 0.06 * w, 0.18))
    kw.setdefault("armR", (2.85 - 0.06 * w, 0.18))
    kw.setdefault("legL", 0.15 * w)
    kw.setdefault("legR", -0.15 * w)
    return person(sc, who, pos, yaw=yaw, lean=lean, expr=expr, s=s, **kw)


def climber(sc, pos, yaw, t, speed=9.0, expr="determined", s=1.0):
    w = math.sin(t * speed)
    return person(sc, "noob", pos, yaw=yaw, expr=expr, s=s, armL=(2.75 + 0.3 * w, 0.1), armR=(2.75 - 0.3 * w, 0.1), legL=-0.5 * w - 0.3, legR=0.5 * w - 0.3)


def house(sc, pos, s=1.0):
    p = np.asarray(pos, float)
    sc.box(p + np.array([0, 3, 0]) * s, np.array([4, 3, 4]) * s, None, (254, 215, 170))
    sc.box(p + np.array([0, 2, 4.02]) * s, np.array([0.9, 2, 0.05]) * s, None, (146, 64, 14))
    for sx in (-2.4, 2.4):
        sc.box(p + np.array([sx, 3.8, 4.02]) * s, np.array([0.8, 0.8, 0.05]) * s, None, (125, 211, 252))
    for side in (-1, 1):
        R = Rz(side * 0.62)
        sc.box(p + np.array([side * 2.2, 7.4, 0]) * s, np.array([2.9, 0.3, 4.4]) * s, R, (220, 38, 38))


def school(sc, pos):
    p = np.asarray(pos, float)
    sc.box(p + (0, 4, 0), (8, 4, 4), col=(248, 113, 113))
    sc.box(p + (0, 8.4, 0), (8.6, 0.4, 4.6), col=(250, 204, 21))
    sc.box(p + (0, 10.5, 0), (1.6, 1.8, 1.6), col=(248, 113, 113))
    sc.box(p + (0, 10.8, 1.62), (0.9, 0.9, 0.04), col=(255, 255, 255))
    for x in (-5.5, -2.5, 2.5, 5.5):
        sc.box(p + (x, 5.2, 4.03), (1.0, 1.0, 0.04), col=(125, 211, 252))
    sc.box(p + (0, 1.8, 4.03), (1.2, 1.8, 0.04), col=(146, 64, 14))


def tree(sc, pos, h=10.0):
    p = np.asarray(pos, float)
    sc.box(p + (0, h / 2, 0), (0.9, h / 2, 0.9), col=(133, 77, 14))
    sc.box(p + (0, h + 1.6, 0), (3.4, 2.4, 3.4), col=(34, 160, 70))


def tower(sc, storm=True):
    x, _, z = TOWER
    seg = TH / 4
    cols = [(148, 163, 184), (100, 116, 139)] * 2
    for i in range(4):
        sc.box((x, seg * i + seg / 2, z), (TW, seg / 2, TW), col=cols[i])
    for i in range(4):
        for sx in (-1.6, 1.6):
            sc.box((x + sx, seg * i + seg * 0.55, z + TW + 0.02), (0.6, 0.8, 0.03), col=(254, 240, 138) if storm else (125, 211, 252), outline=False)
    sc.box((x, TH + 0.3, z), (TW + 0.6, 0.3, TW + 0.6), col=(250, 204, 21))
    sc.box((x + TW - 0.2, TH + 2.6, z - TW + 0.2), (0.12, 2.3, 0.12), col=(60, 60, 70))
    sc.box((x + TW + 0.8, TH + 4.2, z - TW + 0.2), (1.0, 0.6, 0.05), col=(239, 68, 68))


def mountain(sc, pos, s=1.0):
    p = np.asarray(pos, float)
    for i, (hw, col) in enumerate(((9, (120, 113, 108)), (7, (140, 133, 128)), (5, (120, 113, 108)), (3.2, (160, 153, 148)), (1.8, (255, 255, 255)))):
        sc.box(p + np.array([0, 1.5 + 3 * i, 0]) * s, np.array([hw, 1.5, hw]) * s, None, col)


def storm_sky():
    if "storm" not in kit.SKY_CACHE:
        im = gradient((38, 44, 72), (96, 104, 136), h=RH, w=RW)
        for cx, cy, w in [(300, 300, 700), (1500, 200, 640), (1900, 700, 520), (600, 900, 560), (1200, 550, 600), (100, 650, 500)]:
            im.alpha_composite(cloud(w, (90, 96, 120)), (cx - w // 2, cy))
        kit.SKY_CACHE["storm"] = im
    return "storm"


def rain(frame, t, n=90, wind=0.35, a=150):
    d = ImageDraw.Draw(frame)
    rnd = random.Random(3)
    for i in range(n):
        x0 = rnd.uniform(-300, W + 300)
        sp = rnd.uniform(1800, 2600)
        y = (rnd.uniform(0, H) + t * sp) % (H + 200) - 100
        x = x0 + (y * wind)
        L = rnd.uniform(40, 80)
        d.line([(x, y), (x + L * wind, y + L)], fill=(200, 215, 255, a), width=4)


def wind_lines(frame, t, n=9, y0=300, y1=1700, a=200):
    d = ImageDraw.Draw(frame)
    rnd = random.Random(11)
    for i in range(n):
        y = rnd.uniform(y0, y1)
        ph = (t * 1.6 + rnd.random()) % 1
        x = -400 + ph * (W + 800)
        L = rnd.uniform(160, 320)
        pts = [(x - L + k * L / 6, y + 14 * math.sin(k * 1.2 + t * 6)) for k in range(7)]
        d.line(pts, fill=(255, 255, 255, int(a * (1 - abs(ph - 0.5) * 1.6))), width=8, joint="curve")


def gray(img):
    return img.convert("L").convert("RGBA")


def bonk(f, cam, P, t, t0, label="CRASH!", size=150, rot=-8, y=None):
    s = cam.screen(P)
    if not s:
        return
    if t > t0:
        dust(f, s[0], s[1] + 40, cam.px_per_unit(s[2]) * 2.2, prog(t, t0, t0 + 0.7))
        stars_spin(f, s[0], s[1] - 60, t, 90)
        paste(f, text(label, size, fill=(250, 204, 21)), 540, y if y else 1500, scale=pop(t, t0 - 0.03) * (1 + 0.04 * math.sin(t * 14)), rot=rot)


# ================================================================= SHOTS
def sh_intro(t, S, fi):
    a = 0.35 + 0.18 * t
    cam = Cam((34 * math.sin(a), 2.5, 34 * math.cos(a)), (0, 8.5, 0), 58)
    sc = Scene(cam)
    world(sc, obby=False, tower=False, pads=False)
    infos = []
    for i, who in enumerate(KIDS):
        ang = t * 0.8 + i * math.pi / 2
        r = 8
        x, z = r * math.cos(ang), r * math.sin(ang)
        y = 7.5 + 1.0 * math.sin(t * 2 + i)
        yaw = math.atan2(-math.sin(ang), math.cos(ang)) + math.pi
        infos.append((who, flyer(sc, who, (x, y, z), yaw, t, lean=0.95, ph=i)))
    f = finish(sc)
    for who, inf in infos:
        tag(f, cam, inf, who)
    paste(f, text_fit("IN THIS WORLD...", 150, 1000), 540, 330, scale=pop(t, ls(S, "L0") - 0.05))
    paste(f, text_fit("EVERYONE CAN", 120, 1000), 540, 520, scale=pop(t, wt(S, "L0", "everyone")))
    pb = pop(t, wt(S, "L0", "fly"), 0.35)
    paste(f, text_fit("FLY!", 260, 1040, fill=(250, 204, 21)), 540, 1560, scale=pb * (1 + 0.05 * math.sin(t * 9)))
    if pb:
        for k in range(6):
            sparkle(f, 540 + 380 * math.cos(k + t * 2), 1560 + 140 * math.sin(k * 2 + t * 3), 30 * abs(math.sin(t * 4 + k)))
    flash(f, 1 - prog(t, 0, 0.35), (0, 0, 0))
    return f, None


def sh_school(t, S, fi):
    t_z = wt(S, "L1", "Zoomy")
    t_fast = wt(S, "L1", "fastest")
    cam = Cam((0, 5.0, 30), (1, 6.5, 0), 58)
    sc = Scene(cam)
    world(sc, obby=False, tower=False, pads=False)
    school(sc, (10, 0, -16))
    infos = []
    for i, who in enumerate(("sky", "blaze", "titan")):
        x = -11 + 4.0 * t - i * 4.0
        infos.append((who, flyer(sc, who, (x, 5.0 + 2.2 * (i % 2) + 0.4 * math.sin(t * 3 + i), -2 - i * 2.0), 1.0, t, ph=i, lean=0.9)))
    zx = lerp(-30, 30, prog(t, t_z - 0.3, t_fast + 1.2))
    zx = -4 + (zx + 4) * (0.35 if abs(zx + 4) < 8 else 1) if False else zx
    zx = lerp(-24, -2, ease_out(prog(t, t_z - 0.3, t_fast))) + 26 * prog(t, t_fast + 0.5, t_fast + 1.2)
    zi = flyer(sc, "zoomy", (zx, 3.2, 3.5), 1.0, t, lean=1.2, expr="grin")
    f = finish(sc)
    s = cam.screen((10, 11.5, -14))
    if s:
        paste(f, text("SCHOOL", 54, fill=(255, 255, 255)), s[0], s[1], scale=0.9)
    for who, inf in infos:
        tag(f, cam, inf, who)
    tag(f, cam, zi, "zoomy")
    if t > t_z - 0.2:
        s = cam.screen(zi["chest"])
        if s:
            k = cam.px_per_unit(s[2])
            speed_lines(f, s[0] - k * 2, s[1], k * 3, -1, t, (255, 255, 255), 9)
    if t > t_fast - 0.05:
        paste(f, toast("FASTEST:", "ZOOMY", (37, 99, 235)), 540, 1560, scale=pop(t, t_fast - 0.05))
    flash(f, 1 - prog(t, 0, 0.15))
    return f, 470


def sh_tricks(t, S, fi):
    t_ti = ls(S, "L1c")
    t_house = wt(S, "L1c", "house")
    if t < t_ti - 0.1:
        t0 = ls(S, "L1b")
        cam = Cam((0, 5.0, 24), (0, 7.5, 0), 56)
        sc = Scene(cam)
        world(sc, obby=False, tower=False, pads=False)
        ang = max(0.0, t - t0 - 0.1) * 2 * math.pi * 2.2
        r = 3.2
        cx, cy = 0, 5.2
        x, y = cx + r * math.sin(ang), cy - r * math.cos(ang)
        # body faces the direction of travel around the loop (in the x-y plane)
        ln = -ang + math.pi / 2 if ang > 0 else 0.9
        Rc = Ry(math.pi / 2) @ Rx(ln)
        feet = np.array([x, y, 1.5]) - Rc @ np.array([0, 2.8, 0])
        si = person(sc, "sky", feet, yaw=math.pi / 2, lean=ln, expr="laugh", armL=(2.85, 0.15), armR=(2.85, 0.15))
        f = finish(sc)
        c = cam.screen((cx, cy, 1.5))
        if c and ang > 0:
            k = cam.px_per_unit(c[2])
            for j in range(14):
                aa = ang - j * 0.28
                sparkle(f, c[0] + k * (r + 1.5) * math.sin(aa), c[1] + k * (r + 1.5) * math.cos(aa), 26 * (1 - j / 14), RAINBOW[j % 6])
        tag(f, cam, si, "sky")
        loops = min(10, int(prog(t, t0 + 0.1, ls(S, "L1b") + T["L1b"]["dur"]) * 10 + 0.001))
        paste(f, toast("LOOPS:", str(loops), (147, 51, 234)), 540, 1560, scale=pop(t, wt(S, "L1b", "loops") - 0.3))
        flash(f, 1 - prog(t, 0, 0.15))
        return f, 470
    tt = t - t_ti
    cam = Cam((4 + 0.6 * tt, 4.0, 30), (0, 8.0, 0), 58)
    sc = Scene(cam)
    world(sc, obby=False, tower=False, pads=False)
    tx = -6 + 2.4 * tt
    ty = 3.2 + 0.5 * math.sin(t * 2.5)
    ti = person(sc, "titan", (tx, ty, 0), yaw=0.5, s=1.15, lean=0.15, expr="grin", armL=(0.15, 2.7), armR=(0.15, 2.7), legL=0.2, legR=-0.1)
    hy = ti["top"][1] + 0.3
    house(sc, (tx, hy, -0.6), 0.5)
    f = finish(sc)
    tag(f, cam, ti, "titan", extra_y=-0.6)
    if t > t_house - 0.05:
        paste(f, toast("CARRYING:", "HOUSE", (22, 163, 74)), 540, 1560, scale=pop(t, t_house - 0.05))
    flash(f, 1 - prog(t, t_ti - 0.1, t_ti + 0.05))
    return f, 470


def sh_noob(t, S, fi):
    t_ex = wt(S, "L2", "except")
    t_nb = wt(S, "L2", "Noob")
    t_j = wt(S, "L2b", "jumps")
    t_fall = wt(S, "L2b", "falls")
    t_face = wt(S, "L2b", "face")
    if t < t_ex - 0.05:
        cam = Cam((0, 4, 30), (0, 7, 0), 56)
        sc = Scene(cam)
        world(sc, obby=False, tower=False, pads=False)
        for i, who in enumerate(KIDS):
            x = (-10, -3.5, 3.5, 10)[i]
            flyer(sc, who, (x, 6 + (i % 2) * 1.5, 0), 0.0, 0.6, lean=0.2, ph=i, expr="grin", armL=(0.1, 2.6), armR=(0.1, 2.6))
        f = gray(finish(sc))
        f.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, 60)))
        return f, 470
    cam = Cam((9, 5.0, 18), (0.3, 4.4, 0), 52)
    sc = Scene(cam)
    world(sc, obby=False, tower=False, pads=False)
    y, lean, expr, arms = 0.0, 0.0, ("flat" if t < t_j else "determined"), idle(t)
    if t_j - 0.25 < t < t_j:
        y = 0
        arms = dict(armL=(-0.4, 0.2), armR=(-0.4, 0.2))
    elif t >= t_j:
        jp = prog(t, t_j, t_face)
        y = 2.0 * math.sin(math.pi * min(1.0, jp * 1.25)) if jp < 0.8 else 0.0
        fl = 1.2 * math.sin(t * 22)
        arms = dict(armL=(0.0, 1.4 + fl * 0.5), armR=(0.0, 1.4 + fl * 0.5))
        if t > t_fall:
            lean = 1.57 * ease_in_out(prog(t, t_fall, t_face))
            expr = "shock"
            y = max(y, 0.5 * prog(t, t_fall, t_face))
        if t >= t_face:
            y, lean = 0.5, 1.57
            arms = dict(armL=(2.9, 0.2), armR=(2.9, 0.2))
    info = person(sc, "noob", (-2.5, y, 0), yaw=1.57, lean=lean, expr=expr, **arms) if t > t_nb - 0.1 else None
    f = finish(sc)
    if info:
        tag(f, cam, info, "noob", extra_y=0)
        if t < t_j:
            paste(f, toast("FLY:", "NONE", (220, 38, 38)), 540, 1560, scale=pop(t, t_nb + 0.1))
        if t_j < t < t_fall:
            for k in range(3):
                s = cam.screen(info["chest"] + np.array([0, -2.5 - k * 0.3, 0]))
                if s:
                    paste(f, text("FLAP", 60, fill=(255, 255, 255)), s[0] + (k - 1) * 170, s[1] + 60 + 15 * math.sin(t * 20 + k), scale=pop(t, t_j + 0.12 * k), rot=(k - 1) * 10)
        bonk(f, cam, (0.0, 0.6, 0), t, t_face, "OOF!", 170)
    if t_face < t < t_face + 0.3:
        f = shake(f, fi, 16)
    flash(f, 1 - prog(t, t_ex - 0.05, t_ex + 0.1))
    return f, 470


def paper_wings(sc, info, pos, yaw, flap, s=1.0):
    R = Ry(yaw)
    p = np.asarray(pos, float)
    for side in (-1, 1):
        Rw = R @ Rz(side * flap)
        c = p + R @ (np.array([0, 3.6, -0.3]) * s) + Rw @ (np.array([side * 2.9, 0, 0]) * s)
        sc.box(c, np.array([2.2, 0.06, 1.1]) * s, Rw, (255, 255, 255))
        for k in (-0.5, 0.2):
            sc.box(c + Rw @ (np.array([0, 0.07, k]) * s), np.array([2.0, 0.02, 0.06]) * s, Rw, (96, 165, 250), outline=False)


def fan(sc, pos, t, on=True):
    p = np.asarray(pos, float)
    sc.box(p + (0, 1.5, 0), (0.6, 1.5, 0.6), col=(100, 116, 139))
    sc.box(p + (0, 5.0, 0), (0.6, 2.6, 2.6), col=(226, 232, 240))
    sc.box(p + (0.62, 5.0, 0), (0.05, 2.2, 2.2), col=(30, 41, 59), outline=False)
    a = t * 25 if on else 0.4
    for k in range(3):
        R = Rx(a + k * 2 * math.pi / 3)
        sc.box(p + (0.75, 5.0, 0) + R @ np.array([0, 1.0, 0]), (0.06, 0.95, 0.35), R, (96, 165, 250))
    sc.box(p + (0.8, 5.0, 0), (0.12, 0.3, 0.3), col=(250, 204, 21))


def sh_tries(t, S, fi):
    t_w = wt(S, "L3", "wings")
    t_c1 = wt(S, "L3", "Crash")
    t_b = ls(S, "L3b")
    t_fan = wt(S, "L3b", "fan")
    t_c2 = wt(S, "L3b", "Crash")
    if t < t_b - 0.1:
        cam = Cam((5.5, 5.5, 19), (1.8, 3.8, 0), 54)
        sc = Scene(cam)
        world(sc, obby=False, tower=False, pads=False)
        sc.box((-2, 1.5, 0), (1.6, 1.5, 1.6), col=(180, 83, 9))
        sc.box((-2, 1.5, 1.62), (1.3, 0.12, 0.03), col=(120, 53, 15), outline=False)
        jp = prog(t, t_w + 0.1, t_c1)
        x = lerp(-2, 0.5, jp)
        y = 3.0 + 2.2 * math.sin(math.pi * jp * 0.6) - 3.0 * max(0, jp - 0.5) * 2 if jp > 0 else 3.0
        y = max(0.5 if t >= t_c1 else 0.0, y)
        lean = 1.57 * ease_in_out(prog(t, t_c1 - 0.35, t_c1))
        if t >= t_c1:
            x, y, lean = 0.5, 0.5, 1.57
        flap = 0.6 * math.sin(t * 20) if 0 < jp < 1 else 0.05
        expr = "determined" if jp < 0.5 else "shock"
        info = person(sc, "noob", (x, y, 0), yaw=1.57, lean=lean, expr=expr, armL=(0, 1.57), armR=(0, 1.57))
        if t < t_c1:
            paper_wings(sc, info, (x, y, 0), 1.57, flap)
        else:
            for k, (dx, dz, r) in enumerate(((-1.5, 2.0, 0.4), (2.5, -1.0, -0.6))):
                sc.box((x + dx, 0.08, dz), (1.8, 0.06, 0.9), Ry(r), (255, 255, 255))
        f = finish(sc)
        tag(f, cam, info, "noob", extra_y=0)
        paste(f, toast("PAPER WINGS", None, (59, 130, 246)), 540, 1560, scale=pop(t, t_w - 0.1) if t < t_c1 else 0)
        bonk(f, cam, (x + 2.2, 0.8, 0), t, t_c1, "CRASH!", 170)
        if t_c1 < t < t_c1 + 0.3:
            f = shake(f, fi, 16)
        flash(f, 1 - prog(t, 0, 0.15))
        return f, 470
    cam = Cam((2.0, 5.5, 32), (2.0, 5.5, 0), 56)
    sc = Scene(cam)
    world(sc, obby=False, tower=False, pads=False)
    on = t > t_fan - 0.15
    fan(sc, (-5.5, 0, 0), t, on)
    tree(sc, (8.5, 0, -1.5), 5.0)
    bp = prog(t, t_fan + 0.1, t_c2)
    x = lerp(-2.0, 5.8, ease_in_out(bp))
    y = 5.5 * math.sin(math.pi * bp) + (0.5 if t >= t_c2 else 0)
    spin = bp * 4 * math.pi
    if t >= t_c2:
        x, y, spin = 6.0, 0.5, -1.57
    info = person(sc, "noob", (x, y, 0.5), yaw=1.57 + (0 if t >= t_c2 else 0), lean=-spin if bp > 0 else 0,
                  expr="shock" if t > t_fan else "determined", armL=(0, 2.2 if bp > 0 else 0.1), armR=(0, 2.2 if bp > 0 else 0.1),
                  legL=0.4 if bp > 0 else 0, legR=-0.4 if bp > 0 else 0)
    f = finish(sc)
    if on:
        s = cam.screen((-4.5, 5.0, 0))
        if s:
            k = cam.px_per_unit(s[2])
            d = ImageDraw.Draw(f)
            rnd = random.Random(2)
            for j in range(10):
                ph = (t * 2.4 + j / 10) % 1
                yy = s[1] + rnd.uniform(-1, 1) * k * 2.4
                xx = s[0] + ph * k * 16
                d.line([(xx, yy), (xx + k * 2.5, yy + 6 * math.sin(t * 9 + j))], fill=(255, 255, 255, int(220 * (1 - ph))), width=7)
    tag(f, cam, info, "noob", extra_y=0)
    if t < t_c2:
        paste(f, toast("GIANT FAN", None, (14, 165, 233)), 540, 1560, scale=pop(t, t_fan - 0.15))
    bonk(f, cam, (7.2, 1.0, 0.5), t, t_c2, "CRASH AGAIN!", 140)
    if t_c2 < t < t_c2 + 0.3:
        f = shake(f, fi, 18)
    flash(f, 1 - prog(t, t_b - 0.1, t_b + 0.05))
    return f, 470


def sh_laugh(t, S, fi):
    a = -0.1 + 0.05 * t
    cam = Cam((27 * math.sin(a), 6.5, 27 * math.cos(a)), (0, 8.5, -1), 54)
    sc = Scene(cam)
    world(sc, obby=False, tower=False, pads=False)
    ni = person(sc, "noob", (0, 0, 2), yaw=0.1, expr="sad", armL=(0.3, 0.1), armR=(0.3, 0.1), legL=1.4, legR=1.4)
    ring = []
    for i, who in enumerate(KIDS):
        ang = math.pi * (0.85 - 0.233 * i)
        px, pz = 7.0 * math.cos(ang), 1 - 5.0 * math.sin(ang)
        py = 3.2 + 0.6 * math.sin(t * 3 + i) + (i % 2) * 1.5
        yaw = math.atan2(0 - px, 2 - pz)
        arm = 0.3 + 0.25 * math.sin(t * 10 + i)
        ring.append((who, person(sc, who, (px, py, pz), yaw=yaw, expr="laugh", armL=(0.6, arm), armR=(0.6, arm), legL=0.3, legR=-0.2)))
    f = finish(sc)
    msgs = ["LOL", "just walk XD", "haha", "stay down there!"]
    for i, (who, inf) in enumerate(ring):
        tag(f, cam, inf, who)
        s = cam.screen(inf["top"] + np.array([0, 1.8, 0]))
        if s:
            bubble_at(f, msgs[i], min(860, max(220, s[0])), max(640, s[1]), pop(t, ls(S, "L4") + 0.15 * i))
    tag(f, cam, ni, "noob")
    paste(f, text("HA HA HA!", 120, fill=(250, 204, 21)), 540, 1560, scale=pop(t, wt(S, "L4", "laughed")) * (1 + 0.05 * math.sin(t * 14)), rot=-6)
    if t > wt(S, "L4", "ground"):
        paste(f, toast("NOOB:", "GROUNDED", (100, 116, 139)), 540, 1760, scale=pop(t, wt(S, "L4", "ground")))
    flash(f, 1 - prog(t, 0, 0.15))
    return f, 470


def sh_climb(t, S, fi):
    t_cl = wt(S, "L5", "climbed")
    t_ev = wt(S, "L5", "Every")
    t_tr = ls(S, "L5b")
    t_wa = wt(S, "L5b", "Walls")
    t_mo = wt(S, "L5b", "Even")
    t_mt = wt(S, "L5b", "mountains")
    if t < t_ev - 0.1:
        cam = Cam((5, 4.2, 14), (0.5, 3.6, 0), 52)
        sc = Scene(cam)
        world(sc, obby=False, tower=False, pads=False)
        rise = ease_out(prog(t, 0.1, 0.6))
        ni = person(sc, "noob", (0, 0, 0), yaw=-0.3, expr="determined" if t > 0.8 else "flat",
                    armL=(0.1, 0.1), armR=(0.9 * rise, 0.2), legL=1.4 * (1 - rise), legR=1.4 * (1 - rise))
        tree(sc, (-5, 0, -4), 10)
        f = finish(sc)
        tag(f, cam, ni, "noob")
        s = cam.screen(ni["top"] + np.array([0.8, 0.6, 0]))
        if s and t > 0.8:
            paste(f, text("!", 140, fill=(250, 204, 21)), s[0], s[1], scale=pop(t, 0.8))
        paste(f, toast("NEW IDEA", None, (234, 88, 12)), 540, 1560, scale=pop(t, wt(S, "L5", "something")))
        flash(f, 1 - prog(t, 0, 0.15))
        return f, 470
    if t < t_wa - 0.1:
        # trees (starts on "every day, he climbed")
        tt = t - t_ev
        cy = 1.0 + 2.6 * tt
        cam = Cam((9, cy + 3.5, 17), (0, cy + 3.0, -1), 54)
        sc = Scene(cam)
        world(sc, obby=False, tower=False, pads=False)
        tree(sc, (0, 0, -1.2), 16)
        ni = climber(sc, (0, cy - 1.5, 0.15), math.pi, t)
        f = finish(sc)
        tag(f, cam, ni, "noob")
        lvl = 1 + int(prog(t, t_ev, t_mt + 0.6) * 98)
        paste(f, toast("CLIMBING", "LEVEL %d" % lvl, (22, 163, 74)), 540, 1560, scale=pop(t, t_cl))
        flash(f, 1 - prog(t, t_ev - 0.1, t_ev + 0.05))
        return f, 470
    if t < t_mo - 0.1:
        tt = t - t_wa
        cy = 2.0 + 3.0 * tt
        cam = Cam((-8, cy + 3.5, 17), (0, cy + 3.0, -1), 54)
        sc = Scene(cam)
        world(sc, obby=False, tower=False, pads=False)
        for row in range(10):
            for col in range(-3, 4):
                off = 1.2 if row % 2 else 0
                sc.box((col * 2.4 + off, row * 1.2 + 0.6, -1.2), (1.15, 0.58, 0.9), col=(185, 28, 28) if (row + col) % 3 else (153, 27, 27))
        ni = climber(sc, (0, cy - 1.5, 0.0), math.pi, t)
        f = finish(sc)
        tag(f, cam, ni, "noob")
        lvl = 1 + int(prog(t, t_ev, t_mt + 0.6) * 98)
        paste(f, toast("CLIMBING", "LEVEL %d" % lvl, (22, 163, 74)), 540, 1560)
        flash(f, 1 - prog(t, t_wa - 0.1, t_wa + 0.05))
        return f, 470
    a = 0.3 * (t - t_mo)
    cam = Cam((30 * math.sin(0.4 + a), 12, 30 * math.cos(0.4 + a)), (0, 16.5, 0), 56)
    sc = Scene(cam)
    world(sc, obby=False, tower=False, pads=False)
    mountain(sc, (0, 0, 0))
    top = 15.0
    up = t > t_mt
    ni = person(sc, "noob", (0, top, 0), yaw=0.3, expr="laugh" if up else "determined", armL=(0, 2.6) if up else (0.1, 0.1), armR=(0, 2.6) if up else (0.1, 0.1))
    sc.box((1.6, top + 2.5, -0.5), (0.1, 2.5, 0.1), col=(60, 60, 70))
    sc.box((2.5, top + 4.4, -0.5), (0.9, 0.55, 0.05), col=(239, 68, 68))
    f = finish(sc)
    tag(f, cam, ni, "noob")
    if up:
        s = cam.screen(ni["chest"])
        if s:
            for k in range(8):
                sparkle(f, s[0] + 250 * math.cos(k * 0.8 + t * 3), s[1] + 200 * math.sin(k * 1.3 + t * 2), 24 * abs(math.sin(t * 5 + k)))
    lvl = 1 + int(prog(t, t_ev, t_mt + 0.6) * 98)
    gold = lvl >= 99
    paste(f, toast("CLIMBING", "LEVEL %d" % lvl, (202, 138, 4) if gold else (22, 163, 74)), 540, 1560, scale=1 + (0.15 * (1 - prog(t, t_mt + 0.6, t_mt + 0.9)) if gold else 0))
    flash(f, 1 - prog(t, t_mo - 0.1, t_mo + 0.05))
    return f, 470


def sh_storm(t, S, fi):
    storm_sky()
    t_st = wt(S, "L6", "storm")
    t_b = ls(S, "L6b")
    t_nb = wt(S, "L6b", "nobody")
    t_c = ls(S, "L6c")
    t_tow = wt(S, "L6c", "tower")
    dark = prog(t, t_st - 0.4, t_st + 0.3)
    if t < t_c - 0.1:
        wind = prog(t, t_b, t_b + 0.6)
        cam = Cam((0, 5, 26), (0, 7.5, 0), 58)
        sc = Scene(cam)
        world(sc, obby=False, tower=False, pads=False)
        infos = []
        for i, who in enumerate(KIDS):
            bx = (-6, -2, 2, 6)[i]
            by = 3.5 + (i % 2) * 2.0
            x = bx + wind * (3.5 * (t - t_b) + 1.5 * math.sin(t * 5 + i))
            y = by + wind * 1.5 * math.sin(t * 6 + i * 2)
            if wind > 0:
                inf = person(sc, who, (x, y, 0), yaw=0.0, lean=wind * (t - t_b) * 6 + i, expr="shock",
                             armL=(0.3, 2.0 + 0.5 * math.sin(t * 20 + i)), armR=(0.3, 2.0 + 0.5 * math.cos(t * 20 + i)), legL=0.4, legR=-0.4)
            else:
                inf = flyer(sc, who, (x, y, 0), 0.0, t, lean=0.3, ph=i, expr="shock" if t > t_st else "grin", armL=(0.1, 2.5), armR=(0.1, 2.5))
            infos.append((who, inf))
        f = finish(sc, "storm" if dark > 0.5 else "day", (70, 130, 60) if dark > 0.5 else (96, 190, 80))
        if 0 < dark < 1:
            f.alpha_composite(Image.new("RGBA", (W, H), (20, 24, 50, int(160 * (dark if dark < 0.5 else 1 - dark)))))
        for who, inf in infos:
            tag(f, cam, inf, who)
        if dark > 0.5:
            rain(f, t, wind=0.2 + 0.6 * wind)
        if wind > 0:
            wind_lines(f, t, 10, 600, 1500)
        if t > t_st:
            lt = (t - t_st) % 2.2
            if lt < 0.18:
                lightning(f, 780, 0, 700, 560, t, w=10, seed=int((t - t_st) / 2.2))
                flash(f, 0.35 * (1 - lt / 0.18))
        if t > t_nb - 0.05:
            paste(f, toast("FLYING:", "OFF", (220, 38, 38)), 540 + 6 * math.sin(t * 50), 1560, scale=pop(t, t_nb - 0.05))
        else:
            paste(f, toast("GIANT STORM", None, (71, 85, 105)), 540, 1560, scale=pop(t, t_st))
        if t_st < t < t_st + 0.3:
            f = shake(f, fi, 12)
        flash(f, 1 - prog(t, 0, 0.15))
        return f, 470
    # stuck on the tallest tower
    f_ = ease_in_out(prog(t, t_c - 0.1, t_tow + 0.3))
    cam = Cam((lerp(2, 6, f_), lerp(TH + 4, TH * 0.45, f_), lerp(16, 50, f_)), (0, lerp(TH + 0.5, TH * 0.82, f_), TOWER[2]), 58)
    sc = Scene(cam)
    world(sc, obby=False, tower=False, pads=False)
    tower(sc)
    tops = []
    for i, who in enumerate(KIDS):
        x = (-2.4, -0.8, 0.8, 2.4)[i]
        tops.append((who, person(sc, who, (x, TH + 0.6, TOWER[2] + 1.6 - (i % 2) * 1.2), yaw=0.0, s=0.75, expr="shock",
                                 armL=(0.2, 2.4 + 0.3 * math.sin(t * 12 + i)), armR=(0.2, 2.4 + 0.3 * math.cos(t * 12 + i)))))
    f = finish(sc, "storm", (70, 130, 60))
    for i, (who, inf) in enumerate(tops):
        tag(f, cam, inf, who)
    s = cam.screen((0, TH + 6.5, TOWER[2]))
    if s and t > wt(S, "L6c", "stuck"):
        bubble_at(f, "HELP!", s[0] - 200, max(640, s[1]), pop(t, wt(S, "L6c", "stuck")))
        bubble_at(f, "we can't fly!", s[0] + 170, max(700, s[1] + 60), pop(t, wt(S, "L6c", "stuck") + 0.3))
    rain(f, t, wind=0.7)
    wind_lines(f, t, 8, 600, 1400)
    if t > t_tow - 0.05:
        paste(f, toast("STUCK ON", "THE TALLEST TOWER", (220, 38, 38)), 540, 1560, scale=pop(t, t_tow - 0.05))
    flash(f, 1 - prog(t, t_c - 0.1, t_c + 0.05))
    return f, 470


def sh_rescue(t, S, fi):
    storm_sky()
    t_cl = wt(S, "L7", "climbs")
    t_up = ls(S, "L7b")
    ups = [wt(S, "L7b", "up", k) for k in range(3)]
    t_top = wt(S, "L7b", "top")
    face_z = TOWER[2] + TW + 0.55
    if t < t_cl - 0.05:
        cam = Cam((6, 3.5, face_z + 22), (0, 7.0, face_z), 56)
        sc = Scene(cam)
        world(sc, obby=False, tower=False, pads=False)
        tower(sc)
        look = ease_in_out(prog(t, 0.2, 0.8))
        ni = person(sc, "noob", (0, 0, face_z + 2.5), yaw=lerp(0.3, math.pi * 0.9, look), expr="determined", head_tilt=0,
                    armL=(0.1, 0.1), armR=(0.1, 0.1))
        f = finish(sc, "storm", (70, 130, 60))
        tag(f, cam, ni, "noob")
        paste(f, toast("NOOB:", "CAN'T FLY", (100, 116, 139)), 540, 1560, scale=pop(t, wt(S, "L7", "fly")))
        rain(f, t, wind=0.5)
        flash(f, 1 - prog(t, 0, 0.15))
        return f, 470
    # climbing up the tower face
    cp = prog(t, t_cl, t_top)
    y = lerp(0.5, TH - 4.6, ease_in_out(cp))
    if t >= t_top:
        y = TH + 0.6
    cam = Cam((7, y + 4.0, face_z + 20), (0, y + 3.5, face_z), 56)
    sc = Scene(cam)
    world(sc, obby=False, tower=False, pads=False)
    tower(sc)
    if t < t_top:
        ni = climber(sc, (0, y, face_z), math.pi, t, speed=14)
    else:
        ni = person(sc, "noob", (0, y, TOWER[2] + 2.2), yaw=0.3, expr="laugh", armL=(0, 2.6), armR=(0, 2.6))
        for i, who in enumerate(KIDS):
            x = (-2.6, -1.2, 1.4, 2.8)[i]
            person(sc, who, (x, TH + 0.6, TOWER[2] - 0.5 - (i % 2) * 0.8), yaw=0.0, s=0.75, expr="laugh", armL=(0, 2.6), armR=(0, 2.6))
    f = finish(sc, "storm", (70, 130, 60))
    tag(f, cam, ni, "noob")
    s = cam.screen(ni["chest"]) if ni else None
    if s and t < t_top:
        k = cam.px_per_unit(s[2])
        d = ImageDraw.Draw(f)
        for j in range(5):
            ph = (t * 3 + j / 5) % 1
            xx = s[0] + (j - 2) * k * 0.9
            d.line([(xx, s[1] + k * (2 + ph * 4)), (xx, s[1] + k * (3.5 + ph * 4))], fill=(255, 255, 255, int(200 * (1 - ph))), width=6)
    if t < t_top:
        paste(f, toast("CLIMBING", "LEVEL 99", (202, 138, 4)), 540, 1560, scale=pop(t, t_cl - 0.05))
    for k, tu in enumerate(ups):
        if tu - 0.05 < t < tu + 0.6:
            paste(f, text("UP!", 150, fill=(250, 204, 21)), 300 + k * 240, 1000 - k * 120, scale=pop(t, tu - 0.05), rot=(k - 1) * 8,
                  alpha=1 - prog(t, tu + 0.4, tu + 0.6))
    if t > t_top - 0.05:
        paste(f, text("TOP!", 190, fill=(250, 204, 21)), 540, 1560, scale=pop(t, t_top - 0.05) * (1 + 0.04 * math.sin(t * 12)))
        if s:
            for k2 in range(8):
                sparkle(f, s[0] + 300 * math.cos(k2 * 0.8 + t * 3), s[1] + 220 * math.sin(k2 * 1.3 + t * 2), 26 * abs(math.sin(t * 5 + k2)))
    rain(f, t, wind=0.5, a=120)
    if t_top < t < t_top + 0.25:
        f = shake(f, fi, 10)
    flash(f, 1 - prog(t, t_cl - 0.05, t_cl + 0.1))
    return f, 470


def sh_rope(t, S, fi):
    storm_sky()
    t_rope = wt(S, "L8", "rope")
    t_sl = wt(S, "L8", "slid")
    t_safe = wt(S, "L8", "safely")
    A = np.array([TOWER[0] + TW + 0.3, TH + 0.4, TOWER[2] + TW])
    B = np.array([TOWER[0] + 13, 0.4, TOWER[2] + 10])
    a = 0.05 * t
    cam = Cam((6 + 34 * math.sin(0.15 + a), 11, 52 * math.cos(0.15 + a)), (3, 21, 0), 58)
    sc = Scene(cam)
    world(sc, obby=False, tower=False, pads=False)
    tower(sc)
    ni = person(sc, "noob", (TOWER[0] + 2.4, TH + 0.6, TOWER[2] + 1.8), yaw=0.8, expr="laugh", armL=(0, 2.6) if t > t_safe else (0.9, 0.3), armR=(0.9, 0.3))
    kids = []
    rope_len = ease_out(prog(t, t_rope - 0.2, t_rope + 0.4))
    sc.box(B + (0, 0.6, 0), (0.6, 0.6, 0.6), col=(120, 53, 15))
    for i, who in enumerate(KIDS):
        st = t_sl - 0.5 + i * 0.32
        u = ease_in_out(prog(t, st, st + 1.1))
        if u <= 0:
            x = (-2.4, -0.8, 0.8)[i % 3] if i < 3 else 2.0
            kids.append((who, person(sc, who, (TOWER[0] + x * 0.6 - 0.5, TH + 0.6, TOWER[2] - 1.2), yaw=0.4, s=0.75, expr="shock",
                                     armL=(0.1, 0.3), armR=(0.1, 0.3))))
        elif u < 1:
            P = A + (B - A) * u
            kids.append((who, person(sc, who, P - np.array([0, 4.6 * 0.8, 0]), yaw=0.6, s=0.8, expr="laugh",
                                     armL=(0, 2.9), armR=(0, 2.9), legL=0.5, legR=0.3)))
        else:
            gx = B[0] - 9 + i * 2.6
            kids.append((who, person(sc, who, (gx, abs(math.sin(t * 8 + i)) * 0.6, B[2] + 3), yaw=0.2, s=0.9, expr="laugh",
                                     armL=(0, 2.6), armR=(0, 2.6))))
    f = finish(sc, "storm", (70, 130, 60))
    if rope_len > 0:
        sa, sb = cam.screen(A), cam.screen(A + (B - A) * rope_len)
        if sa and sb:
            d = ImageDraw.Draw(f)
            d.line([sa[:2], sb[:2]], fill=(60, 30, 10, 255), width=14)
            d.line([sa[:2], sb[:2]], fill=(217, 160, 90, 255), width=8)
    for who, inf in kids:
        tag(f, cam, inf, who)
    tag(f, cam, ni, "noob")
    if t > t_safe - 0.05:
        paste(f, toast("EVERYONE", "SAFE!", (22, 163, 74)), 540, 1560, scale=pop(t, t_safe - 0.05))
        confetti(f, t - t_safe, 40, 4)
    elif t > t_rope:
        paste(f, toast("ROPE SLIDE!", None, (234, 88, 12)), 540, 1560, scale=pop(t, t_rope))
    rain(f, t, wind=0.3, a=110)
    flash(f, 1 - prog(t, 0, 0.15))
    return f, 470


def sh_fly(t, S, fi):
    t_gone = wt(S, "L9", "gone")
    t_lift = wt(S, "L9", "lifted")
    t_nb = wt(S, "L9", "Noob")
    t_fly = wt(S, "L9", "flying")
    if t < t_gone - 0.1:
        storm_sky()
        clear = 0.0
    if t < t_lift - 0.15:
        clear = prog(t, t_gone - 0.3, t_gone + 0.3)
        cam = Cam((3, 4.5, 18), (0, 4.2, 0), 54)
        sc = Scene(cam)
        world(sc, obby=False, tower=False, pads=False)
        ni = person(sc, "noob", (0, 0, 0), yaw=0.15, expr="smile", **idle(t))
        infos = []
        for i, who in enumerate(KIDS):
            x = (-6.5, -3.5, 3.5, 6.5)[i]
            infos.append((who, person(sc, who, (x, 0, -0.5 - (i % 2)), yaw=-math.copysign(0.6, x), expr="grin", **idle(t, i))))
        f = finish(sc, "day" if clear > 0.5 else "storm", (96, 190, 80) if clear > 0.5 else (70, 130, 60))
        if clear < 0.5:
            rain(f, t, wind=0.2, a=int(110 * (1 - clear * 2)))
        f.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 230, int(160 * (1 - abs(clear - 0.5) * 2)))))
        for who, inf in infos:
            tag(f, cam, inf, who)
        tag(f, cam, ni, "noob")
        if t > t_gone:
            paste(f, toast("STORM:", "GONE", (14, 165, 233)), 540, 1560, scale=pop(t, t_gone))
            s = cam.screen((0, 9, -6))
        return f, 470
    tt = t - t_lift
    rise = ease_in_out(prog(t, t_lift, t_nb)) * 7 + max(0, t - t_nb) * 1.6
    a = 0.25 + 0.12 * tt
    cy = 1.0 + rise
    cam = Cam((20 * math.sin(a), cy + 1.0, 20 * math.cos(a)), (0, cy + 2.4, -1), 58)
    sc = Scene(cam)
    world(sc, obby=False, tower=False, pads=False)
    flying = t > t_nb - 0.1
    lean = 0.9 * ease_in_out(prog(t, t_nb - 0.1, t_nb + 0.5))
    ni = person(sc, "noob", (0, cy, 0), yaw=0.0, lean=lean, expr="laugh",
                armL=(2.85, 0.15) if flying else (0, 2.5), armR=(2.85, 0.15) if flying else (0, 2.5), cape=(239, 68, 68) if flying else None)
    infos = []
    for i, who in enumerate(KIDS):
        side = -1 if i < 2 else 1
        dz = (-1.0, -2.6)[i % 2]
        x = side * (3.0 + 0.6 * (i % 2))
        infos.append((who, person(sc, who, (x, cy + 0.2 + 0.25 * math.sin(t * 6 + i), dz), yaw=-side * 1.2, s=0.85, expr="laugh",
                                  armL=(0.5, 1.2), armR=(0.5, 1.2), legL=0.2, legR=-0.2)))
    f = finish(sc, "epic_rays" if flying else "day")
    s = cam.screen(ni["chest"])
    if s:
        k = cam.px_per_unit(s[2])
        for k2 in range(8):
            sparkle(f, s[0] + k * 5 * math.cos(k2 * 0.8 + t * 3), s[1] + k * 2.5 + k * 3 * math.sin(k2 * 1.3 + t * 2), 22 * abs(math.sin(t * 5 + k2)), RAINBOW[k2 % 6])
        if flying:
            d = ImageDraw.Draw(f)
            for j in range(6):
                ph = (t * 2.5 + j / 6) % 1
                xx = s[0] + (j - 2.5) * k * 1.3
                d.line([(xx, s[1] + k * (3 + ph * 6)), (xx, s[1] + k * (5 + ph * 6))], fill=(255, 255, 255, int(220 * (1 - ph))), width=7)
    for who, inf in infos:
        tag(f, cam, inf, who)
    tag(f, cam, ni, "noob")
    if flying:
        paste(f, text_fit("NOOB IS FLYING!", 140, 1020, fill=(250, 204, 21)), 540, 1560, scale=pop(t, t_fly - 0.05) * (1 + 0.04 * math.sin(t * 9)))
        confetti(f, t - t_nb, 50, 6)
    else:
        paste(f, toast("TEAM", "LIFT!", (147, 51, 234)), 540, 1560, scale=pop(t, t_lift))
    if t_fly < t < t_fly + 0.3:
        f = shake(f, fi, 8)
    flash(f, 0.7 * (1 - prog(t, t_nb - 0.1, t_nb + 0.2)) if t > t_nb - 0.1 else 0)
    flash(f, 1 - prog(t, t_lift - 0.15, t_lift))
    return f, 470


def sh_outro(t, S, fi):
    cam = Cam((1.5, 5.5, 24), (0.5, 5.8, 0), 54)
    sc = Scene(cam)
    world(sc, obby=False, tower=False, pads=False)
    ni = person(sc, "noob", (-2.6, 0, 2.5), yaw=0.3, expr="grin", cape=(239, 68, 68), armL=(0, 0.1), armR=(0, 2.6 + 0.35 * math.sin(t * 8)))
    infos = []
    for i, who in enumerate(KIDS):
        x = (-1.0, 1.5, 4.0, 6.5)[i]
        infos.append((who, flyer(sc, who, (x, 3.5 + (i % 2) * 2 + 0.4 * math.sin(t * 3 + i), -2.5), -0.3, t, lean=0.3, ph=i, expr="laugh",
                                 armL=(0.1, 2.5), armR=(0.1, 0.4))))
    f = finish(sc, "epic_rays")
    for who, inf in infos:
        tag(f, cam, inf, who)
    paste(f, text_fit("WOULD YOU RATHER", 120, 1000), 540, 330, scale=pop(t, ls(S, "L10")))
    paste(f, text_fit("FLY OR CLIMB?", 150, 1020, fill=(250, 204, 21)), 540, 510, scale=pop(t, wt(S, "L10", "fly")) * (1 + 0.04 * math.sin(t * 9)))
    cb = pop(t, wt(S, "L10", "Comment"))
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


SHOT_FN = dict(intro=sh_intro, school=sh_school, tricks=sh_tricks, noob=sh_noob, tries=sh_tries, laugh=sh_laugh, climb=sh_climb,
               storm=sh_storm, rescue=sh_rescue, rope=sh_rope, fly=sh_fly, outro=sh_outro)
