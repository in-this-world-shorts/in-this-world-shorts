import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "engine"))
import math
from shots import *

t = 0.4
f = frame_of("gold")
draw_rays(f, t, 540, 1150, speed=10, alpha=90)
paste(f, camp_stove(), 540, 1700, anchor="b", scale=1.1)
fire(f, 470, 1470, 60, t, seed=3)
fire(f, 610, 1470, 60, t, seed=5)
person(f, HERO, 230, 1820, 1.0, face="laugh", aL=150, aR=150)
li = person(f, LEO, 850, 1820, 1.0, face="laugh", aL=8, aR=-110)
for k, (x, y, r) in enumerate(((420, 1150, 30), (560, 1020, -40), (700, 1180, 60))):
    paste(f, pancake(150), x, y, rot=r)
for k in range(8):
    sparkle(f, 540 + 440 * math.cos(k * 0.8), 1050 + 180 * math.sin(k * 1.3), 26 + 10 * (k % 3))
paste(f, badge("LEO", 52, bg=(37, 99, 235)), li["top"][0], li["top"][1] - 50)
paste(f, text_fit("THE POWER", 150, 1000), 540, 290)
paste(f, text_fit("WENT OUT!", 210, 1040, fill=(239, 68, 68)), 540, 480, rot=-4)
paste(f, text_fit("$0 → RESTAURANT", 96, 1000, fill=GOLD), 540, 650)
paste(f, badge("PART 2  ·  YOU VOTED A!", 64, bg=(37, 99, 235)), 540, 800)
f.convert("RGB").save(os.path.join(HERE, "..", "..", "covers", "rs02_helper.jpg"), quality=92)
print("ok")
