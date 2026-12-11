import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "engine"))
import math
from shots import *

t = 0.4
f = frame_of("gold")
draw_rays(f, t, 540, 1150, speed=10, alpha=90)
info = person(f, HERO, 380, 1820, 1.0, face="laugh", aL=150, aR=150)
li = person(f, LEO, 820, 1820, 0.95, face="laugh", aL=150, aR=8)
hx = (info["handL"][0] + info["handR"][0]) / 2
hy = min(info["handL"][1], info["handR"][1])
paste(f, trophy(), hx, hy - 200, scale=1.1)
paste(f, flour_bag(), 870, 1020, scale=0.7, rot=25)
for k, (x, y, r) in enumerate(((120, 1060, 30), (640, 960, -40))):
    paste(f, banana(), x, y, rot=r, scale=0.7)
for k in range(8):
    sparkle(f, 540 + 440 * math.cos(k * 0.8), 1100 + 220 * math.sin(k * 1.3), 26 + 10 * (k % 3))
paste(f, badge("LEO", 52, bg=(37, 99, 235)), li["top"][0], li["top"][1] - 50)
paste(f, text_fit("THE FLOUR", 150, 1000), 540, 290)
paste(f, text_fit("FLEW AWAY!", 200, 1040, fill=(239, 68, 68)), 540, 470, rot=-4)
paste(f, text_fit("$0 → RESTAURANT", 96, 1000, fill=GOLD), 540, 640)
paste(f, badge("PART 3  ·  YOU VOTED A + B!", 60, bg=(37, 99, 235)), 540, 790)
f.convert("RGB").save(os.path.join(HERE, "..", "..", "covers", "rs03_festival.jpg"), quality=92)
print("ok")
