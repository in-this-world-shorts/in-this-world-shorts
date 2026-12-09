import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "engine"))
MODELS = os.path.expanduser("~/models")
from kit import *
import kit

kit.load_timing(HERE + "/vo/timing.json")

SPEC = [
    ("intro", [("L0", 0.5)], 1.4),
    ("spawn", [("L1", 0.3), ("L1b", 0.4)], 0.9),
    ("noob", [("L2", 0.8), ("L2b", 0.4)], 0.8),
    ("fail", [("L3", 0.3), ("L3b", 0.4)], 1.2),
    ("laugh", [("L4", 0.2)], 1.6),
    ("tower", [("L5", 0.3), ("L5b", 0.2)], 1.0),
    ("touch", [("L6", 0.3), ("L6b", 0.5)], 1.0),
    ("copy", [("L7", 0.3), ("L7b", 0.4)], 1.0),
    ("strong", [("L8", 0.3)], 1.5),
    ("outro", [("L9", 0.3)], 2.0),
]


SHOTS = build(SPEC)
TOTAL = sum(s["dur"] for s in SHOTS)


# ================================================================= SHOTS
def sh_intro(t, S, fi):
    a = 0.6 + 0.35 * t / S["dur"]
    r = lerp(46, 30, ease_out(prog(t, 0, S["dur"])))
    y = lerp(32, 14, ease_out(prog(t, 0, S["dur"])))
    cam = Cam((r * math.sin(a), y, r * math.cos(a)), (0, 3, 0), 50)
    sc = Scene(cam)
    world(sc)
    infos = {}
    for i, who in enumerate(("zoomy", "sky", "blaze", "titan")):
        x = PADS[who]
        hover = 1.2 + 0.4 * math.sin(t * 3) if who == "sky" else 0.3
        infos[who] = person(sc, who, (x, hover, 0), expr="grin", **idle(t, i), ground=0.3)
    for i, (who, info) in enumerate(infos.items()):
        sc_aura(sc, info["chest"], 3.6, AURA[who], t + i)
    f = finish(sc)
    for who, info in infos.items():
        if who == "blaze":
            for h in ("handL", "handR"):
                s = cam.screen(info[h])
                if s:
                    fire(f, s[0], s[1], cam.px_per_unit(s[2]) * 0.9, t, seed=len(h))
        tag(f, cam, info, who)
    paste(f, text_fit("IN THIS WORLD...", 150, 1000), 540, 520, scale=pop(t, ls(S, "L0") - 0.05))
    paste(f, text_fit("EVERYONE IS BORN WITH A", 92, 1000), 540, 700, scale=pop(t, wt(S, "L0", "everyone")))
    pb = pop(t, wt(S, "L0", "superpower"), 0.35)
    paste(f, text_fit("SUPERPOWER!", 200, 1040, fill=(250, 204, 21)), 540, 880, scale=pb * (1 + 0.04 * math.sin(t * 9)))
    if pb:
        for k in range(6):
            sparkle(f, 540 + 440 * math.cos(k + t * 2), 880 + 130 * math.sin(k * 2 + t * 3), 30 * abs(math.sin(t * 4 + k)))
    flash(f, 1 - prog(t, 0, 0.35), (0, 0, 0))
    return f, None


def sh_spawn(t, S, fi):
    t_sp = wt(S, "L1", "spawn")
    t_speed, t_fly, t_fire = wt(S, "L1", "speed"), wt(S, "L1", "Flying"), wt(S, "L1", "Fire")
    t_g0, t_giant = ls(S, "L1b"), wt(S, "L1b", "giant")
    spawn_t = {w: t_sp - 0.1 + 0.22 * i for i, w in enumerate(("zoomy", "sky", "blaze", "titan"))}
    # camera
    if t < t_speed - 0.1:
        cam = Cam((0, 7, 24), (0, 3, 0), 50)
    elif t < t_fly - 0.05:
        cam = Cam((-4, 3.5, 16), (-4, 2.8, 0), 52)
    elif t < t_fire - 0.05:
        f_ = ease_in_out(prog(t, t_fly - 0.1, t_fire))
        cam = Cam((-1, 3 + 4 * f_, 20), (-3, 3.5 + 6 * f_, 0), 55)
    elif t < t_g0 - 0.1:
        cam = Cam((7.5, 4.6, 15), (2.0, 3.4, 0), 50)
    else:
        f_ = ease_in_out(prog(t, t_g0, t_giant + 0.6))
        cam = Cam((lerp(12, 14, f_), lerp(3, 2, f_), lerp(14, 26, f_)), (9, lerp(4, 10, f_), 0), 55)
    gs = 1 + 2.4 * ease_back(prog(t, t_giant - 0.05, t_giant + 0.5), 1.4) if t > t_giant - 0.05 else 1.0
    if t_giant < t < t_giant + 0.5:
        cam = Cam(*shaken([*cam.pos], 0.35, fi)[:1], (9, 10, 0), 55) if False else cam
    sc = Scene(cam)
    world(sc)
    infos = {}
    for i, who in enumerate(("zoomy", "sky", "blaze", "titan")):
        if t < spawn_t[who]:
            continue
        x = PADS[who]
        kw = dict(expr="grin", **idle(t, i))
        pos = [x, 0.3, 0]
        if who == "zoomy" and t > t_speed - 0.1:
            p = prog(t, t_speed - 0.1, t_fly - 0.05)
            pos = [lerp(-26, 30, p), 0.3, 0.5]
            kw.update(run_pose(t, 30, 1.2), yaw=math.pi / 2, expr="laugh", lean=0.35)
        if who == "sky" and t > t_fly - 0.1:
            p = prog(t, t_fly - 0.1, t_fire)
            pos = [x, 0.3 + 7 * ease_in_out(p), 0]
            kw.update(armL=(0, 2.9), armR=(0, 2.9), expr="laugh", legL=-0.2, legR=0.2)
        if who == "blaze" and t > t_fire - 0.1:
            kw.update(armL=(1.5, 0.15), armR=(1.5, -0.15), expr="determined", yaw=0.35)
        if who == "titan":
            kw.update(s=gs, expr="laugh" if t > t_giant else "grin")
            if t > t_giant:
                kw.update(armL=(0.2, 1.2 + 0.2 * math.sin(t * 6)), armR=(0.2, 1.2 + 0.2 * math.sin(t * 6)))
        infos[who] = person(sc, who, pos, ground=0.3, **kw)
        sc_aura(sc, infos[who]["chest"], 3.6 * (gs if who == "titan" else 1), AURA[who], t + i)
    f = finish(sc)
    # spawn beams
    for who, st in spawn_t.items():
        p = prog(t, st - 0.25, st + 0.45)
        if 0 < p < 1 and t < t_speed:
            b = cam.screen((PADS[who], 0.3, 0))
            tp = cam.screen((PADS[who], 9, 0))
            if b and tp:
                beam(f, b[0], b[1], tp[1], cam.px_per_unit(b[2]) * 3.4, AURA[who], math.sin(p * math.pi))
    for who, info in infos.items():
        if who == "zoomy" and t_speed - 0.1 < t < t_fly:
            s = cam.screen(info["chest"])
            if s:
                k = cam.px_per_unit(s[2])
                speed_lines(f, s[0], s[1], k * 1.6, -1, t, (147, 197, 253), 9)
                lightning(f, s[0] - k * 2, s[1] - k * 2, s[0] - k * 5, s[1] + k * 1, t, w=6)
        if who == "blaze":
            for h in ("handL", "handR"):
                s = cam.screen(info[h])
                if s:
                    k = cam.px_per_unit(s[2])
                    if t > t_fire - 0.1 and t < t_g0:
                        fire_blast(f, s[0], s[1], s[0] - k * 7, s[1] + k * 1.5, t, k * 0.8)
                    fire(f, s[0], s[1], k * 0.9, t, seed=len(h))
        if who == "sky" and t > t_fly - 0.1 and t < t_fire:
            s = cam.screen(info["chest"])
            if s:
                for k2 in range(5):
                    sparkle(f, s[0] + 120 * math.cos(t * 5 + k2), s[1] + 260 + 60 * math.sin(t * 7 + k2), 18)
        tag(f, cam, info, who)
    if t > t_giant:
        s = cam.screen((9, 0.3, 0))
        if s:
            dust(f, s[0], s[1], cam.px_per_unit(s[2]) * 1.4, prog(t, t_giant + 0.2, t_giant + 1.0))
    if t > t_speed - 0.1:
        lbl = "SUPER SPEED" if t < t_fly - 0.05 else "FLYING" if t < t_fire - 0.05 else "FIRE HANDS" if t < t_g0 - 0.1 else "GIANT"
        col = {"SUPER SPEED": (37, 99, 235), "FLYING": (147, 51, 234), "FIRE HANDS": (234, 88, 12), "GIANT": (22, 163, 74)}[lbl]
        st0 = {"SUPER SPEED": t_speed, "FLYING": t_fly, "FIRE HANDS": t_fire, "GIANT": t_g0}[lbl]
        paste(f, toast("POWER:", lbl, col), 540, 1500, scale=pop(t, st0 - 0.05))
    if t_giant < t < t_giant + 0.45:
        r = random.Random(fi)
        f = f.transform(f.size, Image.AFFINE, (1, 0, r.uniform(-14, 14), 0, 1, r.uniform(-14, 14)), resample=Image.BILINEAR)
    flash(f, 1 - prog(t, 0, 0.15))
    for st in spawn_t.values():
        flash(f, 0.5 * (1 - prog(t, st, st + 0.15)) if t > st else 0)
    return f, 470


def gray(img):
    g = img.convert("L").convert("RGBA")
    return g


def sh_noob(t, S, fi):
    t_ex = wt(S, "L2", "except")
    t_nb = wt(S, "L2", "Noob")
    t_no = ls(S, "L2b")
    t_nothing = wt(S, "L2b", "Nothing")
    if t < t_ex - 0.05:
        cam = Cam((12, 9, 28), (6, 5, 0), 50)
        sc = Scene(cam)
        world(sc)
        for i, who in enumerate(("zoomy", "sky", "blaze", "titan")):
            person(sc, who, (PADS[who], 0.3, 0), expr="grin", s=3.4 if who == "titan" else 1, **idle(0.6, i), ground=0.3)
        f = gray(finish(sc))
        f.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, 60)))
        return f, 470
    z = lerp(15, 9.5, ease_in_out(prog(t, t_nb + 0.3, S["dur"])))
    cam = Cam((15 + 2.5, 3.6, z), (15, 2.8, 0), 52)
    sc = Scene(cam)
    world(sc)
    expr = "sad" if t > t_no else "flat"
    if t > t_nb - 0.1:
        info = person(sc, "noob", (15, 0.3, 0), expr=expr, yaw=0.15, **idle(t), ground=0.3)
    else:
        info = None
    f = finish(sc, "dim", (80, 150, 70))
    if info:
        p = prog(t, t_nb - 0.25, t_nb + 0.25)
        b = cam.screen((15, 0.3, 0))
        tp = cam.screen((15, 7, 0))
        if 0 < p < 1 and b and tp:
            beam(f, b[0], b[1], tp[1], cam.px_per_unit(b[2]) * 2.2 * (0.5 + 0.5 * abs(math.sin(t * 40))), (200, 200, 200), 0.6 * math.sin(p * math.pi))
        tag(f, cam, info, "noob")
        big = 1 + 0.4 * ease_back(prog(t, t_nothing, t_nothing + 0.25)) if t > t_nothing else 1
        jit = 6 * math.sin(t * 60) if t > t_no else 0
        paste(f, toast("POWER:", "NONE", (220, 38, 38)), 540 + jit, 1560, scale=pop(t, t_no) * big)
        if t > t_nb + 0.5:
            s2 = cam.screen(info["top"] + np.array([1.8, 0.4, 0]))
            if s2:
                paste(f, text("?", 110, fill=(255, 255, 255)), s2[0] + 60, s2[1] + 10 * math.sin(t * 5), scale=pop(t, t_nb + 0.5))
    if t_nothing < t < t_nothing + 0.35:
        r = random.Random(fi)
        f = f.transform(f.size, Image.AFFINE, (1, 0, r.uniform(-12, 12), 0, 1, r.uniform(-12, 12)), resample=Image.BILINEAR)
    vg = vignette(0.55)
    f.alpha_composite(vg)
    return f, 470


_VIG = {}


def vignette(strength):
    if strength not in _VIG:
        y, x = np.mgrid[0:H, 0:W]
        d = np.sqrt(((x - W / 2) / (W * 0.62)) ** 2 + ((y - H * 0.58) / (H * 0.55)) ** 2)
        a = np.clip(d - 0.55, 0, 1) * 255 * strength * 1.6
        im = Image.new("RGBA", (W, H), (5, 5, 20, 0))
        im.putalpha(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)))
        _VIG[strength] = im
    return _VIG[strength]


def sh_fail(t, S, fi):
    t_fly_end = wt(S, "L3", "run")
    t_jump = wt(S, "L3", "jump")
    t_fell = ls(S, "L3b")
    sc = None
    f = None
    if t < t_fly_end - 0.15:
        # tries to fly: flapping, tiny hops
        cam = Cam((48, 4.5, 12), (52, 3.2, 0), 52)
        sc = Scene(cam)
        world(sc)
        hop = abs(math.sin(t * 9)) * 0.5
        flap = 1.6 + 1.0 * math.sin(t * 28)
        info = person(sc, "noob", (52, hop, 0), expr="determined", yaw=0.3, armL=(0, flap), armR=(0, flap), legL=0.2, legR=-0.2)
        f = finish(sc)
        tag(f, cam, info, "noob")
        s = cam.screen(info["top"])
        if s:
            for k in range(3):
                pp = (t * 2 + k / 3) % 1
                paste(f, text("~", 70, fill=(255, 255, 255)), s[0] + (k - 1) * 90, s[1] + 160 - pp * 80, alpha=1 - pp)
    elif t < t_jump - 0.1:
        tt = t - t_fly_end
        cam = Cam((40, 3.8, 13), (44, 2.8, 0), 54)
        sc = Scene(cam)
        world(sc)
        zx = lerp(10, 80, prog(t, t_fly_end + 0.1, t_fly_end + 0.7))
        spin = 0
        if t > t_fly_end + 0.35:
            spin = (t - t_fly_end - 0.35) * 14 * max(0, 1 - (t - t_fly_end - 0.35) / 1.2)
        info = person(sc, "noob", (44, 0, 0), expr="shock" if spin else "determined", yaw=math.pi / 2 + spin * 3, **run_pose(t, 7, 0.5))
        zi = person(sc, "zoomy", (zx, 0, 2.2), yaw=math.pi / 2, expr="laugh", lean=0.35, **run_pose(t, 30, 1.2))
        f = finish(sc)
        tag(f, cam, info, "noob")
        s = cam.screen(zi["chest"])
        if s and 0 < s[0] < W:
            k = cam.px_per_unit(s[2])
            speed_lines(f, s[0], s[1], k * 1.6, -1, t, (147, 197, 253), 9)
        if spin:
            s = cam.screen(info["top"])
            if s:
                stars_spin(f, s[0], s[1] + 40, t)
    elif t < t_fell - 0.1:
        cam = Cam((50, 4.5, 14), (52, 4.5, 0), 54)
        sc = Scene(cam)
        world(sc)
        hop = abs(math.sin((t - t_jump) * 7)) * 0.45
        info = person(sc, "noob", (52, hop, 0), expr="determined", yaw=0.35, armL=(0, 2.6), armR=(0, 2.6))
        sk = person(sc, "sky", (55, 8 + 0.4 * math.sin(t * 3), -3), expr="laugh", yaw=-0.6, armL=(0, 0.3), armR=(0, 0.3), legL=-0.2, legR=0.2)
        f = finish(sc)
        tag(f, cam, info, "noob")
        tag(f, cam, sk, "sky")
        s = cam.screen(sk["head"])
        if s:
            bubble_at(f, "too easy lol", s[0] + 30, s[1] - 120, pop(t, t_jump + 0.2))
    else:
        # obby fall
        t_j = t_fell + 0.25
        t_land = wt(S, "L3b", "obby", end=True) - 0.05
        if t < t_j:
            x, y, lean = 61.2, 3.0, 0.0
        else:
            p = prog(t, t_j, t_land)
            x = lerp(61.2, 64.4, min(1, p * 1.4))
            yy = 3.0 + 3.2 * p - 6.7 * p * p
            y = max(0.5, yy)
            lean = math.pi / 2 * ease_out(prog(t, t_j + 0.25, t_land))
        cx = lerp(56, 59, prog(t, t_fell, t_land))
        cam = Cam((cx, lerp(7, 5, prog(t, t_fell, t_land)), 16), (63, lerp(3.5, 1.5, prog(t, t_j, t_land)), 0), 52)
        sc = Scene(cam)
        world(sc)
        landed = t > t_land
        expr = "dead" if landed else ("shock" if t > t_j + 0.2 else "determined")
        info = person(sc, "noob", (x, y if not landed else 0.5, 0), yaw=math.pi / 2, lean=lean if not landed else math.pi / 2, expr="shock" if expr == "dead" else expr,
                      armL=(2.8, 0.3) if t > t_j else (0.5, 0.1), armR=(2.8, 0.3) if t > t_j else (0.5, 0.1), legL=0.4 if t > t_j else 0, legR=-0.4 if t > t_j else 0, ground=0.0)
        f = finish(sc)
        if not landed:
            tag(f, cam, info, "noob")
        if landed:
            s = cam.screen((x, 0.3, 0))
            if s:
                dust(f, s[0], s[1], cam.px_per_unit(s[2]) * 1.4, prog(t, t_land, t_land + 0.7))
                stars_spin(f, s[0] + 80, s[1] - 90, t, 90)
                paste(f, text("-1 LIFE", 70, fill=(239, 68, 68)), s[0] + 40, s[1] - 260 - 60 * prog(t, t_land, t_land + 1.2), alpha=1 - prog(t, t_land + 0.6, t_land + 1.2))
            if t_land < t < t_land + 0.3:
                r = random.Random(fi)
                f = f.transform(f.size, Image.AFFINE, (1, 0, r.uniform(-12, 12), 0, 1, r.uniform(-12, 12)), resample=Image.BILINEAR)
    flash(f, 1 - prog(t, 0, 0.15))
    return f, 470


def sh_laugh(t, S, fi):
    a = -0.2 + 0.15 * t
    cam = Cam((40 + 21 * math.sin(a), 13, 12 + 21 * math.cos(a)), (40.5, 2.6, 12), 50)
    sc = Scene(cam)
    world(sc)
    info = person(sc, "noob", (39, 0.5, 12), yaw=math.pi / 2, lean=math.pi / 2, expr="sad", armL=(2.8, 0.3), armR=(2.8, 0.3))
    ring = []
    for i, who in enumerate(("zoomy", "sky", "blaze", "titan")):
        ang = math.pi + i * 0.75 + 0.35
        px, pz = 41 + 6 * math.cos(ang), 12 + 6 * math.sin(ang)
        yaw = math.atan2(41 - px, 12 - pz)
        b = abs(math.sin(t * 9 + i)) * 0.5
        arm = 0.3 + 0.25 * math.sin(t * 10 + i)
        ring.append((who, person(sc, who, (px, b, pz), yaw=yaw, expr="laugh", armL=(0.6, arm), armR=(0.6, arm), legL=0, legR=0)))
    f = finish(sc)
    msgs = ["LOL", "noob haha", "XD", "get good"]
    for i, (who, inf) in enumerate(ring):
        tag(f, cam, inf, who)
        s = cam.screen(inf["top"] + np.array([0, 1.8, 0]))
        if s:
            bubble_at(f, msgs[i], s[0], s[1], pop(t, ls(S, "L4") + 0.15 * i))
    s = cam.screen(info["head"])
    if s:
        paste(f, text("HA HA HA!", 120, fill=(250, 204, 21)), 540, 1550, scale=pop(t, wt(S, "L4", "laughed")) * (1 + 0.05 * math.sin(t * 14)), rot=-6)
    flash(f, 1 - prog(t, 0, 0.15))
    return f, 470


def sh_tower(t, S, fi):
    t_fell = wt(S, "L5", "fell")
    t_jump = wt(S, "L5b", "jumped")
    t_save = wt(S, "L5b", "save")
    t_land = t_save + 0.55
    tx = TOWER_X + 4.4
    # zoomy y
    if t < t_fell:
        zy, zlean = TOWER_H + 0.6, 0.0
    elif t < t_save:
        p = prog(t, t_fell, t_save)
        zy = lerp(TOWER_H + 0.6, 7.0, p ** 1.6)
        zlean = -0.4 + 0.3 * math.sin(t * 6)
    else:
        p = prog(t, t_save, t_land)
        zy = lerp(7.0, 1.8, ease_in_out(p))
        zlean = -math.pi / 2
    zx = tx + 1.0 if t > t_fell else tx - 1.2
    # noob
    if t < t_jump:
        nx = lerp(tx + 26, tx + 6, prog(t, ls(S, "L5") + 1.5, t_jump))
        ny = 0
        nkw = run_pose(t, 14, 1.0) if t > ls(S, "L5") + 1.5 else idle(t)
        nexpr = "shock" if t > t_fell else "smile"
    elif t < t_save:
        p = prog(t, t_jump, t_save)
        nx = lerp(tx + 6, zx + 0.6, p)
        ny = 6.5 * math.sin(p * math.pi / 2)
        nkw = dict(armL=(2.6, 0.1), armR=(2.6, 0.1), legL=0.5, legR=-0.3)
        nexpr = "determined"
    else:
        p = prog(t, t_save, t_land)
        nx = zx + 0.6
        ny = lerp(6.5, 0, ease_in_out(p))
        nkw = dict(armL=(1.4, 0.05), armR=(1.4, 0.05))
        nexpr = "determined" if p < 1 else "grin"
    # camera
    if t < t_fell + 0.2:
        cam = Cam((tx + 14, 5, 30), (TOWER_X, lerp(14, 30, prog(t, 0, t_fell)), 0), 56)
    elif t < t_jump:
        cy = max(6, zy)
        cam = Cam((tx + 18, cy * 0.6 + 3, 28), (tx + 4, cy * 0.85, 0), 56)
    else:
        cam = Cam((nx + 9, 5.5, 15), (nx - 1, lerp(5, 3, prog(t, t_save, t_land)), 0), 54)
    sc = Scene(cam)
    world(sc)
    zi = person(sc, "zoomy", (zx, zy, 0.3), yaw=-math.pi / 2 if t > t_save else 0.6, lean=zlean, expr="shock" if t < t_land else "grin",
                armL=(2.6, 0.6 + 0.4 * math.sin(t * 20)) if t_fell < t < t_save else (0.3, 0.1), armR=(2.6, 0.6 + 0.4 * math.sin(t * 20 + 1)) if t_fell < t < t_save else (0.3, 0.1))
    ni = person(sc, "noob", (nx, ny, 0.3), yaw=-math.pi / 2, expr=nexpr, **nkw)
    f = finish(sc)
    tag(f, cam, zi, "zoomy")
    tag(f, cam, ni, "noob")
    if t_fell < t < t_save:
        s = cam.screen(zi["top"])
        if s:
            bubble_at(f, "HELP!!", s[0] + 170, s[1] + 40, pop(t, t_fell + 0.1), 52)
    if t_save < t < t_save + 0.4:
        flash(f, 0.6 * (1 - prog(t, t_save, t_save + 0.3)))
        s = cam.screen(ni["chest"])
        if s:
            ring2d(f, s[0], s[1], 80 + 600 * prog(t, t_save, t_save + 0.4), 20, (255, 255, 255), 1 - prog(t, t_save, t_save + 0.4))
    if t > t_land:
        s = cam.screen((nx, 0, 0.3))
        if s:
            dust(f, s[0], s[1], cam.px_per_unit(s[2]) * 1.4, prog(t, t_land, t_land + 0.7))
        paste(f, text("SAVED!", 150, fill=(250, 204, 21)), 540, 1500, scale=pop(t, t_land) * (1 + 0.04 * math.sin(t * 10)))
    flash(f, 1 - prog(t, 0, 0.15))
    return f, 1380


def sh_touch(t, S, fi):
    t_tch = wt(S, "L6", "touched")
    t_crazy = wt(S, "L6", "crazy")
    t_got = ls(S, "L6b")
    t_power = wt(S, "L6b", "power")
    orbit = 0.15 + (t - t_tch) * 0.5 if t > t_tch else 0.15
    dash = prog(t, t_power - 0.1, t_power + 0.6)
    nx = -46.6 + (22 * ease_in_out(dash) if t > t_power - 0.1 else 0)
    if t < t_got:
        cam = Cam((-48 + 12 * math.sin(orbit), 5.2, 12 * math.cos(orbit)), (-48, 3.4, 0), 50)
    else:
        cam = Cam((nx + 3, 5, 14), (nx - 1, 3, 0), 52)
    sc = Scene(cam)
    world(sc)
    reach = ease_in_out(prog(t, 0.3, t_tch))
    nkw = dict(armR=(1.5 * reach, 0.0), armL=(0, 0.1)) if dash == 0 else run_pose(t, 30, 1.2)
    ni = person(sc, "noob", (nx, 0, 0), yaw=-math.pi / 2 if dash == 0 else math.pi / 2, expr="shock" if t_tch < t < t_got else ("laugh" if t > t_got else "smile"),
                lean=0.35 if dash else 0, **nkw)
    zi = person(sc, "zoomy", (-49.4, 0, 0), yaw=math.pi / 2, expr="grin", armL=(1.5 * reach, 0.0), armR=(0, 0.1))
    if t > t_tch:
        sc_aura(sc, ni["chest"], 3.8 * (1 + 0.5 * (1 - prog(t, t_tch, t_crazy))), AURA["zoomy"], t)
    f = finish(sc)
    s = cam.screen(ni["chest"])
    if s and t > t_tch:
        k = cam.px_per_unit(s[2])
        if t_tch < t < t_got:
            for j in range(2):
                lightning(f, s[0] + k * (j - 0.5) * 3.2, s[1] - k * 3.2, s[0] + k * (j - 0.5) * 2.2, s[1] - k * 0.6, t, seed=j, w=5)
        if dash:
            speed_lines(f, s[0], s[1], k * 1.6, -1, t, (147, 197, 253), 10)
    hs = cam.screen((-48, 3.0, 0))
    if hs and t > t_tch:
        for j in range(3):
            pr = prog(t, t_tch + j * 0.18, t_tch + 0.7 + j * 0.18)
            ring2d(f, hs[0], hs[1], 40 + 700 * ease_out(pr), 26 * (1 - pr) + 3, (147, 197, 253), 1 - pr)
    tag(f, cam, ni, "noob")
    tag(f, cam, zi, "zoomy")
    if t > t_got:
        paste(f, toast("POWER COPIED!", "SUPER SPEED", (37, 99, 235)), 540, 1500, scale=pop(t, t_got))
    if t_tch < t < t_tch + 0.5 or t_crazy < t < t_crazy + 0.4:
        r = random.Random(fi)
        f = f.transform(f.size, Image.AFFINE, (1, 0, r.uniform(-14, 14), 0, 1, r.uniform(-14, 14)), resample=Image.BILINEAR)
    flash(f, 0.7 * (1 - prog(t, t_tch, t_tch + 0.2)) if t > t_tch else 0)
    flash(f, 1 - prog(t, 0, 0.15))
    return f, 470


def sh_copy(t, S, fi):
    t7 = ls(S, "L7")
    t_touch = wt(S, "L7", "touched")
    words = {w: wt(S, "L7b", w) for w in ("Speed", "Flying", "Fire", "Giant", "All")}
    # phase A: noob dashes along line of kids high-fiving
    kids = [("sky", -24), ("blaze", -12), ("titan", 0)]
    if t < words["Speed"] - 0.1:
        p = prog(t, t7, t_touch + 0.3)
        nx = lerp(-36, 4, p)
        cam = Cam((nx + 2, 5, 16), (nx + 1, 3, 0), 52)
        sc = Scene(cam)
        world(sc, obby=False, tower=False, pads=False)
        infos = []
        for who, x in kids:
            hit = nx > x - 1.5
            infos.append((who, x, person(sc, who, (x, 0, -1.8), yaw=0, expr="shock" if hit else "grin", armL=(0, 0.1), armR=(1.4, -0.6) if not hit else (0, 0.1))))
        ni = person(sc, "noob", (nx, 0, 0.5), yaw=math.pi / 2, expr="laugh", lean=0.3, **run_pose(t, 30, 1.2))
        sc_aura(sc, ni["chest"], 3.6, AURA["zoomy"], t)
        f = finish(sc)
        s = cam.screen(ni["chest"])
        if s:
            k = cam.px_per_unit(s[2])
            speed_lines(f, s[0], s[1], k * 1.6, -1, t, (147, 197, 253), 10)
        for who, x, inf in infos:
            tag(f, cam, inf, who)
            touch_t = t7 + (x - (-36)) / 40 * (t_touch + 0.3 - t7)
            hs = cam.screen((x, 3, -0.6))
            if hs and touch_t < t < touch_t + 0.5:
                pr = prog(t, touch_t, touch_t + 0.5)
                ring2d(f, hs[0], hs[1], 30 + 400 * pr, 18 * (1 - pr) + 3, AURA[who], 1 - pr)
                flash(f, 0.35 * (1 - pr), AURA[who])
            if hs and t > touch_t:
                paste(f, text("COPIED!", 60, fill=AURA[who]), hs[0], hs[1] - 330 - 80 * prog(t, touch_t, touch_t + 1), alpha=1 - prog(t, touch_t + 0.5, touch_t + 1.0))
        tag(f, cam, ni, "noob")
        flash(f, 1 - prog(t, 0, 0.15))
        return f, 470
    # phase B: power stack
    fly = ease_in_out(prog(t, words["Flying"] - 0.05, words["Flying"] + 0.6)) if t > words["Flying"] - 0.05 else 0
    gs = 1 + 1.8 * ease_back(prog(t, words["Giant"] - 0.05, words["Giant"] + 0.45), 1.3) if t > words["Giant"] - 0.05 else 1
    ny = 7 * fly
    dashx = 0
    if t < words["Flying"]:
        dashx = lerp(-25, 0, ease_out(prog(t, words["Speed"] - 0.1, words["Flying"] - 0.1)))
    zoom = prog(t, words["Giant"], words["All"] + 0.3)
    cam = Cam((dashx + 4, lerp(4, 2.5, zoom) + ny * 0.4, lerp(16, 30, zoom)), (dashx, 3.2 + ny + 4 * (gs - 1), 0), 55)
    sc = Scene(cam)
    world(sc, obby=False, tower=False, pads=False)
    for who, x in kids:
        person(sc, who, (x - 6, 0, -14), yaw=0.2, expr="shock", armL=(0, 0.2), armR=(0, 0.2))
    cape = (239, 68, 68) if t > words["Flying"] - 0.05 else None
    fireon = t > words["Fire"] - 0.05
    arms = dict(armL=(1.5, 0.3), armR=(1.5, -0.3)) if fireon else (dict(armL=(0, 2.9), armR=(0, 2.9)) if fly else run_pose(t, 30, 1.2))
    ni = person(sc, "noob", (dashx, ny, 0), yaw=0.0 if fly else math.pi / 2, s=gs, expr="laugh" if t > words["All"] else "determined", cape=cape, **arms, lean=0.0 if fly else 0.3)
    sc_aura(sc, ni["chest"], 4.0 * gs, AURA["zoomy"], t, rainbow=t > words["All"])
    f = finish(sc, "epic" if t > words["All"] else "day")
    s = cam.screen(ni["chest"])
    if s:
        k = cam.px_per_unit(s[2])
        if not fly:
            speed_lines(f, s[0], s[1], k * 1.6, -1, t, (147, 197, 253), 10)
        if t > words["All"]:
            for j in range(2):
                lightning(f, s[0] + k * (j - 0.5) * 4 * gs, s[1] - k * 3.5 * gs, s[0] + k * (j - 0.5) * 2.6 * gs, s[1] - k * 0.5 * gs, t, seed=j, w=6)
    if fireon:
        for h in ("handL", "handR"):
            hs = cam.screen(ni[h])
            if hs:
                kk = cam.px_per_unit(hs[2])
                fire(f, hs[0], hs[1], kk * 1.1 * gs, t, seed=len(h))
    if fly and t < words["Fire"]:
        if s:
            for k2 in range(5):
                sparkle(f, s[0] + 140 * math.cos(t * 5 + k2), s[1] + 300 + 60 * math.sin(t * 7 + k2), 20)
    lab = None
    for w_, (lbl, col) in zip(("Speed", "Flying", "Fire", "Giant", "All"), (("SPEED", (37, 99, 235)), ("FLYING", (147, 51, 234)), ("FIRE", (234, 88, 12)), ("GIANT", (22, 163, 74)), ("ALL POWERS!", (202, 138, 4)))):
        if t >= words[w_] - 0.05:
            lab = (lbl, col, words[w_])
    if lab:
        paste(f, toast("+ " + lab[0] if lab[0] != "ALL POWERS!" else lab[0], None, lab[1]), 540, 1560, scale=pop(t, lab[2] - 0.05))
    tag(f, cam, ni, "noob", extra_y=(gs - 1) * 5)
    if words["All"] < t < words["All"] + 0.5 or words["Giant"] < t < words["Giant"] + 0.35:
        r = random.Random(fi)
        f = f.transform(f.size, Image.AFFINE, (1, 0, r.uniform(-14, 14), 0, 1, r.uniform(-14, 14)), resample=Image.BILINEAR)
    for w_ in words.values():
        flash(f, 0.45 * (1 - prog(t, w_, w_ + 0.18)) if t > w_ else 0)
    return f, 470


def sh_strong(t, S, fi):
    a = -0.25 + 0.12 * t
    cam = Cam((44 * math.sin(a), 6, 44 * math.cos(a)), (0, 10.5, 0), 55)
    sc = Scene(cam)
    world(sc, obby=False, tower=False, pads=False)
    gs = 2.8
    ni = person(sc, "noob", (0, 0.8 + 0.5 * math.sin(t * 2.5), 0), s=gs, expr="laugh", cape=(239, 68, 68), armL=(0, 2.7 + 0.15 * math.sin(t * 6)), armR=(0, 2.7 + 0.15 * math.sin(t * 6 + 1)), ground=0.0)
    kids = []
    for i, who in enumerate(("zoomy", "sky", "blaze", "titan")):
        px, pz = (-11, -6, 6, 11)[i], (5, 9, 9, 5)[i]
        yaw = math.atan2(-px, -pz) + math.pi
        b = abs(math.sin(t * 8 + i)) * 0.6
        kids.append((who, person(sc, who, (px, b, pz), yaw=yaw, expr="laugh", armL=(0, 2.7), armR=(0, 2.7))))
    sc_aura(sc, ni["chest"], 4.2 * gs, None, t, rainbow=True)
    f = finish(sc, "epic_rays")
    for h in ("handL", "handR"):
        hs = cam.screen(ni[h])
        if hs:
            fire(f, hs[0], hs[1], cam.px_per_unit(hs[2]) * 1.1 * gs, t, seed=len(h))
    for who, inf in kids:
        tag(f, cam, inf, who)
    msgs = ["GOAT!!", "so cool", "teach me!", "W noob"]
    for i, (who, inf) in enumerate(kids):
        ss = cam.screen(inf["top"] + np.array([0, 1.8, 0]))
        if ss and 0 < ss[0] < W:
            bubble_at(f, msgs[i], ss[0], ss[1], pop(t, 0.4 + 0.25 * i))
    player_list(f, [("Noob", "ALL", (156, 163, 175)), ("Zoomy", "SPEED", AURA["zoomy"]), ("SkyKid", "FLY", AURA["sky"]), ("Blaze", "FIRE", AURA["blaze"]), ("Titan", "GIANT", AURA["titan"])], x=W - 390, y=170, alpha=pop(t, 0.3), highlight=0)
    paste(f, text("#1 STRONGEST!", 120, fill=(250, 204, 21)), 540, 1560, scale=pop(t, wt(S, "L8", "strongest")) * (1 + 0.04 * math.sin(t * 9)))
    confetti(f, t)
    flash(f, 1 - prog(t, 0, 0.2))
    return f, 470


def sh_outro(t, S, fi):
    cam = Cam((2.5, 5.2, 14), (0, 3.6, 0), 52)
    sc = Scene(cam)
    world(sc, obby=False, tower=False, pads=False)
    ni = person(sc, "noob", (0, 0, 0), yaw=0.15, expr="grin", cape=(239, 68, 68), armL=(0, 0.1), armR=(0, 2.6 + 0.35 * math.sin(t * 8)))
    sc_aura(sc, ni["chest"], 4.4, None, t, rainbow=True)
    f = finish(sc, "epic_rays")
    paste(f, text_fit("WHAT POWER", 140, 1000), 540, 330, scale=pop(t, ls(S, "L9")))
    paste(f, text_fit("WOULD YOU WANT?", 132, 1020, fill=(250, 204, 21)), 540, 500, scale=pop(t, wt(S, "L9", "would")) * (1 + 0.04 * math.sin(t * 9)))
    cb = pop(t, wt(S, "L9", "Comment"))
    paste(f, text("COMMENT BELOW!", 112), 540, 1650, scale=cb)
    if cb:
        d = ImageDraw.Draw(f)
        for k, x in enumerate((250, 830)):
            y = 1780 + 18 * math.sin(t * 10 + k)
            d.polygon([(x - 40, y - 30), (x + 40, y - 30), (x, y + 30)], fill=(250, 204, 21, 255))
            d.line([(x - 40, y - 30), (x + 40, y - 30), (x, y + 30), (x - 40, y - 30)], fill=INK, width=6)
    confetti(f, t, 40, 8)
    flash(f, 1 - prog(t, 0, 0.18))
    return f, None


SHOT_FN = dict(intro=sh_intro, spawn=sh_spawn, noob=sh_noob, fail=sh_fail, laugh=sh_laugh, tower=sh_tower, touch=sh_touch, copy=sh_copy, strong=sh_strong, outro=sh_outro)
