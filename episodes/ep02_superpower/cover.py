import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "engine"))
MODELS = os.path.expanduser("~/models")
import math
from shots import *
from PIL import ImageDraw

t = 0.37
cam = Cam((2, 3.6, 36), (0, 6.2, 0), 52)
sc = Scene(cam)
world(sc, obby=False, tower=False, pads=False)
gs = 1.9
ni = person(sc, "noob", (0, 0.6, 0), s=gs, expr="determined", cape=(239, 68, 68), armL=(0.0, -2.35), armR=(0.0, -2.35), ground=0.0)
sc_aura(sc, ni["chest"], 4.6 * gs, None, t, rainbow=True)
kids = []
for who, x, z in (("zoomy", -5.2, 11), ("blaze", 5.2, 11)):
    kids.append((who, person(sc, who, (x, 0, z), yaw=math.atan2(-x, -z) + math.pi * 0.0 - (0.5 if x < 0 else -0.5), expr="shock", armL=(0.4, 0.5), armR=(0.4, 0.5))))
f = finish(sc, "epic_rays")
for h in ("handL", "handR"):
    hs = cam.screen(ni[h])
    if hs:
        fire(f, hs[0], hs[1], cam.px_per_unit(hs[2]) * 1.2 * gs, t, seed=len(h))
s = cam.screen(ni["chest"])
k = cam.px_per_unit(s[2])
for j in range(2):
    lightning(f, s[0] + k * (j - 0.5) * 4.4 * gs, s[1] - k * 3.8 * gs, s[0] + k * (j - 0.5) * 2.8 * gs, s[1] - k * 0.6 * gs, t, seed=j, w=7)
for who, inf in kids:
    ss = cam.screen(inf["top"] + np.array([0, 1.4, 0]))
    bubble_at(f, "WHAT?!" if who == "zoomy" else "NO WAY", min(890, max(190, ss[0])), ss[1], 1.15, 50)
for i in range(8):
    sparkle(f, 540 + 430 * math.cos(i * 0.8), 1000 + 420 * math.sin(i * 1.3), 26 + 10 * (i % 3))
paste(f, text_fit("NOOB GOT", 150, 1000), 540, 330)
paste(f, text_fit("EVERY POWER?!", 170, 1040, fill=(250, 204, 21)), 540, 500)
paste(f, toast("POWER:", "ALL OF THEM", (202, 138, 4)), 540, 1600, scale=1.1)
f.convert("RGB").save("out/Thumbnail Superpower.jpg", quality=93)
# grid preview crops
im = Image.open("out/Thumbnail Superpower.jpg")
im.crop((0, 240, 1080, 1680)).resize((540, 720)).save("out/thumb_grid_check.jpg", quality=85)
print("ok")
