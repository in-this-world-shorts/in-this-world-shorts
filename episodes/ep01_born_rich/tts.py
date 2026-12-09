import json, soundfile as sf
from kokoro_onnx import Kokoro
from lines import LINES, LAUGHS, NARR

k = Kokoro("/home/claude/tts/kokoro-v1.0.int8.onnx", "/home/claude/tts/voices-v1.0.bin")
d = {}
jobs = [(i, t, NARR, 1.08) for i, t in LINES.items()] + [(i, t, v, 1.1) for i, (t, v) in LAUGHS.items()]
for i, t, v, sp in jobs:
    a, sr = k.create(t, voice=v, speed=sp, lang="en-us" if not v.startswith("b") else "en-gb")
    sf.write(f"/home/claude/short/vo/{i}.wav", a, sr)
    d[i] = len(a) / sr
    print(i, round(d[i], 2), t)
json.dump(d, open("/home/claude/short/vo/durations.json", "w"), indent=1)
