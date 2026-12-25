"""Hero clip 1: Price vs Makarov (Fahd Sal). usage: fahd.py OUT.mp4 [draft] | fahd.py sheet NAME f0 f1 step"""
import sys, os, numpy as np, cv2, glob
from herolib import *
FI, RC = ("f_fight.mkv", 2165.0), ("f_recap.mkv", 126.0)
HOOK = "ماكاروف قتل سوب..|شوفوا برايس وش سوّى فيه 😳🔥"
CS, CN, GP, GA = (362, 136, 1920, 845), (362, 136, 1920, 944), (362, 2, 1918, 846), (362, 2, 1918, 1078)
CB = (362, 0, 1920, 1080)   # clean crop areas: cinematic with subs / without, gameplay with / without subs
# name, frames, source, start, speed, crop keys (sec, cx, top, height), limits, look, burned-in subtitle boxes to remove
SA, SB, SC1, SC2, SB5 = [(895, 856, 1120, 902)], [(752, 832, 1168, 880)], [(562, 854, 1150, 902)], [(812, 854, 1128, 902), (560, 830, 1146, 912, 0, .16)], [(725, 832, 1195, 880)]
S = [
 ("A",  29, FI, 2177.02, 1.0, [(0, 700, 150, 760), (.45, 800, 160, 700), (.97, 910, 140, 620)], CB, "cold", SA),
 ("B1", 23, RC, 134.73, 1.0, [(0, 960, 136, 808), (.73, 985, 140, 760)], CB, "bw", SB),
 ("B2", 42, RC, 135.5333, 1.0, [(0, 1230, 160, 790), (1.43, 1250, 175, 720)], CB, "bw", SB),
 ("B3", 20, RC, 137.63, 1.0, [(0, 945, 160, 780), (.67, 945, 175, 710)], CB, "bw", [(825, 832, 1096, 880)]),
 ("B4", 13, RC, 138.50, 1.0, [(0, 1030, 136, 808), (.43, 1040, 150, 760)], CB, "bw", [(825, 832, 1096, 880)]),
 ("B5", 42, RC, 145.87, 1.0, [(0, 950, 165, 790), (1.4, 893, 405, 590)], CB, "bwl", SB5),
 ("C1", 53, FI, 2181.27, 1.0, [(0, 1100, 175, 790), (.33, 1270, 180, 780), (.73, 1190, 185, 770), (1.13, 960, 185, 765), (1.77, 975, 190, 750)], CB, "cold", SC1),
 ("C2", 33, FI, 2184.98, 1.0, [(0, 1140, 170, 800), (.25, 1110, 150, 780), (.5, 1050, 140, 760), (.8, 890, 170, 730), (1.13, 890, 180, 690)], CB, "cold", SC2),
 ("D1", 43, FI, 2267.46, 1.0, [(0, 900, 2, 842), (.14, 860, 2, 842), (.36, 890, 2, 842), (.60, 1230, 2, 830), (.80, 1270, 2, 830), (1.0, 1180, 2, 842), (1.2, 1020, 2, 842), (1.43, 990, 40, 800)], GP, "cold", None),
 ("D2a", 32, FI, 2275.72, 1.0, [(0, 1000, 2, 842), (.2, 820, 2, 842), (.48, 960, 2, 842), (.86, 900, 2, 842), (1.07, 900, 2, 820)], GP, "cold", None),
 ("D2b", 22, FI, 2277.18, 1.0, [(0, 790, 2, 842), (.17, 860, 2, 842), (.52, 1150, 2, 842), (.73, 1150, 2, 830)], GP, "cold", None),
 ("D2c", 58, FI, 2278.13, 1.0, [(0, 990, 60, 780), (.3, 1050, 2, 830), (.5, 830, 2, 842), (.82, 900, 2, 842), (1.07, 1050, 2, 842), (1.47, 950, 2, 842), (1.67, 780, 2, 842), (1.84, 770, 2, 842), (1.93, 900, 2, 842)], GP, "cold", None),
 ("D3", 52, FI, 2280.17, 1.0, [(0, 1080, 2, 842), (.23, 1110, 2, 842), (.43, 1160, 40, 800), (.63, 1230, 90, 750), (.83, 1110, 130, 712), (1.13, 1010, 170, 674), (1.73, 890, 225, 618)], GP, "cold", None),
 ("D4a", 12, FI, 2286.1533, 1.0, [(0, 1100, 200, 640), (.38, 1170, 180, 640)], GP, "gore", None),
 ("D4b", 52, FI, 2287.50, 1.0, [(0, 1230, 170, 670), (.2, 1190, 170, 670), (.3, 1160, 160, 670), (.5, 1130, 180, 660), (.75, 1150, 190, 650), (.85, 1230, 150, 660), (1.1, 1130, 190, 640), (1.4, 1090, 200, 620), (1.55, 1070, 190, 610), (1.73, 1060, 220, 600)], GP, "gore", None),
 ("E1", 14, FI, 2294.80, 1.0, [(0, 800, 112, 826), (.2, 860, 116, 826), (.47, 860, 124, 812)], CB, "gore", None),
 ("E2", 14, FI, 2296.34, 1.0, [(0, 950, 135, 806), (.46, 990, 135, 780)], CB, "lift", None),
 ("E3", 16, FI, 2298.95, 1.0, [(0, 960, 135, 806), (.2, 930, 135, 806), (.53, 1080, 140, 780)], CB, "lift", None),
 ("E4a", 20, FI, 2301.29, .5, [(0, 800, 135, 806), (.33, 770, 135, 790), (.66, 880, 135, 760)], CB, "lift", None),
 ("E4b", 26, FI, 2301.62, 1.0, [(0, 900, 135, 780), (.13, 1330, 150, 780), (.5, 1370, 135, 800), (.87, 1180, 135, 806)], CB, "lift", None),
 ("F1", 20, FI, 2302.62, 1.0, [(0, 1010, 135, 806), (.67, 1005, 135, 790)], CB, "lift", None),
 ("F2", 64, FI, 2303.28, 1.0, [(0, 1005, 135, 790), (.3, 1005, 135, 640), (2.13, 1005, 140, 600)], CB, "lift", None),
 ("F3", 80, FI, 2308.12, 1.0, [(0, 1005, 140, 600), (2.67, 1015, 165, 530)], CB, "lift", None),
]
F0 = {}; n = 0
for s in S: F0[s[0]] = n; n += s[1]
N = n; DUR = N / FPS
def at(name, src_t):
    """output time of a source time inside a segment"""
    s = next(x for x in S if x[0] == name); return F0[name] / FPS + (src_t - s[3]) / s[4]
# facecam runs: first segment of the run, source, start time (the run stays continuous over the cuts below it)
CAM = [("A", FI, 2295.55), ("B1", RC, 136.30), ("C1", FI, 2181.27), ("D1", FI, 2274.90), ("D3", FI, 2280.17), ("E1", FI, 2294.45), ("F1", FI, 2302.62), ("F3", FI, 2308.12)]
T = {k: v / FPS for k, v in F0.items()}; e_ = 1e-3
CZ = [(0, 1.0, 190, 128), (T["B1"] - e_, 1.14, 208, 128), (T["B1"], 1.0, 180, 128), (T["C1"] - e_, 1.06, 185, 128), (T["C1"], 1.0, 180, 128), (T["D1"] - e_, 1.04, 185, 128), (T["D1"], 1.0, 180, 128), (at("D2c", 2279.3), 1.04, 188, 128), (at("D2c", 2279.62), 1.14, 205, 126), (T["D3"] - e_, 1.14, 205, 126), (T["D3"], 1.0, 180, 128),
      (T["E1"] - e_, 1.18, 208, 126), (T["E1"], 1.02, 185, 126), (T["F1"] - e_, 1.2, 212, 124), (T["F1"], 1.0, 170, 128), (at("F2", 2303.34), 1.0, 169, 140), (at("F2", 2303.62), 1.10, 168, 140), (at("F2", 2304.4), 1.04, 160, 140), (T["F3"] - e_, 1.0, 150, 140), (T["F3"], 1.0, 185, 140), (at("F3", 2309.2), 1.03, 185, 140), (DUR, 1.16, 185, 134)]
SEAM = [(0, 800), (at("F2", 2303.28), 800), (at("F2", 2303.62), 1060), (DUR, 1060)]
HIT = [(at("B4", 138.62), .9), (at("D1", 2267.56), .8), (at("D1", 2268.12), .9), (at("D1", 2268.68), .9), (at("D2a", 2275.80), .7), (at("D2b", 2277.20), .7), (at("D2c", 2278.64), .8), (at("D2c", 2279.66), .7), (at("D4a", 2286.40), .9), (at("D4b", 2287.70), 1.0), (at("D4b", 2288.29), 1.0), (at("D4b", 2288.95), 1.3), (at("E1", 2295.00), .9), (at("E2", 2296.60), 1.), (at("E3", 2299.27), 1.), (at("E4b", 2301.70), 2.0)]
FLASH = [(T["B1"], .8, .13), (at("B4", 138.63), .5, .10), (at("E4b", 2301.70), 1., .2)]
C = [  # captions: start, end, text, size
 (-.2, T["B1"] - .01, "<y>برايس:</y> ماكاروووف!!", 78),
 (at("B1", 134.78), at("B2", 136.90), "<y>ماكاروف:</y> بنتقابل|مرة ثانية يا سوب..", 62),
 (at("B3", 137.66), at("B3", 138.28), "أوعدك.", 84),
 (at("B5", 145.92), T["C1"] - .03, "<y>برايس:</y> كان لازم نقتله|يوم جتنا الفرصة 💔", 62),
 (at("C1", 2181.32), at("C1", 2182.93), "<y>ماكاروف:</y> تعدّيت حدود|كثيرة الليلة يا جون", 62),
 (T["C2"] - .10, T["D1"] - .03, "<y>برايس:</y> من اليوم..|ما فيه حدود", 68),
 (at("D2a", 2275.88), at("D2a", 2276.77), "<y>برايس:</y> بقتلك!", 82),
 (at("D2b", 2277.22), at("D2b", 2277.89), "وبقتل رئيسك!", 82),
 (at("D2c", 2278.16), at("D2c", 2280.05), "وبقتل أي واحد|يوقف بطريقي!!", 74),
 (at("D3", 2280.20), at("D3", 2281.88), "<y>ماكاروف:</y> الحرب جاية..|وما تقدر توقفها!", 62),
 (at("D4b", 2287.56), at("D4b", 2288.26), "بس..", 110),
 (at("D4b", 2288.66), at("D4b", 2289.22), "موووت!!", 140),
 (at("F3", 2308.20), at("F3", 2309.36), "لا لا لا..", 100),
 (at("F3", 2309.38), DUR + 1, "والله.. واحد <y>انتقم!</y>", 100),
]
LUT = {"cold": curve([(0, 0), (24, 26), (70, 88), (140, 170), (205, 232), (255, 255)]), "bw": curve([(0, 0), (18, 14), (60, 78), (130, 172), (200, 238), (255, 255)])}
LUT["bwl"] = curve([(0, 0), (10, 14), (36, 78), (90, 168), (160, 228), (255, 255)])
LUT["lift"] = curve([(0, 0), (12, 20), (40, 72), (90, 134), (150, 192), (215, 238), (255, 255)])
LUT["gore"] = curve([(0, 0), (24, 32), (70, 86), (130, 148), (190, 204), (255, 246)])
G = [np.random.default_rng(i).normal(0, 9, (480, 270)).astype(np.float32) for i in range(6)]
FADE = np.ones((1300, 1, 1), np.float32); FADE[-310:, 0, 0] = 1 - .96 * np.linspace(0, 1, 310) ** 1.25
def unsub(im, boxes, u=0, pad=12):
    """paint a burned-in subtitle out with the picture right above and below it, feathered edges (it sits in the dark strip under the TikTok text)"""
    im = im.copy()
    for bx in boxes:
        if len(bx) == 6 and not bx[4] <= u < bx[5]: continue
        x0, y0, x1, y1 = bx[0] - pad, bx[1] - pad, bx[2] + pad, bx[3] + pad
        a = cv2.blur(im[y0 - 6:y0, x0:x1].mean(0, keepdims=True).astype(np.float32), (31, 1)); b = cv2.blur(im[y1:y1 + 6, x0:x1].mean(0, keepdims=True).astype(np.float32), (31, 1)); v = np.linspace(0, 1, y1 - y0)[:, None, None]; p = a * (1 - v) + b * v
        m = np.zeros((y1 - y0, x1 - x0), np.float32); m[pad // 2 + 2:-(pad // 2 + 2), pad // 2 + 2:-(pad // 2 + 2)] = 1; m = cv2.GaussianBlur(m, (0, 0), pad / 4)[..., None]; r = im[y0:y1, x0:x1].astype(np.float32); im[y0:y1, x0:x1] = np.clip(r * (1 - m) + p * m, 0, 255).astype(np.uint8)
    return im
def noR2(im):
    """take the controller-button prompt out of the middle of the picture"""
    im = im.copy(); x0, y0, x1, y1 = 880, 244, 1040, 400; m = np.zeros((y1 - y0, x1 - x0), np.uint8); m[296 - y0:348 - y0, 932 - x0:986 - x0] = 255; im[y0:y1, x0:x1] = cv2.inpaint(im[y0:y1, x0:x1], m, 7, cv2.INPAINT_TELEA); return im
def look(im, kind, i):
    if kind[:2] == "bw":
        g = cv2.LUT(cv2.cvtColor(im, cv2.COLOR_BGR2GRAY), LUT[kind]); g = np.clip(g + cv2.resize(G[i % 6], (g.shape[1], g.shape[0]), interpolation=cv2.INTER_NEAREST) * .8, 0, 255).astype(np.uint8); return vignette(cv2.cvtColor(sharpen3(g), cv2.COLOR_GRAY2BGR), .45)
    if kind == "gore": im = nored(im, .85)
    return vignette(cv2.LUT(sharpen(im, .55, 1.4), LUT[kind]), .22)
def sharpen3(g): return cv2.addWeighted(g, 1.5, cv2.GaussianBlur(g, (0, 0), 1.4), -.5, 0)
def cam_file(src, t):  # upscaled facecam frame if it exists
    p = f"camsr/{src[0][2:4]}_{int(round((t - src[1]) * 60)):06d}.jpg"; return p if os.path.exists(p) else None
def video(sink, want=None):
    hook = box(HOOK, 62); seg = -1; gp = cp = None; caps = [(a, b, text(x, z, stroke=max(6, z // 11))) for a, b, x, z in C]
    tag = text("<y>قبل 3 سنين</y> 💔", 72, "Black", 8); cr = -1; f = 0
    lo, hi = (min(want), max(want)) if want is not None else (0, N)
    for i in range(N):
        if i > hi: break
        t = i / FPS
        while seg < 0 or i >= F0[S[seg][0]] + S[seg][1]:
            seg += 1; nm, nf, src, t0, sp, keys, lim, lk, sub = S[seg]
            if gp: gp.close()
            gp = Pipe(*src, t0)
        while cr + 1 < len(CAM) and i >= F0[CAM[cr + 1][0]]:
            cr += 1; cs, c0 = CAM[cr][1], CAM[cr][2]; ci = F0[CAM[cr][0]]
            if cp: cp.close()
            cp = Pipe(*cs, c0, crop=(18, 18, 338, 300))
        if i < lo: continue
        u = (i - F0[nm]) / FPS
        if nm == "A" and u > .667: u = .667 + (u - .667) * .35   # slow down on his face before he leaves the frame
        g = gp.get(t0 + u * sp); ct = c0 + (i - ci) / FPS; c = cp.get(ct)
        if want is not None and i not in want: continue
        seam = int(round(kf(SEAM, t, outc)[0])); gh = H - seam; cx, top, ch = kf(keys, u, lambda x: x); cy = top + ch / 2
        dx, dy, dz = shake(t, HIT, 20); ch = ch * (1 - dz)
        if nm == "A" and u > .22: e = .5 + .5 * np.sin(u * 95); dx += 5 * np.sin(u * 83); dy += 5 * e
        out = np.zeros((H, W, 3), np.uint8)
        gm = look(warp(unsub(g, sub, u) if sub else noR2(g) if (nm in ('D2a', 'D2b') or nm == 'D2c' and t0 + u < 2278.05) else g, cx, cy, ch, W, gh, dx, dy, lim=lim), lk, i)
        if lim is CB: gm = np.clip(gm * FADE[-gh:], 0, 255).astype(np.uint8)
        if nm == "B4" and u > .30: gm = (gm * max(0, 1 - (u - .30) / .12)).astype(np.uint8)
        if nm == "B5": gm = (gm * min(1, .25 + u / .18)).astype(np.uint8)
        for ft, fa, fd in FLASH:
            if 0 <= t - ft < fd: gm = cv2.addWeighted(gm, 1 - fa * (1 - (t - ft) / fd), np.full_like(gm, 255), fa * (1 - (t - ft) / fd), 0)
        out[seam:] = gm
        z, fx, fy = kf(CZ, t); p = cam_file(cs, ct); k = 1.
        if p: c = cv2.imread(p); k = c.shape[1] / 338
        big = [h for h in HIT if h[1] >= 1.3]; sx, sy, sz = shake(t, big, 9)
        cw = 338 / z / (1 + sz * .6); cm = warp(c, fx * k, fy * k, cw * seam / W * k, W, seam, sx, sy, lim=(0, 0, 338 * k, 300 * k), interp=cv2.INTER_CUBIC if not p else cv2.INTER_AREA)
        out[:seam] = cv2.LUT(sharpen(cm, .35 if p else .8, 1.6), curve([(0, 0), (60, 62), (128, 136), (200, 212), (255, 255)]))
        cv2.rectangle(out, (0, seam - 3), (W, seam + 2), (255, 255, 255), -1)
        if F0["B1"] <= i < F0["B2"] + 9:  # flashback tag
            a = min(1, (i - F0["B1"] + 1) / 4) * min(1, (F0["B2"] + 9 - i) / 5); y = 1548; put(out, tag, W / 2, y, al=a)
        for a, b, sp_ in caps:
            sc, al = pop(t, a, b); 
            if al > 0:
                jx = jy = 0
                if a in (C[11][0], C[0][0]): jx, jy = 6 * np.sin(t * 90), 6 * np.cos(t * 77)
                put(out, sp_, W / 2 + jx, seam + 84 + sp_.shape[0] / 2 + jy, sc, al)
        hs = 1 + .05 * max(0, 1 - t / .18); hx, hy, _ = shake(t, big, 7); put(out, hook, W / 2 + hx, seam + hy, hs)
        sink(i, out)
def auto(x, target):
    h = SR // 20; e = (x[:len(x) // h * h].reshape(-1, h, 2) ** 2).mean((1, 2)); e = e[e > e.max() * .04]; return min(17, target - 10 * np.log10(e.mean() + 1e-9))
def audio(path, rep=False):
    fv, fb = load("fight_voc.wav"), load("fight_bed.wav"); ev, eb = load("fin_voc.wav"), load("fin_bed.wav"); rv, rb = load("recap_voc.wav"), load("recap_bed.wav")
    m = Mix(DUR); mv = Mix(DUR); fx = Mix(DUR); d = {s[0]: s for s in S}
    def seg(nm, v=None, b=0, lo=None, hi=None, pre=.03, post=.06):
        """v = voice target level (None = no voices), b = game sound gain"""
        s = d[nm]; a = s[3]; z = a + s[1] / FPS * s[4]; V, B, o = (rv, rb, 126.) if s[2] is RC else ((ev, eb, 2290.) if a >= 2290.5 else (fv, fb, 2165.))
        if b is not None: m.cut(B, T[nm] - pre / s[4], o, a - pre, z + post, b, s[4], lo, hi, fi=pre, fo=post)
        if v is not None: line(nm, a, z, v)
    def line(nm, a, z, v, duck=()):
        """one spoken line, levelled to v dB; duck = (from, to, dB)"""
        s = d[nm]; V, o = (rv, 126.) if s[2] is RC else ((ev, 2290.) if a >= 2290.5 else (fv, 2165.)); x = V[int((a - o) * SR):int((z - o) * SR)].copy(); x *= 10 ** (auto(x, v) / 20)
        for p, q, g in duck:
            i, j = int((p - a) * SR), int((q - a) * SR); r = np.ones(len(x), np.float32); r[i:j] = 10 ** (g / 20); k = 480; r = np.convolve(np.pad(r, k // 2, mode="edge"), np.ones(k) / k, "same")[k // 2:-(k // 2)]; x *= r[:len(x), None]
        mv.add(x, T[nm] + (a - s[3]) / s[4], 0, .008, .03)
    seg("A", -8.5, 9)
    line("B1", 134.76, 136.93, -16.5)
    for x in ("B1", "B2"): seg(x, None, 2)
    seg("B3", -16.5, 2); seg("B4", None, 5, post=.2); seg("B5", None, 9, post=.1); line("B5", 145.88, 147.27, -16.5)
    seg("C1", None, 7); line("C1", 2181.30, 2182.97, -16); seg("C2", None, 7); line("C2", 2184.79, 2186.04, -14)
    seg("D1", None, 4); seg("D2a", -12, 4); seg("D2b", -12, 4); seg("D2c", None, 3); line("D2c", 2278.13, 2280.06, -11, [(2278.94, 2279.48, -40)])
    seg("D3", -14, 7); seg("D4a", -16, 5); seg("D4b", None, 3); line("D4b", 2287.50, 2289.23, -7, [(2288.25, 2288.69, -40)])
    seg("E1", None, 5); seg("E2", None, 6); seg("E3", None, 5); seg("E4a", None, 1, hi=300); seg("E4b", None, 4, post=.4)
    seg("F1", None, 6); seg("F2", None, 6); line("F1", 2303.20, 2305.41, -10); seg("F3", None, 9); line("F3", 2308.16, 2310.78, -11)
    # designed sound
    fx.add(whoosh(.36), T["B1"] - .24, -13); fx.add(impact(1.0), T["B1"] - .01, -6); z = fb[int((2177.1 - 2165) * SR):int((2178.2 - 2165) * SR)][::-1][::3]; fx.add(z * 3, T["B1"] - .02, -13)
    fx.add(impact(1.2, 42), at("B4", 138.62) - .01, -4); fx.add(drone(T["C1"] - T["B1"] + .3, 55), T["B1"], -24)
    fx.add(whoosh(.5), T["C1"] - .42, -18); fx.add(boom(1.2), T["C1"], -12); fx.add(riser(1.1), T["D1"] - 1.09, -20)
    for h, a in HIT[1:]: fx.add(impact(.9 + .3 * a), h - .012, -10 + 2.5 * min(a, 1.3) - (4 if a < .8 else 0))
    fx.add(drone(T["E4b"] - T["D1"], 58.3), T["D1"], -23)
    fin = at("E4b", 2301.70); fx.add(riser(2.3), fin - 2.32, -13); fx.add(beat(), T["E4a"] + .02, -7); fx.add(boom(2.2), fin - .01, -8)
    fx.add(whoosh(.35), T["F2"] - .1, -17); fx.add(impact(.7), at("F3", 2310.02), -14)
    bed = m.get().copy()
    for nm, p, q in (("D2c", 2278.94, 2279.48), ("D4b", 2288.25, 2288.69)):   # the swear words: also dip what is left of them in the game sound
        r = np.ones(len(bed), np.float32); r[int(at(nm, p) * SR):int(at(nm, q) * SR)] = 10 ** (-16 / 20); bed *= cv2.blur(r.reshape(-1, 1), (1, 1441)).ravel()[:, None]
    V = comp(mv.get()); B = sidechain(bed, V, -5); F = sidechain(fx.get(), V, -4); x = V + B + F; l, p = master(path, x); print("mix", l, "LUFS, peak", p)
    if rep:
        for a, z, tx, _ in C:
            i, j = int(a * SR), int(min(z, DUR) * SR); print(f"{a:6.2f}-{min(z, DUR):5.2f}  voice {lvl(V[i:j]):6.1f}  game {lvl(B[i:j]):6.1f}  fx {lvl(F[i:j]):6.1f}   {re.sub('<.*?>', '', tx)}")
        e = env(x, 400)[::SR // 2]; print("half-second levels:", *[f"{20 * np.log10(v):.0f}" for v in e])

if __name__ == "__main__":
    if sys.argv[1] == "frames":   # frames NAME f f f ... at 540 px wide, 5 per row
        fr = []; video(lambda i, f: fr.append(cv2.resize(f, (540, 960), interpolation=cv2.INTER_AREA)), set(map(int, sys.argv[3:])))
        while len(fr) % 5: fr.append(np.zeros((960, 540, 3), np.uint8))
        cv2.imwrite(f"look/{sys.argv[2]}.jpg", np.vstack([np.hstack(fr[i:i + 5]) for i in range(0, len(fr), 5)]), [cv2.IMWRITE_JPEG_QUALITY, 88])
    elif sys.argv[1] == "audio": audio("fahd_mix.wav", True)
    elif sys.argv[1] == "part":   # part OUT f0 f1 : video only
        a, b = int(sys.argv[3]), min(N, int(sys.argv[4])); o = Out(sys.argv[2], None); video(lambda i, f: o.write(f), range(a, b)); o.close(); print(sys.argv[2], b - a)
    elif sys.argv[1] == "check":   # facecam frames that are still missing their sharpened version
        cr = -1; miss = []
        for i in range(N):
            while cr + 1 < len(CAM) and i >= F0[CAM[cr + 1][0]]: cr += 1
            if not cam_file(CAM[cr][1], CAM[cr][2] + (i - F0[CAM[cr][0]]) / FPS): miss.append(i)
        print(N, "missing", miss)
    elif sys.argv[1] == "sheet":
        a, b, st_ = map(int, sys.argv[3:6]); want = set(range(a, min(b, N), st_)); fr = []
        def sink(i, f):
            f = cv2.resize(f, (270, 480), interpolation=cv2.INTER_AREA); cv2.putText(f, f"{i}", (4, 16), 0, .5, (0, 255, 0), 2); fr.append(f)
        video(sink, want); cols = 10
        while len(fr) % cols: fr.append(np.zeros((480, 270, 3), np.uint8))
        cv2.imwrite(f"look/{sys.argv[2]}.jpg", np.vstack([np.hstack(fr[i:i + cols]) for i in range(0, len(fr), cols)]), [cv2.IMWRITE_JPEG_QUALITY, 86]); print(N, DUR, {k: v for k, v in F0.items()})
    else:
        draft = "draft" in sys.argv; audio("fahd_mix.wav"); o = Out(sys.argv[1], "fahd_mix.wav", draft=draft); video(lambda i, f: o.write(f)); o.close(); print(sys.argv[1], N, DUR)
