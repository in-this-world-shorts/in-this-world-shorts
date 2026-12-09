import json
D = json.load(open("/home/claude/short/vo/durations.json"))
FPS = 30

# each scene: (name, [(item, gap_before)], post_pad)
SPEC = [
    ("intro", [("L0", 0.6)], 1.3),
    ("spawn", [("L1", 0.3), ("L1b", 0.5)], 0.8),
    ("noob", [("L2", 0.9), ("L2b", 0.5)], 0.9),
    ("broke", [("L3", 0.3), ("L3b", 0.4)], 1.2),
    ("burger", [("L4", 0.3), ("L4b", 0.3)], 1.6),
    ("work", [("L5", 0.3), ("L5b", 0.4)], 1.5),
    ("later", [("L6a", 0.3), ("L6", 0.6), ("L6b", 0.15)], 1.3),
    ("rich", [("L7", 0.4), ("L7b", 0.5)], 1.3),
    ("outro", [("L8", 0.3)], 1.7),
]


def build():
    scenes, t0 = [], 0.0
    for name, items, post in SPEC:
        t, lines = 0.0, {}
        for it, gap in items:
            t += gap
            lines[it] = (t, D[it])
            t += D[it]
        dur = round((t + post) * FPS) / FPS
        scenes.append(dict(name=name, start=t0, dur=dur, lines=lines))
        t0 += dur
    return scenes


SCENES = build()
TOTAL = sum(s["dur"] for s in SCENES)

if __name__ == "__main__":
    for s in SCENES:
        print(s["name"], round(s["start"], 2), round(s["dur"], 2), {k: (round(a, 2), round(b, 2)) for k, (a, b) in s["lines"].items()})
    print("TOTAL", round(TOTAL, 2))
