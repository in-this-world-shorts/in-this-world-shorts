import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "engine"))
from shots import *

t = 0.37
cam = Cam((1.0, 5.5, 22), (0.5, 5.8, 0), 56)
sc = Scene(cam)
world(sc, obby=False, tower=False, pads=False)
dr = rainbow_drag(sc, (3.4, 0, -2.5), -0.45, 2.0, t, flap=0.55, expr="laugh")
ni = person(sc, "noob", (-3.4, 0, 3), yaw=0.35, s=1.15, expr="laugh", cape=(239, 68, 68), armL=(0, 2.6), armR=(0, 2.6))
sc_aura(sc, dr["chest"], 7.0, None, t, rainbow=True, strength=0.8)
f = finish(sc, "epic_rays")
m = cam.screen(dr["mouth"])
k = cam.px_per_unit(m[2])
fire_blast(f, m[0], m[1], m[0] + k * 6, m[1] - k * 8, t, k * 1.2)
for i in range(8):
    sparkle(f, 540 + 430 * math.cos(i * 0.8), 1100 + 420 * math.sin(i * 1.3), 26 + 10 * (i % 3))
paste(f, text_fit("HIS EGG HATCHED", 130, 1020), 540, 330)
paste(f, text_fit("A RAINBOW DRAGON?!", 150, 1040, fill=(250, 204, 21)), 540, 500)
paste(f, toast("DRAGON:", "LEGENDARY", (202, 138, 4)), 540, 1620, scale=1.1)
tag(f, cam, ni, "noob")
f.convert("RGB").save(HERE + "/../../covers/ep03_dragon.jpg", quality=92)
print("ok")
