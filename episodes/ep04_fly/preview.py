import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "engine"))
MODELS = os.path.expanduser("~/models")
import sys
from shots import SHOTS
from render2 import frame
from PIL import Image
spec = sys.argv[2:]
ims = []
for i in range(0, len(spec), 2):
    S = [s for s in SHOTS if s['name'] == spec[i]][0]
    t = S['dur'] * float(spec[i + 1])
    ims.append(frame(S, t, int(t * 30)).resize((360, 640)))
cols = 6
rows = (len(ims) + cols - 1) // cols
sh = Image.new('RGB', (360 * cols, 640 * rows))
for i, im in enumerate(ims):
    sh.paste(im, (360 * (i % cols), 640 * (i // cols)))
sh.save(sys.argv[1], quality=80)
print('saved', len(ims))
