import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "engine"))
from shots import *

t = 0.4
cy = 6.0
cam = Cam((5, cy + 1.0, 19), (0, cy + 1.4, -1), 58)
sc = Scene(cam)
world(sc, obby=False, tower=False, pads=False)
ni = person(sc, "noob", (0, cy, 0), yaw=0.0, lean=0.9, expr="laugh", armL=(2.85, 0.15), armR=(2.85, 0.15), cape=(239, 68, 68))
kids = []
for i, who in enumerate(KIDS):
    side = -1 if i < 2 else 1
    x = side * (3.0 + 0.6 * (i % 2))
    kids.append((who, person(sc, who, (x, cy + 0.2, (-1.0, -2.6)[i % 2]), yaw=-side * 1.2, s=0.85, expr="laugh", armL=(0.5, 1.2), armR=(0.5, 1.2))))
f = finish(sc, "epic_rays")
s = cam.screen(ni["chest"])
for i in range(10):
    sparkle(f, 540 + 440 * math.cos(i * 0.7), 1150 + 380 * math.sin(i * 1.3), 26 + 10 * (i % 3), RAINBOW[i % 6])
paste(f, text_fit("HE CAN'T FLY...", 140, 1020), 540, 300)
paste(f, text_fit("BUT HE CAN CLIMB!", 150, 1040, fill=(250, 204, 21)), 540, 480)
paste(f, toast("NOOB:", "FLYING!", (202, 138, 4)), 540, 1640, scale=1.1)
for who, inf in kids:
    pass
tag(f, cam, ni, "noob")
f.convert("RGB").save(HERE + "/../../covers/ep04_fly.jpg", quality=92)
print("ok")
