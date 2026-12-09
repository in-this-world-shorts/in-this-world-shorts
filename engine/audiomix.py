"""Clean audio mixing for episodes.

IMPORTANT: Kokoro voice files are 24 kHz. The mix runs at 44.1 kHz. Always load narration and laughs with
load_voice(), which resamples properly (polyphase filter). Putting 24 kHz samples straight into a 44.1 kHz
buffer plays the voice 1.84x too fast and breaks caption sync.
"""
import numpy as np
import soundfile as sf
from math import gcd
from scipy.signal import resample_poly

SR = 44100


def load_voice(path):
    a, sr = sf.read(path, dtype="float64")
    if a.ndim > 1:
        a = a.mean(1)
    return to_sr(a, sr)


def to_sr(a, sr):
    if sr == SR:
        return a
    g = gcd(SR, sr)
    return resample_poly(a, SR // g, sr // g)


def _smooth(x, n):
    k = np.ones(n) / n
    return np.convolve(x, k, mode="same")


def master(voice, bed, duck_db=9.0, bed_gain=0.5, out_peak=0.95):
    """voice: narration bus; bed: music+sfx bus (same length). Voice stays untouched; the bed is ducked under
    speech and peak-limited on its own, so nothing ever distorts the voice."""
    n = max(len(voice), len(bed))
    v = np.zeros(n)
    v[: len(voice)] = voice
    b = np.zeros(n)
    b[: len(bed)] = bed
    env = _smooth(np.abs(v), int(0.03 * SR))
    speech = np.clip(env / 0.02, 0, 1)
    speech = _smooth(speech, int(0.12 * SR))
    g = 10 ** (-duck_db * speech / 20)
    b = b * g * bed_gain
    # gentle limiter on the bed only (no clipping of narration)
    pk = _smooth(np.abs(b), int(0.01 * SR))
    lim = np.minimum(1.0, 0.45 / np.maximum(pk, 1e-6))
    b = b * _smooth(lim, int(0.02 * SR))
    mix = v + b
    mix = mix / (np.abs(mix).max() + 1e-9) * out_peak
    return np.stack([mix, mix], 1)
