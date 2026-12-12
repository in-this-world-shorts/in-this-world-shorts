import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "engine"))
from shots import *

t = 0.4
cam = Cam((1.5, 5.0, 20), (0.3, 4.4, 0), 54)
sc = Scene(cam)
world(sc, obby=False, tower=False, pads=False)
ni = person(sc, "noob", (-1.2, 0, 1.5), yaw=0.35, expr="laugh", armL=(0, 2.6), armR=(0, 2.6))
ci = animal(sc, "cat", (2.6, 0, 3.0), yaw=-0.5, t=t, expr="happy")
animal(sc, "dog", (-5.0, 0, 3.0), yaw=0.6, t=t, expr="laugh", jump=0.5)
animal(sc, "cow", (6.5, 0, -3.5), yaw=-0.6, t=t, expr="happy")
animal(sc, "horse", (-7.5, 0, -3.5), yaw=0.6, t=t, expr="happy")
for b in range(3):
    bird(sc, (-3 + 3 * b, 9.2 + 0.5 * (b % 2), 0), 0.4 * (b - 1), t + b, col=((59, 130, 246), (250, 204, 21), (239, 68, 68))[b], expr="laugh")
f = finish(sc, "epic_rays")
for i in range(10):
    sparkle(f, 540 + 440 * math.cos(i * 0.7), 1150 + 380 * math.sin(i * 1.3), 26 + 10 * (i % 3), RAINBOW[i % 6])
tag(f, cam, ni, "noob")
s = cam.screen(ci["top"] + np.array([0, 1.4, 0]))
bubble_at(f, "thank you, Noob!", min(820, s[0]), s[1], 1.25, size=50)
paste(f, text_fit("EVERYONE TALKS", 140, 1020), 540, 280)
paste(f, text_fit("TO ANIMALS...", 140, 1020), 540, 440)
paste(f, text_fit("EXCEPT HIM?!", 170, 1040, fill=(250, 204, 21)), 540, 620)
paste(f, toast("THE CAT", "TALKED!", (236, 72, 153)), 540, 1640, scale=1.1)
f.convert("RGB").save(HERE + "/../../covers/ep05_animals.jpg", quality=92)
print("ok")
