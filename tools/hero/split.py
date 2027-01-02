# Split-screen style: camera on top, gameplay / settings below, 2-line hook box on the seam for the whole clip.
# split.py CONFIG.json OUT.mp4 [v|a|all]   run in a work dir. Sound chain is shared with horiz.py (same config keys: stems, mute, bed...).
# config: src "fahd"|"cambo", hook, color "yellow"|"white"|"black", seg [[start,end,gamma],...],
#   cam: [[t0, x,y,w,h, crop_h], ...]  region the crop may use from source time t0 on; the crop follows the face
#        an 8th-style marker "ui" as 7th item = fixed crop (settings / picture shot without the big camera)
#   flip: true = gameplay on top, camera below;  lim: [x0,y0,x1,y1] clean area of the gameplay (default keeps the facecam box out)
#        or "sr": folder of upscaled facecam frames from srcam.py (fahd)
#   bot: [[t0, file, file_time, speed(0 = still), x0,y0,w0, x1,y1,w1, dur, gamma], ...]   box moves from 0 to 1 over dur seconds (width:height = 9:8)
#   game: [[t, cx, cy, ch], ...] follow keys for the fahd gameplay (instead of bot), gg = gamma
import sys, json, os, subprocess, numpy as np, cv2
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0, "/home/user/clips/tools/hero"); sys.path.insert(0, "/home/user/clips/tools")
import herolib as hl
C = json.load(open(sys.argv[1])); OUT = sys.argv[2]; what = sys.argv[3] if len(sys.argv) > 3 else "all"
name = os.path.splitext(os.path.basename(OUT))[0]; F = 30; W, HF = 1080, 960; SRC = {k: f"/home/user/src/{k}.mp4" for k in ("fahd", "cambo")}
SEG = C["seg"]; NF = [round((s[1] - s[0]) * F) for s in SEG]; N = sum(NF); cv2.setNumThreads(1)
def src_t(i):
    for (a, b, *_), m in zip(SEG, NF):
        if i < m: return a + i / F + .001
        i -= m
def last(keys, t): return [k for k in keys if k[0] <= t + 1e-3][-1]
def lut(g): x = np.arange(256) / 255; q = max(0, g - 1.4) * .1; return (np.clip((x ** (1 / g) - q) / (1 - q), 0, 1) * 255).round().astype(np.uint8)
def hook():
    import hookimg as h; h.FONT = "/usr/share/fonts/truetype/vazirmatn/Vazirmatn-Black.ttf"
    h.render(C["hook"], f"{name}_hook.png", max_w=1000, size=C.get("size", 62), pad_x=32, pad_y=6, radius=26, single=True, fg=(255, 255, 255, 255) if C.get("color") == "black" else (0, 0, 0, 255), bg={"white": (255, 255, 255, 255), "black": (0, 0, 0, 255)}.get(C.get("color"), (255, 214, 10, 255)), gap=-14)
def track():
    """face centre for every output frame (cambo), smoothed inside each camera shot"""
    det = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml"); T = np.array([src_t(i) for i in range(N)]); out = np.zeros((N, 2)); ids = [C["cam"].index(last(C["cam"], t)) for t in T]
    s = 0; brk = set(np.cumsum(NF).tolist())
    for i in range(1, N + 1):
        if i == N or ids[i] != ids[s] or i in brk:
            _, x, y, w, h, ch, *ui = C["cam"][ids[s]]
            if ui: out[s:i] = (x + w / 2, y + h / 2); s = i; continue
            p = hl.Pipe(SRC[C["src"]], 0, T[s], crop=(x, y, w, h)); K = []; P = []
            for j in range(s, i, 8):
                g = cv2.cvtColor(p.get(T[j]), cv2.COLOR_BGR2GRAY); z = 360 / h; g = cv2.equalizeHist(cv2.resize(g, None, fx=z, fy=z)); f = det.detectMultiScale(g, 1.1, 5, minSize=(int(ch * z * .25),) * 2)
                if len(f): q = max(f, key=lambda v: v[2]); K.append(j); P.append(((q[0] + q[2] / 2) / z + x, (q[1] + q[3] / 2) / z + y))
            p.close(); P = np.array(P) if P else np.array([[x + w / 2, y + h * .42]]); K = K or [s]
            med = np.median(P, 0); ok = np.abs(P - med).max(1) < ch * .3; P, K = P[ok], np.array(K)[ok]; n = np.arange(s, i)
            for c in (0, 1):
                v = np.interp(n, K, P[:, c]); k = min(45, len(v) // 2 * 2 - 1); r = k // 2; out[s:i, c] = np.convolve(np.pad(v, r, mode="edge"), np.hanning(k + 2)[1:-1] / np.hanning(k + 2).sum(), "valid")
            print("shot", C["cam"][ids[s]][0], "faces", len(K), "centre", med.round()); s = i
    return out
def part(a):
    k, f0, f1, tr = a; o = f"{name}_{k}.mp4"; hk = cv2.imread(f"{name}_hook.png", -1); hh, hw = hk.shape[:2]; hx, hy = (W - hw) // 2, HF - hh // 2 - C.get("up", 0); al = hk[..., 3:] / 255.
    e = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", "1080x1920", "-r", str(F), "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-maxrate", "14M", "-bufsize", "28M", "-g", "60", "-threads", "1", o], stdin=subprocess.PIPE)
    main = sub = None; mk = sk = None; still = {}; fr = np.zeros((1920, W, 3), np.uint8)
    for i in range(f0, f1):
        t = src_t(i); seg = [s for s in range(len(SEG)) if i >= sum(NF[:s])][-1]
        if mk != seg: main and main.close(); main = hl.Pipe(SRC[C["src"]], 0, t); mk = seg
        im = main.get(t)
        if C.get("game") and C.get("gg", 1.4) > 1.6: im = cv2.bilateralFilter(im, 5, 14, 5)   # dark scenes: smooth the noise before brightening
        if C.get("sr"):
            n = int(round((t - .001) * 60)); q = next((p for p in (f"{C['sr']}/om_{n + d:06d}.jpg" for d in (0, 1, -1)) if os.path.exists(p)), None); assert q, (t, n)
            z = cv2.imread(q); h, w = z.shape[:2]; x, y, ww = C.get("camcrop", [0, 0, w]); c = z[y:y + ww * HF // W, x:x + ww]; top = hl.sharpen(cv2.resize(c, (W, HF), interpolation=cv2.INTER_AREA if c.shape[1] > W else cv2.INTER_CUBIC), .2)
        else:
            _, x, y, w, h, ch, *ui = last(C["cam"], t); cx, cy = tr[i]; s = HF / ch; top = hl.warp(im, cx, cy + (0 if ui else ch * C.get("drop", .06)), ch, W, HF, lim=(x, y, x + w, y + h)); top = hl.sharpen(top, .35 if s < 2 else .7, 1.2 if s < 2 else 2.2)
            if s > 2: top = cv2.bilateralFilter(top, 5, 12, 5)
        if C.get("game"):
            cx, cy, ch = hl.kf(C["game"], t); y0, y1 = (130, 985) if t < C.get("lbox", 0) else (0, 1080); g = hl.warp(im, cx, cy, ch, W, HF, lim=(366, y0, 1920, y1)); g = hl.nored(g, C.get("nored", .5)); g = hl.sharpen(cv2.LUT(cv2.fastNlMeansDenoisingColored(g, None, 2, 2, 3, 7) if C.get("dn") else g, lut(C.get("gg", 1.4))), .35); g = hl.nored(g, C.get("nored", .5))
            if any(p <= t < q for p, q in C.get("gray", [])): y = cv2.cvtColor(g, cv2.COLOR_BGR2GRAY).astype(np.float32); g = np.clip(np.dstack([y * 1.06, y * 1.02, y * .86]), 0, 255).astype(np.uint8)   # hides blood for a few frames (cold tint)
        else:
            b = last(C["bot"], t); t0, f, ft, sp, x0, y0, w0, x1, y1, w1, dur, gm = b; u = hl.ease((t - t0) / dur) if dur else 0; q = ft + (t - t0) * sp
            if f == C["src"] and sp == 1 and abs(q - t) < .002: g = im
            elif sp == 0:
                if (f, ft) not in still: p = hl.Pipe(SRC[f], 0, ft); still[(f, ft)] = p.get(ft).copy(); p.close()
                g = still[(f, ft)]
            else:
                if sk != tuple(b): sub and sub.close(); sub = hl.Pipe(SRC[f], 0, q); sk = tuple(b)
                g = sub.get(q)
            ww = w0 + (w1 - w0) * u; hh2 = ww * HF / W; xx, yy = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u; g = hl.warp(g, xx + ww / 2, yy + hh2 / 2, hh2, W, HF); g = hl.sharpen(cv2.LUT(g, lut(gm)), .35)
        fr[:HF], fr[HF:] = (g, top) if C.get("flip") else (top, g); r = fr[hy:hy + hh, hx:hx + hw]; fr[hy:hy + hh, hx:hx + hw] = (r * (1 - al) + hk[..., :3] * al).round().astype(np.uint8); e.stdin.write(fr.tobytes())
    e.stdin.close(); assert e.wait() == 0; main.close(); sub and sub.close()
if __name__ == "__main__":
    if what in ("v", "all"):
        hook(); tr = None if C.get("sr") else track(); cut = [round(N * i / 4) for i in range(5)]
        with ProcessPoolExecutor(4) as p: list(p.map(part, [(i, cut[i], cut[i + 1], tr) for i in range(4)]))
        open(f"{name}.txt", "w").write("".join(f"file '{name}_{i}.mp4'\n" for i in range(4)))
    subprocess.run([sys.executable, "/home/user/clips/tools/hero/horiz.py", sys.argv[1], OUT, "a"], check=True)
