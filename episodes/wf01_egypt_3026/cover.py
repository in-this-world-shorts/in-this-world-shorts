import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from shots import *
import shots
shots.label = lambda *a, **k: None
S = {s["name"]: s for s in SHOTS}["reveal"]
f, _ = sh_reveal(wt(S, "W7", "carrying"), S, 0)
f = f.copy()
d = ImageDraw.Draw(f)
f2 = Image.new("RGBA", f.size)
f2.alpha_composite(f)
paste(f2, text_fit("WHAT IF EGYPT", 150, 1000), 540, 320)
paste(f2, text_fit("NEVER ENDED?", 170, 1020, fill=GOLD), 540, 490)
paste(f2, text("YEAR 3026", 165, fill=(110, 235, 255)), 540, 1565, rot=-3)
f2.convert("RGB").save(os.path.join(HERE, "..", "..", "covers", "wf01_egypt_3026.jpg"), quality=92)
print("cover ok")
