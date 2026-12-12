import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "engine"))
MODELS = os.path.expanduser("~/models")
from kit import *
import kit

kit.load_timing(HERE + "/vo/timing.json")
kit.NAMES.update(dict(dog="Buddy", cat="Mittens", cow="Moo", horse="Star"))

SPEC = [
    ("intro", [("L0", 0.4)], 0.4),
    ("morning", [("L1", 0.15)], 0.3),
    ("tricks", [("L1b", 0.15), ("L1c", 0.15)], 0.35),
    ("noob", [("L2", 0.25), ("L2b", 0.15)], 0.4),
    ("tries", [("L3", 0.15), ("L3b", 0.15)], 0.35),
    ("laugh", [("L4", 0.15)], 0.4),
    ("help", [("L5", 0.15), ("L5b", 0.15)], 0.35),
    ("storm", [("L6", 0.2), ("L6b", 0.1), ("L6c", 0.1)], 0.3),
    ("calm", [("L7", 0.15)], 0.2),
    ("lead", [("L7b", 0.1)], 0.6),
    ("cat", [("L9", 0.3)], 0.6),
    ("outro", [("L10", 0.2)], 0.55),
]

SHOTS = build(SPEC)
TOTAL = sum(s["dur"] for s in SHOTS)

KIDS = ("zoomy", "sky", "blaze", "titan")
GROUND = (96, 190, 80)
SGROUND = (70, 130, 60)


def shake(f, fi, amt=14):
    r = random.Random(fi)
    return f.transform(f.size, Image.AFFINE, (1, 0, r.uniform(-amt, amt), 0, 1, r.uniform(-amt, amt)), resample=Image.BILINEAR)


def gray(img):
    return img.convert("L").convert("RGBA")


# ================================================================= animals
SPECIES = {
    #        body half (w,h,len)  leg (half w, half h)  head half      main col          second col
    "dog": dict(body=(0.6, 0.55, 1.25), leg=(0.22, 0.55), head=(0.55, 0.5, 0.5), col=(194, 132, 70), col2=(120, 74, 36), ears="flop", tail="up"),
    "puppy": dict(body=(0.42, 0.38, 0.8), leg=(0.16, 0.36), head=(0.45, 0.42, 0.42), col=(230, 190, 140), col2=(140, 90, 50), ears="flop", tail="up"),
    "cat": dict(body=(0.42, 0.38, 0.9), leg=(0.15, 0.42), head=(0.48, 0.44, 0.44), col=(251, 146, 60), col2=(255, 237, 213), ears="point", tail="tall"),
    "cow": dict(body=(1.15, 1.0, 2.1), leg=(0.34, 0.85), head=(0.72, 0.68, 0.62), col=(250, 250, 250), col2=(35, 35, 40), ears="side", tail="down", horns=True, spots=True, muzzle=(251, 182, 193)),
    "horse": dict(body=(0.85, 0.85, 2.0), leg=(0.28, 1.35), head=(0.5, 0.55, 0.85), col=(160, 98, 52), col2=(70, 40, 20), ears="point", tail="down", neck=True),
    "sheep": dict(body=(1.0, 0.9, 1.35), leg=(0.2, 0.55), head=(0.48, 0.5, 0.45), col=(245, 245, 240), col2=(60, 60, 70), ears="side", tail="none", headcol=(60, 60, 70)),
    "pig": dict(body=(0.85, 0.7, 1.35), leg=(0.24, 0.45), head=(0.6, 0.55, 0.5), col=(249, 168, 212), col2=(236, 112, 170), ears="point", tail="up", muzzle=(236, 112, 170)),
}


def animal(sc, kind, pos, yaw=0.0, t=0.0, run=0.0, expr="smile", s=1.0, jump=0.0, head_pitch=0.0, col=None):
    """Blocky quadruped. pos = feet centre. Faces +z at yaw 0. run = gait amount (0..1)."""
    sp = SPECIES[kind]
    bw, bh, bl = sp["body"]
    lw, lh = sp["leg"]
    hw, hh, hd = sp["head"]
    c1 = col or sp["col"]
    c2 = sp["col2"]
    p = np.asarray(pos, float) + np.array([0, jump, 0])
    R = Ry(yaw)

    def Wp(v):
        return p + R @ (np.asarray(v, float) * s)

    ph = t * 13
    bob = abs(math.sin(ph)) * 0.25 * run
    legtop = 2 * lh
    for i, (sx, sz) in enumerate(((-1, 1), (1, 1), (-1, -1), (1, -1))):
        a = run * 0.7 * math.sin(ph + (0 if i in (0, 3) else math.pi))
        Rl = Rx(a)
        piv = np.array([sx * (bw - lw), legtop + bob, sz * (bl - lw * 1.4)])
        ctr = piv + Rl @ np.array([0, -lh, 0])
        lc = c2 if kind in ("sheep",) else c1
        sc.box(Wp(ctr), np.array([lw, lh, lw]) * s, R @ Rl, lc)
        sc.box(Wp(piv + Rl @ np.array([0, -2 * lh + 0.12, 0])), np.array([lw * 1.02, 0.12, lw * 1.02]) * s, R @ Rl, c2, outline=False)
    by = legtop + bh + bob
    sc.box(Wp([0, by, 0]), np.array([bw, bh, bl]) * s, R, c1)
    if sp.get("spots"):
        for (u, v, w_) in ((1, 0.2, 0.6), (-1, -0.3, -0.9), (1, -0.4, -1.2), (-1, 0.3, 0.9)):
            sc.box(Wp([u * (bw + 0.02), by + v * bh, w_]), np.array([0.03, 0.4, 0.5]) * s, R, c2, outline=False)
        sc.box(Wp([0.2, by + bh + 0.02, -0.4]), np.array([0.5, 0.03, 0.6]) * s, R, c2, outline=False)
    # head
    if sp.get("neck"):
        Rn = R @ Rx(0.6)
        nc = np.array([0, by + bh * 0.9, bl - 0.3])
        sc.box(Wp(nc), np.array([0.45, 1.1, 0.45]) * s, Rn, c1)
        sc.box(Wp(nc + Rx(0.6) @ np.array([0, 0.2, -0.5])), np.array([0.2, 1.0, 0.12]) * s, Rn, c2)
        hc = nc + Rx(0.6) @ np.array([0, 1.1, 0]) + np.array([0, 0.25, 0.55])
    else:
        hc = np.array([0, by + bh * 0.6 + hh * 0.4, bl + hd * 0.6])
    Rh = R @ Rx(head_pitch)
    hcol = sp.get("headcol", c1)
    sc.box(Wp(hc), np.array([hw, hh, hd]) * s, Rh, hcol, decal=make_decal(sc.cam, expr))
    if sp.get("muzzle"):
        sc.box(Wp(hc + Rx(head_pitch) @ np.array([0, -hh * 0.55, hd + 0.08])), np.array([hw * 0.6, hh * 0.3, 0.1]) * s, Rh, sp["muzzle"])
    elif kind in ("dog", "puppy", "cat"):
        sc.box(Wp(hc + Rx(head_pitch) @ np.array([0, -hh * 0.05, hd + 0.04])), np.array([0.1, 0.08, 0.05]) * s, Rh, (30, 25, 25), outline=False)
    if kind == "horse":
        sc.box(Wp(hc + np.array([0, hh * 0.75, -hd * 0.7])), np.array([0.18, 0.3, 0.3]) * s, Rh, c2)
    ears = sp["ears"]
    for sx in (-1, 1):
        if ears == "flop":
            Re = Rh @ Rz(sx * 0.35)
            sc.box(Wp(hc + Rx(head_pitch) @ np.array([sx * (hw + 0.1), 0.05, -0.05])), np.array([0.12, hh * 0.65, hd * 0.45]) * s, Re, c2)
        elif ears == "point":
            sc.box(Wp(hc + Rx(head_pitch) @ np.array([sx * hw * 0.55, hh + 0.18, -0.1])), np.array([hw * 0.25, 0.2, 0.1]) * s, Rh, c2 if kind != "cat" else c1)
        elif ears == "side":
            sc.box(Wp(hc + Rx(head_pitch) @ np.array([sx * (hw + 0.25), hh * 0.35, -0.2])), np.array([0.28, 0.12, 0.18]) * s, Rh, c1 if kind != "sheep" else c2)
        if sp.get("horns"):
            sc.box(Wp(hc + Rx(head_pitch) @ np.array([sx * hw * 0.6, hh + 0.25, -0.2])), np.array([0.12, 0.28, 0.12]) * s, Rh, (254, 243, 199))
    tail = sp["tail"]
    wag = math.sin(t * (18 if expr in ("laugh", "happy", "grin") else 5)) * 0.5
    if tail == "up":
        Rt = R @ Rz(wag) @ Rx(-0.7)
        sc.box(Wp(np.array([0, by + bh * 0.6, -bl]) + Rx(-0.7) @ np.array([0, 0.5, 0])), np.array([0.12, 0.5, 0.12]) * s, Rt, c1 if kind != "dog" else c2)
    elif tail == "tall":
        Rt = R @ Rz(wag * 0.4) @ Rx(-0.2)
        sc.box(Wp(np.array([0, by + bh * 0.8 + 0.8, -bl - 0.1])), np.array([0.1, 0.85, 0.1]) * s, Rt, c1)
    elif tail == "down":
        Rt = R @ Rz(wag * 0.3) @ Rx(0.3)
        sc.box(Wp(np.array([0, by - 0.1, -bl - 0.15])), np.array([0.14, 0.75, 0.14]) * s, Rt, c2)
    top = Wp(hc + np.array([0, hh + 0.4, 0]))
    sc.shadow(p[0], p[2], max(bw, bl) * 1.05 * s, alpha=int(55 / (1 + jump * 0.3)))
    return dict(top=top, head=Wp(hc), chest=Wp([0, by, bl * 0.5]))


def bird(sc, pos, yaw, t, col=(59, 130, 246), expr="smile", s=1.0, ph=0.0):
    p = np.asarray(pos, float)
    R = Ry(yaw)

    def Wp(v):
        return p + R @ (np.asarray(v, float) * s)

    sc.box(Wp([0, 0, 0]), np.array([0.38, 0.32, 0.55]) * s, R, col)
    sc.box(Wp([0, 0.45, 0.45]), np.array([0.32, 0.3, 0.3]) * s, R, col, decal=make_decal(sc.cam, expr))
    sc.box(Wp([0, 0.4, 0.82]), np.array([0.1, 0.07, 0.1]) * s, R, (251, 146, 60))
    sc.box(Wp([0, 0.1, -0.7]), np.array([0.25, 0.06, 0.25]) * s, R, col)
    fl = 0.8 * math.sin(t * 22 + ph)
    for sx in (-1, 1):
        Rw = R @ Rz(sx * fl)
        sc.box(Wp([sx * 0.38, 0.1, 0]) + Rw @ (np.array([sx * 0.55, 0, 0]) * s), np.array([0.55, 0.05, 0.35]) * s, Rw, col)
    return dict(top=Wp([0, 1.0, 0.4]), head=Wp([0, 0.45, 0.45]))


def heart(f, x, y, s, col=(239, 68, 68), a=255):
    if s < 2:
        return
    d = ImageDraw.Draw(f, "RGBA")
    r = s * 0.5
    pts = []
    for k in range(40):
        u = k / 40 * 2 * math.pi
        hx = 16 * math.sin(u) ** 3
        hy = 13 * math.cos(u) - 5 * math.cos(2 * u) - 2 * math.cos(3 * u) - math.cos(4 * u)
        pts.append((x + hx * r / 16, y - hy * r / 16))
    d.polygon(pts, fill=(25, 25, 40, a))
    pts2 = [(x + (px - x) * 0.82, y + (py - y) * 0.82) for px, py in pts]
    d.polygon(pts2, fill=col + (a,))
    f.putalpha(255)


def float_hearts(f, x, y, t, t0, n=4, k=1.0):
    if t < t0:
        return
    for i in range(n):
        ph = (t - t0) * 0.9 + i / n
        u = ph % 1
        heart(f, x + (i - n / 2 + 0.5) * 70 * k + 20 * math.sin(t * 4 + i), y - u * 260 * k, 54 * k * (1 - 0.4 * u), a=int(255 * (1 - u)))


def atag(f, cam, info, name, extra_y=0):
    s = cam.screen(info["top"] + np.array([0, 0.3 + extra_y, 0]))
    if s and 0 < s[0] < W and 0 < s[1] < H:
        sz = clamp(cam.px_per_unit(s[2]) / 22, 0.45, 1.2)
        paste(f, name_tag(name), s[0], s[1], scale=sz)


def say(f, cam, info, msg, t, t0, dx=0, dy=1.6, miny=640, size=46):
    if t < t0:
        return
    s = cam.screen(info["top"] + np.array([0, dy, 0]))
    if s:
        bubble_at(f, msg, min(860, max(220, s[0] + dx)), max(miny, s[1]), pop(t, t0), size=size)


def house(sc, pos, s=1.0, wall=(254, 215, 170), roof=(220, 38, 38)):
    p = np.asarray(pos, float)
    sc.box(p + np.array([0, 3, 0]) * s, np.array([4, 3, 4]) * s, None, wall)
    sc.box(p + np.array([0, 2, 4.02]) * s, np.array([0.9, 2, 0.05]) * s, None, (146, 64, 14))
    for sx in (-2.4, 2.4):
        sc.box(p + np.array([sx, 3.8, 4.02]) * s, np.array([0.8, 0.8, 0.05]) * s, None, (125, 211, 252))
    for side in (-1, 1):
        R = Rz(-side * 0.62)
        sc.box(p + np.array([side * 2.2, 7.4, 0]) * s, np.array([2.9, 0.3, 4.4]) * s, R, roof)


def barn(sc, pos, s=1.0, open_=1.0):
    p = np.asarray(pos, float)
    sc.box(p + np.array([0, 4.5, 0]) * s, np.array([6, 4.5, 5]) * s, None, (200, 40, 40))
    for side in (-1, 1):
        R = Rz(-side * 0.7)
        sc.box(p + np.array([side * 3.2, 11.4, 0]) * s, np.array([4.4, 0.35, 5.4]) * s, R, (90, 50, 30))
    sc.box(p + np.array([0, 3.2, 5.02]) * s, np.array([3.0, 3.2, 0.04]) * s, None, (45, 25, 15), outline=False)
    for sx in (-1, 1):
        dx = sx * (1.5 + 3.0 * open_)
        sc.box(p + np.array([dx, 3.2, 5.1]) * s, np.array([1.5, 3.2, 0.08]) * s, None, (220, 50, 50))
        sc.box(p + np.array([dx, 3.2, 5.2]) * s, np.array([1.5, 0.15, 0.04]) * s, None, (255, 255, 255), outline=False)
    sc.box(p + np.array([0, 6.9, 5.02]) * s, np.array([6.0, 0.2, 0.05]) * s, None, (255, 255, 255), outline=False)
    sc.box(p + np.array([0, 8.3, 5.04]) * s, np.array([0.9, 0.9, 0.04]) * s, None, (255, 255, 255))


def fence(sc, x0, x1, z, h=1.6):
    n = int((x1 - x0) / 3) + 1
    for i in range(n):
        sc.box((x0 + i * 3, h / 2, z), (0.18, h / 2, 0.18), col=(240, 240, 235))
    for y in (h * 0.4, h * 0.85):
        sc.box(((x0 + x1) / 2, y, z), ((x1 - x0) / 2, 0.1, 0.08), col=(240, 240, 235))


def storm_sky():
    if "storm" not in kit.SKY_CACHE:
        im = gradient((38, 44, 72), (96, 104, 136), h=RH, w=RW)
        for cx, cy, w in [(300, 300, 700), (1500, 200, 640), (1900, 700, 520), (600, 900, 560), (1200, 550, 600), (100, 650, 500)]:
            im.alpha_composite(cloud(w, (90, 96, 120)), (cx - w // 2, cy))
        kit.SKY_CACHE["storm"] = im
    return "storm"


def night_sky():
    if "night" not in kit.SKY_CACHE:
        im = gradient((12, 16, 52), (52, 64, 128), h=RH, w=RW)
        d = ImageDraw.Draw(im)
        rnd = random.Random(8)
        for _ in range(160):
            x, y, r = rnd.uniform(0, RW), rnd.uniform(0, RH * 0.7), rnd.uniform(1.5, 4)
            d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 255, 230, 255))
        cx, cy, r = RW * 0.72, RH * 0.18, 110
        im.alpha_composite(glow(200, (255, 250, 210)), (int(cx - 200), int(cy - 200)))
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(255, 250, 220, 255))
        kit.SKY_CACHE["night"] = im
    return "night"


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
    frame.putalpha(255)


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
    a = 0.3 + 0.16 * t
    cam = Cam((29 * math.sin(a), 6.5, 29 * math.cos(a)), (0, 4.5, 0), 58)
    sc = Scene(cam)
    world(sc, obby=False, tower=False, pads=False)
    t_talk = wt(S, "L0", "talk")
    pairs = [("zoomy", "dog"), ("sky", None), ("blaze", "horse"), ("titan", "cow")]
    infos, anis = [], []
    for i, (who, ani) in enumerate(pairs):
        ang = i * math.pi / 2 + 0.4
        r = 9.5
        x, z = r * math.cos(ang), r * math.sin(ang)
        k_yaw = math.atan2(-x, -z)
        tang = np.array([-math.sin(ang), 0, math.cos(ang)])
        kp = np.array([x, 0, z]) - tang * 1.8
        ap = np.array([x, 0, z]) + tang * 2.4
        infos.append((who, person(sc, who, kp, yaw=k_yaw, expr="laugh", **idle(t, i))))
        if ani:
            anis.append((ani, animal(sc, ani, ap, yaw=math.atan2(kp[0] - ap[0], kp[2] - ap[2]), t=t, expr="laugh", jump=0.5 * abs(math.sin(t * 6 + i)) if ani == "dog" else 0)))
        else:
            for b in range(3):
                ba = t * 2.2 + b * 2.1
                bp = kp + np.array([2.2 * math.cos(ba), 7.2 + 0.4 * math.sin(t * 5 + b), 2.2 * math.sin(ba)])
                anis.append((None, bird(sc, bp, -ba, t, col=((59, 130, 246), (250, 204, 21), (239, 68, 68))[b], expr="laugh", ph=b)))
    f = finish(sc)
    for who, inf in infos:
        tag(f, cam, inf, who)
    msgs = ["hi!", "hello!", "moo!", "hey!"]
    j = 0
    for ani, inf in anis:
        if ani:
            say(f, cam, inf, msgs[j % 4], t, t_talk + 0.15 * j, dy=0.6, miny=700, size=40)
            j += 1
    paste(f, text_fit("IN THIS WORLD...", 150, 1000), 540, 330, scale=pop(t, ls(S, "L0") - 0.05))
    paste(f, text_fit("EVERYONE CAN", 120, 1000), 540, 1460, scale=pop(t, wt(S, "L0", "everyone")))
    pb = pop(t, t_talk, 0.35)
    paste(f, text_fit("TALK TO ANIMALS!", 160, 1040, fill=(250, 204, 21)), 540, 1640, scale=pb * (1 + 0.04 * math.sin(t * 9)))
    if pb:
        for k in range(6):
            sparkle(f, 540 + 420 * math.cos(k + t * 2), 1640 + 120 * math.sin(k * 2 + t * 3), 30 * abs(math.sin(t * 4 + k)))
    flash(f, 1 - prog(t, 0, 0.35), (0, 0, 0))
    return f, None


def sh_morning(t, S, fi):
    t_ch = wt(S, "L1", "chats")
    t_dog = wt(S, "L1", "dog")
    t_m = wt(S, "L1", "morning")
    cam = Cam((4 + 0.4 * t, 4.5, 19), (0, 3.6, 0), 54)
    sc = Scene(cam)
    world(sc, obby=False, tower=False, pads=False)
    house(sc, (0, 0, -9))
    zi = person(sc, "zoomy", (-2.2, 0, 0), yaw=0.9, expr="laugh", armL=(0.1, 0.1), armR=(0.3, 0.6 + 0.4 * math.sin(t * 8)) if t > t_ch else (0.1, 0.1))
    di = animal(sc, "dog", (2.4, 0, 0.5), yaw=-1.1, t=t, expr="laugh", jump=0.9 * abs(math.sin(t * 7)) if t > t_dog else 0)
    f = finish(sc)
    tag(f, cam, zi, "zoomy")
    atag(f, cam, di, "Buddy", extra_y=0.3)
    say(f, cam, zi, "good morning, Buddy!", t, t_ch, dx=-60)
    say(f, cam, di, "walk time?! WALK TIME!", t, t_dog + 0.2, dx=60, dy=2.6, miny=860)
    if t > t_m - 0.05:
        paste(f, toast("BEST FRIEND:", "BUDDY THE DOG", (37, 99, 235)), 540, 1560, scale=pop(t, t_m - 0.05))
        sd = cam.screen(di["head"])
        if sd:
            float_hearts(f, sd[0], sd[1], t, t_m)
    flash(f, 1 - prog(t, 0, 0.15))
    return f, 470


def sh_tricks(t, S, fi):
    t_c = ls(S, "L1c")
    if t < t_c - 0.1:
        t_j = wt(S, "L1b", "jokes")
        t_b = wt(S, "L1b", "birds")
        cam = Cam((0, 5.5, 16), (0, 6.4, 0), 56)
        sc = Scene(cam)
        world(sc, obby=False, tower=False, pads=False)
        si = person(sc, "sky", (0, 0, 0), yaw=0.0, expr="grin", armL=(0.1, 0.1), armR=(0.4, 0.5 + 0.3 * math.sin(t * 6)))
        birds = []
        for b in range(3):
            ba = t * 1.8 + b * 2.1
            bp = (3.4 * math.cos(ba), 7.8 + 0.5 * math.sin(t * 4 + b), 1.5 * math.sin(ba))
            laugh = t > t_b
            birds.append(bird(sc, bp, -ba + (0 if not laugh else 0), t, col=((59, 130, 246), (250, 204, 21), (239, 68, 68))[b],
                              expr="laugh" if laugh else "smile", ph=b, s=1.2))
        f = finish(sc)
        tag(f, cam, si, "sky")
        say(f, cam, si, "why did the bird go to school?", t, t_j - 0.2, dy=-6.6, miny=1250, size=40)
        if t > t_b:
            for k, bi in enumerate(birds):
                s = cam.screen(bi["top"])
                if s:
                    paste(f, text("HAHA", 64, fill=(250, 204, 21)), s[0], max(640, s[1] - 30 + 10 * math.sin(t * 14 + k)), scale=pop(t, t_b + 0.12 * k), rot=(k - 1) * 12)
            paste(f, toast("JOKES:", "10 / 10", (147, 51, 234)), 540, 1560, scale=pop(t, t_b))
        flash(f, 1 - prog(t, 0, 0.15))
        return f, 470
    t_cow = wt(S, "L1c", "cow")
    t_hw = wt(S, "L1c", "homework")
    cam = Cam((1.5, 5.5, 21), (0.5, 4.6, 0), 54)
    sc = Scene(cam)
    world(sc, obby=False, tower=False, pads=False)
    sc.box((0.5, 2.6, 0.5), (2.0, 0.15, 1.2), col=(180, 120, 60))
    for sx in (-1.6, 2.6):
        sc.box((sx, 1.25, 0.5), (0.18, 1.25, 0.9), col=(140, 90, 40))
    sc.box((0.3, 2.8, 0.7), (0.9, 0.05, 0.6), Ry(0.15), (255, 255, 255))
    write = 0.15 * math.sin(t * 16) if t > t_hw else 0
    ti = person(sc, "titan", (-2.8, 0, 0.8), yaw=0.9, expr="grin" if t < t_hw else "laugh", armL=(0.1, 0.1), armR=(1.1 + write, 0.1))
    ci = animal(sc, "cow", (4.6, 0, -0.5), yaw=-1.3, t=t, expr="smile" if t < t_hw else "laugh", head_pitch=0.25 * math.sin(t * 3))
    f = finish(sc)
    tag(f, cam, ti, "titan")
    atag(f, cam, ci, "Moo")
    say(f, cam, ci, "7 x 8 = 56!", t, t_cow + 0.1, dy=1.0, miny=760)
    if t > t_hw - 0.05:
        paste(f, toast("HOMEWORK:", "DONE!", (22, 163, 74)), 540, 1560, scale=pop(t, t_hw - 0.05))
        sp_ = cam.screen((0.3, 3.4, 0.7))
        if sp_:
            sparkle(f, sp_[0], sp_[1], 40 * abs(math.sin(t * 6)))
    flash(f, 1 - prog(t, t_c - 0.1, t_c + 0.05))
    return f, 470


def sh_noob(t, S, fi):
    t_ex = wt(S, "L2", "except")
    t_nb = wt(S, "L2", "Noob")
    t_hi = wt(S, "L2b", "hello")
    t_meow = wt(S, "L2b", "meow")
    if t < t_ex - 0.05:
        cam = Cam((0, 5, 26), (0, 4, 0), 56)
        sc = Scene(cam)
        world(sc, obby=False, tower=False, pads=False)
        for i, who in enumerate(KIDS):
            x = (-9, -3, 3, 9)[i]
            person(sc, who, (x, 0, 0), yaw=0.0, expr="laugh", armL=(0, 2.6), armR=(0, 2.6))
        animal(sc, "dog", (-6, 0, 3), yaw=0.3, expr="laugh")
        animal(sc, "cow", (6, 0, -3), yaw=-0.4, expr="laugh")
        f = gray(finish(sc))
        f.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, 60)))
        return f, 470
    cam = Cam((1.0, 4.6, 17), (-0.2, 4.0, 0), 50)
    sc = Scene(cam)
    world(sc, obby=False, tower=False, pads=False)
    ni = person(sc, "noob", (-2.4, 0, 0), yaw=0.9, expr="smile" if t < t_meow else "flat",
                armL=(0.1, 0.1), armR=(0.2, 2.3 + 0.3 * math.sin(t * 10)) if t_hi < t < t_meow else (0.1, 0.1))
    ci = animal(sc, "cat", (2.2, 0, 0.6), yaw=-1.0, t=t, expr="flat" if t > t_meow - 0.1 else "smile")
    f = finish(sc)
    tag(f, cam, ni, "noob")
    atag(f, cam, ci, "Mittens")
    paste(f, toast("ANIMAL TALK:", "NONE", (220, 38, 38)), 540, 1560, scale=pop(t, t_nb + 0.1) if t < t_hi else 0)
    say(f, cam, ni, "hello, kitty!", t, t_hi, dy=1.0, miny=700)
    say(f, cam, ci, "meow.", t, t_meow, dy=1.6, miny=900, size=56)
    if t > t_meow + 0.4:
        s = cam.screen(ni["top"] + np.array([0.6, 0.2, 0]))
        if s:
            paste(f, text("?", 130, fill=(250, 204, 21)), s[0] + 40, s[1] + 40, scale=pop(t, t_meow + 0.4))
    flash(f, 1 - prog(t, t_ex - 0.05, t_ex + 0.1))
    return f, 470


def trans_hat(sc, info, t, on):
    h = info["head"]
    sc.box(h + np.array([0, 0.85, 0]), (0.75, 0.3, 0.75), col=(148, 163, 184))
    sc.box(h + np.array([0, 1.2, 0]), (0.5, 0.12, 0.5), col=(100, 116, 139))
    sc.box(h + np.array([0, 1.8, 0]), (0.06, 0.55, 0.06), col=(60, 60, 70))
    blink = (int(t * 8) % 2 == 0) and on
    sc.box(h + np.array([0, 2.45, 0]), (0.2, 0.2, 0.2), col=(239, 68, 68) if blink else (120, 30, 30), emissive=blink)
    for sx in (-1, 1):
        sc.box(h + np.array([sx * 0.8, 0.85, 0]), (0.1, 0.25, 0.25), col=(250, 204, 21))


def sh_tries(t, S, fi):
    t_b = ls(S, "L3b")
    if t < t_b - 0.1:
        t_hat = wt(S, "L3", "translator")
        t_boom = wt(S, "L3", "Boom")
        cam = Cam((2.0, 5.0, 16), (0.2, 4.8, 0), 50)
        sc = Scene(cam)
        world(sc, obby=False, tower=False, pads=False)
        boomed = t >= t_boom
        ni = person(sc, "noob", (-2.0, 0, 0), yaw=0.8, expr="shock" if boomed else "determined",
                    skin=(110, 100, 95) if boomed else CAST["noob"]["skin"], armL=(0.1, 0.1), armR=(0.1, 0.1) if not boomed else (0.2, 2.5))
        if not boomed:
            trans_hat(sc, ni, t, t > t_hat)
        else:
            for k in range(4):
                u = t - t_boom
                d = np.array([math.cos(k * 1.7) * 3, 0, math.sin(k * 1.7) * 2]) * u
                sc.box(ni["head"] + np.array([0, 1.4 + 6 * u - 9 * u * u, 0]) + d, (0.25, 0.25, 0.25), Rz(u * 8 + k), (148, 163, 184))
        di = animal(sc, "dog", (2.6, 0, 0.6), yaw=-1.0, t=t, expr="shock" if boomed else "smile")
        f = finish(sc)
        tag(f, cam, ni, "noob")
        atag(f, cam, di, "Buddy")
        if t > t_hat and not boomed:
            paste(f, toast("TRANSLATOR HAT", None, (59, 130, 246)), 540, 1560, scale=pop(t, t_hat - 0.05))
            s = cam.screen(ni["head"] + np.array([0, 2.5, 0]))
            if s:
                ring2d(f, s[0], s[1], 40 + ((t * 120) % 80), 6, (239, 68, 68), 200)
        if boomed:
            s = cam.screen(ni["head"] + np.array([0, 1.0, 0]))
            if s:
                u = prog(t, t_boom, t_boom + 0.6)
                for k in range(10):
                    a = k * 0.63
                    rr = 60 + 260 * u
                    r2 = 80 * (1 - u) + 30
                    x, y = s[0] + rr * math.cos(a), s[1] + rr * 0.6 * math.sin(a)
                    ImageDraw.Draw(f, "RGBA").ellipse((x - r2, y - r2, x + r2, y + r2), fill=(120, 120, 130, int(200 * (1 - u))))
                f.putalpha(255)
                stars_spin(f, s[0], s[1] - 20, t, 90)
            paste(f, text("BOOM!", 200, fill=(250, 204, 21)), 540, 1500, scale=pop(t, t_boom - 0.03) * (1 + 0.04 * math.sin(t * 14)), rot=-8)
            flash(f, 0.8 * (1 - prog(t, t_boom, t_boom + 0.2)))
        if t_boom < t < t_boom + 0.3:
            f = shake(f, fi, 18)
        flash(f, 1 - prog(t, 0, 0.15))
        return f, 470
    t_bark = wt(S, "L3b", "barking")
    t_ran = wt(S, "L3b", "ran")
    cam = Cam((0.5, 4.8, 18), (0.5, 4.2, 0), 54)
    sc = Scene(cam)
    world(sc, obby=False, tower=False, pads=False)
    bend = 0.45 if t > t_bark else 0.0
    ni = person(sc, "noob", (-2.6, 0, 0), yaw=1.57, lean=bend, expr="grin" if t < t_ran else "shock",
                armL=(0.8, 0.2) if t > t_bark else (0.1, 0.1), armR=(0.8, 0.2) if t > t_bark else (0.1, 0.1))
    run = prog(t, t_ran - 0.1, t_ran + 0.1)
    dx = 2.4 + max(0, t - t_ran) * 22
    yaw = -1.57 if t < t_ran - 0.1 else 1.57
    di = animal(sc, "dog", (dx, 0, 0), yaw=yaw, t=t, run=run, expr="shock" if t > wt(S, "L3b", "dog") else "smile",
                jump=0.8 * (1 - abs(prog(t, t_bark + 0.2, t_bark + 0.6) * 2 - 1)) if t < t_ran else 0)
    f = finish(sc)
    tag(f, cam, ni, "noob", extra_y=-0.4)
    atag(f, cam, di, "Buddy")
    if t_bark < t < t_ran + 0.4:
        s = cam.screen(ni["head"])
        if s:
            for k in range(2):
                paste(f, text("WOOF!", 92, fill=(255, 255, 255)), s[0] + 120 + k * 150, s[1] - 120 - k * 90 + 8 * math.sin(t * 20), scale=pop(t, t_bark + 0.15 + 0.25 * k), rot=-10 + k * 14)
    if t > t_ran:
        s = cam.screen(di["chest"])
        if s:
            k = cam.px_per_unit(s[2])
            speed_lines(f, s[0] - k * 2, s[1], k * 2.5, -1, t, (255, 255, 255), 9)
            dust(f, s[0] - k * 3, s[1] + k * 1.5, k * 1.5, prog(t, t_ran, t_ran + 0.6))
        paste(f, toast("DOG:", "RAN AWAY!", (220, 38, 38)), 540, 1560, scale=pop(t, t_ran))
    flash(f, 1 - prog(t, t_b - 0.1, t_b + 0.05))
    return f, 470


def sh_laugh(t, S, fi):
    a = -0.1 + 0.05 * t
    cam = Cam((26 * math.sin(a), 7.0, 26 * math.cos(a)), (0, 4.5, -1), 54)
    sc = Scene(cam)
    world(sc, obby=False, tower=False, pads=False)
    ni = person(sc, "noob", (0, 0, 2), yaw=0.1, expr="sad", armL=(0.3, 0.1), armR=(0.3, 0.1), legL=1.4, legR=1.4)
    ring = []
    pets = ("dog", "cat", "horse", "cow")
    for i, who in enumerate(KIDS):
        ang = math.pi * (0.85 - 0.233 * i)
        px, pz = 8.0 * math.cos(ang), 1 - 6.0 * math.sin(ang)
        yaw = math.atan2(0 - px, 2 - pz)
        arm = 0.3 + 0.25 * math.sin(t * 10 + i)
        ring.append((who, person(sc, who, (px, 0, pz), yaw=yaw, expr="laugh", armL=(0.6, arm), armR=(0.6, arm))))
    for i, pet in enumerate(pets):
        ang = math.pi * (0.85 - 0.233 * i) + 0.14 * (1 if i < 2 else -1)
        px, pz = 11.5 * math.cos(ang), -1 - 8.0 * math.sin(ang)
        animal(sc, pet, (px, 0, pz), yaw=math.atan2(-px, 2 - pz), t=t, expr="laugh", s=0.8,
               jump=0.3 * abs(math.sin(t * 9 + i)))
    f = finish(sc)
    msgs = ["LOL", "haha XD", "try mooing!", "hahaha"]
    for i, (who, inf) in enumerate(ring):
        tag(f, cam, inf, who)
        s = cam.screen(inf["top"] + np.array([0, 1.8, 0]))
        if s:
            bubble_at(f, msgs[i], min(860, max(220, s[0])), max(660 + 150 * (i % 2), s[1] - 150 * (i % 2)), pop(t, ls(S, "L4") + 0.15 * i))
    tag(f, cam, ni, "noob")
    paste(f, text("HA HA HA!", 120, fill=(250, 204, 21)), 540, 1560, scale=pop(t, wt(S, "L4", "laughed")) * (1 + 0.05 * math.sin(t * 14)), rot=-6)
    if t > wt(S, "L4", "never"):
        paste(f, toast("ANIMAL FRIENDS:", "ZERO", (100, 116, 139)), 540, 1760, scale=pop(t, wt(S, "L4", "never")))
    flash(f, 1 - prog(t, 0, 0.15))
    return f, 470


def kind_toast(f, t, S):
    t0 = wt(S, "L5", "Every")
    t1 = wt(S, "L5b", "puppy") + 0.4
    lvl = 1 + int(prog(t, t0, t1) * 98)
    gold = lvl >= 99
    paste(f, toast("KINDNESS", "LEVEL %d" % lvl, (202, 138, 4) if gold else (236, 72, 153)), 540, 1560,
          scale=pop(t, t0) + (0.15 * (1 - prog(t, t1, t1 + 0.3)) if gold else 0))


def sh_help(t, S, fi):
    t_ev = wt(S, "L5", "Every")
    t_b = ls(S, "L5b")
    t_br = wt(S, "L5b", "brushed")
    t_fd = wt(S, "L5b", "found")
    if t < t_b - 0.1:
        cam = Cam((5, 4.2, 15), (0.5, 3.4, 0), 52)
        sc = Scene(cam)
        world(sc, obby=False, tower=False, pads=False)
        rise = ease_out(prog(t, 0.1, 0.6))
        happy = t > t_ev
        ni = person(sc, "noob", (0, 0, 0), yaw=-0.2, expr="smile" if happy else ("determined" if t > 0.8 else "flat"),
                    armL=(0.1, 0.1), armR=(0.9 * rise, 0.2), legL=1.4 * (1 - rise), legR=1.4 * (1 - rise))
        if happy:
            animal(sc, "cat", (3.2, 0, -1.0), yaw=-0.8, t=t, expr="smile", s=0.9)
        f = finish(sc)
        tag(f, cam, ni, "noob")
        s = cam.screen(ni["top"] + np.array([0.8, 0.6, 0]))
        if s and 0.8 < t < t_ev:
            paste(f, text("!", 140, fill=(250, 204, 21)), s[0], s[1], scale=pop(t, 0.8))
        if t < t_ev:
            paste(f, toast("NEW IDEA", None, (234, 88, 12)), 540, 1560, scale=pop(t, wt(S, "L5", "something")))
        else:
            kind_toast(f, t, S)
        flash(f, 1 - prog(t, 0, 0.15))
        return f, 470
    if t < t_br - 0.1:
        cam = Cam((0, 5.5, 15), (0, 3.4, 0), 54)
        sc = Scene(cam)
        world(sc, obby=False, tower=False, pads=False)
        ni = person(sc, "noob", (0, 0, -1.5), yaw=0.0, expr="laugh", armL=(0.1, 0.1), armR=(1.0 + 0.4 * math.sin(t * 9), 0.3))
        birds = []
        for b in range(5):
            bx = (-4.5, -2.5, 2.4, 4.2, 0.8)[b]
            bz = (0.5, 1.8, 1.6, 0.3, 2.4)[b]
            peck = 0.25 * max(0, math.sin(t * 9 + b * 1.3))
            birds.append(bird(sc, (bx, 0.55 - peck, bz), math.atan2(-bx, -1.5 - bz), 0.0, s=0.9, col=((59, 130, 246), (250, 204, 21), (239, 68, 68), (34, 197, 94), (168, 85, 247))[b], expr="happy", ph=0))
        f = finish(sc)
        d = ImageDraw.Draw(f, "RGBA")
        rnd = random.Random(5)
        for k in range(26):
            P = (rnd.uniform(-5, 5), 0.05, rnd.uniform(-0.5, 3.0))
            s = cam.screen(P)
            if s:
                d.ellipse((s[0] - 7, s[1] - 5, s[0] + 7, s[1] + 5), fill=(250, 204, 21, 255), outline=INK)
        tag(f, cam, ni, "noob")
        float_hearts(f, 540, 1150, t, t_b + 0.3, 3)
        kind_toast(f, t, S)
        flash(f, 1 - prog(t, t_b - 0.1, t_b + 0.05))
        return f, 470
    if t < t_fd - 0.1:
        cam = Cam((1, 5.0, 19), (0.0, 4.4, 0), 54)
        sc = Scene(cam)
        world(sc, obby=False, tower=False, pads=False)
        hi = animal(sc, "horse", (2.6, 0, -0.3), yaw=-1.57, t=t, expr="happy")
        stroke = math.sin(t * 8)
        ni = person(sc, "noob", (-3.4, 0, 0.3), yaw=1.57, expr="smile", armL=(0.1, 0.1), armR=(1.6 + 0.3 * stroke, 0.2))
        hand = ni["handR"]
        sc.box(hand + np.array([0, 0.1, 0]), (0.4, 0.15, 0.2), col=(146, 64, 14))
        f = finish(sc)
        tag(f, cam, ni, "noob")
        atag(f, cam, hi, "Star")
        s = cam.screen(hi["head"])
        if s:
            float_hearts(f, s[0], s[1] - 40, t, t_br + 0.2, 3, 0.9)
        kind_toast(f, t, S)
        flash(f, 1 - prog(t, t_br - 0.1, t_br + 0.05))
        return f, 470
    tt = t - t_fd
    cam = Cam((10, 4.0, 16), (0.5 + 1.2 * tt, 2.6, 0), 54)
    sc = Scene(cam)
    world(sc, obby=False, tower=False, pads=False)
    nx = -2.5 + 2.2 * tt
    ni = person(sc, "noob", (nx, 0, 0), yaw=1.57, expr="laugh", **run_pose(t, 9, 0.5))
    pups = []
    for k in range(3):
        px = nx - 3.0 - k * 2.2
        pups.append(animal(sc, "puppy", (px, 0, (k % 2) * 1.2 - 0.6), yaw=1.57, t=t + k, run=0.8, expr="happy",
                           col=((230, 190, 140), (250, 250, 245), (120, 80, 50))[k], jump=0.2 * abs(math.sin(t * 10 + k))))
    f = finish(sc)
    tag(f, cam, ni, "noob")
    for k, pi in enumerate(pups):
        s = cam.screen(pi["top"])
        if s:
            heart(f, s[0], s[1] - 30 - 10 * math.sin(t * 6 + k), 46 * pop(t, t_fd + 0.2 * k))
    kind_toast(f, t, S)
    flash(f, 1 - prog(t, t_fd - 0.1, t_fd + 0.05))
    return f, 470


HERD = [("cow", -3.0, 0.0), ("horse", 3.5, -3.0), ("sheep", 0.5, -6.0), ("pig", -5.5, -8.5), ("cow", 5.0, -11.0),
        ("sheep", -1.5, -13.5), ("horse", -6.0, -17.0), ("pig", 2.5, -18.0), ("cow", 0.0, -22.0)]


def sh_storm(t, S, fi):
    storm_sky()
    t_th = wt(S, "L6", "thunderstorm")
    t_sc = wt(S, "L6", "scared")
    t_b = ls(S, "L6b")
    t_c = ls(S, "L6c")
    t_sh = wt(S, "L6c", "shouted")
    t_too = wt(S, "L6c", "too")
    dark = prog(t, t_th - 0.4, t_th + 0.2)
    if t < t_b - 0.1:
        cam = Cam((2, 6.0, 30), (0, 5.0, -4), 56)
        sc = Scene(cam)
        world(sc, obby=False, tower=False, pads=False)
        barn(sc, (-6, 0, -12), open_=0.0)
        fence(sc, -14, 16, 6)
        scared = t > t_sc
        for i, (kind, x, z) in enumerate(HERD[:6]):
            animal(sc, kind, (x * 1.3 + 1, 0, z * 0.5 + 1), yaw=0.3 * math.sin(i * 2), t=t + i, expr="shock" if scared else "smile",
                   jump=(1.2 * abs(math.sin(t * 7 + i)) if scared else 0), s=0.9)
        f = finish(sc, "storm" if dark > 0.5 else "day", SGROUND if dark > 0.5 else GROUND)
        if 0 < dark < 1:
            f.alpha_composite(Image.new("RGBA", (W, H), (20, 24, 50, int(160 * (dark if dark < 0.5 else 1 - dark)))))
        if dark > 0.5:
            rain(f, t)
        if t > t_th:
            lt = (t - t_th) % 1.6
            if lt < 0.18:
                lightning(f, 760, 0, 680, 620, t, w=10, seed=int((t - t_th) / 1.6))
                flash(f, 0.4 * (1 - lt / 0.18))
        if t > t_th:
            paste(f, text("KA-BOOM!", 150, fill=(250, 204, 21)), 540, 1480, scale=pop(t, t_th + 0.1) * (1 + 0.04 * math.sin(t * 14)), rot=-6,
                  alpha=1 - prog(t, t_sc + 0.6, t_sc + 0.8))
        if t > t_sc + 0.6:
            paste(f, toast("FARM ANIMALS:", "SCARED!", (71, 85, 105)), 540, 1560, scale=pop(t, t_sc + 0.6))
        if t_th < t < t_th + 0.3:
            f = shake(f, fi, 14)
        flash(f, 1 - prog(t, 0, 0.15))
        return f, 470
    if t < t_c - 0.1:
        tt = t - t_b
        cam = Cam((0, 3.5, 26), (0, 3.5, 0), 60)
        sc = Scene(cam)
        world(sc, obby=False, tower=False, pads=False)
        for side in (-1, 1):
            for k in range(3):
                house(sc, (side * 15, 0, -6 - k * 13), wall=((254, 215, 170), (191, 219, 254), (254, 240, 138))[(k + side) % 3])
        for i, (kind, x, z) in enumerate(HERD):
            zz = z - 18 + tt * 16
            if zz > 12:
                continue
            animal(sc, kind, (x, 0, zz), yaw=0.15 * math.sin(i), t=t + i * 0.3, run=1.0, expr="shock")
        f = finish(sc, "storm", SGROUND)
        d = ImageDraw.Draw(f, "RGBA")
        rnd = random.Random(4)
        for k in range(14):
            u = (tt * 1.2 + k / 14) % 1
            x = rnd.uniform(150, 930)
            y = 1250 + u * 400
            r = 40 + 90 * u
            d.ellipse((x - r, y - r * 0.5, x + r, y + r * 0.5), fill=(200, 190, 170, int(140 * (1 - u))))
        f.putalpha(255)
        rain(f, t, a=120)
        paste(f, text("STAMPEDE!", 180, fill=(250, 204, 21)), 540, 1560, scale=pop(t, wt(S, "L6b", "stampeded")) * (1 + 0.05 * math.sin(t * 16)), rot=-5)
        f = shake(f, fi, 7)
        flash(f, 1 - prog(t, t_b - 0.1, t_b + 0.05))
        return f, 470
    tt = t - t_c
    cam = Cam((0, 6.5, 28), (0, 4.5, 0), 58)
    sc = Scene(cam)
    world(sc, obby=False, tower=False, pads=False)
    house(sc, (-9, 0, -16))
    house(sc, (9, 0, -16), wall=(191, 219, 254))
    kids = []
    for i, who in enumerate(KIDS):
        x = (-7.5, -2.5, 2.5, 7.5)[i]
        arm = 0.3 * math.sin(t * 14 + i)
        kids.append((who, person(sc, who, (x, 0, -5), yaw=0.0, expr="shock",
                                 armL=(0.4, 2.3 + arm), armR=(0.4, 2.3 - arm))))
    for i, (kind, x, z) in enumerate(HERD):
        xx = -26 + ((tt * 15 + i * 6.5) % 52)
        animal(sc, kind, (xx, 0, 4.0 + (i % 3) * 1.6), yaw=1.57, t=t + i * 0.3, run=1.0, expr="shock", s=0.9)
    f = finish(sc, "storm", SGROUND)
    msgs = ["STOP!", "PLEASE!", "LISTEN!", "SLOW DOWN!"]
    for i, (who, inf) in enumerate(kids):
        tag(f, cam, inf, who)
        s = cam.screen(inf["top"] + np.array([0, 1.6, 0]))
        if s and t > t_sh:
            bubble_at(f, msgs[i], min(860, max(220, s[0])), 660 + 150 * (i % 2), pop(t, t_sh + 0.12 * i))
    rain(f, t, a=120)
    if t > t_too - 0.05:
        paste(f, toast("TOO SCARED", "TO LISTEN!", (220, 38, 38)), 540 + 6 * math.sin(t * 50), 1560, scale=pop(t, t_too - 0.05))
    flash(f, 1 - prog(t, t_c - 0.1, t_c + 0.05))
    return f, 470


def sh_calm(t, S, fi):
    storm_sky()
    t_nb = wt(S, "L7", "Noob")
    t_w = wt(S, "L7", "words")
    t_kn = wt(S, "L7", "knew")
    cam = Cam((5, 3.5, 24), (0, 3.8, 0), 56)
    sc = Scene(cam)
    world(sc, obby=False, tower=False, pads=False)
    step = ease_out(prog(t, t_nb - 0.2, t_nb + 0.6))
    ni = person(sc, "noob", (lerp(8, 1.5, step), 0, 9), yaw=lerp(-1.57, math.pi, step), expr="determined",
                **(run_pose(t, 10, 0.6) if 0 < step < 1 else idle(t)))
    slow = ease_out(prog(t, t_kn - 0.8, t_kn + 0.2))
    infos = []
    for i, (kind, x, z) in enumerate(HERD[:7]):
        zz = z - 6 + (1 - slow) * (t * 14 % 6) + slow * 3
        happy = t > t_kn
        infos.append(animal(sc, kind, (x * 1.1, 0, zz - 2), yaw=0.0, t=t + i * 0.3, run=1 - slow, expr="happy" if happy else "shock",
                            s=0.95))
    f = finish(sc, "storm", SGROUND)
    tag(f, cam, ni, "noob")
    if t > t_kn:
        for k, inf in enumerate(infos[:5]):
            s = cam.screen(inf["top"])
            if s:
                heart(f, s[0], s[1] - 20 - 12 * math.sin(t * 6 + k), 50 * pop(t, t_kn + 0.1 * k))
        paste(f, toast("ANIMAL FRIENDS:", "ALL OF THEM!", (236, 72, 153)), 540, 1560, scale=pop(t, t_kn))
    elif t > t_w - 0.1:
        paste(f, toast("NO WORDS", "NEEDED", (59, 130, 246)), 540, 1560, scale=pop(t, t_w - 0.1))
    rain(f, t, a=110)
    flash(f, 1 - prog(t, 0, 0.15))
    return f, 470


def sh_lead(t, S, fi):
    storm_sky()
    t_held = wt(S, "L7b", "held")
    t_led = wt(S, "L7b", "led")
    t_barn = wt(S, "L7b", "barn")
    if t < t_led - 0.1:
        cam = Cam((0.5, 4.8, 17), (1.0, 4.0, 0), 50)
        sc = Scene(cam)
        world(sc, obby=False, tower=False, pads=False)
        reach = ease_in_out(prog(t, t_held, t_held + 0.4))
        ni = person(sc, "noob", (-1.8, 0, 1.0), yaw=1.2, expr="smile", armL=(0.1, 0.1), armR=(1.5 * reach, 0.1))
        near = ease_out(prog(t, t_held + 0.2, t_held + 0.9))
        ci = animal(sc, "cow", (lerp(5.5, 3.6, near), 0, 0.2), yaw=-1.4, t=t, expr="happy" if near > 0.5 else "sad", head_pitch=0.3 * near)
        f = finish(sc, "storm", SGROUND)
        tag(f, cam, ni, "noob")
        atag(f, cam, ci, "Moo")
        if near > 0.6:
            s = cam.screen(ci["head"])
            if s:
                float_hearts(f, s[0], s[1] - 30, t, t_held + 0.6, 3, 0.9)
        paste(f, toast("STAY CALM", None, (59, 130, 246)), 540, 1560, scale=pop(t, wt(S, "L7b", "calm") - 0.1))
        rain(f, t, a=int(110 * (1 - 0.5 * near)))
        flash(f, 1 - prog(t, 0, 0.15))
        return f, 470
    tt = t - t_led
    cam = Cam((16, 9.0, 30), (-3, 3.5, -6), 56)
    sc = Scene(cam)
    world(sc, obby=False, tower=False, pads=False)
    door = 0.0 + ease_out(prog(t, t_led, t_led + 0.6))
    barn(sc, (-6, 0, -14), open_=door)
    path = lambda u: np.array([lerp(12, -6, u), 0, lerp(10, -9.0, u)])
    nu = prog(t, t_led, t_barn + 0.2)
    ni_pos = path(nu)
    d = path(min(1, nu + 0.05)) - ni_pos
    yaw = math.atan2(d[0], d[2])
    ni = person(sc, "noob", ni_pos, yaw=yaw, expr="laugh", **(run_pose(t, 9, 0.5) if nu < 1 else dict(armL=(0, 2.6), armR=(0, 2.6))))
    kinds = ["cow", "horse", "sheep", "pig", "dog", "cow", "sheep"]
    infos = []
    for k, kind in enumerate(kinds):
        u = nu - 0.14 * (k + 1)
        if u > 1.02:
            continue
        P = path(clamp(u, -0.4, 1.0)) if u >= 0 else path(0) + np.array([4, 0, 5]) * (-u)
        if u < 0:
            P = np.array([12, 0, 10]) + np.array([3.0, 0, 3.5]) * (-u / 0.14)
        infos.append(animal(sc, kind, P, yaw=yaw, t=t + k, run=0.7, expr="happy", s=0.85))
    f = finish(sc, "storm" if t < t_barn else "day", SGROUND if t < t_barn else GROUND)
    tag(f, cam, ni, "noob")
    if t < t_barn:
        rain(f, t, a=int(100 * (1 - prog(t, t_barn - 0.6, t_barn))))
        paste(f, toast("FOLLOW NOOB!", None, (234, 88, 12)), 540, 1560, scale=pop(t, t_led))
    else:
        paste(f, toast("EVERYONE", "SAFE!", (22, 163, 74)), 540, 1560, scale=pop(t, t_barn))
        confetti(f, t - t_barn, 40, 4)
        flash(f, 0.7 * (1 - prog(t, t_barn, t_barn + 0.25)))
    flash(f, 1 - prog(t, t_led - 0.1, t_led + 0.05))
    return f, 470


def sh_cat(t, S, fi):
    night_sky()
    t_cat = wt(S, "L9", "cat")
    t_said = wt(S, "L9", "said")
    t_th = wt(S, "L9", "thank")
    t_nb = wt(S, "L9", "Noob", 1)
    a = 0.1 * t
    cam = Cam((2 + 6 * math.sin(a), 4.6, 19), (0.3, 3.8, 0), 50)
    sc = Scene(cam)
    world(sc, obby=False, tower=False, pads=False)
    barn(sc, (-2, 0, -16), open_=0.0)
    talked = t > t_th
    ni = person(sc, "noob", (-2.0, 0, 0.5), yaw=0.8, expr="smile" if t < t_th else ("shock" if t < t_nb else "laugh"),
                armL=(0.1, 0.1) if t < t_nb else (0, 2.6), armR=(0.1, 0.1) if t < t_nb else (0, 2.6))
    walk = ease_out(prog(t, t_cat - 0.3, t_said))
    cx = lerp(7.0, 2.0, walk)
    ci = animal(sc, "cat", (cx, 0, 0.8), yaw=-1.2, t=t, run=0.6 * (1 - walk) + (0.3 if 0 < walk < 1 else 0), expr="happy" if talked else "smile")
    f = finish(sc, "night", (50, 95, 60))
    f.alpha_composite(Image.new("RGBA", (W, H), (10, 20, 60, 50)))
    tag(f, cam, ni, "noob")
    atag(f, cam, ci, "Mittens")
    if talked:
        s = cam.screen(ci["top"])
        if s:
            for k in range(8):
                sparkle(f, s[0] + 200 * math.cos(k * 0.8 + t * 3), s[1] + 120 * math.sin(k * 1.3 + t * 2), 26 * abs(math.sin(t * 5 + k)))
    say(f, cam, ci, "thank you, Noob!", t, t_th, dy=1.6, miny=760, size=54)
    if t > t_nb + 0.1:
        paste(f, text_fit("THE CAT TALKED!", 140, 1020, fill=(250, 204, 21)), 540, 1560, scale=pop(t, t_nb + 0.1) * (1 + 0.04 * math.sin(t * 9)))
        confetti(f, t - t_nb, 40, 6)
        float_hearts(f, 540, 1300, t, t_nb + 0.1, 4)
    elif t > t_said:
        paste(f, text("...", 140, fill=(255, 255, 255)), 540, 1560, scale=pop(t, t_said))
    flash(f, 1 - prog(t, 0, 0.2), (0, 0, 0))
    return f, 470


def sh_outro(t, S, fi):
    cam = Cam((1.5, 5.5, 25), (0.5, 4.0, 0), 56)
    sc = Scene(cam)
    world(sc, obby=False, tower=False, pads=False)
    ni = person(sc, "noob", (-1.0, 0, 2.5), yaw=0.2, expr="grin", armL=(0, 0.1), armR=(0, 2.6 + 0.35 * math.sin(t * 8)))
    animal(sc, "cat", (1.8, 0, 3.6), yaw=-0.4, t=t, expr="happy", s=0.9)
    animal(sc, "dog", (-4.6, 0, 3.4), yaw=0.5, t=t, expr="laugh", jump=0.6 * abs(math.sin(t * 7)), s=0.9)
    animal(sc, "cow", (6.5, 0, -2.5), yaw=-0.5, t=t, expr="happy")
    animal(sc, "horse", (-7.5, 0, -2.5), yaw=0.5, t=t, expr="happy")
    for b in range(3):
        ba = t * 2 + b * 2.1
        bird(sc, (-1.0 + 2.6 * math.cos(ba), 8.2 + 0.4 * math.sin(t * 4 + b), 2.5 + 1.5 * math.sin(ba)), -ba, t,
             col=((59, 130, 246), (250, 204, 21), (239, 68, 68))[b], expr="laugh", ph=b)
    infos = []
    for i, who in enumerate(KIDS):
        x = (-10.5, -4.0, 4.5, 11.0)[i]
        infos.append((who, person(sc, who, (x, 0, -5.5), yaw=-math.copysign(0.3, x), expr="laugh", armL=(0, 2.5), armR=(0, 2.5))))
    f = finish(sc, "epic_rays")
    for who, inf in infos:
        tag(f, cam, inf, who)
    tag(f, cam, ni, "noob")
    paste(f, text_fit("WHICH ANIMAL WOULD", 110, 1000), 540, 320, scale=pop(t, ls(S, "L10")))
    paste(f, text_fit("YOU TALK TO FIRST?", 130, 1020, fill=(250, 204, 21)), 540, 480, scale=pop(t, wt(S, "L10", "talk")) * (1 + 0.04 * math.sin(t * 9)))
    cb = pop(t, wt(S, "L10", "Comment"))
    paste(f, text("COMMENT BELOW!", 112), 540, 1650, scale=cb)
    if cb:
        d = ImageDraw.Draw(f, "RGBA")
        for k, x in enumerate((250, 830)):
            y = 1780 + 18 * math.sin(t * 10 + k)
            d.polygon([(x - 40, y - 30), (x + 40, y - 30), (x, y + 30)], fill=(250, 204, 21, 255))
            d.line([(x - 40, y - 30), (x + 40, y - 30), (x, y + 30), (x - 40, y - 30)], fill=INK, width=6)
    confetti(f, t, 40, 8)
    flash(f, 1 - prog(t, 0, 0.18))
    return f, None


SHOT_FN = dict(intro=sh_intro, morning=sh_morning, tricks=sh_tricks, noob=sh_noob, tries=sh_tries, laugh=sh_laugh, help=sh_help,
               storm=sh_storm, calm=sh_calm, lead=sh_lead, cat=sh_cat, outro=sh_outro)
