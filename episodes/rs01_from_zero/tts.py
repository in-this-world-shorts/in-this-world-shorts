import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "engine"))
MODELS = os.path.expanduser("~/models")
import json, soundfile as sf
from kokoro_onnx import Kokoro
from lines import LINES, NARR, SPEED, VOICES
k = Kokoro(MODELS + "/kokoro-dur.onnx", MODELS + "/voices-v1.0.bin")
out = {}
for lid, text in LINES.items():
    v, spd = VOICES.get(lid, (NARR, SPEED))
    a, sr, sp = k.create_timed(text, voice=v, speed=spd)
    sf.write(HERE + f"/vo/{lid}.wav", a, sr)
    # group phonemes into words
    groups, cur = [], []
    for p in sp:
        if p.phoneme == " ":
            if cur: groups.append(cur); cur = []
        else:
            cur.append(p)
    if cur: groups.append(cur)
    puncts = set(".,!?;:…—\"'")
    words = [g for g in groups if any(p.phoneme not in puncts for p in g)]
    tw = text.split()
    times = [(min(p.start for p in g if p.phoneme not in puncts), max(p.end for p in g if p.phoneme not in puncts)) for g in words]
    ok = len(times) == len(tw)
    print(lid, round(len(a)/sr, 2), len(tw), len(times), "OK" if ok else "MISMATCH", ["".join(p.phoneme for p in g) for g in words] if not ok else "")
    out[lid] = dict(dur=len(a)/sr, words=[(w, s, e) for w, (s, e) in zip(tw, times)] if ok else None)
json.dump(out, open(HERE + "/vo/timing.json", "w"), indent=1)
