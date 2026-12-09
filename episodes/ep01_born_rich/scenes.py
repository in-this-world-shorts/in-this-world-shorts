import math, random
from functools import lru_cache
from PIL import Image, ImageDraw
from gfx import *
from props import *
from lines import LINES

# ---------------------------------------------------------------- cast
RICH = [
    dict(skin=SKIN[0], shirt=(124, 58, 237), pants=(30, 30, 40), acc=("crown", "chain", "suit"), val=1_000_000),
    dict(skin=SKIN[2], shirt=(236, 72, 153), pants=(80, 30, 120), acc=("shades", "chain"), hair=((60, 30, 10), "long"), val=5_000_000),
    dict(skin=SKIN[3], shirt=(250, 204, 21), pants=(30, 64, 175), acc=("shades", "suit"), hair=((20, 20, 20), "short"), val=2_500_000),
    dict(skin=SKIN[4], shirt=(239, 68, 68), pants=(40, 40, 40), acc=("crown", "shades"), hair=((250, 200, 60), "short"), val=9_999_999),
]
NOOB = dict(skin=SKIN[1], shirt=(160, 160, 168), pants=(95, 99, 104))
NOOB_RICH = dict(skin=SKIN[1], shirt=(30, 30, 45), pants=(30, 30, 45), acc=("crown", "shades", "chain", "suit"))
GOLD = (250, 204, 21)
RED = (239, 68, 68)


def person(frame, who, x, fy, scale, **kw):
    p = {k: v for k, v in who.items() if k != "val"}
    p.update(kw)
    return avatar(frame, x, fy, scale, **p)


# ---------------------------------------------------------------- word timing
def word_times(lid, dur):
    words = LINES[lid].split()
    wts = []
    for w in words:
        core = len(w.strip(".,!?")) + 2.0
        if w.endswith("..."):
            core += 4
        elif w[-1] in ".!?":
            core += 2.2
        elif w[-1] == ",":
            core += 1.5
        wts.append(core)
    lead, tail = 0.08, 0.15
    span = dur - lead - tail
    tot = sum(wts)
    out, t = [], lead
    for w, wt in zip(words, wts):
        out.append((w, t, t + span * wt / tot))
        t += span * wt / tot
    return out


def wt(S, lid, needle, which=0):
    st, dur = S["lines"][lid]
    hits = [a for w, a, b in word_times(lid, dur) if needle.lower() in w.lower()]
    return st + hits[min(which, len(hits) - 1)]


def lstart(S, lid):
    return S["lines"][lid][0]


def lend(S, lid):
    a, b = S["lines"][lid]
    return a + b


def subtitles(frame, S, t, y=430):
    for lid, (st, dur) in S["lines"].items():
        if not (st <= t < st + dur + 0.25):
            continue
        ws = word_times(lid, dur)
        chunks, cur = [], []
        for i, w in enumerate(ws):
            cur.append(i)
            if len(cur) == 3 or w[0][-1] in ".,!?" or (len(cur) == 2 and len(w[0]) > 7):
                chunks.append(cur)
                cur = []
        if cur:
            chunks.append(cur)
        tl = t - st
        ci = 0
        for k, ch in enumerate(chunks):
            if tl >= ws[ch[0]][1] - 0.02:
                ci = k
        ch = chunks[ci]
        cur_w = max([i for i in ch if tl >= ws[i][1] - 0.02] or [ch[0]])
        size = 118
        while True:
            sprs = [text(ws[i][0].upper().rstrip(","), size, fill=GOLD if i == cur_w else (255, 255, 255)) for i in ch]
            tw = sum(s.width for s in sprs) - 28 * (len(sprs) - 1)
            if tw < 1000 or size < 60:
                break
            size -= 8
        sc = 0.75 + 0.25 * ease_back(prog(tl, ws[ch[0]][1], ws[ch[0]][1] + 0.16))
        x = W / 2 - tw * sc / 2
        for i, s in zip(ch, sprs):
            bump = 1.0 + (0.1 * (1 - prog(tl, ws[i][1], ws[i][1] + 0.12)) if i == cur_w else 0)
            paste(frame, s, x + s.width * sc / 2, y, scale=sc * bump)
            x += (s.width - 28) * sc
        return


# ---------------------------------------------------------------- shared bits
@lru_cache(maxsize=1)
def mound_pts(seed=9, n=260):
    rnd = random.Random(seed)
    pts = []
    for _ in range(n):
        u = rnd.uniform(-1, 1)
        hmax = 1 - abs(u) ** 1.6
        v = rnd.uniform(0, hmax)
        pts.append((u, v, rnd.randrange(12)))
    pts.sort(key=lambda p: p[1])
    return pts


def mound(frame, cx, base, halfw, height, p, r=44):
    d = ImageDraw.Draw(frame)
    top = base - height * p
    d.ellipse((cx - halfw * 1.05, top - 10, cx + halfw * 1.05, base + height * 0.9), fill=(214, 150, 20, 255), outline=INK, width=8)
    for u, v, sp in mound_pts():
        y = base - v * height
        if y < top + r * 0.6:
            continue
        x = cx + u * halfw * (0.5 + 0.5 * p)
        paste(frame, coin(r, sp if sp % 6 else 0), x, y)


def flying_coins(frame, t, t0, x, y, n=7, seed=1):
    if t < t0 or t > t0 + 1.2:
        return
    rnd = random.Random(seed)
    tt = t - t0
    for i in range(n):
        vx = rnd.uniform(-420, 420)
        vy = rnd.uniform(-1100, -700)
        px, py = x + vx * tt, y + vy * tt + 2200 * tt * tt
        paste(frame, coin(30, int(tt * 24 + i) % 12), px, py)


def ring(frame, t, t0, x, y, col=(255, 255, 255)):
    p = prog(t, t0, t0 + 0.35)
    if 0 < p < 1:
        d = ImageDraw.Draw(frame)
        r = 60 + 220 * ease_out(p)
        d.ellipse((x - r, y - r * 0.32, x + r, y + r * 0.32), outline=col + (int(255 * (1 - p)),), width=int(18 * (1 - p)) + 2)


def stars_circle(frame, t, x, y, n=4):
    for i in range(n):
        a = t * 7 + i * 2 * math.pi / n
        sparkle(frame, x + 95 * math.cos(a), y + 30 * math.sin(a), 26, (255, 230, 60))


def money_hud(frame, v, y, scale=1.0, col=(34, 197, 94), size=70):
    paste(frame, badge(money(v), size, col), W / 2, y, scale=scale)


BG = {}


def bg(key, fn):
    if key not in BG:
        BG[key] = fn()
    return BG[key]


# ================================================================= SCENES
def s_intro(t, S):
    f = bg("town", town).copy()
    draw_rays(f, t, 540, 760, alpha=80)
    particles(f, t, 24, 11, lambda i, tt, r: coin(34 + (i % 3) * 8, int(tt * 14 + i) % 12), speed=(500, 900))
    mound(f, 540, 1990, 640, 420, ease_out(prog(t, 0.2, 3.0)), 46)
    s1 = pop(t, 0.55)
    paste(f, text_fit("IN THIS WORLD...", 150, 1000), 540, 560, scale=s1)
    paste(f, text("EVERYONE IS", 118), 540, 765, scale=pop(t, wt(S, "L0", "everyone")))
    pb = pop(t, wt(S, "L0", "born"), 0.35)
    paste(f, text("BORN RICH!", 210, fill=GOLD), 540, 960, scale=pb * (1 + 0.04 * math.sin(t * 9)))
    if pb > 0:
        for i in range(6):
            sparkle(f, 540 + 420 * math.cos(i + t * 2), 960 + 140 * math.sin(i * 2 + t * 3), 30 * abs(math.sin(t * 4 + i)))
    z = lerp(1.14, 1.0, ease_out(prog(t, 0, 1.2)))
    flash(f, 1 - prog(t, 0, 0.35), (0, 0, 0))
    return f, dict(z=z), None


def s_spawn(t, S):
    f = bg("town", town).copy()
    xs = [165, 400, 680, 915]
    FY = 1650
    tm, tc, te = wt(S, "L1", "Mansions"), wt(S, "L1", "Supercars"), wt(S, "L1", "Everything")
    # mansion + car
    paste(f, mansion(), 300, 1000, scale=pop(t, tm, 0.35) * 0.95)
    pc = ease_out(prog(t, tc - 0.1, tc + 0.35))
    if pc > 0:
        paste(f, car(), lerp(1500, 800, pc), 1080, scale=0.9)
        if pc < 1:
            d = ImageDraw.Draw(f)
            for k in range(4):
                yy = 1030 + k * 28
                d.line((lerp(1500, 800, pc) + 200, yy, lerp(1500, 800, pc) + 200 + 180 * (1 - pc) + 60, yy), fill=(255, 255, 255, 200), width=8)
    if t > te:
        particles(f, t - te, 16, 21, lambda i, tt, r: bill(110), speed=(600, 900), spin="rot")
    ts = [lstart(S, "L1") + 0.15 + 0.55 * i for i in range(4)]
    focus = t >= lstart(S, "L1b")
    for i, (x, who) in enumerate(zip(xs, RICH)):
        if t < ts[i]:
            continue
        p = prog(t, ts[i], ts[i] + 0.55)
        y = FY - 1300 * (1 - ease_bounce(p))
        land = ts[i] + 0.2
        cheer = land < t < land + 0.7 or (focus and i == 1)
        bob = math.sin(t * 6 + i)
        aL = 150 + 10 * bob if cheer else 12 + 6 * bob
        face = "laugh" if (focus and i == 1) else "grin"
        sq = 1.0
        if focus and i == 1:
            sq = 1 + 0.05 * math.sin(t * 16)
        person(f, who, x, y, 0.66, face=face, aL=aL, aR=aL, sq=sq)
        ring(f, t, land, x, FY)
        flying_coins(f, t, land, x, FY - 150, seed=i)
        bp = pop(t, land + 0.15)
        v = who["val"] * ease_out(prog(t, land + 0.15, land + 0.9))
        bs = bp * (1.35 + 0.08 * math.sin(t * 10) if (focus and i == 1) else 1.0)
        paste(f, badge(money(v), 38), x, FY - 410 - (48 if i % 2 else 0), scale=bs)
    if focus:
        for k in range(5):
            sparkle(f, 400 + 200 * math.cos(k * 1.3 + t * 3), 1350 + 200 * math.sin(k * 2 + t * 2), 34 * abs(math.sin(t * 5 + k)))
    zf = ease_in_out(prog(t, lstart(S, "L1b"), lstart(S, "L1b") + 0.45))
    cam = dict(z=lerp(1.0, 1.5, zf), cx=lerp(540, 430, zf), cy=lerp(960, 1300, zf))
    if te < t < te + 0.25:
        cam["shake"] = 10
    flash(f, 1 - prog(t, 0, 0.15))
    return f, cam, 430


def s_noob(t, S):
    t_noob = wt(S, "L2", "except")
    FY = 1660
    if t < t_noob:
        # frozen gray recap
        f = bg("town_gray", lambda: town().convert("LA").convert("RGBA")).copy()
        for i, (x, who) in enumerate(zip([165, 400, 680, 915], RICH)):
            person(f, who, x, 1650, 0.66, face="grin", aL=14, aR=14, gray=True)
        f.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, 70)))
        return f, dict(z=1.06), 430
    f = bg("town_dim", lambda: town(sky_top=(60, 90, 150), sky_bot=(130, 160, 200), ground=(80, 150, 70))).copy()
    for x, who in ((70, RICH[0]), (1010, RICH[3])):
        person(f, who, x, 1700, 0.6, face="grin", aL=12, aR=12, gray=True)
    tl = wt(S, "L2", "Noob") - 0.25
    p = prog(t, tl, tl + 0.7)
    y = FY - 1300 * (1 - ease_bounce(p)) if t >= tl else -500
    z2 = lstart(S, "L2b")
    face = "sad" if t > z2 else "flat"
    person(f, NOOB, 540, y, 0.8, face=face, aL=10, aR=10)
    f.alpha_composite(bg("spot", lambda: vignette_spot(540, 1480, 330, 0.72)))
    if t > tl + 0.3:
        d = ImageDraw.Draw(f)
        for k in range(3):
            pp = prog(t, tl + 0.3, tl + 0.8)
            if pp < 1:
                d.ellipse((540 - 140 - k * 60, FY - 20, 540 - 60 - k * 60 + 40, FY + 20), fill=(220, 220, 220, int(200 * (1 - pp))))
    bp = pop(t, z2)
    second = wt(S, "L2b", "Zero!", 1)
    big = 1 + 0.6 * ease_back(prog(t, second, second + 0.25)) if t > second else 1
    jit = 6 * math.sin(t * 60) if t > z2 else 0
    paste(f, badge("$0", 70, RED), 540 + jit, FY - 600, scale=bp * big)
    zf = ease_in_out(prog(t, tl + 0.6, S["dur"]))
    cam = dict(z=lerp(1.0, 1.22, zf), cx=540, cy=lerp(960, 1250, zf))
    if second < t < second + 0.35:
        cam["shake"] = 16
    return f, cam, 430


def s_broke(t, S):
    f = bg("gloom", lambda: town(sky_top=(95, 110, 140), sky_bot=(165, 175, 195), ground=(110, 150, 90), sun=False, seed=5)).copy()
    FY, X = 1680, 540
    hit = lstart(S, "L3b") + 0.1
    run = wt(S, "L3b", "ran")
    face = "shock" if hit < t < hit + 0.9 else "sad"
    acc = ("tear",) if t > hit + 0.9 or t < hit else ()
    info = person(f, NOOB, X, FY, 0.85, face=face, aL=34 + 3 * math.sin(t * 3), aR=34 + 3 * math.sin(t * 3), acc=acc)
    hx, hy = info["head"]
    # rain cloud
    d = ImageDraw.Draw(f)
    cy = FY - 760 + 10 * math.sin(t * 2)
    for k in range(10):
        rx = X - 120 + k * 26
        ry = cy + 80 + ((t * 900 + k * 97) % 380)
        d.line((rx, ry, rx - 6, ry + 34), fill=(120, 180, 255, 255), width=6)
    paste(f, cloud(300, (120, 125, 140)), X, cy)
    # icons
    for i, (word, spr, x) in enumerate((("money", bill(170), 210), ("house", house_icon(), 540), ("coin", coin(80, 0), 870))):
        tw = wt(S, "L3", word)
        paste(f, spr, x, 790, scale=pop(t, tw - 0.05))
        red_x(f, x, 790, ease_back(prog(t, tw + 0.18, tw + 0.38)))
    # bonk coin
    if t > hit - 0.45:
        if t < hit:
            p = prog(t, hit - 0.45, hit)
            paste(f, coin(52, int(t * 20) % 12), X, lerp(-100, hy - 90, p * p))
        elif t < run:
            p = prog(t, hit, hit + 0.55)
            cx = lerp(X, X + 190, p)
            cyy = hy - 90 - math.sin(p * math.pi) * 230 + p * (FY - 60 - (hy - 90))
            paste(f, coin(52, int(t * 20) % 12), cx, cyy)
        else:
            tt = t - run
            cx = X + 190 + 900 * tt
            cyy = FY - 60 - abs(math.sin(tt * 18)) * 20
            for s_ in (-1, 1):
                ph = math.sin(tt * 30) * s_
                d.line((cx + s_ * 14, cyy + 40, cx + s_ * 14 + ph * 22, cyy + 80), fill=INK, width=8)
            for k in range(3):
                d.line((cx - 80 - k * 10, cyy - 20 + k * 20, cx - 150 - k * 30, cyy - 20 + k * 20), fill=(255, 255, 255, 220), width=7)
            paste(f, coin(52, 0), cx, cyy)
            d.ellipse((cx - 22, cyy - 14, cx - 6, cyy + 4), fill=(255, 255, 255, 255), outline=INK, width=3)
            d.ellipse((cx + 6, cyy - 14, cx + 22, cyy + 4), fill=(255, 255, 255, 255), outline=INK, width=3)
        if hit < t < hit + 1.0:
            stars_circle(f, t, hx, hy - 120)
    cam = dict(z=1.0)
    if hit < t < hit + 0.25:
        cam["shake"] = 14
    flash(f, 1 - prog(t, 0, 0.15))
    return f, cam, 430


def s_burger(t, S):
    f = bg("town2", lambda: town(seed=8)).copy()
    FY = 1690
    aw, ct = stand_front("burger")
    no_t = wt(S, "L4", "burger")
    lf = lstart(S, "L4b")
    # shopkeeper behind counter
    shake = 9 * math.sin((t - no_t) * 22) if no_t < t < no_t + 1.3 else 0
    person(f, dict(skin=SKIN[2], shirt=(255, 255, 255), pants=(40, 40, 40), acc=("cap",)), 790, 1500, 0.72, face="flat" if t > no_t else "smile", aL=10, aR=10, rot=shake)
    paste(f, ct, 790, 1530, anchor="tl" if False else "c")
    paste(f, aw, 790, 1030)
    paste(f, burger(240), 790, 890 + 8 * math.sin(t * 4))
    paste(f, badge("$1", 64, GOLD, (255, 255, 255)), 930, 820, scale=pop(t, wt(S, "L4", "one-dollar")) * (1 + 0.06 * math.sin(t * 12)))
    if t > no_t + 0.1:
        paste(f, bubble("NO!", 96), 650, 1060, scale=pop(t, no_t + 0.1))
    sad = t > no_t + 0.2
    person(f, NOOB, 300, FY, 0.82, face="sad" if sad else "smile", aL=10, aR=10 if sad else 70, acc=("tear",) if t > lf else ())
    # laughers
    if t > lf - 0.1:
        for k, (x, who, ph) in enumerate(((105, RICH[1], 0), (985, RICH[3], 1.7))):
            p = ease_back(prog(t, lf - 0.1 + k * 0.12, lf + 0.3 + k * 0.12))
            bounce = abs(math.sin(t * 9 + ph)) * 26
            person(f, who, x, lerp(2400, 2095, p) - bounce, 0.8, face="laugh", aL=60 + 20 * math.sin(t * 9 + ph), aR=60 + 20 * math.sin(t * 9 + ph))
            for j in range(2):
                tt = (t - lf + j * 0.45 + k * 0.2) % 0.9
                paste(f, text("HA!", 80, fill=GOLD if j else (255, 255, 255)), x + (70 if k == 0 else -80) + j * 40 * (1 if k == 0 else -1), 1560 - tt * 220, alpha=1 - tt / 0.9, rot=(-12 if k else 12))
    cam = dict(z=1.0)
    if no_t + 0.1 < t < no_t + 0.3:
        cam["shake"] = 10
    flash(f, 1 - prog(t, 0, 0.15))
    return f, cam, 430


def _sky(night):
    day_t, day_b = (70, 170, 255), (190, 235, 255)
    ngt_t, ngt_b = (15, 20, 60), (60, 50, 120)
    return lerpc(day_t, ngt_t, night), lerpc(day_b, ngt_b, night)


@lru_cache(maxsize=24)
def work_bg(q):
    n = q / 20
    top, bot = _sky(n)
    im = town(sky_top=top, sky_bot=bot, ground=lerpc((92, 201, 70), (40, 90, 50), n), sun=False, buildings=True, seed=4, night=n)
    if n > 0.3:
        d = ImageDraw.Draw(im)
        rnd = random.Random(2)
        for _ in range(40):
            x, y = rnd.uniform(0, W), rnd.uniform(0, 900)
            d.ellipse((x - 3, y - 3, x + 3, y + 3), fill=(255, 255, 255, int(255 * n)))
    return im


def s_work(t, S):
    t_sw, t_fx, t_ld, t_dn = wt(S, "L5b", "swept"), wt(S, "L5b", "fixed"), wt(S, "L5b", "sold"), wt(S, "L5b", "Day")
    if t < t_dn:
        night = 0.0
    else:
        night = 0.5 - 0.5 * math.cos((t - t_dn) * 2 * math.pi * 1.1)
    f = work_bg(int(round(night * 20))).copy()
    d = ImageDraw.Draw(f)
    # sun / moon arc
    ang = math.pi * (prog(t, 0, t_dn) * 0.4 + 0.3) if t < t_dn else math.pi * ((t - t_dn) * 2.2 % 2)
    sx, sy = 540 - 560 * math.cos(ang), 820 - 560 * math.sin(ang)
    if sy < 1100:
        if night < 0.5:
            d.ellipse((sx - 80, sy - 80, sx + 80, sy + 80), fill=(255, 236, 120, 255), outline=(255, 200, 60, 255), width=10)
        else:
            d.ellipse((sx - 70, sy - 70, sx + 70, sy + 70), fill=(240, 240, 255, 255))
            d.ellipse((sx - 40, sy - 80, sx + 90, sy + 50), fill=lerpc((70, 170, 255), (15, 20, 60), night) + (255,))
    FY, X = 1690, 540
    fast = 2.2 if t > t_dn else 1.0
    worked = wt(S, "L5", "worked")
    # props
    if t > t_fx - 0.1:
        paste(f, car((96, 165, 250), sporty=False), 215, 1560, scale=pop(t, t_fx - 0.1) * 0.85)
        if t > t_fx + 0.2:
            for k in range(3):
                sparkle(f, 330 + 30 * math.sin(t * 20 + k), 1480 + 25 * math.cos(t * 17 + k * 2), 22 * abs(math.sin(t * 25 + k)), (255, 200, 60))
    if t > t_ld - 0.1:
        aw, ct = stand_front("lemon")
        s = pop(t, t_ld - 0.1) * 0.55
        paste(f, ct, 880, 1560, scale=s)
        paste(f, aw, 880, 1380, scale=s)
    # noob + tools
    phase = math.sin(t * 9 * fast)
    if t < worked:
        face, aL, aR = "flat", 10, 10
    elif t < t_sw:
        face, aL, aR = "grin", 150, 150
    else:
        face, aL, aR = "grin", 12, 30 + 18 * phase
    if t_fx <= t < t_ld or t > t_dn:
        aL = 60 + 25 * math.sin(t * 14 * fast)
    info = person(f, NOOB, X, FY - (abs(phase) * 10 if t > t_sw else 0), 0.82, face=face, aL=aL, aR=aR)
    if t >= t_sw:
        hx, hy = info["handR"]
        bx, by = broom(d, hx, hy, -18 - 20 * phase)
        if phase > 0.6:
            for k in range(3):
                d.ellipse((bx - 40 - k * 40, by - 30 - k * 10, bx + 20 - k * 40, by + 10 - k * 10), fill=(230, 220, 200, 160))
    if (t_fx <= t < t_ld) or t > t_dn:
        hx, hy = info["handL"]
        wrench(d, hx, hy, -60 + 25 * math.sin(t * 14 * fast))
    if t >= t_ld:
        hx, hy = info["handR"] if t < t_dn else info["handL"]
        if t < t_dn:
            paste(f, cup(), hx + 10, hy - 30, scale=0.9)
    # thinking -> lightbulb
    hx, hy = info["head"]
    th = wt(S, "L5", "thing")
    if lstart(S, "L5") < t < th:
        paste(f, text("?", 120, fill=GOLD), hx + 120, hy - 200 + 10 * math.sin(t * 6), scale=pop(t, lstart(S, "L5")))
    elif th <= t < t_sw:
        paste(f, bulb(), hx, hy - 250, scale=pop(t, th) * (1 + 0.05 * math.sin(t * 10)))
        for k in range(8):
            a = k * math.pi / 4 + t
            sparkle(f, hx + 130 * math.cos(a), hy - 250 + 130 * math.sin(a), 18)
    # HUD money
    if t > worked:
        if t < t_fx:
            v = lerp(0, 50, prog(t, t_sw, t_fx))
        elif t < t_ld:
            v = lerp(50, 500, prog(t, t_fx, t_ld))
        elif t < t_dn:
            v = lerp(500, 2000, prog(t, t_ld, t_dn))
        else:
            v = 2000 + 98000 * prog(t, t_dn, S["dur"] - 0.4) ** 2
        money_hud(f, v, 650, pop(t, worked) * (1 + 0.04 * math.sin(t * 14)), size=78)
    cam = dict(z=1.0)
    if worked < t < worked + 0.2:
        cam["shake"] = 8
    flash(f, 1 - prog(t, 0, 0.15))
    flash(f, 0.8 * (1 - prog(t, worked, worked + 0.18)) if t > worked else 0, (255, 255, 200))
    return f, cam, 430


def s_later(t, S):
    card_end = lstart(S, "L6") - 0.15
    if t < card_end:
        f = bg("purple", lambda: radial_gradient((120, 60, 220), (30, 10, 70), cy=900)).copy()
        draw_rays(f, t, 540, 860, speed=40, col=(200, 160, 255), alpha=60)
        clock(f, 540, 860, 230 * pop(t, 0.0, 0.3) + 0.01, t)
        paste(f, text("1 YEAR LATER...", 150, fill=GOLD), 540, 1280, scale=pop(t, lstart(S, "L6a")))
        return f, dict(z=lerp(1.08, 1.0, prog(t, 0, card_end))), None
    tt = t - card_end
    f = bg("town3", lambda: town(seed=12)).copy()
    FY = 1660
    broke = lstart(S, "L6b") + 0.05
    cast = [(200, RICH[0]), (540, RICH[1]), (880, RICH[3])]
    for i, (x, who) in enumerate(cast):
        v = who["val"] * (1 - ease_in_out(prog(t, card_end + 0.2, broke - 0.05)))
        throwing = t < broke
        ph = math.sin(t * 10 + i * 2)
        if throwing:
            face = "laugh" if v > who["val"] * 0.25 else "shock"
            acc = who["acc"]
            aL, aR = (150 + 15 * ph, 30 + 15 * ph) if i % 2 else (30 + 15 * ph, 150 + 15 * ph)
        else:
            face = "sad"
            acc = tuple(a for a in who["acc"] if a not in ("crown", "shades")) + ("tear",)
            aL = aR = 8
        info = person(f, who, x, FY, 0.68, face=face, acc=acc, aL=aL, aR=aR)
        if throwing:
            rnd = random.Random(i)
            for k in range(5):
                ph2 = ((t - card_end) * 1.6 + k / 5) % 1
                hx, hy = info["handL"] if k % 2 else info["handR"]
                bx = hx + rnd.uniform(-260, 260) * ph2
                by = hy - 700 * ph2 + 900 * ph2 * ph2
                paste(f, bill(90), bx, by, rot=(k * 70 + t * 300) % 360)
        else:
            # accessories fall off
            hx, hy = info["head"]
            p = prog(t, broke, broke + 0.7)
            if "crown" in who["acc"]:
                paste(f, crown_sprite(), hx + 160 * p, hy - 150 + 460 * p * p - 260 * p, rot=-200 * p, scale=0.8)
            if "shades" in who["acc"]:
                paste(f, shades_sprite(), hx - 140 * p, hy + 330 * p * p, rot=160 * p, scale=0.8)
        col = (34, 197, 94) if v > who["val"] * 0.25 else RED
        paste(f, badge(money(v), 44, col), x, FY - 430)
    if t > broke:
        s = lerp(2.4, 1.0, ease_out(prog(t, broke, broke + 0.16)))
        paste(f, text("BROKE!", 250, fill=RED), 540, 930, scale=s, rot=-8)
    cam = dict(z=1.0)
    if broke < t < broke + 0.35:
        cam["shake"] = 22
    flash(f, 1 - prog(tt, 0, 0.18))
    return f, cam, 430


def s_rich(t, S):
    f = bg("goldbg", lambda: radial_gradient((255, 240, 170), (255, 140, 50), cy=1000)).copy()
    draw_rays(f, t, 540, 1050, speed=20, col=(255, 255, 230), alpha=110)
    mound(f, 540, 2050, 620, 800, 1.0, 50)
    top = 2050 - 800 + 40
    bounce = abs(math.sin(t * 7)) * 30
    person(f, NOOB_RICH, 540, top - bounce, 0.8, face="laugh", aL=145 + 10 * math.sin(t * 7), aR=145 + 10 * math.sin(t * 7 + 1), sq=1 + 0.03 * math.sin(t * 14))
    for k in range(7):
        sparkle(f, 540 + 500 * math.cos(k * 0.9 + t * 1.3), 1500 + 260 * math.sin(k * 1.7 + t), 30 * abs(math.sin(t * 4 + k)))
    v = 10_000_000 * ease_in_out(prog(t, lstart(S, "L7") + 0.3, lend(S, "L7")))
    money_hud(f, v, 690, pop(t, lstart(S, "L7")) * (1 + 0.05 * math.sin(t * 12)), col=(234, 179, 8), size=96)
    wk = lstart(S, "L7b")
    if t > wk - 0.1:
        for i, (x, who) in enumerate(((170, RICH[0]), (540, RICH[1]), (910, RICH[3]))):
            p = ease_back(prog(t, wk - 0.1 + i * 0.1, wk + 0.35 + i * 0.1))
            fy = lerp(2500, 1985, p)
            ph = math.sin(t * 9 + i)
            acc = tuple(a for a in who["acc"] if a not in ("crown", "shades"))
            info = person(f, who, x, fy, 0.72, face="sad", acc=acc, aL=10, aR=25 + 15 * ph)
            hx, hy = info["handR"]
            broom(ImageDraw.Draw(f), hx, hy, -15 - 18 * ph)
    confetti(f, t)
    zf = ease_in_out(prog(t, 0.0, lend(S, "L7")))
    cam = dict(z=lerp(1.35, 1.0, zf), cx=540, cy=lerp(1150, 960, zf))
    flash(f, 1 - prog(t, 0, 0.2))
    return f, cam, 430


def s_outro(t, S):
    f = bg("outro", lambda: radial_gradient((96, 165, 250), (49, 46, 129), cy=1100)).copy()
    draw_rays(f, t, 540, 1150, speed=15, col=(255, 255, 255), alpha=55)
    confetti(f, t, 40, 8)
    wave = 140 + 25 * math.sin(t * 8)
    person(f, NOOB_RICH, 540, 1560, 0.95, face="grin", aL=10, aR=wave)
    paste(f, text_fit("WOULD YOU SURVIVE", 128, 1000), 540, 330, scale=pop(t, lstart(S, "L8")))
    paste(f, text("IN THIS WORLD?", 160, fill=GOLD), 540, 500, scale=pop(t, wt(S, "L8", "this")) * (1 + 0.04 * math.sin(t * 9)))
    cb = pop(t, wt(S, "L8", "Comment"))
    paste(f, text("COMMENT BELOW!", 112), 540, 1680, scale=cb)
    if cb > 0:
        d = ImageDraw.Draw(f)
        for k, x in enumerate((250, 830)):
            y = 1790 + 18 * math.sin(t * 10 + k)
            d.polygon([(x - 40, y - 30), (x + 40, y - 30), (x, y + 30)], fill=GOLD + (255,), outline=INK)
            d.line([(x - 40, y - 30), (x + 40, y - 30), (x, y + 30), (x - 40, y - 30)], fill=INK, width=6)
    flash(f, 1 - prog(t, 0, 0.18))
    return f, dict(z=lerp(1.08, 1.0, ease_out(prog(t, 0, 0.8)))), None


SCENE_FN = dict(intro=s_intro, spawn=s_spawn, noob=s_noob, broke=s_broke, burger=s_burger, work=s_work, later=s_later, rich=s_rich, outro=s_outro)
