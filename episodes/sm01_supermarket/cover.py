from scene import *

f = bg("street")
draw_rays(f, 0.5, 1350, 500, speed=0, col=(255, 240, 180), alpha=60)
paste(f, supermarket(False), 1350, HOR + 80, anchor="b", scale=0.72)
for k in range(8):
    sparkle(f, 1350 + 560 * math.cos(k * 0.8), 420 + 260 * math.sin(k * 1.3), 40, [(239, 68, 68), (250, 204, 21), (59, 130, 246), (34, 197, 94), (236, 72, 153), (168, 85, 247)][k % 6])
paste(f, basket(), 330, FEET + 40, anchor="b", scale=1.0)
mi = person(f, MIA, 560, FEET + 60, 0.75, face="laugh", aL=8, aR=150)
paste(f, badge("$0", 150, bg=(239, 68, 68)), 330, 420, rot=-8)
paste(f, text("→", 260, fill=(255, 255, 255)), 820, 520)
paste(f, text_fit("I BUILT A SUPERMARKET", 150, 1800, fill=(255, 255, 255)), W / 2, 110)
paste(f, text_fit("FROM $0!", 190, 1000, fill=GOLD), 1350, 900, rot=-3)
f.convert("RGB").save(HERE + "/../../covers/sm01_supermarket.jpg", quality=92)
print("ok")
