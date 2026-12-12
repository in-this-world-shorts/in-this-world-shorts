"""Tiny box-world 3D renderer (painter's algorithm) for a blocky game look."""
import math
import numpy as np
from PIL import Image, ImageDraw

import os as _osz
W, H = int(_osz.environ.get("ITW_W", 1080)), int(_osz.environ.get("ITW_H", 1920))  # vertical default; ITW_W/ITW_H for 16:9
SS = 2
RW, RH = W * SS, H * SS
LIGHT = np.array([0.4, 0.75, 0.6])
LIGHT = LIGHT / np.linalg.norm(LIGHT)
NEAR = 0.15


def Rx(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])


def Ry(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])


def Rz(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])


class Cam:
    def __init__(self, pos, target, fov=52, roll=0.0):
        self.pos = np.array(pos, float)
        t = np.array(target, float)
        fwd = t - self.pos
        fwd /= np.linalg.norm(fwd)
        right = np.cross(fwd, [0, 1, 0])
        if np.linalg.norm(right) < 1e-6:
            right = np.array([1.0, 0, 0])
        right /= np.linalg.norm(right)
        up = np.cross(right, fwd)
        if roll:
            c, s = math.cos(roll), math.sin(roll)
            right, up = right * c + up * s, -right * s + up * c
        self.R = np.stack([right, up, fwd])  # rows
        self.f = (RH / 2) / math.tan(math.radians(fov) / 2)

    def cam(self, P):
        return (np.asarray(P, float) - self.pos) @ self.R.T

    def proj_c(self, pc):
        z = pc[..., 2]
        return np.stack([RW / 2 + self.f * pc[..., 0] / z, RH / 2 - self.f * pc[..., 1] / z], -1)

    def screen(self, P):
        """world point -> (x, y, z) in OUTPUT (1x) pixels; z = depth (None if behind)."""
        pc = self.cam(P)
        if pc[2] < NEAR:
            return None
        s = self.proj_c(pc)
        return s[0] / SS, s[1] / SS, pc[2]

    def px_per_unit(self, z):
        return self.f / z / SS


def clip_near(pc):
    out = []
    n = len(pc)
    for i in range(n):
        a, b = pc[i], pc[(i + 1) % n]
        ain, bin_ = a[2] >= NEAR, b[2] >= NEAR
        if ain:
            out.append(a)
        if ain != bin_:
            t = (NEAR - a[2]) / (b[2] - a[2])
            out.append(a + (b - a) * t)
    return np.array(out) if len(out) >= 3 else None


def shade(col, n, amb=0.64):
    k = amb + (1 - amb) * max(0.0, float(np.dot(n, LIGHT)))
    return tuple(int(min(255, c * k)) for c in col)


# box faces: (normal, corner indices)
_SIGNS = np.array([[-1, -1, -1], [1, -1, -1], [1, 1, -1], [-1, 1, -1], [-1, -1, 1], [1, -1, 1], [1, 1, 1], [-1, 1, 1]], float)
_FACES = [((0, 0, -1), (0, 3, 2, 1)), ((0, 0, 1), (4, 5, 6, 7)), ((-1, 0, 0), (0, 4, 7, 3)), ((1, 0, 0), (1, 2, 6, 5)), ((0, -1, 0), (0, 1, 5, 4)), ((0, 1, 0), (3, 7, 6, 2))]


class Scene:
    def __init__(self, cam):
        self.cam = cam
        self.faces = []  # (depth, screen_pts, fill, decals)
        self.flats = []  # ground-level things drawn right after ground

    def box(self, c, h, R=None, col=(200, 200, 200), decal=None, outline=True, bias=0.0, emissive=False):
        c = np.asarray(c, float)
        h = np.asarray(h, float)
        R = np.eye(3) if R is None else R
        corners = c + (_SIGNS * h) @ R.T
        cam = self.cam
        for k, (n, idx) in enumerate(_FACES):
            nw = R @ np.array(n, float)
            fc = corners[list(idx)]
            ctr = fc.mean(0)
            if np.dot(nw, ctr - cam.pos) >= 0:
                continue
            pc = cam.cam(fc)
            if (pc[:, 2] < NEAR).all():
                continue
            pcc = clip_near(pc) if (pc[:, 2] < NEAR).any() else pc
            if pcc is None:
                continue
            sp = cam.proj_c(pcc)
            if sp[:, 0].max() < -50 or sp[:, 0].min() > RW + 50 or sp[:, 1].max() < -50 or sp[:, 1].min() > RH + 50:
                continue
            fill = col if emissive else shade(col, nw)
            dec = None
            if decal is not None and n == (0, 0, 1):
                dec = decal(c, h, R)
            self.faces.append((float(pc[:, 2].mean()) + bias, [tuple(p) for p in sp], fill, dec, outline))

    def quad_world(self, pts, col, depth_bias=0.0):
        pc = self.cam.cam(np.asarray(pts, float))
        pcc = clip_near(pc)
        if pcc is None:
            return
        sp = self.cam.proj_c(pcc)
        self.faces.append((float(pc[:, 2].mean()) + depth_bias, [tuple(p) for p in sp], col, None, False))

    def render(self, sky, ground_col=(96, 190, 80), grid=4.0, ground=True, ground_y=0.0):
        img = sky.copy()
        d = ImageDraw.Draw(img)
        cam = self.cam
        if ground:
            ext = 400
            g = np.array([[-ext, ground_y, -ext], [ext, ground_y, -ext], [ext, ground_y, ext], [-ext, ground_y, ext]], float)
            pc = clip_near(cam.cam(g))
            if pc is not None:
                d.polygon([tuple(p) for p in cam.proj_c(pc)], fill=ground_col)
                # checker tiles near camera target
                tx, tz = cam.pos[0], cam.pos[2]
                alt = tuple(int(c * 0.9) for c in ground_col)
                R = 90
                x0 = math.floor((tx - R) / grid) * grid
                z0 = math.floor((tz - R) / grid) * grid
                xs = np.arange(x0, tx + R, grid)
                zs = np.arange(z0, tz + R, grid)
                for xi in xs:
                    for zi in zs:
                        if (int(round(xi / grid)) + int(round(zi / grid))) % 2:
                            continue
                        q = np.array([[xi, ground_y, zi], [xi + grid, ground_y, zi], [xi + grid, ground_y, zi + grid], [xi, ground_y, zi + grid]])
                        qc = cam.cam(q)
                        if (qc[:, 2] < NEAR).all():
                            continue
                        if (qc[:, 2] < NEAR).any():
                            qc = clip_near(qc)
                            if qc is None:
                                continue
                        sp = cam.proj_c(qc)
                        if sp[:, 1].max() < 0 or sp[:, 1].min() > RH or sp[:, 0].max() < 0 or sp[:, 0].min() > RW:
                            continue
                        d.polygon([tuple(p) for p in sp], fill=alt)
        for fn in self.flats:
            fn(img, d)
        ow = 2 * SS
        for depth, pts, fill, dec, outline in sorted(self.faces, key=lambda f: -f[0]):
            d.polygon(pts, fill=fill)
            if outline:
                oc = tuple(int(c * 0.55) for c in fill)
                d.line(pts + [pts[0]], fill=oc, width=ow)
            if dec:
                for dp, dc in dec:
                    d.polygon(dp, fill=dc)
        return img

    def shadow(self, x, z, r, y=0.0, alpha=70):
        cam = self.cam
        pts = np.array([[x + r * math.cos(a), y + 0.02, z + r * math.sin(a)] for a in np.linspace(0, 2 * math.pi, 18, endpoint=False)])
        pc = cam.cam(pts)
        if (pc[:, 2] < NEAR).any():
            return
        sp = [tuple(p) for p in cam.proj_c(pc)]

        def fn(img, d):
            ov = Image.new("RGBA", img.size, (0, 0, 0, 0))
            ImageDraw.Draw(ov).polygon(sp, fill=(0, 0, 0, alpha))
            xs = [p[0] for p in sp]
            ys = [p[1] for p in sp]
            bb = (max(0, int(min(xs))), max(0, int(min(ys))), min(img.width, int(max(xs)) + 1), min(img.height, int(max(ys)) + 1))
            if bb[2] > bb[0] and bb[3] > bb[1]:
                img.alpha_composite(ov.crop(bb), (bb[0], bb[1]))

        self.flats.append(fn)


# ---------------------------------------------------------------- character rig
def _ell(u, v, ru, rv, n=10):
    return [(u + ru * math.cos(a), v + rv * math.sin(a)) for a in np.linspace(0, 2 * math.pi, n, endpoint=False)]


def _arc_band(cu, cv, r, a0, a1, th, n=10):
    outer = [(cu + (r + th) * math.cos(a), cv + (r + th) * math.sin(a)) for a in np.linspace(a0, a1, n)]
    inner = [(cu + r * math.cos(a), cv + r * math.sin(a)) for a in np.linspace(a1, a0, n)]
    return outer + inner


INK = (25, 25, 40)


def face_polys(expr):
    """list of (uv poly, color) in head-front uv space [-1,1] (v up)."""
    P = []
    ey = 0.16
    if expr in ("laugh", "happy"):
        for eu in (-0.32, 0.32):
            P.append((_arc_band(eu, ey - 0.12, 0.14, math.radians(20), math.radians(160), 0.07), INK))
    elif expr == "closed":
        for eu in (-0.32, 0.32):
            P.append(([(eu - 0.16, ey - 0.03), (eu + 0.16, ey - 0.03), (eu + 0.16, ey + 0.04), (eu - 0.16, ey + 0.04)], INK))
    else:
        for eu in (-0.32, 0.32):
            P.append((_ell(eu, ey, 0.1, 0.17), INK))
            P.append((_ell(eu - 0.03, ey + 0.07, 0.035, 0.05, 6), (255, 255, 255)))
    if expr == "angry" or expr == "determined":
        P.append(([(-0.5, 0.48), (-0.14, 0.34), (-0.14, 0.42), (-0.5, 0.56)], INK))
        P.append(([(0.5, 0.48), (0.14, 0.34), (0.14, 0.42), (0.5, 0.56)], INK))
    if expr == "sad":
        P.append(([(-0.5, 0.36), (-0.14, 0.48), (-0.14, 0.56), (-0.5, 0.44)], INK))
        P.append(([(0.5, 0.36), (0.14, 0.48), (0.14, 0.56), (0.5, 0.44)], INK))
    if expr == "smile":
        P.append((_arc_band(0, -0.12, 0.3, math.radians(200), math.radians(340), 0.08), INK))
    elif expr in ("grin", "laugh", "happy", "determined"):
        pts = [(0.36 * math.cos(a), -0.3 + 0.32 * math.sin(a)) for a in np.linspace(math.pi, 2 * math.pi, 12)]
        pts = [(-0.38, -0.28), (0.38, -0.28)] + pts[::-1]
        P.append((pts, INK))
        P.append(([(-0.3, -0.33), (0.3, -0.33), (0.28, -0.4), (-0.28, -0.4)], (255, 255, 255)))
    elif expr == "sad":
        P.append((_arc_band(0, -0.62, 0.28, math.radians(30), math.radians(150), 0.08), INK))
    elif expr == "shock":
        P.append((_ell(0, -0.38, 0.14, 0.2), INK))
    elif expr == "flat":
        P.append(([(-0.24, -0.35), (0.24, -0.35), (0.24, -0.27), (-0.24, -0.27)], INK))
    return P


def make_decal(cam, expr, extra=()):
    polys = face_polys(expr) + list(extra)

    def decal(c, h, R):
        out = []
        for uv, col in polys:
            pts = np.array([c + R @ np.array([u * h[0] * 0.95, v * h[1] * 0.95, h[2] * 1.004]) for u, v in uv])
            pc = cam.cam(pts)
            if (pc[:, 2] < NEAR).any():
                continue
            out.append(([tuple(p) for p in cam.proj_c(pc)], col))
        return out

    return decal


def character(sc, pos, yaw=0.0, s=1.0, skin=(255, 214, 160), shirt=(150, 150, 160), pants=(90, 95, 105), expr="smile",
              armL=(0.0, 0.0), armR=(0.0, 0.0), legL=0.0, legR=0.0, hair=None, cap=None, cape=None, visor=None, lean=0.0, head_tilt=0.0, bias=0.0, ground=0.0, lean_pivot=None):
    """pos = feet centre (world). arm = (pitch forward, roll out) radians. Returns dict of world points."""
    p = np.asarray(pos, float)
    Rc = Ry(yaw) @ Rx(lean)

    def W_(v):
        return p + Rc @ (np.asarray(v, float) * s)

    out = {}
    # legs
    for side, pitch, col in ((-1, legL, pants), (1, legR, pants)):
        piv = np.array([0.5 * side, 2.0, 0])
        Rl = Rx(pitch)
        ctr = piv + Rl @ np.array([0, -1.0, 0])
        sc.box(W_(ctr), np.array([0.49, 1.0, 0.5]) * s, Rc @ Rl, col, bias=bias)
    # torso
    sc.box(W_([0, 3.0, 0]), np.array([1.0, 1.0, 0.5]) * s, Rc, shirt, bias=bias)
    if cape:
        Rcape = Rx(-0.25 - 0.15 * abs(math.sin(lean * 3)))
        ctr = np.array([0, 3.9, -0.55]) + Rcape @ np.array([0, -1.3, 0])
        sc.box(W_(ctr), np.array([0.95, 1.4, 0.06]) * s, Rc @ Rcape, cape, bias=bias + 0.05)
    # arms (upper + hand)
    for side, (pitch, roll), key in ((-1, armL, "handL"), (1, armR, "handR")):
        piv = np.array([1.5 * side, 3.8, 0])
        Ra = Rz(-roll * side) @ Rx(-pitch)
        ctr = piv + Ra @ np.array([0, -0.6, 0])
        sc.box(W_(ctr), np.array([0.49, 0.8, 0.49]) * s, Rc @ Ra, shirt, bias=bias)
        hc = piv + Ra @ np.array([0, -1.6, 0])
        sc.box(W_(hc), np.array([0.49, 0.22, 0.49]) * s, Rc @ Ra, skin, bias=bias)
        out[key] = W_(piv + Ra @ np.array([0, -1.85, 0]))
    # head
    Rh = Rc @ Rz(head_tilt)
    hc = W_([0, 4.62, 0])
    extra = []
    if visor:
        extra.append(([(-0.75, 0.0), (0.75, 0.0), (0.75, 0.42), (-0.75, 0.42)], visor))
    sc.box(hc, np.array([0.62, 0.62, 0.62]) * s, Rh, skin, decal=make_decal(sc.cam, expr, extra), bias=bias)
    if hair:
        sc.box(hc + Rh @ (np.array([0, 0.5, -0.06]) * s), np.array([0.68, 0.18, 0.68]) * s, Rh, hair, bias=bias)
        sc.box(hc + Rh @ (np.array([0, 0.18, -0.5]) * s), np.array([0.68, 0.45, 0.18]) * s, Rh, hair, bias=bias)
    if cap:
        sc.box(hc + Rh @ (np.array([0, 0.62, 0]) * s), np.array([0.66, 0.14, 0.66]) * s, Rh, cap, bias=bias)
        sc.box(hc + Rh @ (np.array([0, 0.52, 0.8]) * s), np.array([0.5, 0.06, 0.3]) * s, Rh, cap, bias=bias)
    out["head"] = hc
    out["top"] = W_([0, 5.6, 0])
    out["chest"] = W_([0, 3.2, 0])
    hgt = max(0.0, p[1] - ground)
    sc.shadow(p[0], p[2], 1.4 * s * max(0.5, 1 - hgt / 25), y=ground, alpha=int(60 * max(0.3, 1 - hgt / 20)))
    return out
