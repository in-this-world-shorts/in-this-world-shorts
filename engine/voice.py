"""Narration with exact word timings (full-quality Kokoro model patched to output phoneme durations).

timed_line(text, voice, speed) -> (audio float32, sample_rate, [(word, start_s, end_s), ...])
The voice engine sometimes merges short words ("was the", "at once") into one sound group, or splits one
word into two; words are aligned to sound groups with a small dynamic programme, so every written word
gets its real time (merged words share their group's time by length).
"""
import os, re
from functools import lru_cache

MODELS = os.path.expanduser("~/models")
PUNCT = set(".,!?;:…—\"'()")
STRESS = re.compile(r"[ˈˌː.,!?;:…—\"'()\s]")


@lru_cache(maxsize=1)
def kokoro():
    from kokoro_onnx import Kokoro
    path = MODELS + "/kokoro-dur-fp32.onnx"
    if not os.path.exists(path):
        path = MODELS + "/kokoro-dur.onnx"
    return Kokoro(path, MODELS + "/voices-v1.0.bin")


def _lang(voice):
    return "en-gb" if voice.startswith("b") else "en-us"


def timed_line(text, voice="am_michael", speed=1.0):
    k = kokoro()
    lang = _lang(voice)
    a, sr, sp = k.create_timed(text, voice=voice, speed=speed, lang=lang)
    groups, cur = [], []
    for p in sp:
        if p.phoneme == " ":
            if cur:
                groups.append(cur)
                cur = []
        else:
            cur.append(p)
    if cur:
        groups.append(cur)
    groups = [g for g in groups if any(p.phoneme not in PUNCT for p in g)]
    gt = [(min(p.start for p in g if p.phoneme not in PUNCT), max(p.end for p in g if p.phoneme not in PUNCT)) for g in groups]
    gl = [max(1, len(STRESS.sub("", "".join(p.phoneme for p in g)))) for g in groups]
    words = text.split()
    wl = [max(1, len(STRESS.sub("", k.tokenizer.phonemize(re.sub(r"[^\w'-]", "", w) or w, lang)))) for w in words]
    W, G = len(words), len(groups)
    INF = 1e9
    cost = [[INF] * (G + 1) for _ in range(W + 1)]
    back = [[None] * (G + 1) for _ in range(W + 1)]
    cost[0][0] = 0
    for i in range(W + 1):
        for j in range(G + 1):
            c = cost[i][j]
            if c >= INF:
                continue
            for dw, dg in ((1, 1), (2, 1), (3, 1), (1, 2), (1, 3)):
                ni, nj = i + dw, j + dg
                if ni > W or nj > G:
                    continue
                diff = abs(sum(wl[i:ni]) - sum(gl[j:nj]))
                nc = c + diff + (0 if (dw, dg) == (1, 1) else 2.5)
                if nc < cost[ni][nj]:
                    cost[ni][nj] = nc
                    back[ni][nj] = (i, j)
    if cost[W][G] >= INF:
        raise ValueError("could not align words to sounds: " + text)
    spans, i, j = [], W, G
    while (i, j) != (0, 0):
        pi, pj = back[i][j]
        spans.append((pi, i, pj, j))
        i, j = pi, pj
    spans.reverse()
    out = []
    for wi0, wi1, gj0, gj1 in spans:
        s, e = gt[gj0][0], gt[gj1 - 1][1]
        tot = sum(wl[wi0:wi1])
        t = s
        for w in range(wi0, wi1):
            d = (e - s) * wl[w] / tot
            out.append((words[w], t, t + d))
            t += d
    assert len(out) == W
    return a, sr, out
