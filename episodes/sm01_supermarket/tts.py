import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "engine"))
import numpy as np
import soundfile as sf
from voice import timed_line
from lines import LINES, NARR, SPEED, VOICES

ONLY = set(sys.argv[1:])
out = json.load(open(HERE + "/vo/timing.json")) if ONLY else {}
os.makedirs(HERE + "/vo", exist_ok=True)
for lid, text in LINES.items():
    if ONLY and lid not in ONLY:
        continue
    v, spd = VOICES.get(lid, (NARR, SPEED))
    a, sr, words = timed_line(text, v, spd)
    sf.write(HERE + f"/vo/{lid}.wav", a, sr)
    peak = float(np.abs(a).max())
    tail = float(np.abs(a[-int(0.05 * sr):]).max())
    flag = "CLIP?" if peak > 0.99 else ("CUT?" if tail > 0.08 else "ok")
    out[lid] = dict(dur=len(a) / sr, words=words)
    print(lid, round(len(a) / sr, 2), flag, " ".join(f"{w}@{s:.2f}" for w, s, e in words))
out = {k: out[k] for k in LINES}
json.dump(out, open(HERE + "/vo/timing.json", "w"), indent=1)
