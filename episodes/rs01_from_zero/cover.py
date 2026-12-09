import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "engine"))
import math
from shots import *

t = 0.4
f = frame_of("gold")
draw_rays(f, t, 540, 1150, speed=10, alpha=90)
paste(f, mega_truck(), 820, 1560, anchor="b", scale=0.7, alpha=0.95)
person(f, HERO, 430, 1800, 1.15, face="laugh", aL=150, aR=150)
paste(f, stack(6, 220), 760, 1820, anchor="b", scale=1.15)
for k in range(8):
    sparkle(f, 540 + 460 * math.cos(k * 0.8), 1200 + 420 * math.sin(k * 1.3), 26 + 10 * (k % 3))
paste(f, text_fit("I STARTED A", 140, 1000), 540, 300)
paste(f, text_fit("RESTAURANT", 200, 1040, fill=GOLD), 540, 480)
paste(f, text_fit("WITH $0!", 240, 1040, fill=(239, 68, 68)), 540, 700, rot=-4)
paste(f, badge("PART 1  ·  YOU VOTE!", 64, bg=(37, 99, 235)), 540, 900)
f.convert("RGB").save(os.path.join(HERE, "..", "..", "covers", "rs01_from_zero.jpg"), quality=92)
print("ok")
