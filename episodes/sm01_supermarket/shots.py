from scene import *
import scene

kit.load_timing(HERE + "/vo/timing.json")


def g(*ids, gap=0.5, first=0.4):
    return [(ids[0], first)] + [(i, gap) for i in ids[1:]]


SPEC = [
    ("hook", g("a1", "a2"), 0.5),
    ("laugh", g("a3"), 0.4),
    ("tree", g("a4", "a5", "a6", "a7"), 0.8),
    ("ch1", [], 3.0),
    ("pick", g("b1"), 0.4),
    ("walkpark", g("b2", "b2b"), 0.4),
    ("park", g("b3", "b4"), 0.5),
    ("rush", g("b5", "b6"), 0.5),
    ("sunset", g("b7", "b8"), 0.8),
    ("farm", g("c1", "c2", "c2b"), 0.5),
    ("trade", g("c3", "c4", "c4b"), 0.6),
    ("grow", g("c5", "c6"), 0.5),
    ("overflow", g("c7"), 0.7),
    ("ch2", [], 3.0),
    ("alley", g("d1", "d2"), 0.5),
    ("dusty", g("d3"), 0.5),
    ("clean", g("d4", "d5"), 0.5),
    ("sign", g("d6", "d7"), 0.9),
    ("ch3", [], 3.0),
    ("opening", g("e1", "e2", "e3", gap=0.9), 0.6),
    ("nobody", g("e4", "e5"), 0.5),
    ("steps", g("e6", "e6b"), 0.8),
    ("samidea", g("e7"), 0.5),
    ("arrow", g("e8", "e9"), 0.5),
    ("follow", g("e10", "e11"), 0.8),
    ("growth", g("f1", "f2"), 0.4),
    ("register", g("f3", "f4"), 0.6),
    ("cans", g("f5", "f6", "f7"), 0.5),
    ("chase", g("f8", "f9"), 0.8),
    ("ch4", [], 3.0),
    ("icecream", g("g1", "g2"), 0.5),
    ("hot", g("g3", "g4"), 0.5),
    ("melt", g("g5", "g6"), 0.5),
    ("shakeidea", g("g7", "g8"), 0.5),
    ("shakes", g("g9", "g10"), 0.5),
    ("fixed", g("g11", "g12"), 0.8),
    ("ch5", [], 3.0),
    ("dozer", g("h1", "h2", "h3"), 0.5),
    ("grumble", g("h4", "h5"), 0.6),
    ("megaopen", g("h6", "h7"), 0.5),
    ("empty", g("h8", "h9"), 0.6),
    ("rose", g("h10", "h11"), 0.5),
    ("kind", g("h12", "h13"), 0.5),
    ("deliver", g("h14", "h15"), 0.5),
    ("fresh", g("h16", "h17"), 0.5),
    ("worried", g("h18", "h19"), 0.8),
    ("ch6", [], 3.0),
    ("storm", g("i1", "i2", "i3"), 0.5),
    ("leak", g("i4", "i5"), 0.5),
    ("ruined", g("i6", "i7", "i8", "i9"), 0.7),
    ("knock", g("i10", "i11", "i12"), 0.5),
    ("repair", g("i13", "i14", "i15"), 0.5),
    ("reopen", g("i16", "i17"), 0.9),
    ("ch7", [], 3.0),
    ("inspector", g("j1", "j2", "j3"), 0.5),
    ("check", g("j4", "j5", "j6"), 0.4),
    ("mouse", g("j7", "j8", "j9"), 0.6),
    ("robot", g("j10", "j11"), 0.5),
    ("score", g("j12", "j13"), 0.8),
    ("ch8", [], 3.0),
    ("lost", g("l1", "l2", "l3"), 0.5),
    ("mic", g("l4", "l5", "l6"), 0.5),
    ("found", g("l7", "l8", "l9", "l10"), 0.8),
    ("ch9", [], 3.0),
    ("mayor", g("k1", "k2", "k3"), 0.5),
    ("pack", g("k4", "k5", "k6", "k7"), 0.5),
    ("grumtruck", g("k8", "k9", "k10"), 0.5),
    ("festival", g("k11"), 0.6),
    ("friends", g("k12", "k13"), 0.9),
    ("ch10", [], 3.0),
    ("save", g("m1", "m2", "m3", "m3b"), 0.5),
    ("countdown", g("m4", "m5", "m6"), 0.8),
    ("inside", g("m7", "m8", "m8b"), 0.6),
    ("final", g("m9", "m10"), 0.9),
    ("outro", g("m11"), 0.8),
    ("end", g("m12"), 1.6),
]
SHOTS = build(SPEC)
TOTAL = sum(s["dur"] for s in SHOTS)
SC = {s["name"]: s for s in SHOTS}
BYLINE = {lid: s for s in SHOTS for lid in s["lines"]}

scene.MONEY[:] = [
    ("b7", "Twenty", 20, 0, 0.6),
    ("c3", "twenty", 0, 0, 0.5),
    ("c4", "sixty", 60, 0, 0.5),
    ("c6", "One", 100, 0, 0.4), ("c6", "Two", 200, 0, 0.4), ("c6", "Three", 300, 0, 0.4),
    ("d2", "two", 100, 0, 0.5),
    ("e11", "fifty", 250, 0, 0.7),
    ("f3", "register", 150, 0, 0.4),
    ("f4", "Ka-ching", 600, 0, 1.6),
    ("g1", "freezer", 300, 0, 0.5),
    ("g10", "sold", 700, 0, 0.8),
    ("g11", "fix", 550, 0, 0.5),
    ("h8", "Day", 250, 0, 2.5),
    ("h17", "came", 900, 0, 1.0),
    ("h19", "Ka-ching", 1500, 0, 0.8),
    ("i7", "Eight", 700, 0, 0.8),
    ("i16", "Grand", 1500, 0, 1.2),
    ("j13", "cheese", 1510, 0, 0.3),
    ("l10", "More", 2500, 0, 1.0),
    ("k11", "paid", 7500, 0, 1.0),
    ("m1", "twenty", 20000, 0, 1.0),
    ("m3", "bought", 2000, 0, 0.8),
    ("m8", "five", 7000, 0, 1.0),
]
scene._KEYS[:] = money_events(BYLINE)

CHAPTERS = {
    "ch1": ("CHAPTER 1", "THE APPLE WAGON", "green"),
    "ch2": ("CHAPTER 2", "MY FIRST SHOP", "blue"),
    "ch3": ("PROBLEM #1", "NOBODY CAME", "dark"),
    "ch4": ("PROBLEM #2", "THE MELTING FREEZER", "red"),
    "ch5": ("PROBLEM #3", "THE GIANT RIVAL", "dark"),
    "ch6": ("PROBLEM #4", "THE BIG STORM", "blue"),
    "ch7": ("PROBLEM #5", "THE SURPRISE VISIT", "dark"),
    "ch8": ("PROBLEM #6", "LOST IN AISLE THREE", "pink"),
    "ch9": ("PROBLEM #7", "ONE THOUSAND PEOPLE", "red"),
    "ch10": ("THE FINALE", "MY BIG DREAM", "gold"),
}


def sh_chapter(t, S, fi):
    a, b, kind = CHAPTERS[S["name"]]
    f = bg(kind)
    draw_rays(f, t, W / 2, H / 2, speed=10, alpha=50)
    paste(f, text(a, 110, fill=(255, 255, 255)), W / 2, 380, scale=pop(t, 0.1))
    paste(f, text_fit(b, 170, 1700, fill=GOLD), W / 2, 580, scale=pop(t, 0.35) * (1 + 0.03 * math.sin(t * 8)))
    flash(f, 1 - prog(t, 0, 0.2), (0, 0, 0))
    flash(f, prog(t, S["dur"] - 0.2, S["dur"]), (0, 0, 0))
    return f, None


# ================================================================== hook
def sh_hook(t, S, fi):
    f = bg("pink")
    draw_rays(f, t, 1280, 470, speed=8, alpha=50)
    t0 = wt(S, "a1", "zero")
    t_d = wt(S, "a1", "dream")
    t_s = wt(S, "a2", "supermarket")
    person(f, MIA, 520, FEET, 0.62, face="smile" if t < t_d else "grin", aL=8, aR=8 if t < t_d else wave(t))
    paste(f, badge("$0", 120, bg=(239, 68, 68)), 520, 230, scale=pop(t, t0) * (1 + 0.04 * math.sin(t * 8)))
    if t > t_d:
        d = ImageDraw.Draw(f)
        for k, (x, y, r) in enumerate(((700, 380, 16), (760, 320, 26))):
            if t > t_d + 0.1 * k:
                d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 255, 255, 255), outline=INK, width=5)
        p = pop(t, t_d + 0.25)
        if p:
            cl = cloud(820, (255, 255, 255))
            paste(f, cl, 1300, 360, scale=p)
            paste(f, supermarket(False), 1300, 380, scale=0.42 * pop(t, t_s - 0.1))
    ptext(f, "MY OWN SUPERMARKET!", 1300, 720, t, t_s, 110, GOLD, wob=0.04, maxw=1500)
    return f, CAP


def sh_laugh(t, S, fi):
    f = bg("street")
    t_l = wt(S, "a3", "laughed")
    t_no = wt(S, "a3", "No")
    for i in range(6):
        x = 220 + i * 300 + (300 if i >= 3 else 0) - (150 if i >= 3 else 0)
        if 3 <= i:
            x += 160
        person(f, crowd(i), x if i < 3 else x + 80, FEET + 10, 0.5, face="laugh", aL=wave(t, 12, 60, 30), aR=wave(t, 12, 60, -30))
    person(f, MIA, W / 2, FEET, 0.55, face="sad" if t > t_no else "shock")
    msgs = ["HAHA!", "A KID?!", "NO WAY!", "LOL", "NO MONEY?", "HAHAHA"]
    for i, m in enumerate(msgs):
        x = (220, 520, 820, 1260, 1560, 1860)[i]
        say(f, m, min(1820, x), 380 + 40 * (i % 2), t, t_l + 0.12 * i, 44)
    ptext(f, "NO WAY!", W / 2, 230, t, t_no, 150, RED, rot=-5, wob=0.05)
    return f, CAP


def sh_tree(t, S, fi):
    f = bg("garden")
    t_g = wt(S, "a5", "Grandma")
    t_full = wt(S, "a6", "full")
    paste(f, apple_tree(), 1300, FEET + 10, anchor="b", scale=1.05)
    person(f, MIA, 620, FEET, 0.58, face="smile" if t < t_g else "grin", aL=8, aR=110 if t > t_g else 8)
    if t > t_full:
        for k in range(5):
            u = ((t - t_full) * 0.8 + k / 5) % 1
            paste(f, apple(30), 1150 + k * 70, 260 + u * 560, rot=u * 300)
    ptext(f, "GRANDMA'S APPLE TREE", 1300, 140, t, t_g, 90, GOLD, maxw=900)
    if t > wt(S, "a7", "story"):
        paste(f, badge("THE STORY BEGINS...", 60, bg=(236, 72, 153)), 620, 220, scale=pop(t, wt(S, "a7", "story")))
    flash(f, 1 - prog(t, 0, 0.2))
    return f, CAP


# ================================================================== chapter 1
def sh_pick(t, S, fi):
    f = bg("garden")
    paste(f, apple_tree(), 1000, FEET + 10, anchor="b", scale=1.05)
    t_b = wt(S, "b1", "basket")
    reach = 150 + 20 * math.sin(t * 7)
    mi = person(f, MIA, 760, FEET, 0.58, face="grin", aL=8, aR=reach)
    n = int(prog(t, t_b - 0.5, le(S, "b1") + 0.2) * 7)
    paste(f, basket(n > 3), 560, FEET + 5, anchor="b", scale=0.8)
    for k in range(3):
        u = ((t * 1.4) + k / 3) % 1
        paste(f, apple(30), lerp(mi["handR"][0], 560, u), lerp(mi["handR"][1], FEET - 140, u) - 120 * math.sin(math.pi * u))
    pbadge(f, "APPLES: %d" % (n * 8), 560, 470, t, t_b - 0.4, 56, (239, 68, 68))
    return f, CAP


def sh_walkpark(t, S, fi):
    f = bg("street")
    off = (t * 180) % 400
    d = ImageDraw.Draw(f)
    for x in range(-400, W + 400, 400):
        d.rectangle((x - off, FEET + 30, x - off + 200, FEET + 45), fill=(255, 255, 255, 255))
    x = 760 + 20 * math.sin(t)
    person(f, MIA, x, FEET, 0.55, face="grin", aL=60, aR=walk(t) + 20, legs=walk(t))
    paste(f, wagon(), x - 380, FEET + 10, anchor="b", scale=0.75)
    if t > ls(S, "b2b"):
        for k in range(3):
            ptext(f, "SQUEAK!", 300 + k * 260, 560 - k * 50, t, ls(S, "b2b") + 0.6 + 0.5 * k, 60, (255, 255, 255), rot=-10 + 10 * k, until=ls(S, "b2b") + 1.6 + 0.5 * k)
    pbadge(f, "TO THE PARK!", 1500, 300, t, wt(S, "b2", "park"), 64, (34, 197, 94))
    return f, CAP


def sh_park(t, S, fi):
    f = bg("park")
    t_f = wt(S, "b3", "Fresh")
    t_no = ls(S, "b4")
    mi = person(f, MIA, 820, FEET, 0.55, face="grin" if t < t_no + 0.5 else "sad", aL=8, aR=150 if t < t_no else 8)
    paste(f, wagon(), 520, FEET + 10, anchor="b", scale=0.7)
    if t < t_no:
        say(f, "FRESH APPLES! ONLY $1!", 900, 470, t, t_f, 50)
    else:
        for i in range(4):
            x = (t - t_no) * 420 - 300 - i * 380
            person(f, crowd(i), x if i % 2 else W - x, FEET + 30, 0.5, face="flat", aL=walk(t) + 10, aR=-walk(t) + 10, legs=walk(t))
        ptext(f, "...", 820, 400, t, t_no + 0.3, 140)
        pbadge(f, "CUSTOMERS: 0", 1500, 250, t, wt(S, "b4", "nobody"), 60, (100, 116, 139))
    return f, CAP


def sh_rush(t, S, fi):
    f = bg("park")
    t_j, t_m, t_s = wt(S, "b5", "jogger"), wt(S, "b5", "mom"), wt(S, "b6", "soccer")
    person(f, MIA, 820, FEET, 0.55, face="laugh", aL=wave(t, 12), aR=wave(t, 12, 150, -20))
    paste(f, wagon(), 520, FEET + 10, anchor="b", scale=0.7)
    if t > t_j:
        person(f, crowd(3), lerp(1900, 1150, ease_out(prog(t, t_j, t_j + 0.6))), FEET + 20, 0.5, face="grin", aL=walk(t, 14, 40), aR=-walk(t, 14, 40), legs=walk(t, 14, 30))
    if t > t_m:
        x = lerp(2000, 1400, ease_out(prog(t, t_m, t_m + 0.8)))
        person(f, MOM, x, FEET + 20, 0.52, face="smile", aL=60, aR=60)
        person(f, MAX, x + 120, FEET + 30, 0.32, face="grin")
        person(f, MAX, x + 210, FEET + 30, 0.32, face="laugh")
    if t > t_s:
        for i in range(7):
            x = lerp(-200 - i * 120, 150 + i * 70, ease_out(prog(t, t_s + 0.05 * i, t_s + 0.9 + 0.05 * i)))
            person(f, dict(crowd(i), shirt=(37, 99, 235), acc=("stripe",)), x, FEET + 60 + (i % 2) * 20, 0.44, face="laugh", aL=wave(t, 12, 140), aR=wave(t, 12, 140), legs=walk(t + i, 14, 30))
        ptext(f, "THE WHOLE TEAM!", W / 2, 250, t, t_s + 0.2, 110, GOLD, rot=-4, wob=0.04)
    sold = int(prog(t, t_j, le(S, "b6")) * 30)
    pbadge(f, "SOLD: %d" % sold, 1650, 450, t, t_j, 56, (239, 68, 68))
    return f, CAP


def sh_sunset(t, S, fi):
    f = bg("park_sunset")
    t_tw = wt(S, "b7", "Twenty")
    t_c = wt(S, "b8", "counted")
    person(f, MIA, 760, FEET, 0.6, face="laugh", aL=wave(t, 6, 130), aR=wave(t, 6, 130, -20))
    paste(f, wagon(False), 1200, FEET + 10, anchor="b", scale=0.7)
    if t > t_tw:
        for k in range(4):
            paste(f, bill(140), 760 + 200 * math.cos(t * 2 + k * 1.57), 360 + 60 * math.sin(t * 2 + k * 1.57), rot=10 * math.sin(t * 3 + k))
    ptext(f, "$20!", 1300, 300, t, t_tw, 220, GOLD, wob=0.05)
    if t > t_c:
        n = 1 + int((t - t_c) * 6)
        pbadge(f, "COUNTED %dx" % min(10, n), 1300, 520, t, t_c, 60, (59, 130, 246))
    return f, CAP


def sh_farm(t, S, fi):
    f = bg("farm")
    t_joe = wt(S, "c2", "Farmer")
    t_h = ls(S, "c2b")
    person(f, MIA, 420, FEET, 0.55, face="smile" if t < t_joe else "grin")
    if t > t_joe - 0.2:
        jx = lerp(1500, 1050, ease_out(prog(t, t_joe - 0.2, t_joe + 0.6)))
        person(f, JOE, jx, FEET, 0.6, face="smile" if t < t_h else "laugh", aL=8, aR=wave(t, 8) if t > t_h else 8)
        pbadge(f, "FARMER JOE", jx, 230, t, t_joe, 50, (59, 130, 246))
    for k, kind in enumerate(("carrot", "tomato", "egg", "carrot", "tomato")):
        paste(f, crate(kind), 640 + k * 150 + (k % 2) * 40, FEET + 20 - (k % 2) * 30, anchor="b", scale=0.6)
    if t < t_joe:
        paste(f, bulb(), 420, 300, scale=0.5 * pop(t, wt(S, "c1", "idea")))
    pbadge(f, "TOO MANY VEGGIES!", 900, 420, t, wt(S, "c2", "many"), 56, (249, 115, 22), until=t_h)
    return f, CAP


def sh_trade(t, S, fi):
    t_c4 = ls(S, "c4")
    t_p = ls(S, "c4b")
    if t < t_c4 - 0.1:
        f = bg("farm")
        person(f, JOE, 1250, FEET, 0.58, face="grin", aL=60, aR=8)
        mi = person(f, MIA, 650, FEET, 0.55, face="grin", aL=8, aR=100)
        for k, kind in enumerate(("carrot", "tomato", "egg")):
            paste(f, crate(kind), 900 + k * 120, FEET + 10, anchor="b", scale=0.55 * pop(t, wt(S, "c3", ("carrots", "tomatoes", "eggs")[k])))
        float_text(f, "-$20", 650, 380, t, wt(S, "c3", "twenty"), (239, 68, 68))
        return f, CAP
    f = bg("street")
    person(f, MIA, 760, FEET, 0.55, face="laugh", aL=8, aR=wave(t, 9))
    for k, kind in enumerate(("carrot", "tomato", "egg")):
        paste(f, crate(kind), 380 + k * 150, FEET + 15, anchor="b", scale=0.55)
    for i in range(4):
        person(f, crowd(i + 2), 1150 + i * 190, FEET + 20, 0.5, face="grin", aL=70, aR=8)
    float_text(f, "+$60", 760, 380, t, wt(S, "c4", "sixty"))
    if t > t_p:
        ptext(f, "+$40 PROFIT!", W / 2, 230, t, wt(S, "c4b", "Forty"), 130, GOLD, wob=0.04)
    flash(f, 1 - prog(t, t_c4 - 0.1, t_c4 + 0.1))
    return f, CAP


def sh_grow(t, S, fi):
    f = bg("street")
    day = 3 + int(prog(t, 0, S["dur"]) * 6)
    k = int(t * 1.2) % 3
    kinds = [("carrot", "tomato"), ("egg", "milk"), ("bread", "cheese")][k]
    person(f, MIA, 560, FEET, 0.55, face="laugh", aL=wave(t, 10), aR=8, legs=walk(t, 10, 15))
    paste(f, wagon(False), 900, FEET + 10, anchor="b", scale=0.7)
    for j, kind in enumerate(kinds):
        paste(f, crate(kind), 840 + j * 120, FEET - 150, anchor="b", scale=0.45)
    for i in range(3):
        person(f, crowd(i + k), 1350 + i * 180, FEET + 20, 0.5, face="grin", aL=70, aR=8)
    for w_ in ("One", "Two", "Three"):
        tw = wt(S, "c6", w_)
        float_text(f, "+$100", 560, 360, t, tw)
    _b = badge(f"DAY {day}", 56, bg=(59, 130, 246))
    paste(f, _b, W - 36 - _b.width, 34, anchor="tl")
    return f, CAP


def sh_overflow(t, S, fi):
    f = bg("street")
    t_n = wt(S, "c7", "not")
    paste(f, wagon(False), 900, FEET + 10, anchor="b", scale=0.9, rot=(6 * math.sin(t * 20) if t > t_n else 0))
    for k in range(9):
        kind = ("carrot", "tomato", "egg", "milk", "bread", "cheese", "candy", "can", "juice")[k]
        y = FEET - 220 - (k // 3) * 90 - 10 * math.sin(t * 6 + k)
        paste(f, crate(kind), 780 + (k % 3) * 120, y, anchor="b", scale=0.45)
    person(f, MIA, 1400, FEET, 0.55, face="shock" if t > t_n else "flat", aL=150, aR=150)
    if t > t_n + 0.3:
        u = prog(t, t_n + 0.3, t_n + 1.0)
        paste(f, apple(40), 1000 + 300 * u, FEET - 40 - 200 * math.sin(math.pi * u), rot=500 * u)
        ptext(f, "TOO SMALL!", W / 2, 230, t, t_n + 0.2, 140, RED, rot=-5, wob=0.05)
    return f, CAP


# ================================================================== chapter 2
def sh_alley(t, S, fi):
    f = bg("alley")
    t_r = wt(S, "d2", "rent")
    z = 1 + 0.25 * ease_in_out(prog(t, 0, wt(S, "d1", "alley")))
    paste(f, small_shop(clean=False, sign=False), 960, HOR + 60, anchor="b", scale=1.1)
    person(f, MIA, 1460, FEET, 0.55, face="shock" if t < t_r else "flat", aL=8, aR=100)
    pbadge(f, "FOR RENT", 960, 260, t, wt(S, "d1", "empty"), 64, (239, 68, 68))
    if t > t_r:
        paste(f, badge("RENT: $200 / MONTH", 60, bg=(234, 88, 12)), 960, 150, scale=pop(t, t_r))
        float_text(f, "-$200", 1460, 380, t, wt(S, "d2", "two"), (239, 68, 68))
    return f, CAP


def sh_dusty(t, S, fi):
    f = bg("shop_dusty")
    t_sp = wt(S, "d3", "spider")
    person(f, MIA, 960, FEET + 30, 0.58, face="shock", aL=30 + 10 * math.sin(t * 8), aR=30)
    if t > wt(S, "d3", "dusty"):
        for k in range(12):
            u = ((t * 0.3) + k / 12) % 1
            ImageDraw.Draw(f).ellipse((200 + k * 140 - 10, 200 + u * 500 - 10, 200 + k * 140 + 10, 200 + u * 500 + 10), fill=(200, 190, 170, 255))
    ptext(f, "YUCK!", 1450, 320, t, t_sp, 150, GOLD, rot=-6, wob=0.04)
    return f, CAP


def sh_clean(t, S, fi):
    t_sam = wt(S, "d4", "Sam")
    t_sh = ls(S, "d5")
    cl = prog(t, wt(S, "d4", "cleaned"), t_sh)
    f = bg("shop_dusty") if cl < 0.5 else bg("shop_empty")
    if 0 < cl < 1:
        flash(f, 0.6 * (1 - abs(cl - 0.5) * 2))
    mi = person(f, MIA, 700, FEET + 30, 0.56, face="laugh", aL=wave(t, 14, 110, 30), aR=8)
    paste(f, text("|", 10), 0, 0)
    d = ImageDraw.Draw(f)
    hx, hy = mi["handL"]
    d.line((hx, hy, hx - 60 + 30 * math.sin(t * 14), hy + 200), fill=(160, 100, 50, 255), width=14)
    if t > t_sam - 0.2:
        sx = lerp(2050, 1200, ease_out(prog(t, t_sam - 0.2, t_sam + 0.6)))
        person(f, SAM, sx, FEET + 30, 0.56, face="grin", aL=wave(t, 14), aR=wave(t, 14, 150, -20))
        pbadge(f, "SAM (BEST FRIEND)", sx, 300, t, t_sam, 48, (34, 197, 94), until=t_sh)
    if t > t_sh:
        for k in range(3):
            p = pop(t, t_sh + 0.4 * k)
            if p:
                paste(f, crate(("carrot", "tomato", "egg")[k]), 200 + k * 260, HOR + 60, anchor="b", scale=0.7 * p)
        ptext(f, "BOX SHELVES!", 1200, 230, t, wt(S, "d5", "shelves"), 100, GOLD)
    if t < t_sh:
        clock_badge(f, "ALL NIGHT!", 1600, 160, pop(t, wt(S, "d4", "night")))
    return f, CAP


def sh_sign(t, S, fi):
    f = bg("alley")
    t_m = wt(S, "d6", "Mia")
    paste(f, small_shop(clean=True, sign=False), 960, HOR + 60, anchor="b", scale=1.1)
    sp = ease_back(prog(t, t_m - 0.3, t_m + 0.3))
    if sp > 0:
        paste(f, store_sign(), 960, lerp(-100, 235, sp), scale=0.95)
        for k in range(8):
            sparkle(f, 960 + 380 * math.cos(k + t * 2), 235 + 90 * math.sin(k * 2 + t * 3), 30 * abs(math.sin(t * 4 + k)))
    person(f, MIA, 1450, FEET, 0.55, face="laugh", aL=wave(t, 8), aR=wave(t, 8, 150, -20))
    person(f, SAM, 470, FEET, 0.55, face="grin", aL=60, aR=8)
    if t > ls(S, "d7"):
        pbadge(f, "IT'S MINE!", 1450, 330, t, wt(S, "d7", "mine"), 60, (236, 72, 153))
    return f, CAP


# ================================================================== problem 1
def sh_opening(t, S, fi):
    f = bg("alley")
    paste(f, small_shop(), 960, HOR + 60, anchor="b", scale=1.1)
    t2, t3 = ls(S, "e2"), ls(S, "e3")
    face = "grin" if t < t2 else ("flat" if t < t3 else "sad")
    person(f, MIA, 1450, FEET, 0.55, face=face, aL=8, aR=150 if t < 1.0 else 8)
    pbadge(f, "OPEN!", 960, 120, t, wt(S, "e1", "unlocked"), 70, (34, 197, 94))
    hr = 9 + int(prog(t, t2 - 0.4, S["dur"]) * 8)
    clock_badge(f, f"{hr if hr <= 12 else hr - 12}:00 {'AM' if hr < 12 else 'PM'}", 1700, 210, col=(30, 41, 59))
    if t > t2:
        u = ((t - t2) * 0.35) % 1
        x = lerp(-150, W + 150, u)
        d = ImageDraw.Draw(f)
        r = 70
        cx, cy = x, FEET - 40 - 30 * abs(math.sin(t * 6))
        for a in range(0, 360, 30):
            aa = math.radians(a + t * 300)
            d.arc((cx - r, cy - r, cx + r, cy + r), a + t * 300, a + t * 300 + 80, fill=(150, 110, 60, 255), width=8)
    if t > t3:
        ptext(f, "*CRICKETS*", W / 2, 420, t, t3 + 0.4, 90, (255, 255, 255))
    return f, CAP


def sh_nobody(t, S, fi):
    t5 = ls(S, "e5")
    if t < t5 - 0.1:
        f = bg("alley")
        paste(f, small_shop(), 960, HOR + 60, anchor="b", scale=1.1)
        person(f, MIA, 1450, FEET, 0.55, face="sad")
        ptext(f, "CUSTOMERS: 0", W / 2, 230, t, wt(S, "e4", "Nobody"), 120, RED, wob=0.04)
        return f, CAP
    f = bg("street")
    z = 1.0
    for i in range(6):
        x = (t * 300 + i * 330) % (W + 300) - 150
        person(f, crowd(i), x, FEET + 30, 0.42, face="smile", aL=walk(t + i) + 10, aR=-walk(t + i) + 10, legs=walk(t + i))
    d = ImageDraw.Draw(f)
    d.rectangle((1500, 250, 1920, HOR + 30), fill=(120, 60, 50, 255), outline=INK, width=6)
    paste(f, small_shop(), 1720, HOR + 20, anchor="b", scale=0.45)
    ptext(f, "HIDDEN!", 1710, 200, t, wt(S, "e5", "hidden"), 100, GOLD, rot=8)
    flash(f, 1 - prog(t, t5 - 0.1, t5 + 0.1))
    return f, CAP


def sh_steps(t, S, fi):
    f = bg("alley")
    paste(f, small_shop(), 960, HOR + 60, anchor="b", scale=1.1)
    darken(f, 0.3 * prog(t, 0, 1.5))
    person(f, MIA, 1250, FEET + 20, 0.55, face="sad", acc=("blush", "tear") if t > wt(S, "e6", "cried") else ("blush",), aL=40, aR=40, legs=0)
    paste(f, cloud(300, (120, 130, 160)), 1250, 330, scale=pop(t, wt(S, "e6", "almost")))
    if t > wt(S, "e6", "almost"):
        rain_drop = ImageDraw.Draw(f)
        for k in range(8):
            y = 380 + ((t * 600 + k * 90) % 300)
            rain_drop.line((1150 + k * 28, y, 1146 + k * 28, y + 30), fill=(150, 190, 255, 255), width=5)
    if t > ls(S, "e6b"):
        ptext(f, "A KID CAN'T RUN A STORE?", W / 2, 180, t, ls(S, "e6b") + 0.3, 80, (255, 255, 255), maxw=1600)
    return f, CAP


def sh_samidea(t, S, fi):
    f = bg("alley")
    paste(f, small_shop(), 960, HOR + 60, anchor="b", scale=1.1)
    t_i = wt(S, "e7", "idea")
    sx = lerp(-200, 650, ease_out(prog(t, 0, 0.7)))
    si = person(f, SAM, sx, FEET, 0.56, face="grin", aL=8, aR=150 if t > t_i else 60)
    person(f, MIA, 1250, FEET + 20, 0.55, face="shock" if t > t_i else "sad", aL=40, aR=40)
    if t > t_i:
        paste(f, bulb(), sx + 40, 230, scale=0.6 * pop(t, t_i), rot=6 * math.sin(t * 9))
    say(f, "WE GO FIND THEM!", sx, 340, t, wt(S, "e7", "go"), 50)
    return f, CAP


def sh_arrow(t, S, fi):
    f = bg("street")
    t_a = wt(S, "e8", "arrow")
    t_free = ls(S, "e9")
    for i in range(5):
        x = (t * 260 + i * 420) % (W + 300) - 150
        if 500 < x < 1300:
            continue
        person(f, crowd(i), x, FEET + 40, 0.42, face="smile", aL=walk(t + i) + 10, aR=-walk(t + i) + 10, legs=walk(t + i))
    paste(f, arrow_sign(), 980, FEET + 10, anchor="b", scale=0.8 * pop(t, t_a - 0.1), rot=3 * math.sin(t * 5))
    person(f, SAM, 620, FEET, 0.55, face="laugh", aL=wave(t, 10), aR=8)
    mi = person(f, MIA, 1380, FEET, 0.55, face="laugh", aL=8, aR=110)
    if t > t_free:
        paste(f, apple(36), mi["handR"][0], mi["handR"][1] - 20)
        say(f, "FREE APPLE SLICES!", 1380, 420, t, t_free, 50)
        pbadge(f, "JUST AROUND THE CORNER", 960, 180, t, wt(S, "e9", "corner"), 54, (236, 72, 153))
    return f, CAP


def sh_follow(t, S, fi):
    f = bg("alley")
    paste(f, small_shop(), 1300, HOR + 60, anchor="b", scale=1.0)
    ts = [wt(S, "e10", "One"), wt(S, "e10", "ten"), wt(S, "e10", "fifty")]
    n = 1 if t < ts[1] else (4 if t < ts[2] else 12)
    for i in range(n):
        x = 1050 - i * 140 + ((t * 120) % 140)
        person(f, crowd(i), x, FEET + 40 + (i % 2) * 15, 0.44, face="laugh" if i % 3 else "grin", aL=60, aR=walk(t + i) + 20, legs=walk(t + i, 10, 15))
    person(f, MIA, 1620, FEET, 0.55, face="laugh", aL=wave(t, 10), aR=wave(t, 10, 150, -20))
    counts = ["1", "10", "50!"]
    for k, tk in enumerate(ts):
        ptext(f, counts[k], 400 + k * 450, 230, t, tk, 170, GOLD if k == 2 else (255, 255, 255), wob=0.04)
    if t > ls(S, "e11"):
        float_text(f, "+$150", 1620, 400, t, wt(S, "e11", "fifty"))
        confetti(f, t - ls(S, "e11"), 60)
    return f, CAP


def sh_growth(t, S, fi):
    p = prog(t, 0, le(S, "f2"))
    f = bg("shop_half" if p < 0.5 else "shop")
    for k, kind in enumerate(("milk", "bread", "cheese", "candy")):
        tk = wt(S, "f2", kind)
        if t > tk:
            paste(f, _big(kind), 480 + k * 320, 420, scale=pop(t, tk) * (1 + 0.04 * math.sin(t * 8 + k)))
    person(f, MIA, 960, FEET + 40, 0.56, face="laugh", aL=wave(t, 8), aR=wave(t, 8, 150, -20))
    ptext(f, "MIA'S MARKET IS GROWING!", W / 2, 200, t, wt(S, "f1", "grew"), 90, GOLD, maxw=1500, until=ls(S, "f2"))
    return f, CAP


def _big(kind):
    return veg(kind).resize((200, 200))


def sh_register(t, S, fi):
    f = bg("shop")
    t_b = [wt(S, "f3", "Beep", k) for k in range(3)]
    t_k = wt(S, "f4", "Ka-ching")
    ImageDraw.Draw(f).rectangle((620, FEET - 70, 1300, FEET + 60), fill=(180, 120, 70, 255), outline=INK, width=7)
    paste(f, register(), 960, FEET - 60, anchor="b", scale=1.2 * pop(t, wt(S, "f3", "register") - 0.2))
    person(f, MIA, 1450, FEET + 40, 0.56, face="laugh", aL=110, aR=8)
    for k, tb in enumerate(t_b):
        ptext(f, "BEEP!", 700 + k * 260, 330 - k * 30, t, tb, 90, (255, 255, 255), rot=-8 + 8 * k, until=t_k)
    for i in range(4):
        person(f, crowd(i + 4), 300 - i * 60 + (i % 2) * 30, FEET + 40, 0.48, face="grin", aL=60, aR=8)
    if t > t_k:
        ptext(f, "KA-CHING!", W / 2, 230, t, t_k, 160, GOLD, rot=-4, wob=0.05)
        for k in range(6):
            u = ((t - t_k) * 0.8 + k / 6) % 1
            paste(f, coin(40, t * 3 + k), 960 + (k - 2.5) * 160, 300 + u * 400, alpha=1 - u)
    return f, CAP


def sh_cans(t, S, fi):
    f = bg("shop")
    t_t = wt(S, "f5", "tower")
    t_kid = ls(S, "f6")
    t_pull = wt(S, "f6", "pulled")
    t_cr = wt(S, "f7", "Crash")
    base_x, base_y = 960, FEET + 40
    can = veg("can").resize((70, 70))
    rows = 10
    built = int(prog(t, 0.2, t_t + 0.6) * rows) + 1
    if t < t_cr:
        wob = 4 * math.sin(t * 20) if t > t_pull else 0
        for r in range(min(rows, built)):
            n = rows - r
            for c in range(n):
                paste(f, can, base_x + (c - (n - 1) / 2) * 66 + wob * r * 0.4, base_y - 35 - r * 64)
    else:
        u = t - t_cr
        rnd = random.Random(1)
        for k in range(40):
            vx = rnd.uniform(-900, 900)
            vy = rnd.uniform(-900, -200)
            x = base_x + vx * u
            y = min(base_y - 35, base_y - 300 + vy * u + 1400 * u * u)
            paste(f, can, x, y, rot=u * rnd.uniform(-600, 600))
    person(f, SAM, 1520, FEET + 40, 0.56, face="grin" if t < t_pull else "shock", aL=150 if t < t_kid else 30, aR=150 if t < t_kid else 30)
    if t > t_kid - 0.2:
        person(f, MAX, lerp(400, 740, ease_out(prog(t, t_kid - 0.2, t_kid + 0.5))), FEET + 40, 0.36, face="grin" if t < t_cr else "shock", aL=8, aR=60 if t > t_pull else 8)
    pbadge(f, "100 CANS!", 960, 160, t, wt(S, "f5", "hundred"), 64, (239, 68, 68), until=t_cr)
    if t > t_cr:
        ptext(f, "CRASH!", W / 2, 250, t, t_cr, 190, GOLD, rot=-6, wob=0.05)
    ox, oy = shake_off(t, t_cr, 22)
    return post(f, 1.0, W / 2, H / 2, ox, oy), CAP


def sh_chase(t, S, fi):
    f = bg("street")
    t9 = ls(S, "f9")
    can = veg("can").resize((70, 70))
    if t < t9 - 0.1:
        for k in range(8):
            x = (t * 500 + k * 250) % (W + 200) - 100
            paste(f, can, x, FEET + 10 - (k % 3) * 20, rot=-t * 400 - k * 30)
        x = (t * 500) % (W + 200) - 400
        person(f, MIA, x, FEET, 0.5, face="shock", aL=150, aR=150, legs=walk(t, 16, 30))
        person(f, SAM, x - 250, FEET, 0.5, face="laugh", aL=150, aR=150, legs=walk(t + 1, 16, 30))
        for i in range(4):
            person(f, crowd(i), 1500 + i * 120, FEET + 50, 0.42, face="laugh", aL=wave(t, 12, 120), aR=wave(t, 12, 120))
        ptext(f, "BEST SHOW EVER!", 1600, 300, t, wt(S, "f8", "funniest"), 80, GOLD, rot=5)
        return f, CAP
    f = bg("shop")
    can_tower = veg("can").resize((60, 60))
    for r in range(8):
        for c in range(8 - r):
            paste(f, can_tower, 960 + (c - (7 - r) / 2) * 58, FEET - r * 56)
    person(f, SAM, 1450, FEET + 40, 0.56, face="laugh", aL=150, aR=8)
    pbadge(f, "NOW WITH GLUE!", 960, 300, t, wt(S, "f9", "glue"), 70, (34, 197, 94))
    for i in range(3):
        person(f, crowd(i + 2), 400 - i * 110, FEET + 50, 0.46, face="laugh", aL=wave(t, 10, 140), aR=8)
    flash(f, 1 - prog(t, t9 - 0.1, t9 + 0.1))
    return f, CAP


# ================================================================== problem 2: freezer
def sh_icecream(t, S, fi):
    f = bg("shop")
    t_k = ls(S, "g2")
    paste(f, freezer(), 960, FEET + 20, anchor="b", scale=0.95 * pop(t, wt(S, "g1", "freezer") - 0.2))
    person(f, MIA, 1450, FEET + 40, 0.56, face="laugh", aL=8, aR=wave(t, 8))
    if t > t_k:
        for i in range(4):
            ki = person(f, dict(crowd(i), hair=crowd(i).get("hair")), 250 + i * 150, FEET + 50, 0.38, face="laugh", aL=8, aR=120)
            paste(f, veg("icecream").resize((70, 70)), ki["handR"][0], ki["handR"][1] - 30)
        pbadge(f, "SOLD OUT!", 960, 300, t, wt(S, "g2", "sold"), 70, (239, 68, 68), rot=-5)
    return f, CAP


def sh_hot(t, S, fi):
    t4 = ls(S, "g4")
    if t < t4 - 0.1:
        f = town(sky_top=(255, 140, 40), sky_bot=(255, 220, 120), ground=(210, 190, 150), horizon=HOR, seed=4, sun=False)
        d = ImageDraw.Draw(f)
        r = 130 + 10 * math.sin(t * 6)
        d.ellipse((1500 - r, 260 - r, 1500 + r, 260 + r), fill=(255, 230, 80, 255), outline=(255, 150, 30, 255), width=12)
        person(f, MIA, 700, FEET, 0.55, face="flat", acc=("blush", "tear"), aL=150, aR=8)
        th = prog(t, 0.3, t4 - 0.3)
        d.rounded_rectangle((1000, 200, 1060, 700), radius=30, fill=(255, 255, 255, 255), outline=INK, width=6)
        d.rounded_rectangle((1012, 700 - 480 * th - 10, 1048, 690), radius=18, fill=(239, 68, 68, 255))
        ptext(f, "SO HOT!", 1500, 520, t, wt(S, "g3", "hottest"), 120, RED, wob=0.05)
        return f, CAP
    f = bg("shop")
    t_n = wt(S, "g4", "noise")
    t_st = wt(S, "g4", "stopped")
    broken = t > t_st
    ox = 6 * math.sin(t * 60) if t_n < t < t_st else 0
    paste(f, freezer(broken), 960 + ox, FEET + 20, anchor="b", scale=0.95)
    if t_n < t < t_st + 0.5:
        ptext(f, "BRRZZT!", 960, 330, t, t_n, 110, (255, 255, 255), rot=-6)
    if broken:
        pbadge(f, "FREEZER: OFF", 960, 200, t, t_st, 70, (239, 68, 68))
        d = ImageDraw.Draw(f)
        for k in range(3):
            y = 470 - ((t * 120 + k * 40) % 120)
            d.arc((900 + k * 50, y, 940 + k * 50, y + 40), 180, 360, fill=(120, 120, 130, 255), width=6)
    person(f, MIA, 1500, FEET + 40, 0.56, face="shock" if broken else "flat", aL=8, aR=8)
    flash(f, 1 - prog(t, t4 - 0.1, t4 + 0.1))
    return f, CAP


def sh_melt(t, S, fi):
    f = bg("shop")
    d = ImageDraw.Draw(f)
    m = prog(t, 0, S["dur"])
    d.ellipse((960 - 200 - 300 * m, FEET + 10 - 30 - 20 * m, 960 + 200 + 300 * m, FEET + 10 + 30 + 20 * m), fill=(255, 190, 210, 255), outline=INK, width=6)
    paste(f, freezer(True), 960, FEET + 20, anchor="b", scale=0.95)
    for k in range(6):
        y = 640 + ((t * 200 + k * 50) % 200)
        d.ellipse((760 + k * 70, y, 780 + k * 70, y + 28), fill=(255, 190, 210, 255), outline=INK, width=3)
    person(f, MIA, 1500, FEET + 40, 0.56, face="shock", aL=150, aR=150)
    person(f, SAM, 420, FEET + 40, 0.56, face="shock", aL=150, aR=150)
    ptext(f, "MELTING!", W / 2, 230, t, wt(S, "g5", "melting"), 150, RED, wob=0.06)
    pbadge(f, "$200 OF ICE CREAM!", W / 2, 400, t, wt(S, "g6", "Two"), 60, (234, 88, 12))
    return f, CAP


def sh_shakeidea(t, S, fi):
    t8 = ls(S, "g8")
    if t < t8 - 0.1:
        f = bg("shop")
        paste(f, freezer(True), 960, FEET + 20, anchor="b", scale=0.95)
        person(f, SAM, 520, FEET + 40, 0.56, face="flat", aL=60, aR=8)
        say(f, "JUST THROW IT AWAY...", 520, 380, t, wt(S, "g7", "throw"), 46)
        person(f, MIA, 1450, FEET + 40, 0.56, face="grin" if t > wt(S, "g7", "smiled") else "flat", aL=8, aR=8)
        if t > wt(S, "g7", "smiled"):
            paste(f, bulb(), 1450, 280, scale=0.55 * pop(t, wt(S, "g7", "smiled")))
        return f, CAP
    f = bg("pink")
    draw_rays(f, t, W / 2, 540, speed=10, alpha=50)
    paste(f, veg("icecream").resize((260, 260)), 420, 470, scale=pop(t, wt(S, "g8", "Melted")))
    ptext(f, "+", 720, 470, t, wt(S, "g8", "plus"), 160)
    paste(f, veg("milk").resize((260, 260)), 980, 470, scale=pop(t, wt(S, "g8", "milk")))
    ptext(f, "=", 1260, 470, t, wt(S, "g8", "equals"), 160)
    paste(f, milkshake(), 1540, 470, scale=1.6 * pop(t, wt(S, "g8", "milkshakes")) * (1 + 0.04 * math.sin(t * 8)))
    ptext(f, "MILKSHAKES!", W / 2, 180, t, wt(S, "g8", "milkshakes"), 140, GOLD, wob=0.04)
    flash(f, 1 - prog(t, t8 - 0.1, t8 + 0.1))
    return f, CAP


def sh_shakes(t, S, fi):
    f = bg("shop")
    t10 = ls(S, "g10")
    ImageDraw.Draw(f).rectangle((560, FEET - 70, 1360, FEET + 60), fill=(180, 120, 70, 255), outline=INK, width=7)
    paste(f, blender(), 800, FEET - 70, anchor="b", scale=1.0, rot=(4 * math.sin(t * 50)))
    for k in range(5):
        paste(f, milkshake(), 1000 + k * 70, FEET - 70, anchor="b", scale=0.6 * pop(t, wt(S, "g9", "milkshakes") + 0.15 * k))
    person(f, MIA, 1550, FEET + 40, 0.56, face="laugh", aL=110, aR=wave(t, 9))
    person(f, SAM, 380, FEET + 40, 0.56, face="laugh", aL=wave(t, 9), aR=110)
    if t > t10:
        for i in range(8):
            person(f, crowd(i), 120 + i * 90 - ((t - t10) * 40) % 90, FEET + 70, 0.36, face="laugh", aL=60, aR=8)
        pbadge(f, "SOLD OUT IN 1 HOUR!", W / 2, 230, t, wt(S, "g10", "sold"), 72, (34, 197, 94), rot=-3)
    else:
        ptext(f, "VRRRRR!", 800, 330, t, wt(S, "g9", "blender"), 100, (255, 255, 255), rot=-6)
    return f, CAP


def sh_fixed(t, S, fi):
    f = bg("shop")
    t_f = wt(S, "g11", "fix")
    paste(f, freezer(False), 960, FEET + 20, anchor="b", scale=0.95)
    person(f, MIA, 1450, FEET + 40, 0.56, face="laugh", aL=8, aR=wave(t, 8))
    pbadge(f, "FREEZER: FIXED!", 960, 230, t, t_f, 70, (34, 197, 94))
    float_text(f, "-$150", 1450, 400, t, t_f, (239, 68, 68))
    if t > ls(S, "g12"):
        paste(f, store_sign("MILKSHAKES!", (59, 130, 246), 560), 960, 380, scale=pop(t, wt(S, "g12", "milkshakes")))
    return f, CAP


# ================================================================== problem 3: Mega Mart
def mart_street(f, t, built=1.0, opened=True):
    if built < 1:
        paste(f, construction(), 1300, HOR + 30, anchor="b", scale=0.8)
    else:
        paste(f, megamart(), 1300, HOR + 30, anchor="b", scale=0.8)
    paste(f, small_shop(), 300, HOR + 40, anchor="b", scale=0.6)


def sh_dozer(t, S, fi):
    t2 = ls(S, "h2")
    t3 = ls(S, "h3")
    if t < t2 - 0.1:
        f = bg("shop")
        person(f, MIA, 960, FEET + 40, 0.56, face="smile", aL=8, aR=wave(t, 4, 60, 10))
        paste(f, veg("bread").resize((90, 90)), 1100, 600)
        return f, CAP
    f = bg("street")
    mart_street(f, t, built=0 if t < t3 else 1)
    if t < t3:
        x = lerp(2100, 1300, ease_out(prog(t, t2, t2 + 1.0)))
        paste(f, bulldozer(), x, FEET + 30, anchor="b", scale=0.7, rot=1.5 * math.sin(t * 25))
        ptext(f, "RUMBLE!", 1300, 200, t, wt(S, "h2", "Bulldozers"), 130, GOLD, rot=-5, wob=0.05)
        ox, oy = shake_off(t, t2, 12, 0.8)
        return post(f, 1.0, W / 2, H / 2, ox, oy), CAP
    person(f, MIA, 520, FEET + 20, 0.5, face="shock", aL=150, aR=150)
    ptext(f, "MEGA MART?!", 1300, 150, t, wt(S, "h3", "Mega"), 130, RED, wob=0.04)
    flash(f, 1 - prog(t, t3 - 0.1, t3 + 0.1))
    return f, CAP


def sh_grumble(t, S, fi):
    f = bg("shop")
    t_in = wt(S, "h4", "walked")
    t5 = ls(S, "h5")
    gx = lerp(2050, 1250, ease_out(prog(t, t_in - 0.3, t_in + 0.7)))
    person(f, GRUM, gx, FEET + 40, 0.62, face="grin" if t < t5 else "laugh", aL=8, aR=8 if t < t5 else 110, legs=walk(t) if t < t_in + 0.7 else 0)
    pbadge(f, "MR. GRUMBLE", gx, 270, t, wt(S, "h4", "Grumble"), 54, (30, 41, 59))
    if t > wt(S, "h4", "shiny"):
        for k in range(3):
            sparkle(f, gx - 40 + k * 40, FEET + 30, 30 * abs(math.sin(t * 6 + k)))
    person(f, MIA, 620, FEET + 40, 0.52, face="shock" if t > t5 else "flat")
    if t > t5:
        say(f, "EVERYTHING CHEAPER!", gx, 330, t, wt(S, "h5", "cheaper"), 48)
        ptext(f, "FINISHED?!", 620, 300, t, wt(S, "h5", "finished"), 100, RED, rot=-6)
    return f, CAP


def sh_megaopen(t, S, fi):
    f = bg("street")
    t7 = ls(S, "h7")
    mart_street(f, t)
    if t < t7:
        for k in range(5):
            paste(f, balloon((RED, (59, 130, 246), GOLD, (34, 197, 94), (236, 72, 153))[k]), 900 + k * 160, 280 - 20 * math.sin(t * 2 + k), scale=0.7)
        for k in range(3):
            tk = wt(S, "h6", "fireworks") + k * 0.5
            if t > tk:
                u = prog(t, tk, tk + 0.8)
                cx, cy = 1000 + k * 300, 140 + k * 30
                for a in range(12):
                    aa = a * math.pi / 6
                    sparkle(f, cx + 160 * u * math.cos(aa), cy + 160 * u * math.sin(aa), 30 * (1 - u), ((239, 68, 68), (250, 204, 21), (59, 130, 246))[k])
        pbadge(f, "GRAND OPENING!", 1300, 120, t, wt(S, "h6", "opened"), 64, (239, 68, 68))
    else:
        for i in range(6):
            st = t7 + 0.2 * i
            x = lerp(300 + i * 40, 1300, ease_in_out(prog(t, st, st + 2.0)))
            person(f, crowd(i), x, FEET + 30 + (i % 2) * 20, 0.44, face="grin", aL=walk(t + i) + 10, aR=-walk(t + i) + 10, legs=walk(t + i))
        person(f, MIA, 300, FEET + 20, 0.5, face="sad")
    return f, CAP


def sh_empty(t, S, fi):
    f = bg("shop_half")
    d = ImageDraw.Draw(f)
    person(f, MIA, 960, FEET + 40, 0.56, face="sad", aL=20, aR=20)
    day = 41 + int(prog(t, wt(S, "h8", "Day"), le(S, "h8")) * 8)
    _b = badge(f"DAY {day}", 56, bg=(59, 130, 246))
    paste(f, _b, W - 36 - _b.width, 34, anchor="tl")
    pbadge(f, "CUSTOMERS: 1... 0", 960, 230, t, wt(S, "h8", "emptier"), 64, (100, 116, 139))
    if t > ls(S, "h9"):
        paste(f, badge("$1.99", 60, bg=(59, 130, 246)), 560, 420, scale=pop(t, wt(S, "h9", "prices")))
        paste(f, badge("$0.99", 60, bg=(239, 68, 68)), 1360, 420, scale=pop(t, wt(S, "h9", "prices") + 0.2))
        ptext(f, "TOO BIG!", W / 2, 330, t, wt(S, "h9", "big"), 100, RED)
    return f, CAP


def sh_rose(t, S, fi):
    f = bg("shop_half")
    t_in = wt(S, "h10", "came")
    t11 = ls(S, "h11")
    rx = lerp(2050, 1250, ease_out(prog(t, t_in - 0.4, t_in + 0.8)))
    person(f, ROSE, rx, FEET + 40, 0.52, face="sad" if t > t11 else "smile", aL=40, aR=8, legs=walk(t, 5, 10) if t < t_in + 0.8 else 0)
    pbadge(f, "MRS. ROSE", rx, 320, t, wt(S, "h10", "Rose"), 50, (168, 85, 247), until=t11)
    person(f, MIA, 620, FEET + 40, 0.56, face="smile", aL=8, aR=8)
    if t > t11:
        say(f, "I GET LOST THERE!", rx, 330, t, wt(S, "h11", "lost"), 46, until=wt(S, "h11", "bags"))
        say(f, "MY BAGS ARE SO HEAVY!", rx, 330, t, wt(S, "h11", "bags"), 46)
        for k in range(2):
            paste(f, crate(("tomato", "carrot")[k]), rx - 60 + k * 120, FEET + 40, anchor="b", scale=0.4)
    return f, CAP


def sh_kind(t, S, fi):
    t13 = ls(S, "h13")
    if t < t13 - 0.1:
        f = bg("shop_half")
        person(f, MIA, 960, FEET + 40, 0.58, face="grin", aL=8, aR=150)
        paste(f, bulb(), 960, 230, scale=0.7 * pop(t, wt(S, "h12", "idea")), rot=6 * math.sin(t * 9))
        ptext(f, "BEST IDEA EVER!", 1450, 300, t, wt(S, "h12", "best"), 90, GOLD)
        return f, CAP
    f = bg("pink")
    draw_rays(f, t, W / 2, 540, speed=10, alpha=50)
    paste(f, text("MEGA MART = BIG", 110, fill=(255, 255, 255)), W / 2, 330, scale=pop(t, wt(S, "h13", "Mega")))
    paste(f, text("MIA'S MARKET = KIND", 130, fill=GOLD), W / 2, 560, scale=pop(t, wt(S, "h13", "kind")) * (1 + 0.04 * math.sin(t * 8)))
    hearts(f, W / 2, 800, t, wt(S, "h13", "kind"), 5)
    flash(f, 1 - prog(t, t13 - 0.1, t13 + 0.1))
    return f, CAP


def sh_deliver(t, S, fi):
    t15 = ls(S, "h15")
    if t < t15 - 0.1:
        f = bg("street")
        off = (t * 250) % 400
        d = ImageDraw.Draw(f)
        for x in range(-400, W + 400, 400):
            d.rectangle((x - off, FEET + 30, x - off + 200, FEET + 45), fill=(255, 255, 255, 255))
        for k, (who, x) in enumerate(((MIA, 1100), (SAM, 600))):
            bx = x + 20 * math.sin(t * 2 + k)
            paste(f, bike(), bx, FEET + 30, anchor="b", scale=0.8)
            person(f, who, bx - 20, FEET - 60, 0.45, face="laugh", aL=120, aR=120, legs=walk(t * 2, 10, 25))
        pbadge(f, "FREE DELIVERY!", W / 2, 200, t, wt(S, "h14", "delivery"), 80, (34, 197, 94))
        return f, CAP
    f = bg("street")
    names = [("ROSE", ROSE), ("LEE", LEE), ("MAX", MAX), ("TOM", crowd(3))]
    for i, (nm, who) in enumerate(names):
        x = 300 + i * 440
        person(f, who, x, FEET + 20, 0.5 if who is not MAX else 0.34, face="laugh")
        if t > wt(S, "h15", "name") + 0.2 * i:
            say(f, "HI " + nm + "!", x, 420, t, wt(S, "h15", "name") + 0.2 * i, 46)
        if t > wt(S, "h15", "snacks"):
            paste(f, veg(("cheese", "juice", "candy", "bread")[i]).resize((100, 100)), x + 120, 560, scale=pop(t, wt(S, "h15", "snacks") + 0.1 * i))
    flash(f, 1 - prog(t, t15 - 0.1, t15 + 0.1))
    return f, CAP


def sh_fresh(t, S, fi):
    t17 = ls(S, "h17")
    if t < t17 - 0.1:
        f = bg("farm")
        person(f, JOE, 650, FEET, 0.58, face="laugh", aL=110, aR=8)
        for k, kind in enumerate(("carrot", "tomato", "egg", "milk")):
            paste(f, crate(kind), 900 + k * 160, FEET + 15, anchor="b", scale=0.6)
        pbadge(f, "FARM FRESH!", 1100, 300, t, wt(S, "h16", "fresh"), 80, (34, 197, 94))
        return f, CAP
    f = bg("street")
    mart_street(f, t)
    for i in range(7):
        st = t17 + 0.25 * i
        x = lerp(1300, 300 + i * 30, ease_in_out(prog(t, st, st + 1.6)))
        person(f, crowd(i), x, FEET + 30 + (i % 2) * 20, 0.44, face="laugh", aL=walk(t + i) + 10, aR=-walk(t + i) + 10, legs=walk(t + i))
    ptext(f, "THEY CAME BACK!", W / 2, 230, t, wt(S, "h17", "back"), 120, GOLD, wob=0.04)
    flash(f, 1 - prog(t, t17 - 0.1, t17 + 0.1))
    return f, CAP


def sh_worried(t, S, fi):
    t19 = ls(S, "h19")
    if t < t19 - 0.1:
        f = bg("street")
        mart_street(f, t)
        person(f, GRUM, 1300, FEET + 30, 0.6, face="shock", acc=("suit", "shades", "chain", "tear"), aL=40, aR=150)
        ptext(f, "UH OH...", 1300, 240, t, wt(S, "h18", "worried"), 110, (255, 255, 255))
        return f, CAP
    f = bg("shop")
    for i in range(6):
        person(f, crowd(i), 250 + i * 150, FEET + 50, 0.44, face="laugh", aL=60, aR=8)
    person(f, MIA, 1500, FEET + 40, 0.56, face="laugh", aL=wave(t, 9), aR=8)
    ptext(f, "KA-CHING!", W / 2, 230, t, wt(S, "h19", "Ka-ching"), 150, GOLD, rot=-4, wob=0.05)
    flash(f, 1 - prog(t, t19 - 0.1, t19 + 0.1))
    return f, CAP


# ================================================================== problem 4: storm
def sh_storm(t, S, fi):
    t2 = ls(S, "i2")
    if t < t2 - 0.1:
        f = bg("shop")
        for i in range(8):
            person(f, crowd(i), 200 + i * 200, FEET + 50 + (i % 2) * 20, 0.44, face="laugh", aL=60, aR=8, legs=walk(t + i, 6, 10))
        pbadge(f, "BUSIER THAN EVER!", W / 2, 230, t, wt(S, "i1", "busier"), 70, (34, 197, 94))
        return f, CAP
    f = bg("street_storm")
    paste(f, small_shop(), 960, HOR + 40, anchor="b", scale=0.9)
    rain(f, t, 160)
    t_th = wt(S, "i3", "Thunder")
    t_li = wt(S, "i3", "Lightning")
    if t > t_li:
        lt = (t - t_li) % 1.4
        if lt < 0.2:
            lightning(f, 1400, 0, 1250, 500, t, w=12, seed=int((t - t_li) / 1.4))
            flash(f, 0.4 * (1 - lt / 0.2))
    ptext(f, "BOOM!", 500, 250, t, t_th, 150, GOLD, rot=-6, until=t_li + 0.6)
    ptext(f, "FLASH!", 1450, 250, t, t_li, 130, (255, 255, 255), rot=6, until=t_li + 0.8)
    ox, oy = shake_off(t, t_th, 14)
    flash(f, 1 - prog(t, t2 - 0.1, t2 + 0.1), (0, 0, 0))
    return post(f, 1.0, W / 2, H / 2, ox, oy), CAP


def drips(f, t, n=10, wet=1.0):
    d = ImageDraw.Draw(f)
    for k in range(n):
        x = 150 + k * 175
        y = 40 + ((t * 500 + k * 130) % 700)
        d.ellipse((x - 12, y - 18, x + 12, y + 18), fill=(120, 170, 255, 255), outline=INK, width=3)
    d.rectangle((0, HOR + 60 + 140 - 80 * wet, W, H), fill=(110, 160, 230, 255))
    for k in range(6):
        cx = (k * 330 + t * 60) % W
        d.ellipse((cx - 90, HOR + 150 - 80 * wet, cx + 90, HOR + 190 - 80 * wet), outline=(200, 225, 255, 255), width=5)


def sh_leak(t, S, fi):
    t5 = ls(S, "i5")
    if t < t5 - 0.1:
        f = bg("alley")
        paste(f, small_shop(), 960, HOR + 60, anchor="b", scale=1.1)
        person(f, MIA, 1450, FEET, 0.55, face="smile" if t < wt(S, "i4", "gasped") else "shock", aL=8, aR=100)
        ptext(f, "GASP!", 1450, 300, t, wt(S, "i4", "gasped"), 130, GOLD)
        return f, CAP
    f = bg("shop_wet")
    drips(f, t, 10, prog(t, t5, t5 + 1.5))
    person(f, MIA, 960, FEET + 40, 0.58, face="shock", aL=150, aR=150)
    ptext(f, "WATER EVERYWHERE!", W / 2, 230, t, wt(S, "i5", "everywhere"), 120, (147, 197, 253), wob=0.04)
    flash(f, 1 - prog(t, t5 - 0.1, t5 + 0.1))
    return f, CAP


def sh_ruined(t, S, fi):
    f = bg("shop_wet")
    drips(f, t, 6, 1.0)
    t7, t8, t9 = ls(S, "i7"), ls(S, "i8"), ls(S, "i9")
    if t < t7:
        paste(f, _big("bread").rotate(-20), 620, 450, scale=pop(t, wt(S, "i6", "soggy")))
        paste(f, _big("cereal").rotate(25), 1300, 450, scale=pop(t, wt(S, "i6", "mush")))
        ptext(f, "SOGGY!", 620, 260, t, wt(S, "i6", "soggy"), 100, (147, 197, 253))
        ptext(f, "MUSH!", 1300, 260, t, wt(S, "i6", "mush"), 100, (147, 197, 253))
    person(f, MIA, 960, FEET + 40, 0.58, face="sad", acc=("blush", "tear") if t > t7 else ("blush",), aL=30, aR=30)
    if t7 < t < t8:
        ptext(f, "-$800", W / 2, 260, t, wt(S, "i7", "Eight"), 170, RED, wob=0.05)
    if t8 < t < t9:
        pbadge(f, "CLOSED", W / 2, 300, t, wt(S, "i8", "close"), 90, (239, 68, 68), rot=-6)
    if t > t9:
        darken(f, 0.35)
        ptext(f, "?", 960, 300, t, t9 + 0.3, 200)
    return f, CAP


def sh_knock(t, S, fi):
    t11, t12 = ls(S, "i11"), ls(S, "i12")
    f = bg("alley")
    paste(f, small_shop(), 760, HOR + 60, anchor="b", scale=1.0)
    for k in range(3):
        ptext(f, "KNOCK!", 560 + k * 200, 300 - k * 40, t, wt(S, "i10", "knock") + 0.25 * k, 80, (255, 255, 255), rot=-8 + 8 * k, until=t11)
    person(f, MIA, 620, FEET, 0.55, face="shock" if t < t11 + 0.5 else "laugh", aL=8, aR=8)
    if t > t11 - 0.2:
        rx = lerp(2000, 1100, ease_out(prog(t, t11 - 0.2, t11 + 0.6)))
        person(f, ROSE, rx, FEET, 0.55, face="smile", aL=60, aR=8)
        if t > wt(S, "i11", "neighborhood"):
            for i in range(7):
                p = ease_out(prog(t, wt(S, "i11", "neighborhood") + 0.1 * i, wt(S, "i11", "neighborhood") + 0.6 + 0.1 * i))
                person(f, crowd(i) if i != 3 else LEE, rx + 160 + i * 110 + (1 - p) * 600, FEET + 20 + (i % 2) * 15, 0.46, face="grin", aL=wave(t, 8, 100) if t > t12 else 8, aR=8)
            ptext(f, "THE WHOLE NEIGHBORHOOD!", 1350, 200, t, wt(S, "i11", "neighborhood"), 80, GOLD, maxw=1100)
    if t > t12:
        say(f, "NOW IT'S OUR TURN!", 1150, 380, t, wt(S, "i12", "turn"), 50)
        hearts(f, 1350, 330, t, wt(S, "i12", "help"), 4)
    return f, CAP


def sh_repair(t, S, fi):
    t14, t15 = ls(S, "i14"), ls(S, "i15")
    f = bg("alley")
    paste(f, small_shop(), 960, HOR + 60, anchor="b", scale=1.1)
    if t < t15:
        paste(f, ladder(), 760, FEET + 10, anchor="b", scale=0.9 * pop(t, wt(S, "i13", "ladder")))
        person(f, LEE, 760, 520 + 10 * math.sin(t * 8), 0.42, face="grin", aL=wave(t, 16, 150, 30), aR=8)
        for k in range(2):
            mx = person(f, MAX, 1250 + k * 150, FEET + 20, 0.34, face="laugh", aL=8, aR=110)
            paste(f, bucket(), mx["handR"][0], mx["handR"][1] + 30, scale=0.5 * pop(t, wt(S, "i13", "buckets")))
        for k in range(3):
            ptext(f, "BANG!", 600 + k * 120, 240 - k * 30, t, wt(S, "i13", "ladder") + 0.4 + 0.4 * k, 70, (255, 255, 255), until=t14)
        if t > t14:
            jx = lerp(-200, 380, ease_out(prog(t, t14, t14 + 0.6)))
            person(f, JOE, jx, FEET, 0.55, face="laugh", aL=110, aR=110)
            paste(f, crate("tomato"), jx, FEET - 280, anchor="b", scale=0.5)
            pbadge(f, "FREE FOOD!", jx, 200, t, wt(S, "i14", "free"), 60, (34, 197, 94))
        return f, CAP
    f = bg("shop")
    for k in range(6):
        sparkle(f, 200 + k * 300, 200 + 80 * math.sin(k * 2 + t * 3), 34 * abs(math.sin(t * 4 + k)))
    person(f, MIA, 960, FEET + 40, 0.58, face="laugh", aL=wave(t, 9), aR=wave(t, 9, 150, -20))
    ptext(f, "GOOD AS NEW!", W / 2, 230, t, wt(S, "i15", "fixed"), 140, GOLD, wob=0.04)
    flash(f, 1 - prog(t, t15 - 0.1, t15 + 0.1))
    return f, CAP


def sh_reopen(t, S, fi):
    t17 = ls(S, "i17")
    f = bg("street")
    paste(f, small_shop(), 300, HOR + 40, anchor="b", scale=0.6)
    for i in range(14):
        x = 520 + i * 105 - ((t * 30) % 105)
        person(f, crowd(i), x, FEET + 20 + (i % 2) * 15, 0.42, face="laugh", aL=60 if i % 3 else wave(t + i, 10, 140), aR=8)
    pbadge(f, "GRAND REOPENING!", W / 2, 200, t, wt(S, "i16", "Grand"), 84, (236, 72, 153), rot=-3)
    if t > t17:
        darken(f, 0.25)
        paste(f, text_fit("A STORE IS NOTHING", 110, 1500), W / 2, 420, scale=pop(t, wt(S, "i17", "nothing")))
        paste(f, text_fit("WITHOUT ITS NEIGHBORS", 120, 1600, fill=GOLD), W / 2, 570, scale=pop(t, wt(S, "i17", "neighbors")))
        hearts(f, W / 2, 780, t, wt(S, "i17", "neighbors"), 5)
    else:
        confetti(f, t, 60)
    return f, CAP


# ================================================================== problem 5: inspector
def sh_inspector(t, S, fi):
    f = bg("shop")
    t2, t3 = ls(S, "j2"), ls(S, "j3")
    ix = lerp(2050, 1250, ease_out(prog(t, wt(S, "j1", "walked") - 0.3, wt(S, "j1", "walked") + 0.7)))
    ii = person(f, INSP, ix, FEET + 40, 0.6, face="flat", aL=110, aR=8)
    paste(f, clipboard(), ii["handL"][0] - 20, ii["handL"][1] - 40, scale=0.6)
    person(f, MIA, 620, FEET + 40, 0.56, face="shock" if t > t2 else "smile", aL=8, aR=8)
    pbadge(f, "HEALTH INSPECTOR", ix, 270, t, wt(S, "j2", "inspector"), 54, (100, 116, 139), until=t3)
    if t > t3:
        darken(f, 0.2)
        ptext(f, "ONE PROBLEM = CLOSED!", W / 2, 230, t, wt(S, "j3", "close"), 100, RED, wob=0.04, maxw=1600)
        ox, oy = shake_off(t, wt(S, "j3", "close"), 10)
        return post(f, 1.0, W / 2, H / 2, ox, oy), CAP
    return f, CAP


def sh_check(t, S, fi):
    f = bg("shop")
    items = [("j4", "floors", "CLEAN!"), ("j5", "fridge", "COLD!"), ("j6", "fruit", "FRESH!")]
    k = 0
    for i, (lid, w_, _) in enumerate(items):
        if t > ls(S, lid) - 0.1:
            k = i
    xs = (600, 1000, 1400)
    ix = lerp(xs[max(0, k - 1)] if t < ls(S, items[k][0]) + 0.4 else xs[k], xs[k], ease_out(prog(t, ls(S, items[k][0]), ls(S, items[k][0]) + 0.4)))
    if k == 1:
        paste(f, freezer(), 1000, FEET + 20, anchor="b", scale=0.7)
    if k == 2:
        paste(f, crate("tomato"), 1500, FEET + 30, anchor="b", scale=0.7)
        paste(f, basket(), 1300, FEET + 30, anchor="b", scale=0.6)
    ii = person(f, INSP, ix, FEET + 40, 0.6, face="flat", aL=110, aR=60 if k == 0 else 120)
    paste(f, clipboard(), ii["handL"][0] - 20, ii["handL"][1] - 40, scale=0.6)
    if k == 0:
        for j in range(5):
            sparkle(f, 300 + j * 300, FEET + 60, 40 * abs(math.sin(t * 6 + j)))
    person(f, MIA, 200, FEET + 40, 0.5, face="flat", acc=("blush", "tear"), aL=150, aR=150)
    for i, (lid, w_, lab) in enumerate(items):
        if t > wt(S, lid, lab.rstrip("!").capitalize()):
            paste(f, badge("✓ " + lab if False else lab, 60, bg=(34, 197, 94)), 560 + i * 400, 200, scale=pop(t, wt(S, lid, lab.rstrip("!").capitalize())))
    return f, CAP


def sh_mouse(t, S, fi):
    f = bg("shop")
    t8 = ls(S, "j8")
    t9 = ls(S, "j9")
    ii = person(f, INSP, 1250, FEET + 40, 0.6, face="flat" if t < t8 else "shock", aL=110, aR=8 if t < t9 else 150)
    paste(f, clipboard(), ii["handL"][0] - 20, ii["handL"][1] - 40, scale=0.6)
    person(f, MIA, 620, FEET + 40, 0.56, face="smile" if t < t8 else "shock", aL=8 if t < t8 else 150, aR=8 if t < t8 else 150)
    t_t = wt(S, "j7", "tiny")
    if t > t_t:
        x = lerp(-200, W + 200, prog(t, t_t, t_t + 2.6))
        paste(f, robot_mouse(), x, FEET + 60, anchor="b", scale=0.6)
        speed_lines(f, x - 60, FEET + 20, 60, -1, t, (255, 255, 255), 5)
    ptext(f, "A MOUSE!", W / 2, 230, t, t8, 180, RED, rot=-5, wob=0.06)
    if t > t9:
        darken(f, 0.3 * prog(t, t9, t9 + 0.5))
        paste(f, text("!!!", 150, fill=GOLD), 620, 330, scale=pop(t, wt(S, "j9", "heart")))
    ox, oy = shake_off(t, t8, 16)
    return post(f, 1.0, W / 2, H / 2, ox, oy), CAP


def sh_robot(t, S, fi):
    f = bg("shop")
    t_w = wt(S, "j10", "wait")
    t_toy = wt(S, "j10", "toy")
    t11 = ls(S, "j11")
    if t < t11 - 0.1:
        paste(f, robot_mouse(), 960, FEET + 40, anchor="b", scale=1.6 * (1 + 0.03 * math.sin(t * 20)))
        if t > t_toy:
            pbadge(f, "TOY ROBOT MOUSE!", 960, 260, t, t_toy, 80, (59, 130, 246))
            person(f, SAM, 1500, FEET + 40, 0.56, face="grin", acc=("cap", "blush"), aL=150, aR=8)
            paste(f, _big("candy").resize((1, 1)), 0, 0)
        ptext(f, "WAIT...", W / 2, 140, t, t_w, 110, (255, 255, 255), until=t_toy)
        return f, CAP
    ii = person(f, INSP, 1000, FEET + 40, 0.6, face="laugh", aL=wave(t, 14, 120), aR=wave(t, 14, 120), rot=5 * math.sin(t * 10))
    u = prog(t, wt(S, "j11", "dropped"), wt(S, "j11", "dropped") + 0.6)
    paste(f, clipboard(), 1150 + 100 * u, lerp(500, FEET, u), scale=0.6, rot=200 * u)
    ptext(f, "HAHAHA!", 1000, 230, t, wt(S, "j11", "laughed"), 140, GOLD, wob=0.05)
    person(f, MIA, 520, FEET + 40, 0.56, face="laugh", aL=wave(t, 9), aR=8)
    flash(f, 1 - prog(t, t11 - 0.1, t11 + 0.1))
    return f, CAP


def sh_score(t, S, fi):
    t13 = ls(S, "j13")
    if t < t13 - 0.1:
        f = bg("gold")
        draw_rays(f, t, W / 2, 540, speed=12, alpha=80)
        paste(f, text_fit("PERFECT SCORE!", 170, 1600, fill=(255, 255, 255)), W / 2, 330, scale=pop(t, wt(S, "j12", "Perfect")) * (1 + 0.03 * math.sin(t * 8)))
        paste(f, badge("100 / 100", 110, bg=(34, 197, 94)), W / 2, 560, scale=pop(t, wt(S, "j12", "score")))
        paste(f, badge("CLEANEST SHOP IN TOWN", 64, bg=(236, 72, 153)), W / 2, 760, scale=pop(t, wt(S, "j12", "cleanest")))
        confetti(f, t, 60)
        return f, CAP
    f = bg("shop")
    ii = person(f, INSP, 1000, FEET + 40, 0.6, face="grin", aL=8, aR=110, legs=walk(t, 7, 12))
    paste(f, veg("cheese").resize((110, 110)), ii["handR"][0], ii["handR"][1] - 30)
    person(f, MIA, 520, FEET + 40, 0.56, face="laugh", aL=wave(t, 9), aR=8)
    float_text(f, "+$10", 1000, 300, t, wt(S, "j13", "cheese"))
    return f, CAP


# ================================================================== problem 6: lost boy
def sh_lost(t, S, fi):
    f = bg("mart_inside" if False else "shop")
    t2, t3 = ls(S, "l2"), ls(S, "l3")
    for i in range(6):
        x = (t * 160 + i * 380) % (W + 300) - 150
        if 700 < x < 1220:
            continue
        person(f, crowd(i), x, FEET + 20, 0.42, face="smile", aL=walk(t + i) + 10, aR=-walk(t + i) + 10, legs=walk(t + i))
    pbadge(f, "SATURDAY", 960, 140, t, wt(S, "l1", "Saturday"), 60, (59, 130, 246), until=t2)
    pbadge(f, "AISLE 3", 960, 220, t, wt(S, "l1", "aisle"), 60, (236, 72, 153), until=t2)
    if t > wt(S, "l1", "crying") - 0.1:
        mx = person(f, MAX, 960, FEET + 90, 0.46, face="sad", acc=("tear",), aL=60, aR=8)
        paste(f, teddy(), mx["handL"][0], mx["handL"][1] + 10, scale=0.55)
        for k in range(2):
            ptext(f, "SNIFF", 820 + k * 260, 460 - k * 30, t, wt(S, "l1", "crying") + 0.3 * k, 60, (147, 197, 253), until=t3)
    if t > t3:
        say(f, "I LOST MY MOMMY!", 960, 470, t, t3, 50)
    return f, CAP


def sh_mic(t, S, fi):
    t5, t6 = ls(S, "l5"), ls(S, "l6")
    f = bg("shop")
    for i in range(8):
        person(f, crowd(i), (120, 300, 480, 1420, 1580, 1740, 1880, 40)[i], FEET + 40 - (i % 2) * 10, 0.42, face="smile" if t < t6 else "shock", aL=8, aR=8)
    mx = person(f, MAX, 760, FEET + 80, 0.4, face="sad" if t < t5 else "smile", acc=("tear",) if t < t5 else (), aL=60, aR=60 if t > wt(S, "l5", "cookie") else 8)
    paste(f, teddy(), mx["handL"][0], mx["handL"][1] + 10, scale=0.55)
    if t > wt(S, "l5", "cookie"):
        paste(f, veg("bread").resize((70, 70)), mx["handR"][0], mx["handR"][1] - 10)
    mi = person(f, MIA, 1100, FEET + 40, 0.56, face="smile" if t < t6 else "grin", aL=8, aR=130 if t > wt(S, "l5", "microphone") else 60)
    if t > wt(S, "l5", "microphone"):
        paste(f, microphone(), mi["handR"][0], mi["handR"][1] - 40, scale=0.5)
    ptext(f, "WHERE IS HIS MOM?", W / 2, 230, t, wt(S, "l4", "Where"), 90, (255, 255, 255), until=t5)
    if t > t6:
        paste(f, badge("ATTENTION SHOPPERS!", 70, bg=(234, 88, 12)), W / 2, 200, scale=pop(t, wt(S, "l6", "Attention")) * (1 + 0.03 * math.sin(t * 12)))
        for k in range(3):
            r = 60 + ((t * 200 + k * 60) % 180)
            ImageDraw.Draw(f).arc((mi["handR"][0] + 40 - r, mi["handR"][1] - 60 - r, mi["handR"][0] + 40 + r, mi["handR"][1] - 60 + r), -50, 50, fill=(255, 255, 255, 255), width=6)
    return f, CAP


def sh_found(t, S, fi):
    t8, t9, t10 = ls(S, "l8"), ls(S, "l9"), ls(S, "l10")
    f = bg("shop")
    for i in range(6):
        person(f, crowd(i), 150 + i * 300 + (100 if i >= 3 else 0), FEET + 60, 0.44, face="laugh" if t > t9 else "smile", aL=wave(t + i, 10, 140) if t > t9 else 8, aR=8)
    momx = lerp(2050, 1080, ease_out(prog(t, wt(S, "l7", "lady") - 0.2, wt(S, "l7", "running") + 0.5)))
    hug = t > t9
    person(f, MOM, momx, FEET + 50, 0.56, face="laugh" if t > t8 else "shock", aL=150 if not hug else 60, aR=150 if not hug else 60, legs=walk(t, 14, 25) if momx > 1090 else 0)
    mx = person(f, MAX, 940 if hug else 860, FEET + 80, 0.4, face="laugh" if t > t8 else "sad", aL=150 if t > t8 else 60, aR=60)
    paste(f, teddy(), mx["handR"][0], mx["handR"][1] + 10, scale=0.55)
    ptext(f, "10 SECONDS LATER...", W / 2, 140, t, wt(S, "l7", "Ten"), 80, (255, 255, 255), until=t8)
    say(f, "MAX! THERE YOU ARE!", momx, 380, t, t8, 50, until=t10)
    if hug:
        hearts(f, 1000, 520, t, t9, 5)
        ptext(f, "CLAP CLAP CLAP!", W / 2, 180, t, wt(S, "l9", "clapped"), 90, GOLD, until=t10)
    if t > t10:
        pbadge(f, "MORE CUSTOMERS THAN EVER!", W / 2, 200, t, wt(S, "l10", "More"), 70, (34, 197, 94))
    return f, CAP


# ================================================================== problem 7: festival
def sh_mayor(t, S, fi):
    t2, t3 = ls(S, "k2"), ls(S, "k3")
    f = bg("shop")
    if t < t3 - 0.1:
        mi = person(f, MIA, 620, FEET + 40, 0.58, face="smile" if t < wt(S, "k1", "mayor") else "shock", aL=8, aR=130)
        paste(f, phone(), mi["handR"][0] + 10, mi["handR"][1] - 30, scale=0.6, rot=(8 * math.sin(t * 40) if t < wt(S, "k1", "rang") + 0.8 else 0))
        ptext(f, "RING RING!", 620, 260, t, wt(S, "k1", "rang"), 90, GOLD, until=t2)
        if t > t2 - 0.2:
            d = ImageDraw.Draw(f)
            d.rounded_rectangle((1000, 150, 1800, 700), radius=40, fill=(255, 250, 240, 255), outline=INK, width=8)
            person(f, MAYOR, 1400, 660, 0.55, face="smile", aL=8, aR=110)
            pbadge(f, "THE MAYOR", 1400, 190, t, t2 - 0.2, 50, (30, 41, 59))
            ptext(f, "1,000 PEOPLE?!", 1400, 760, t, wt(S, "k2", "thousand"), 90, GOLD)
        return f, CAP
    f = bg("gold")
    draw_rays(f, t, W / 2, 540, speed=12, alpha=80)
    person(f, MIA, W / 2, FEET + 40, 0.66, face="laugh", aL=wave(t, 10), aR=wave(t, 10, 150, -20))
    ptext(f, "YES!", W / 2, 230, t, wt(S, "k3", "Yes"), 220, (255, 255, 255), wob=0.05)
    flash(f, 1 - prog(t, t3 - 0.1, t3 + 0.1))
    return f, CAP


def sh_pack(t, S, fi):
    t5, t6, t7 = ls(S, "k5"), ls(S, "k6"), ls(S, "k7")
    if t < t5 - 0.1:
        f = bg("shop")
        darken(f, 0.35, (10, 15, 50))
        n = int(prog(t, 0.2, t5) * 30)
        for k in range(n):
            kind = ("sandwich", "juice", "tomato")[k % 3]
            paste(f, veg(kind).resize((80, 80)), 300 + (k % 15) * 90, 560 - (k // 15) * 90)
        person(f, MIA, 700, FEET + 40, 0.56, face="grin", aL=wave(t, 14, 110, 30), aR=wave(t, 14, 110, -30))
        person(f, SAM, 1250, FEET + 40, 0.56, face="grin", aL=wave(t, 14, 110, -30), aR=wave(t, 14, 110, 30))
        clock_badge(f, "ALL NIGHT!", 1600, 160, pop(t, wt(S, "k4", "night")))
        return f, CAP
    f = bg("street_dawn")
    paste(f, van(False), 900, FEET + 30, anchor="b", scale=0.9, rot=(1.5 * math.sin(t * 40) if t6 < t < t7 else 0))
    person(f, MIA, 1500, FEET + 20, 0.55, face="shock", aL=150, aR=150)
    clock_badge(f, "5:00 AM", 1700, 210)
    for k in range(3):
        ptext(f, "CLICK.", 600 + k * 300, 300, t, wt(S, "k6", "Click", k), 90, (255, 255, 255), until=t7)
    if t > t6:
        pbadge(f, "DEAD BATTERY!", 900, 470, t, wt(S, "k6", "Dead"), 64, (239, 68, 68), until=t7)
    if t > t7:
        clock_badge(f, "FESTIVAL IN 1:00:00", W / 2, 330, pop(t, wt(S, "k7", "hour")), (239, 68, 68))
        ptext(f, "STUCK!", 900, 520, t, wt(S, "k7", "stuck"), 140, RED, rot=-5, wob=0.05)
    flash(f, 1 - prog(t, t5 - 0.1, t5 + 0.1))
    return f, CAP


def sh_grumtruck(t, S, fi):
    t9, t10 = ls(S, "k9"), ls(S, "k10")
    if t < t10 - 0.1:
        f = bg("street_dawn")
        paste(f, van(False), 450, FEET + 30, anchor="b", scale=0.7)
        tx = lerp(2400, 1350, ease_out(prog(t, wt(S, "k8", "truck") - 0.3, wt(S, "k8", "truck") + 0.9)))
        paste(f, grumble_truck(), tx, FEET + 30, anchor="b", scale=0.75)
        person(f, MIA, 900, FEET + 20, 0.52, face="shock", aL=8, aR=8)
        if t > wt(S, "k8", "Grumble"):
            person(f, GRUM, 1350, FEET + 20, 0.56, face="grin", aL=8, aR=wave(t, 6, 130))
            ptext(f, "MR. GRUMBLE?!", 1000, 200, t, wt(S, "k8", "Grumble"), 110, GOLD, until=t9)
        say(f, "HOP IN, KID!", 1350, 380, t, wt(S, "k9", "Hop"), 52)
        return f, CAP
    f = bg("street")
    off = (t * 900) % 400
    d = ImageDraw.Draw(f)
    for x in range(-400, W + 400, 400):
        d.rectangle((x - off, FEET + 50, x - off + 200, FEET + 65), fill=(255, 255, 255, 255))
    paste(f, grumble_truck(), 960, FEET + 40 + 6 * math.sin(t * 20), anchor="b", scale=0.8)
    speed_lines(f, 500, 700, 200, -1, t, (255, 255, 255), 9)
    clock_badge(f, "JUST IN TIME!", W / 2, 180, pop(t, wt(S, "k10", "time")), (34, 197, 94))
    flash(f, 1 - prog(t, t10 - 0.1, t10 + 0.1))
    return f, CAP


def sh_festival(t, S, fi):
    f = bg("park")
    d = ImageDraw.Draw(f)
    cols = [(239, 68, 68), (59, 130, 246), (34, 197, 94), (250, 204, 21), (168, 85, 247), (236, 72, 153)]
    pts = [(x, 140 + 60 * math.sin(x / W * math.pi)) for x in range(-20, W + 40, 70)]
    d.line(pts, fill=INK, width=4)
    for i, (x, y) in enumerate(pts[:-1]):
        d.polygon([(x + 5, y), (x + 60, y + 4), (x + 32, y + 66)], fill=cols[i % 6] + (255,), outline=INK)
    for i in range(14):
        person(f, crowd(i), 80 + i * 135, FEET + 60 + (i % 2) * 20, 0.38, face="laugh", aL=wave(t + i, 10, 140), aR=wave(t + i, 10, 140, -20))
    t_m = wt(S, "k11", "medal")
    mi = person(f, MIA, 820, FEET - 40, 0.56, face="laugh", aL=8, aR=wave(t, 8))
    person(f, MAYOR, 1150, FEET - 40, 0.56, face="grin", aL=110, aR=8)
    if t > t_m:
        paste(f, medal(), mi["head"][0], mi["head"][1] + 130, scale=0.5 * pop(t, t_m))
    ptext(f, "1,000 HAPPY PEOPLE!", W / 2, 300, t, wt(S, "k11", "happy"), 110, GOLD, until=t_m)
    if t > wt(S, "k11", "paid"):
        float_text(f, "+$5,000", 820, 400, t, wt(S, "k11", "paid"), size=110, dur=1.6)
    confetti(f, t, 70)
    return f, CAP


def sh_friends(t, S, fi):
    t13 = ls(S, "k13")
    f = bg("park")
    person(f, GRUM, 1150, FEET, 0.62, face="smile" if t < t13 else "laugh", aL=8, aR=110 if t > t13 else 8)
    person(f, MIA, 760, FEET, 0.56, face="smile" if t < t13 else "laugh", aL=110 if t > t13 else 8, aR=8)
    say(f, "FRIENDS, NOT RIVALS!", 1150, 330, t, wt(S, "k12", "friends"), 52)
    if t > t13:
        hearts(f, 960, 450, t, wt(S, "k13", "shook"), 4)
        pbadge(f, "HANDSHAKE!", W / 2, 180, t, wt(S, "k13", "hands"), 80, (59, 130, 246))
        for i in range(8):
            person(f, crowd(i), 100 + i * 120 + (1100 if i >= 4 else 0), FEET + 60, 0.4, face="laugh", aL=wave(t + i, 10, 140), aR=8)
    return f, CAP


# ================================================================== finale
def sh_save(t, S, fi):
    t2, t3, t3b = ls(S, "m2"), ls(S, "m3"), ls(S, "m3b")
    if t < t2 - 0.1:
        f = bg("gold")
        draw_rays(f, t, W / 2, 540, speed=12, alpha=80)
        for k in range(10):
            u = ((t * 0.7) + k / 10) % 1
            paste(f, bill(160), 200 + k * 170, 100 + u * 800, rot=40 * math.sin(t + k))
        ptext(f, "$20,000!", W / 2, 460, t, wt(S, "m1", "twenty"), 230, (255, 255, 255), wob=0.04)
        return f, CAP
    if t < t3b - 0.1:
        f = bg("street")
        paste(f, small_shop(), 520, HOR + 40, anchor="b", scale=0.7)
        d = ImageDraw.Draw(f)
        d.rectangle((900, 230, 1700, HOR + 40), fill=(160, 160, 170, 255), outline=INK, width=7)
        for r in range(3):
            for c in range(5):
                d.rectangle((960 + c * 150, 290 + r * 130, 1060 + c * 150, 370 + r * 130), fill=(100, 110, 120, 255), outline=INK, width=5)
        if t > t3:
            paste(f, badge("SOLD!", 80, bg=(239, 68, 68)), 1300, 200, scale=pop(t, wt(S, "m3", "bought")), rot=-6)
        person(f, MIA, 780, FEET + 20, 0.55, face="grin" if t > t3 else "smile", aL=8, aR=150 if t > t3 else 8)
        ptext(f, "THE BIGGEST DECISION...", W / 2, 120, t, wt(S, "m2", "biggest"), 80, GOLD, until=t3)
        return f, CAP
    f = bg("street")
    d = ImageDraw.Draw(f)
    p = prog(t, t3b, S["dur"])
    d.rectangle((300, 230, 1620, HOR + 40), fill=lerpc((160, 160, 170), (255, 250, 240), p) + (255,), outline=INK, width=8)
    for x in range(300, 1640, 180):
        d.rectangle((x, 200, x + 20, HOR + 40), fill=(250, 140, 40, 255), outline=INK, width=4)
    for k, (w_, lab) in enumerate((("Hammers", "BANG!"), ("saws", "BZZZ!"), ("paint", "SPLAT!"))):
        ptext(f, lab, 500 + k * 450, 330 + 40 * (k % 2), t, wt(S, "m3b", w_), 110, GOLD, rot=-8 + 8 * k)
    for i, who in enumerate((SAM, JOE, LEE)):
        person(f, who, 500 + i * 450, FEET + 20, 0.5, face="laugh", aL=wave(t + i, 16, 130, 30), aR=8)
    flash(f, 1 - prog(t, t3b - 0.1, t3b + 0.1))
    return f, CAP


def sh_countdown(t, S, fi):
    t5, t6 = ls(S, "m5"), ls(S, "m6")
    f = bg("street")
    paste(f, supermarket(ribbon=t < t6 + 0.3), W / 2, HOR + 60, anchor="b", scale=0.9)
    for i in range(16):
        person(f, crowd(i), 60 + i * 120, FEET + 90 + (i % 2) * 20, 0.36, face="laugh" if t > t6 else "smile", aL=wave(t + i, 10, 140) if t > t6 else 8, aR=8)
    for who, x in ((ROSE, 520), (JOE, 1400), (SAM, 1560), (GRUM, 380)):
        person(f, who, x, FEET + 20, 0.48, face="laugh" if t > t6 else "smile", aL=wave(t, 9, 140) if t > t6 else 8, aR=8)
    person(f, MIA, W / 2, FEET + 20, 0.56, face="laugh" if t > t6 else "grin", aL=8, aR=110)
    if t5 < t < t6:
        for k, w_ in enumerate(("Three", "Two", "One")):
            tk = wt(S, "m5", w_)
            nk = wt(S, "m5", ("Two", "One", "One")[k]) if k < 2 else t6
            if tk <= t < nk:
                paste(f, text(("3", "2", "1")[k], 320, fill=GOLD), 1720, 400, scale=pop(t, tk))
    if t > t6:
        ptext(f, "SNIP!", 1100, 560, t, t6, 110, (255, 255, 255), until=t6 + 1.0)
        confetti(f, t - t6, 90)
        for k in range(3):
            tk = t6 + 0.4 * k
            u = prog(t, tk, tk + 0.8)
            if 0 < u < 1:
                cx, cy = 500 + k * 450, 150 + 30 * k
                for a in range(12):
                    aa = a * math.pi / 6
                    sparkle(f, cx + 160 * u * math.cos(aa), cy + 160 * u * math.sin(aa), 34 * (1 - u), ((239, 68, 68), (250, 204, 21), (59, 130, 246))[k])
    pbadge(f, "THE WHOLE TOWN!", W / 2, 120, t, wt(S, "m4", "town"), 64, (236, 72, 153), until=t5)
    return f, CAP


def sh_inside(t, S, fi):
    t8, t8b = ls(S, "m8"), ls(S, "m8b")
    f = bg("mart_inside")
    if t < t8 - 0.1:
        labels = [("aisles", "10 AISLES"), ("carts", "SHINY CARTS"), ("bakery", "BAKERY"), ("freezer", "NEVER BREAKS!")]
        for k, (w_, lab) in enumerate(labels):
            pbadge(f, lab, 360 + k * 400, 230 + 40 * (k % 2), t, wt(S, "m7", w_), 56, ((59, 130, 246), (34, 197, 94), (249, 115, 22), (236, 72, 153))[k])
        x = lerp(200, 1500, prog(t, 0, t8))
        paste(f, cart(), x + 200, FEET + 40, anchor="b", scale=0.8)
        person(f, MIA, x, FEET + 40, 0.56, face="laugh", aL=110, aR=110, legs=walk(t, 8, 18))
        return f, CAP
    if t < t8b - 0.1:
        for i in range(10):
            x = (t * 200 + i * 230) % (W + 300) - 150
            paste(f, cart(), x + 120, FEET + 60, anchor="b", scale=0.55)
            person(f, crowd(i), x, FEET + 60, 0.46, face="laugh", aL=100, aR=100, legs=walk(t + i))
        ptext(f, "+$5,000 ON DAY ONE!", W / 2, 300, t, wt(S, "m8", "five"), 120, GOLD, wob=0.04, maxw=1600)
        flash(f, 1 - prog(t, t8 - 0.1, t8 + 0.1))
        return f, CAP
    person(f, GRUM, 400, FEET + 40, 0.56, face="laugh", aL=110, aR=8)
    paste(f, cart(), 620, FEET + 40, anchor="b", scale=0.7)
    person(f, ROSE, 900, FEET + 40, 0.52, face="laugh", aL=110, aR=110)
    pbadge(f, "FIRST CART!", 900, 330, t, wt(S, "m8b", "first"), 54, (168, 85, 247))
    can = veg("can").resize((60, 60))
    built = int(prog(t, wt(S, "m8b", "Sam"), S["dur"]) * 12) + 1
    for r in range(min(12, built)):
        for c in range(12 - r):
            paste(f, can, 1550 + (c - (11 - r) / 2) * 56, FEET + 20 - r * 54)
    person(f, SAM, 1250, FEET + 40, 0.52, face="laugh", aL=150, aR=8)
    pbadge(f, "BIGGEST CAN TOWER EVER!", 1500, 210, t, wt(S, "m8b", "biggest"), 50, (239, 68, 68))
    flash(f, 1 - prog(t, t8b - 0.1, t8b + 0.1))
    return f, CAP


def sh_final(t, S, fi):
    t10 = ls(S, "m10")
    if t < t10 - 0.1:
        f = bg("pink")
        draw_rays(f, t, W / 2, 540, speed=8, alpha=50)
        a = ease_in_out(prog(t, wt(S, "m9", "supermarket") - 0.8, wt(S, "m9", "supermarket") + 0.2))
        paste(f, basket(), 480, 520, scale=1.2 * (1 - 0.3 * a))
        paste(f, badge("$0", 90, bg=(239, 68, 68)), 480, 250, scale=pop(t, wt(S, "m9", "zero")))
        ptext(f, "→", W / 2, 520, t, wt(S, "m9", "to"), 200)
        paste(f, supermarket(False), 1400, 560, scale=0.5 * pop(t, wt(S, "m9", "supermarket") - 0.1))
        return f, CAP
    f = bg("garden")
    paste(f, apple_tree(), 1300, FEET + 10, anchor="b", scale=1.05)
    mi = person(f, MIA, 700, FEET, 0.6, face="smile", aL=8, aR=110)
    paste(f, apple(50), mi["handR"][0], mi["handR"][1] - 40, scale=1 + 0.05 * math.sin(t * 6))
    for k in range(6):
        sparkle(f, mi["handR"][0] + 120 * math.cos(k + t * 2), mi["handR"][1] - 40 + 90 * math.sin(k * 2 + t * 3), 26 * abs(math.sin(t * 4 + k)))
    ptext(f, "IT STARTED WITH ONE APPLE", W / 2, 200, t, wt(S, "m10", "one"), 100, GOLD, maxw=1600)
    flash(f, 1 - prog(t, t10 - 0.1, t10 + 0.1))
    return f, CAP


def sh_outro(t, S, fi):
    f = bg("mart_inside")
    person(f, MIA, 760, FEET + 40, 0.58, face="grin", aL=8, aR=wave(t, 8))
    person(f, SAM, 1160, FEET + 40, 0.56, face="grin", aL=wave(t, 8, 150, -20), aR=8)
    paste(f, text_fit("WHAT WOULD YOU SELL?", 130, 1600, fill=GOLD), W / 2, 230, scale=pop(t, wt(S, "m11", "sell")) * (1 + 0.03 * math.sin(t * 8)))
    cb = pop(t, wt(S, "m11", "comments"))
    if cb:
        paste(f, badge("TELL ME IN THE COMMENTS!", 70, bg=(236, 72, 153)), W / 2, 400, scale=cb)
    return f, CAP


def sh_end(t, S, fi):
    f = bg("gold")
    draw_rays(f, t, W / 2, 540, speed=14, alpha=80)
    person(f, MIA, 330, FEET + 60, 0.62, face="grin", aL=8, aR=wave(t, 10))
    person(f, SAM, 1590, FEET + 60, 0.6, face="grin", aL=wave(t, 10), aR=8)
    t_s = wt(S, "m12", "Subscribe")
    paste(f, sub_button(), W / 2, 380, scale=1.2 * pop(t, t_s - 0.1) * (1 + 0.04 * math.sin(t * 7)))
    pb = pop(t, t_s + 0.4)
    if pb:
        paste(f, bell(), W / 2 + 460, 360, scale=pb, rot=18 * math.sin(t * 18))
    paste(f, text_fit("MORE STORIES SOON!", 110, 1200), W / 2, 600, scale=pop(t, wt(S, "m12", "stories")))
    if t > t_s:
        confetti(f, t - t_s, 60)
    return f, CAP


# ------------------------------------------------------------------ days + HUD
DAY = {}
for nm, d in (("pick", 1), ("walkpark", 1), ("park", 1), ("rush", 1), ("sunset", 1), ("farm", 2), ("trade", 2), ("overflow", 9),
              ("alley", 10), ("dusty", 10), ("clean", 10), ("sign", 10), ("opening", 11), ("nobody", 11), ("steps", 11),
              ("samidea", 11), ("arrow", 11), ("follow", 11), ("growth", 20), ("register", 20), ("cans", 25), ("chase", 25),
              ("icecream", 30), ("hot", 32), ("melt", 32), ("shakeidea", 32), ("shakes", 32), ("fixed", 33), ("dozer", 40),
              ("grumble", 40), ("megaopen", 41), ("rose", 49), ("kind", 49), ("deliver", 50), ("fresh", 52), ("worried", 55),
              ("storm", 60), ("leak", 61), ("ruined", 61), ("knock", 61), ("repair", 62), ("reopen", 64), ("inspector", 90),
              ("check", 90), ("mouse", 90), ("robot", 90), ("score", 90), ("lost", 95), ("mic", 95), ("found", 95),
              ("mayor", 100), ("pack", 101), ("grumtruck", 101), ("festival", 101), ("friends", 101), ("save", "MONTHS LATER"),
              ("countdown", 150), ("inside", 150)):
    DAY[nm] = d
NO_HUD = {"hook", "laugh", "tree", "final", "outro", "end", "grow", "empty"} | set(CHAPTERS)


def _wrap(name):
    fn = sh_chapter if name in CHAPTERS else globals()["sh_" + name]

    def gfn(t, S, fi):
        f, y = fn(t, S, fi)
        if name not in NO_HUD and name not in ("kind", "shakeidea", "score", "mayor", "save") or name in ("grow", "empty"):
            hud(f, S, t, DAY.get(name) if name not in ("grow", "empty") else None)
        elif name in ("kind", "shakeidea", "score", "mayor", "save") and DAY.get(name):
            hud(f, S, t, DAY.get(name))
        return f, y
    return gfn


SHOT_FN = {s["name"]: _wrap(s["name"]) for s in SHOTS}
subtitles = kit.subtitles

if __name__ == "__main__":
    for s in SHOTS:
        print(s["name"], round(s["start"], 1), round(s["dur"], 2))
    print("TOTAL", round(TOTAL, 1), "=", int(TOTAL // 60), "min", round(TOTAL % 60), "s")
