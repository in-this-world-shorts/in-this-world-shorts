"""Subscribe & follow end card (about 3.5 s) with its own synced voice line and sound.

Usage: python3 endcard.py <out.mp4> "<voice line>" "<big caption under button>"
e.g.   python3 endcard.py end.mp4 "Subscribe and follow for part three!" "PART 3 TOMORROW!"
Append to an episode with: bash concat_end.sh episode.mp4 end.mp4 final.mp4
"""
import os, sys, subprocess, json, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import soundfile as sf
from kokoro_onnx import Kokoro
from kit import *
import kit
import sfx

MODELS = os.path.expanduser("~/models")


def timed_tts(text, voice="am_michael", speed=1.08):
    k = Kokoro(MODELS + "/kokoro-dur.onnx", MODELS + "/voices-v1.0.bin")
    a, sr, sp = k.create_timed(text, voice=voice, speed=speed)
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
    puncts = set(".,!?;:…—\"'")
    words = [g for g in groups if any(p.phoneme not in puncts for p in g)]
    tw = text.split()
    assert len(words) == len(tw), "word/phoneme group mismatch; rephrase the line"
    times = [(min(p.start for p in g if p.phoneme not in puncts), max(p.end for p in g if p.phoneme not in puncts)) for g in words]
    return a, sr, dict(dur=len(a) / sr, words=[(w, s, e) for w, (s, e) in zip(tw, times)])


def main(out, line, caption):
    a, sr, tim = timed_tts(line)
    kit.T.clear()
    kit.T["END"] = tim
    S = build([("end", [("END", 0.25)], 1.0)])[0]
    n = int(round(S["dur"] * FPS))
    tmpv = out + ".v.mp4"
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", tmpv]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    t_sub = wt(S, "END", "Subscribe")
    t_fol = wt(S, "END", "follow")
    for i in range(n):
        t = i / FPS
        cam = Cam((2.2, 4.4, 13), (0, 3.2, 0), 52)
        sc = Scene(cam)
        world(sc, obby=False, tower=False, pads=False)
        wave = 2.6 + 0.35 * math.sin(t * 9)
        ni = person(sc, "noob", (0, 0, 0), yaw=0.15, expr="grin", cape=(239, 68, 68), armL=(1.2, 0.1), armR=(0, wave))
        sc_aura(sc, ni["chest"], 4.4, None, t, rainbow=True)
        f = finish(sc, "epic_rays")
        # subscribe button
        sb = pop(t, t_sub - 0.05, 0.3)
        if sb:
            btn = toast("SUBSCRIBE", None, (220, 38, 38))
            click = 1 - 0.12 * math.sin(math.pi * prog(t, t_sub + 0.45, t_sub + 0.7))
            paste(f, btn, 540, 1330, scale=sb * click * 1.25)
            if t > t_sub + 0.7:
                paste(f, toast("SUBSCRIBED!", None, (100, 116, 139)), 540, 1330, scale=1.25 * ease_back(prog(t, t_sub + 0.7, t_sub + 0.9)))
                for k2 in range(6):
                    sparkle(f, 540 + 330 * math.cos(k2 + t * 3), 1330 + 120 * math.sin(k2 * 2 + t * 4), 26)
        fp = pop(t, t_fol - 0.05, 0.3)
        if fp:
            paste(f, text_fit(caption, 120, 1000, fill=(250, 204, 21)), 540, 1560, scale=fp * (1 + 0.04 * math.sin(t * 9)))
        confetti(f, t, 40, 9)
        subtitles(f, S, t, 470)
        flash(f, 1 - prog(t, 0, 0.15))
        p.stdin.write(f.convert("RGB").tobytes())
    p.stdin.close()
    p.wait()
    # audio
    N = int(S["dur"] * sfx.SR)
    mix = np.zeros(N)

    def put(y, at, g=1.0):
        i0 = int(at * sfx.SR)
        j0 = min(N, i0 + len(y))
        if j0 > i0:
            mix[i0:j0] += y[: j0 - i0] * g

    music = sfx.happy_track(N) * 0.3
    mix += music
    put(sfx.s_whoosh(0.3), 0.0, 0.5)
    vo = a if sr == sfx.SR else np.interp(np.linspace(0, len(a) - 1, int(len(a) * sfx.SR / sr)), np.arange(len(a)), a)
    put(vo, S["lines"]["END"][0], 1.0)
    put(sfx.s_pop(), t_sub - 0.05, 0.8)
    put(sfx.s_ding(), t_sub + 0.7, 0.6)
    put(sfx.s_pop(), t_fol - 0.05, 0.7)
    mix = np.tanh(mix * 1.1) / np.tanh(1.1)
    mix = mix / (np.abs(mix).max() + 1e-9) * 0.93
    tmpa = out + ".a.wav"
    sf.write(tmpa, np.stack([mix, mix], 1), sfx.SR)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", tmpv, "-i", tmpa, "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                    "-af", "loudnorm=I=-14:TP=-1:LRA=11", "-c:a", "aac", "-b:a", "192k", "-ar", "44100", "-shortest", out], check=True)
    os.remove(tmpv)
    os.remove(tmpa)
    print("endcard ok", round(S["dur"], 2))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3])
