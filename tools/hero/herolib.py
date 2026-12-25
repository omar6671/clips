"""Small compositor used for the two hero clips: warped crops, grades, Arabic caption sprites, sound design."""
import subprocess, wave, re, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W, H, FPS, SR = 1080, 1920, 30, 48000
FD = "/usr/share/fonts/truetype/vazirmatn/Vazirmatn-%s.ttf"; EMO = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"
WHITE, YEL, BLACK = (255, 255, 255, 255), (255, 212, 0, 255), (0, 0, 0, 255)

# ---------- time helpers
def ease(x): x = float(np.clip(x, 0, 1)); return x * x * (3 - 2 * x)
def outc(x): x = float(np.clip(x, 0, 1)); return 1 - (1 - x) ** 3
def kf(keys, t, fn=ease):
    """keys = [(t, v...)], eased between keys"""
    if t <= keys[0][0]: return np.array(keys[0][1:], float)
    for a, b in zip(keys, keys[1:]):
        if t <= b[0]:
            u = fn((t - a[0]) / max(1e-6, b[0] - a[0])); return np.array(a[1:], float) * (1 - u) + np.array(b[1:], float) * u
    return np.array(keys[-1][1:], float)

# ---------- video in
class Pipe:
    """forward-only 60 fps reader: get(t) returns the frame at source time t (t never goes back)"""
    def __init__(s, src, off, t0, crop=None, size=None, fps=60):
        s.fps, s.i, s.f = fps, -1, None; s.t0 = t0; vf = []
        if crop: vf.append("crop=%d:%d:%d:%d" % (crop[2], crop[3], crop[0], crop[1]))
        s.w, s.h = (crop[2], crop[3]) if crop else (1920, 1080)
        s.p = None; s.cmd = (["ffmpeg", "-v", "quiet", "-ss", f"{max(0, t0 - off):.4f}", "-i", src, "-an"] + (["-vf", ",".join(vf)] if vf else []) + ["-f", "rawvideo", "-pix_fmt", "bgr24", "-"])
    def get(s, t):
        if s.p is None: s.p = subprocess.Popen(s.cmd, stdout=subprocess.PIPE, bufsize=10 ** 8)
        k = max(0, int(round((t - s.t0) * s.fps)))
        while s.i < k:
            d = s.p.stdout.read(s.w * s.h * 3)
            if len(d) < s.w * s.h * 3: break
            s.f = np.frombuffer(d, np.uint8).reshape(s.h, s.w, 3); s.i += 1
        return s.f
    def close(s):
        if s.p: s.p.stdout.close(); s.p.kill(); s.p.wait()

def warp(src, cx, cy, ch, ow, oh, dx=0, dy=0, rot=0, lim=None, interp=cv2.INTER_CUBIC):
    """crop of height ch (source px) centred on cx,cy -> ow x oh; lim=(x0,y0,x1,y1) keeps the crop inside the clean area"""
    k = ch / oh; cw = ow * k
    if lim:
        x0, y0, x1, y1 = lim
        if ch > y1 - y0: k *= (y1 - y0) / ch
        if ow * k > x1 - x0: k = (x1 - x0) / ow
        cw, ch = ow * k, oh * k
        cx = np.clip(cx - dx * k, x0 + cw / 2, x1 - cw / 2) ; cy = np.clip(cy - dy * k, y0 + ch / 2, y1 - ch / 2)
    else: cx, cy = cx - dx * k, cy - dy * k
    c, s = np.cos(np.radians(rot)) * k, np.sin(np.radians(rot)) * k
    M = np.array([[c, -s, cx - c * (ow - 1) / 2 + s * (oh - 1) / 2], [s, c, cy - s * (ow - 1) / 2 - c * (oh - 1) / 2]])
    return cv2.warpAffine(src, M, (ow, oh), flags=interp | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE)

def shake(t, hits, amp=16, tau=.13):
    """decaying shake after each hit time (output seconds)"""
    x = y = z = 0.
    for h in hits:
        th, a = (h if isinstance(h, tuple) else (h, 1.)); d = t - th
        if 0 <= d < .6: e = a * np.exp(-d / tau); x += amp * e * np.sin(d * 71 + th * 9); y += amp * e * np.cos(d * 59 + th * 5); z += .055 * e
    return x, y, z

# ---------- grades
def curve(pts):
    x, y = zip(*pts); return np.clip(np.interp(np.arange(256), x, y), 0, 255).astype(np.uint8)
def sharpen(im, a=.5, s=1.2): return cv2.addWeighted(im, 1 + a, cv2.GaussianBlur(im, (0, 0), s), -a, 0)
def nored(im, k=.8):
    """takes the red out of blood only (strong red excess), everything else keeps its colour"""
    f = im.astype(np.float32); m = np.maximum(f[..., 0], f[..., 1]); ex = np.clip(f[..., 2] - m * 1.12 - 6, 0, None) * k
    f[..., 2] -= ex; return np.clip(f, 0, 255).astype(np.uint8)
_v = {}
def vignette(im, a=.35):
    h, w = im.shape[:2]
    if (h, w, a) not in _v:
        y, x = np.mgrid[0:h, 0:w]; r = np.hypot((x / w - .5) * 1.5, (y / h - .5) * 1.5); _v[(h, w, a)] = (1 - a * np.clip(r - .35, 0, 1) ** 1.5 * 2)[..., None].astype(np.float32)
    return np.clip(im * _v[(h, w, a)], 0, 255).astype(np.uint8)

# ---------- text sprites
EM = re.compile("([\U0001F000-\U0001FAFF\u2600-\u27BF\u2B00-\u2BFF]\uFE0F?)")
def _emoji(s, px):
    im = Image.new("RGBA", (180, 180)); ImageDraw.Draw(im).text((10, 10), s, font=ImageFont.truetype(EMO, 109), embedded_color=True)
    im = im.crop(im.getbbox()); return im.resize((px, int(px * im.height / im.width)), Image.LANCZOS)
def wdir(w): return "rtl"   # every word is laid out inside an Arabic line, so punctuation lands on the correct side
def words(txt, base=WHITE):
    """'<y>..</y>' = yellow. returns [(word, colour)]"""
    out, col = [], base
    for part in re.split(r"(<y>|</y>)", txt):
        if part == "<y>": col = YEL
        elif part == "</y>": col = base
        else: out += [(p.replace("_", " "), col) for w in part.split() for p in EM.split(w) if p]   # "_" = space inside an English phrase (keeps its word order)
    return out
def text(txt, size=60, weight="Black", stroke=6, maxw=880, lh=1.28, shadow=True, base=WHITE, active=None, hot=YEL):
    """Arabic text block (RTL, '|' = line break) -> RGBA float array. active = index of the word drawn in the hot colour"""
    F = ImageFont.truetype(FD % weight, size, layout_engine=ImageFont.Layout.RAQM); sp = int(size * .27); lines = []; n = 0
    for ln in txt.split("|"):
        cur, wd = [], 0
        for w, c in words(ln, base):
            if EM.fullmatch(w): im = _emoji(w, int(size * 1.12)); ww = im.width; it = ("e", im, ww, c, n)
            else:
                d = wdir(w); ww = int(F.getlength(w, direction=d)); it = (d, w, ww, c, n)
            n += 1
            if cur and wd + sp + ww > maxw: lines.append((cur, wd)); cur, wd = [], 0
            wd += ww + (sp if cur else 0); cur.append(it)
        lines.append((cur, wd))
    P = stroke + 22; LH = int(size * lh); Wd = max(w for _, w in lines) + 2 * P; Ht = LH * len(lines) + 2 * P + int(size * .25)
    im = Image.new("RGBA", (Wd, Ht)); d = ImageDraw.Draw(im); st = Image.new("RGBA", (Wd, Ht)); ds = ImageDraw.Draw(st)
    for r, (cur, wd) in enumerate(lines):
        x = (Wd + wd) // 2; base_y = P + int(size * .98) + r * LH
        for kind, w, ww, c, k in cur:
            if kind == "e": im.alpha_composite(w, (x - ww, base_y - int(size * .86)))
            else:
                if active is not None: c = hot if k == active else base
                ds.text((x, base_y), w, font=F, anchor="rs", direction=kind, fill=BLACK, stroke_width=stroke, stroke_fill=BLACK)
                d.text((x, base_y), w, font=F, anchor="rs", direction=kind, fill=c)
            x -= ww + sp
    if shadow:
        sh = Image.new("RGBA", (Wd, Ht)); sh.paste((0, 0, 0, 150), (0, 0, Wd, Ht), st.split()[3]); sh = sh.filter(ImageFilter.GaussianBlur(9)); st = Image.alpha_composite(sh, st)
    return np.asarray(Image.alpha_composite(st, im)).astype(np.float32)
def box(txt, size=62, fg=BLACK, bg=WHITE, px=34, py=14, r=26, lh=1.34, weight="Bold", shadow=True):
    """hook: one solid rounded box, '|' = line break"""
    F = ImageFont.truetype(FD % weight, size, layout_engine=ImageFont.Layout.RAQM); sp = int(size * .27); L = []
    for ln in txt.split("|"):
        it = []
        for w, _ in words(ln):
            if EM.fullmatch(w): e = _emoji(w, int(size * 1.08)); it.append(("e", e, e.width))
            else: d = wdir(w); it.append((d, w, int(F.getlength(w, direction=d))))
        L.append((it, sum(i[2] for i in it) + sp * (len(it) - 1)))
    LH = int(size * lh); bw = max(w for _, w in L) + 2 * px; bh = LH * len(L) + 2 * py; M = 26
    im = Image.new("RGBA", (bw + 2 * M, bh + 2 * M)); d = ImageDraw.Draw(im)
    if shadow:
        d.rounded_rectangle((M, M + 6, M + bw, M + bh + 6), r, fill=(0, 0, 0, 120)); im = im.filter(ImageFilter.GaussianBlur(10)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((M, M, M + bw, M + bh), r, fill=bg)
    for k, (it, wd) in enumerate(L):
        x = M + (bw + wd) // 2; by = M + py + int(size * 1.0) + k * LH
        for kind, w, ww in it:
            if kind == "e": im.alpha_composite(w, (x - ww, by - int(size * .84)))
            else: d.text((x, by), w, font=F, anchor="rs", direction=kind, fill=fg)
            x -= ww + sp
    return np.asarray(im).astype(np.float32)
def put(dst, spr, cx, cy, sc=1., al=1.):
    """alpha-blend sprite centred at cx,cy"""
    if al <= 0: return
    if abs(sc - 1) > .003: spr = cv2.resize(spr, None, fx=sc, fy=sc, interpolation=cv2.INTER_AREA if sc < 1 else cv2.INTER_LINEAR)
    h, w = spr.shape[:2]; x, y = int(round(cx - w / 2)), int(round(cy - h / 2))
    x0, y0, x1, y1 = max(0, x), max(0, y), min(dst.shape[1], x + w), min(dst.shape[0], y + h)
    if x1 <= x0 or y1 <= y0: return
    s = spr[y0 - y:y1 - y, x0 - x:x1 - x]; a = s[..., 3:4] / 255 * al; d = dst[y0:y1, x0:x1]
    dst[y0:y1, x0:x1] = np.clip(d * (1 - a) + s[..., 2::-1] * a, 0, 255).astype(np.uint8)
def pop(t, t0, t1, fin=.10, fout=.07, s0=.82, over=.05):
    """(scale, alpha) of a caption living t0..t1: quick pop with a little overshoot"""
    if t < t0 or t >= t1: return 1, 0
    u = (t - t0) / fin; sc = s0 + (1 + over - s0) * outc(u) if u < 1 else 1 + over * max(0, 1 - (t - t0 - fin) / .08)
    return sc, min(1, .35 + u) * min(1, (t1 - t) / fout + .25)

# ---------- sound
def load(p, sr=SR):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-vn", "-ac", "2", "-ar", str(sr), "-f", "f32le", "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).copy()
def band(x, lo=None, hi=None, sl=.25):
    """FFT band-pass with soft edges"""
    n = len(x); f = np.fft.rfftfreq(n, 1 / SR); g = np.ones_like(f)
    if lo: g *= 1 / (1 + (lo / np.maximum(f, 1e-3)) ** 4)
    if hi: g *= 1 / (1 + (f / hi) ** 4)
    return np.fft.irfft(np.fft.rfft(x, axis=0) * (g[:, None] if x.ndim == 2 else g), n, axis=0).astype(np.float32)
rng = np.random.default_rng(7)
def st(x): return np.repeat(x[:, None], 2, 1).astype(np.float32)
def tt(d): return np.arange(int(d * SR)) / SR
def impact(p=1., low=48, d=.9):
    t = tt(d); f = low + 150 * np.exp(-t / .035); b = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / .16)
    n = rng.standard_normal(len(t)).astype(np.float32); x = 1.1 * b + 1.6 * band(n, 180, 900) * np.exp(-t / .05) + .55 * band(n, 1200, 5200) * np.exp(-t / .012) + .9 * band(n, 40, 160) * np.exp(-t / .22)
    x = np.tanh(1.7 * p * x) * .8; x[-2400:] *= np.linspace(1, 0, 2400); return st(x)
def boom(d=1.8):
    t = tt(d); f = 34 + 85 * np.exp(-t / .22); s = np.sin(2 * np.pi * np.cumsum(f) / SR); x = np.tanh(2.6 * s * np.exp(-t / .55)) * .7
    x += .5 * band(rng.standard_normal(len(t)), 60, 700) * np.exp(-t / .12); x *= np.minimum(1, (d - t) / .3); return st(np.tanh(x))
def whoosh(d=.45, lo=350, hi=4200, up=True):
    t = tt(d); n = rng.standard_normal(len(t)); u = t / d; c = np.geomspace(lo, hi, 7); x = 0
    for i, fc in enumerate(c): x = x + band(n, fc * .7, fc * 1.4) * np.exp(-((u if up else 1 - u) - (i + .5) / 7) ** 2 / .03)
    x = x * np.sin(np.pi * u) ** 1.3; return st(x / np.abs(x).max())
def riser(d=1.8):
    t = tt(d); u = t / d; n = rng.standard_normal(len(t)); x = 0
    for i, fc in enumerate(np.geomspace(300, 7000, 9)): x = x + band(n, fc * .75, fc * 1.33) * np.exp(-(u - (i + 1) / 9) ** 2 / .035)
    f = 90 * 2 ** (2.2 * u); x = .8 * x / np.abs(x).max() + .25 * np.sin(2 * np.pi * np.cumsum(f) / SR); return st(x * u ** 2.2)
def beat():
    t = tt(.7); g = lambda s, a: a * np.sin(2 * np.pi * np.cumsum(52 + 60 * np.exp(-np.maximum(t - s, 0) / .02)) / SR) * np.exp(-np.maximum(t - s, 0) / .07) * (t >= s)
    return st(np.tanh(2.2 * (g(0, 1) + g(.24, .7))) * .7)
def drone(d, root=55.):
    t = tt(d); x = 0
    for m, a in ((1, .5), (1.5, .28), (2, .35), (2.997, .16), (4.01, .1)):
        for det in (-.35, .35): x = x + a * np.sin(2 * np.pi * (root * m + det) * t + m) * (1 + .25 * np.sin(2 * np.pi * (.21 + .07 * m) * t))
    x = np.tanh(x * .9) * .5; return st(x * np.minimum(1, t / .6) * np.minimum(1, (d - t) / .8))
class Mix:
    def __init__(s, d): s.b = np.zeros((int(d * SR) + SR, 2), np.float32); s.d = d
    def add(s, x, t, db=0, fi=.006, fo=.012):
        x = x.copy(); a, b = int(fi * SR), int(fo * SR)
        if a: x[:a] *= np.linspace(0, 1, a)[:, None]
        if b: x[-b:] *= np.linspace(1, 0, b)[:, None]
        i = int(round(t * SR)); j = max(0, -i); i = max(0, i); n = min(len(x) - j, len(s.b) - i)
        if n > 0: s.b[i:i + n] += x[j:j + n] * 10 ** (db / 20)
    def cut(s, stem, t0, off, a, b, db=0, speed=1., lo=None, hi=None, fi=.006, fo=.012):
        """play stem (whose first sample is source time off) from source a..b at output time t0"""
        x = stem[max(0, int((a - off) * SR)):int((b - off) * SR)]
        if speed != 1:
            n = int(len(x) / speed); k = np.arange(n) * speed; x = np.stack([np.interp(k, np.arange(len(x)), x[:, c]) for c in (0, 1)], 1).astype(np.float32)
        if lo or hi: x = band(x, lo, hi)
        s.add(x, t0, db, fi, fo)
    def get(s): return s.b[:int(s.d * SR)]
    def out(s, path):
        x = s.b[:int(s.d * SR)]; m = np.abs(x).max(); x = np.tanh(x * 1.0) if m > 1 else x
        with wave.open(path, "wb") as o: o.setnchannels(2); o.setsampwidth(2); o.setframerate(SR); o.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes())
def env(x, ms=30):
    """smooth RMS envelope, one value per sample"""
    k = int(SR * ms / 1000) | 1; m = (x ** 2).mean(1) if x.ndim == 2 else x ** 2; return np.sqrt(np.maximum(cv2.blur(m.astype(np.float32).reshape(-1, 1), (1, k)).ravel(), 1e-12))
def sidechain(bed, voice, db=-5., lo=-38., hi=-24., ms=90):
    """lower bed by up to db while the voice is active"""
    v = 20 * np.log10(env(voice, ms)); u = np.clip((v - lo) / (hi - lo), 0, 1); u = cv2.blur(u.astype(np.float32).reshape(-1, 1), (1, int(SR * .05) | 1)).ravel(); return bed * (10 ** (db * u / 20))[:, None]
def comp(x, thr=-20., ratio=2.6, ms=18):
    """gentle compressor"""
    e = 20 * np.log10(env(x, ms)); g = -np.maximum(0, e - thr) * (1 - 1 / ratio); g = cv2.blur(g.astype(np.float32).reshape(-1, 1), (1, int(SR * .02) | 1)).ravel(); return x * (10 ** (g / 20))[:, None]
def limiter(x, thr_db=-1.5, ms=4, rel=60):
    thr = 10 ** (thr_db / 20); k = int(SR * ms / 1000); p = np.abs(x).max(1).astype(np.float32); g = np.minimum(1, thr / np.maximum(p, 1e-6)).reshape(-1, 1)
    g = cv2.erode(g, np.ones((2 * k + 1, 1), np.uint8)); r = cv2.erode(g, np.ones((2 * int(SR * rel / 2000) + 1, 1), np.uint8)); r = cv2.blur(r, (1, int(SR * rel / 2000) | 1)); g = np.minimum(cv2.blur(g, (1, k | 1)), np.maximum(r, g)); g = cv2.erode(g, np.ones((k | 1, 1), np.uint8)); g = cv2.blur(g, (1, k | 1))
    return np.clip(x * g, -thr, thr)
def wav(path, x):
    with wave.open(path, "wb") as o: o.setnchannels(2); o.setsampwidth(2); o.setframerate(SR); o.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes())
def lufs(x):
    p = f"/tmp/claude-0/s/147414429124/scratchpad/lufs_{np.random.randint(1e9)}.wav"; wav(p, x); r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", p, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
    import os; os.remove(p); r = r[r.rindex("Summary"):]; return float(re.search(r"I:\s+(-?[\d.]+)", r).group(1)), float(re.search(r"Peak:\s+(-?[\d.]+)", r).group(1))
def master(path, x, target=-14.):
    """loudness to target, peaks held under -1.5 dB"""
    for _ in range(4):
        y = limiter(x); l, p = lufs(y); 
        if abs(l - target) < .25: break
        x = x * 10 ** ((target - l) / 20)
    wav(path, y); return l, p
def lvl(x): return 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-6)
# ---------- video out
class Out:
    def __init__(s, path, audio, crf=17, draft=False):
        s.p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-"] + (["-i", audio, "-map", "0:v", "-map", "1:a"] if audio else ["-an"]) + [
            "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-preset", "veryfast" if draft else "slow", "-crf", str(26 if draft else crf), "-maxrate", "16M", "-bufsize", "24M", "-profile:v", "high",
            "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", ] + (["-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-shortest"] if audio else ["-threads", "2"]) + ["-movflags", "+faststart", path], stdin=subprocess.PIPE)
    def write(s, f): s.p.stdin.write(f.tobytes())
    def close(s): s.p.stdin.close(); s.p.wait()

def join(parts, audio, out):
    """glue separately rendered parts (same encoder settings) and add the sound"""
    import os
    with open(out + ".txt", "w") as f: f.writelines(f"file '{os.path.abspath(p)}'\n" for p in parts)
    r = subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", out + ".txt", "-i", audio, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", out], capture_output=True, text=True); os.remove(out + ".txt"); print(out, r.stderr[-300:] or "ok")
