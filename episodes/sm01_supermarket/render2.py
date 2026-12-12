import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "engine"))
MODELS = os.path.expanduser("~/models")
import os, sys, subprocess
from multiprocessing import Pool
from shots import SHOTS, SHOT_FN, FPS, subtitles, W, H

OUT = HERE + "/out"

def frame(S, t, fi):
    img, sub_y = SHOT_FN[S["name"]](t, S, fi)
    if sub_y is not None:
        subtitles(img, S, t, sub_y)
    return img.convert("RGB")

def render_shot(idx):
    S = SHOTS[idx]
    n = int(round(S["dur"] * FPS))
    tmp = f"{OUT}/shot{idx:02d}.part.mp4"
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", "-f", "mp4", tmp]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(n):
        p.stdin.write(frame(S, i / FPS, i).tobytes())
    p.stdin.close()
    if p.wait() == 0:
        os.replace(tmp, f"{OUT}/shot{idx:02d}.mp4")
    return idx, n

if __name__ == "__main__":
    if sys.argv[1] == "stills":
        a = sys.argv[2:]
        names = [s["name"] for s in SHOTS]
        for i in range(0, len(a), 2):
            S = SHOTS[names.index(a[i])]
            frame(S, float(a[i + 1]), 0).save(f"{OUT}/st_{a[i]}_{a[i+1]}.jpg", quality=80)
    else:
        ids = [int(x) for x in sys.argv[2:]] or list(range(len(SHOTS)))
        with Pool(int(os.environ.get('NPROC', 2))) as pool:
            for idx, n in pool.imap_unordered(render_shot, ids):
                print("done", idx, n, flush=True)
