import sys, json
sys.path.insert(0, "/home/claude/repo/engine")
import soundfile as sf
from voice import timed_line
from lines import LINES, LAUGHS, NARR

d, tim = {}, {}
for lid, text in LINES.items():
    a, sr, words = timed_line(text, NARR, 1.05)
    sf.write(f"/home/claude/short/vo/{lid}.wav", a, sr)
    d[lid] = len(a) / sr
    tim[lid] = words
    print(lid, round(d[lid], 2), " ".join(f"{w}@{s:.2f}" for w, s, e in words))
for lid, (text, v) in LAUGHS.items():
    a, sr, _ = timed_line(text, v, 1.1)
    sf.write(f"/home/claude/short/vo/{lid}.wav", a, sr)
    d[lid] = len(a) / sr
json.dump(d, open("/home/claude/short/vo/durations.json", "w"), indent=1)
json.dump(tim, open("/home/claude/short/vo/timing.json", "w"), indent=1)
