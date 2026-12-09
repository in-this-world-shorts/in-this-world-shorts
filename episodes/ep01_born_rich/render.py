import os, sys, math, subprocess, random
from multiprocessing import Pool
from PIL import Image
from gfx import W, H
from timeline import SCENES, FPS
import scenes as SC

OUT = "/home/claude/short/out"
os.makedirs(OUT, exist_ok=True)


def camera(img, cam, fi):
    z = cam.get("z", 1.0)
    cx, cy = cam.get("cx", W / 2), cam.get("cy", H / 2)
    sh = cam.get("shake", 0)
    if sh:
        r = random.Random(fi)
        cx += r.uniform(-sh, sh) / z
        cy += r.uniform(-sh, sh) / z
        if z < 1.02:
            z = 1.03
    if z <= 1.001:
        return img
    w, h = W / z, H / z
    cx = min(max(cx, w / 2), W - w / 2)
    cy = min(max(cy, h / 2), H - h / 2)
    box = (cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2)
    return img.resize((W, H), Image.BILINEAR, box=box)


def frame(S, t, fi):
    img, cam, sub_y = SC.SCENE_FN[S["name"]](t, S)
    img = camera(img, cam, fi)
    if sub_y is not None:
        SC.subtitles(img, S, t, sub_y)
    return img.convert("RGB")


def render_scene(idx):
    S = SCENES[idx]
    n = int(round(S["dur"] * FPS))
    tmp = f"{OUT}/scene{idx:02d}.part.mp4"
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", "-r", str(FPS), "-movflags", "+faststart", "-f", "mp4", tmp]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(n):
        p.stdin.write(frame(S, i / FPS, i).tobytes())
    p.stdin.close()
    if p.wait() == 0:
        os.replace(tmp, f"{OUT}/scene{idx:02d}.mp4")
    return idx, n


def stills(spec):
    for name, t in spec:
        idx = [s["name"] for s in SCENES].index(name)
        S = SCENES[idx]
        frame(S, t, 0).save(f"{OUT}/still_{name}_{t:.2f}.jpg", quality=80)


if __name__ == "__main__":
    if sys.argv[1] == "stills":
        args = sys.argv[2:]
        stills([(args[i], float(args[i + 1])) for i in range(0, len(args), 2)])
    else:
        ids = [int(x) for x in sys.argv[2:]] or list(range(len(SCENES)))
        with Pool(2) as pool:
            for idx, n in pool.imap_unordered(render_scene, ids):
                print("done", idx, n, flush=True)
