"""Hero clip 2: 90 vs 780 FPS (Cambotar). usage: cambo.py frames NAME f.. | sheet NAME f0 f1 step | audio | part OUT f0 f1"""
import sys, os, numpy as np, cv2
from herolib import *
CM = "/home/user/src/cambo.mp4"; SEAM = 860; PH = H - SEAM; HY = SEAM + 34
HOOK = "وحدة 90 فريم.. والثانية 780! 😳|أي وحدة الـ780؟ 1 ولا 2 👇"
# his voice = the camera (lip sync): beat, source start, frames, camera box (T small top-left, B small bottom-left, L large), zoom
V = [("V1", 1202.62, 42, "T", 1.0), ("V2a", 1063.84, 54, "T", 1.0), ("V2b", 1078.07, 20, "T", 1.1), ("V2b", 1079.17, 49, "T", 1.1), ("V3", 1124.59, 27, "B", 1.0), ("V3", 1125.69, 14, "B", 1.1),
     ("S1", 1128.13, 54, "L", 1.0), ("S2", 1138.05, 67, "L", 1.0), ("S3a", 1159.17, 36, "L", 1.0), ("S3b", 1163.91, 48, "L", 1.07), ("S3b", 1165.70, 14, "L", 1.07), ("S4a", 1172.46, 21, "L", 1.0), ("S4b", 1177.74, 26, "L", 1.07),
     ("V4a", 1200.66, 12, "B", 1.0), ("V4b", 1201.28, 35, "B", 1.06), ("R", 1204.71, 21, "T", 1.0), ("R", 1205.57, 98, "T", 1.0), ("C", 1213.30, 48, "T", 1.0), ("C", 1215.02, 22, "T", 1.08), ("D", 1215.7533, 60, "T", 1.0), ("E", 1232.11, 45, "T", 1.0), ("E", 1233.60, 27, "hold", 1.0)]
F0, FV, n = {}, [], 0
for b, a, k, *_ in V: F0.setdefault(b, n); FV.append(n); n += k
N = n; DUR = N / FPS; B_ = list(F0); T = {b: f / FPS for b, f in F0.items()}; END = {b: (F0[B_[i + 1]] if i + 1 < len(B_) else N) / FPS for i, b in enumerate(B_)}
def at(t):
    """output time of a moment in his speech"""
    for (b, a, k, c, _), f in zip(V, FV):
        if a - .03 <= t <= a + k / FPS + .03 and c != "hold": return f / FPS + (t - a)
    raise ValueError(t)
O1, O2 = 137.487, 127.7   # run 1 = run 2 - offset (same camera path, checked frame by frame)
GX = (440, 75, 1480, 900)
# lower picture: beat -> (kind, source start, speed, crop keys, highlight boxes)
UIK = lambda y, x=275, w1=500, w0=960, ti=.12, d=.32: [(0, 490, y, w0), (ti, 490, y, w0), (ti + d, x, y, w1), (9, x, y, w1 - 60)]
LOW = {
 "V1": ("split", 1206.0, 1.0, [(0, 960, 480, 825), (1.4, 960, 470, 770)]),
 "V2a": ("game", 1089.95, 1.0, [(0, 980, 480, 825), (1.8, 980, 480, 760)]),
 "V2b": ("game", 1095.95, 1.0, [(0, 960, 480, 825), (2.3, 940, 470, 740)]),
 "V3": ("game", 1098.25, 1.0, [(0, 940, 470, 740), (1.37, 940, 470, 640)]),
 "S1": ("ui", 1130.62, 1.0, UIK(470), [(.62, 1.15, (104, 472, 444, 516)), (1.17, 9, (92, 412, 452, 456))]),
 "S2": ("ui", 1138.05, 1.0, UIK(520), [(.42, 9, (104, 466, 444, 510))]),
 "S3a": ("ui", 1159.0, 1.0, [(0, 490, 449, 960), (.08, 490, 449, 960), (.36, 275, 449, 500), (.55, 275, 449, 500), (.78, 310, 340, 520), (9, 310, 340, 480)], [(.36, .56, (102, 427, 446, 471)), (.80, 9, (92, 318, 520, 362))]),
 "S3b": ("ui", 1163.91, 1.0, [(0, 330, 600, 640), (.3, 270, 640, 520), (.72, 250, 716, 440), (1.08, 250, 716, 440), (1.3, 300, 500, 520), (9, 300, 500, 470)], [(.74, 1.08, (74, 724, 416, 768)), (1.28, 9, (92, 464, 452, 508))]),
 "S4a": ("ui", 1172.55, .72, [(0, 490, 528, 960), (.12, 490, 528, 960), (.4, 330, 644, 640), (9, 330, 644, 600)], [(.18, 9, (92, 622, 520, 666))]),
 "S4b": ("ui", 1177.50, .40, [(0, 270, 780, 520), (.26, 250, 826, 440), (9, 250, 826, 410)], [(.28, 9, (74, 815, 416, 859))]),
 "V4a": ("ui", 1200.60, .8, [(0, 490, 290, 960), (.4, 640, 285, 640)], [(.02, 9, (90, 258, 948, 304))]),
 "V4b": ("game", 1203.56, 1.1, [(0, 960, 480, 800), (1.2, 960, 480, 825)]),
 "R": ("game", 1213.05, 1.0, [(0, 960, 480, 825), (1.1, 960, 480, 720), (1.9, 960, 470, 650), (2.0, 960, 480, 800), (4.0, 960, 480, 740)]),
 "C": ("split", 1206.0, 1.0, [(0, 960, 480, 825), (2.4, 960, 500, 740)]),
 "D": ("split", 1208.34, .55, [(0, 960, 500, 740), (2.0, 960, 510, 700)]),
 "E": ("card", 1214.0, .5, [(0, 960, 480, 825), (2.6, 960, 480, 760)]),
}
Y7, Y8, Y87 = at(1205.75), at(1206.68), at(1208.44)   # "770", "780", "قربنا على 800"
C = [  # captions: start, end, text, size
 (-.2, at(1203.42), "لاحظوا الفرق", 74), (at(1203.42), T["V2a"] - .02, "اللي صار <y>بالفريمات!</y>", 74),
 (T["V2a"] + .02, at(1064.5), "إحنا حالياً", 74), (at(1064.5), END["V2a"] - .02, "على <y>أعلى إعدادات</y>", 74),
 (T["V2b"] + .02, at(1079.55), "والفريمات تقريباً", 74), (at(1079.55), END["V2b"] - .02, "<y>90 فريم</y> بالثانية", 74),
 (T["V3"] + .02, at(1125.70), "بدنا نعمل الفريمات", 74), (at(1125.70), END["V3"] - .02, "<y>أقصى إشي!</y>", 88),
 (T["S1"] + .02, END["S1"] - .05, "بدنا نطفي <y>Ray_Tracing</y>", 74),
 (T["S2"] + .02, at(1138.98), "نحطها <y>متوازن</y>", 80), (at(1138.98), END["S2"] - .03, "مش الأقصى ولا فائقة", 74),
 (T["S3a"] + .02, END["S3a"] - .02, "نعمل <y>توليد إطارات</y> DLSS", 70),
 (T["S3b"] + .02, at(1165.27), "ونحطه <y>6X</y>", 88), (at(1165.27), END["S3b"] - .03, "أعلى إشي! 🔥", 84),
 (T["S4a"] + .02, END["S4a"] - .01, "نروح على <y>DLSS</y>", 78), (T["S4b"] + .01, END["S4b"] - .03, "خلينا نروح على <y>جودة</y>", 74),
 (T["V4a"] + .02, END["V4a"] - .01, "يلا!", 90), (T["V4b"] + .04, END["V4b"] - .03, "اختبار أداء مرة ثانية", 74),
 (T["R"] + .02, Y7 - .01, "وصلنا لـ..", 80), (Y7 - .01, Y8 - .01, "<y>770..</y>", 90), (Y8 - .01, at(1207.96), "<y>780 فريم</y> بالثانية!!", 78), (at(1208.0), END["R"] - .02, "قربنا على <y>800!!</y> 🔥", 84),
 (T["C"] + .02, at(1214.45), "أنا ما بنكر إنه فيه", 74), (at(1214.45), END["C"] - .02, "<y>فرق واضح</y> بالصورة", 78),
 (T["D"] + .02, at(1216.72), "ولكن ما زالت اللعبة", 74), (at(1216.72), END["D"] - .04, "الجرافيكس تبعتها <y>لطيفة</y>", 72),
 (T["E"] + .02, T["E"] + 1.52, "بس لك تجرب شو أفضل لك", 66),
]
HIT = [(Y8, 1.6), (T["D"] + .03, 1.3), (T["V2a"] + .01, .6), (at(1079.57), .7)] + [(T[b] + u, .45) for b, u in (("S1", 1.13), ("S2", .42), ("S3a", .55), ("S3b", 1.08), ("S4b", .28))]
CLICK = [T["S1"] + 1.13, T["S2"] + .42, T["S3a"] + .55, T["S3b"] + 1.08, T["S4b"] + .28, T["V4a"] + .1]
DARK = [T[b] for b in ("S1", "S2", "S3a", "S4a")]   # menu shots start dark, so no strong flash there
CUT = [T[b] for b in ("V2a", "S1", "S2", "S3a", "S4a", "V4b", "R", "C", "E")]
STEP = {"S1": (1, "تتبّع الأشعة: OFF"), "S2": (2, "الجرافيكس: متوازن"), "S3a": (3, "توليد الإطارات: 6X"), "S3b": (3, "توليد الإطارات: 6X"), "S4a": (4, "DLSS: جودة"), "S4b": (4, "DLSS: جودة")}
LUTG = curve([(0, 0), (30, 26), (90, 98), (160, 180), (220, 238), (255, 255)]); LUTU = curve([(0, 0), (12, 18), (40, 74), (90, 150), (150, 212), (255, 255)])
def vivid(im, s=1.18):
    im = cv2.LUT(im, LUTG).astype(np.float32); g = im.mean(2, keepdims=True); return np.clip(g + (im - g) * s, 0, 255).astype(np.uint8)
def circle(num, r=58, fg=(0, 0, 0, 255), bg=YEL):
    im = Image.new("RGBA", (2 * r + 24, 2 * r + 24)); d = ImageDraw.Draw(im); d.ellipse((10, 12, 2 * r + 14, 2 * r + 16), fill=(0, 0, 0, 130)); im = im.filter(ImageFilter.GaussianBlur(5)); d = ImageDraw.Draw(im); d.ellipse((12, 12, 2 * r + 12, 2 * r + 12), fill=bg, outline=(0, 0, 0, 255), width=6)
    F = ImageFont.truetype(FD % "Black", int(r * 1.35)); d.text((r + 12, r + 14), str(num), font=F, anchor="mm", fill=fg); return np.asarray(im).astype(np.float32)
def pill(num, tx, size=58):
    """white label with a yellow 1/4 counter on its right"""
    F = ImageFont.truetype(FD % "ExtraBold", size, layout_engine=ImageFont.Layout.RAQM); w = [x for x, _ in words(tx)]; sp = int(size * .27); dr = wdir; ln = [int(F.getlength(x, direction=dr(x))) for x in w]; tw = sum(ln) + sp * (len(w) - 1); bw = 150; hh = int(size * 1.75); W0 = tw + bw + 78; M = 22
    im = Image.new("RGBA", (W0 + 2 * M, hh + 2 * M)); d = ImageDraw.Draw(im); d.rounded_rectangle((M, M + 6, M + W0, M + hh + 6), 24, fill=(0, 0, 0, 140)); im = im.filter(ImageFilter.GaussianBlur(9)); d = ImageDraw.Draw(im); d.rounded_rectangle((M, M, M + W0, M + hh), 24, fill=WHITE); d.rounded_rectangle((M + W0 - bw, M, M + W0, M + hh), 24, fill=YEL); d.rectangle((M + W0 - bw, M, M + W0 - bw + 30, M + hh), fill=YEL)
    d.text((M + W0 - bw / 2, M + hh / 2 + 2), f"{num}/4", font=ImageFont.truetype(FD % "Black", int(size * .92)), anchor="mm", fill=BLACK); x = M + W0 - bw - 34
    for t_, l in zip(w, ln): d.text((x, M + hh / 2 + size * .33), t_, font=F, anchor="rs", direction=dr(t_), fill=BLACK); x -= l + sp
    return np.asarray(im).astype(np.float32)
def card(k, size=54):
    """the 4 settings as a list to save; k = lines shown"""
    L = ["تتبّع الأشعة: OFF", "الجرافيكس: متوازن", "توليد الإطارات: 6X", "DLSS: جودة"]; F = ImageFont.truetype(FD % "ExtraBold", size, layout_engine=ImageFont.Layout.RAQM); LH = 84; W0, H0, M = 700, LH * 4 + 36, 24
    im = Image.new("RGBA", (W0 + 2 * M, H0 + 2 * M)); d = ImageDraw.Draw(im); d.rounded_rectangle((M, M + 6, M + W0, M + H0 + 6), 30, fill=(0, 0, 0, 150)); im = im.filter(ImageFilter.GaussianBlur(10)); d = ImageDraw.Draw(im); d.rounded_rectangle((M, M, M + W0, M + H0), 30, fill=WHITE)
    for i in range(k):
        y = M + 18 + LH * i + LH // 2; d.ellipse((M + W0 - 90, y - 31, M + W0 - 28, y + 31), fill=YEL); d.text((M + W0 - 59, y + 1), str(i + 1), font=ImageFont.truetype(FD % "Black", 42), anchor="mm", fill=BLACK); x = M + W0 - 112
        for w, _ in words(L[i]): dr = wdir(w); d.text((x, y + size * .33), w, font=F, anchor="rs", direction=dr, fill=BLACK); x -= int(F.getlength(w, direction=dr)) + int(size * .27)
        if i < 3: d.line((M + 34, y + LH // 2, M + W0 - 34, y + LH // 2), fill=(0, 0, 0, 40), width=2)
    return np.asarray(im).astype(np.float32)
_num = {}; XR, XL = 760, 270
TOP = np.clip((np.arange(PH, dtype=np.float32) - 236) / 70, 0, 1)[:, None, None]; TOP = .12 + .88 * TOP * TOP * (3 - 2 * TOP)   # quiet area behind the caption on menu shots
def number(v, col=YEL, size=250, unit=True):
    """big FPS counter"""
    k = (v, col, size, unit)
    if k not in _num:
        F = ImageFont.truetype(FD % "Black", size); G = ImageFont.truetype(FD % "Black", int(size * .36)); s = str(v); w1 = int(F.getlength(s)); w2 = int(G.getlength("FPS")) if unit else 0; g = int(size * .1) if unit else 0; Wd, Ht = w1 + w2 + g + 90, int(size * 1.25); st_ = Image.new("RGBA", (Wd, Ht)); d = ImageDraw.Draw(st_); b = int(size * 1.0); sw = max(8, size // 16)
        for col_, sw_ in ((BLACK, sw), (col, 0)):
            d.text((45, b), s, font=F, anchor="ls", fill=col_, stroke_width=sw_, stroke_fill=col_)
            if unit: d.text((45 + w1 + g, b), "FPS", font=G, anchor="ls", fill=WHITE if col_ != BLACK else BLACK, stroke_width=sw_, stroke_fill=BLACK if col_ == BLACK else None)
        sh = Image.new("RGBA", (Wd, Ht)); sh.paste((0, 0, 0, 150), (0, 0, Wd, Ht), st_.split()[3]); _num[k] = np.asarray(Image.alpha_composite(sh.filter(ImageFilter.GaussianBlur(12)), st_)).astype(np.float32)
    return _num[k]
def stacked(s, col, size=215):
    """number over FPS (split picture)"""
    k = ("s", s, col, size)
    if k not in _num:
        F = ImageFont.truetype(FD % "Black", size); G = ImageFont.truetype(FD % "Black", int(size * .36)); w = int(F.getlength(s)); Wd, Ht = max(w, int(G.getlength("FPS"))) + 90, int(size * 1.62); st_ = Image.new("RGBA", (Wd, Ht)); d = ImageDraw.Draw(st_); sw = max(8, size // 16)
        for c1, s1 in ((BLACK, sw), (col, 0)): d.text((Wd // 2, int(size * .98)), s, font=F, anchor="ms", fill=c1, stroke_width=s1, stroke_fill=c1); d.text((Wd // 2, int(size * 1.42)), "FPS", font=G, anchor="ms", fill=BLACK if s1 else WHITE, stroke_width=s1, stroke_fill=BLACK)
        sh = Image.new("RGBA", (Wd, Ht)); sh.paste((0, 0, 0, 150), (0, 0, Wd, Ht), st_.split()[3]); _num[k] = np.asarray(Image.alpha_composite(sh.filter(ImageFilter.GaussianBlur(12)), st_)).astype(np.float32)
    return _num[k]
def sr_file(box, t): p = f"camsr_c/om_{int(round(t * 60)):06d}.jpg"; return p if os.path.exists(p) else None
FACE = {"S1": 1345, "S2": 1445, "S3a": 1390, "S3b": 1400, "S4a": 1440, "S4b": 1440}
def video(sink, want=None):
    hook = box(HOOK, 60); caps = [(a, b, text(x, z, stroke=max(6, z // 11))) for a, b, x, z in C]; big = [h for h in HIT if h[1] >= 1.3]
    c1, c2 = circle(1), circle(2); q = stacked("؟", WHITE); pills = {b: pill(*v) for b, v in STEP.items()}; cards = [card(k) for k in range(5)]; ask = text("<y>كم صار فريمك؟</y> 👇", 78, "Black", 9); tagp = box("RTX_5090 - أعلى إعدادات", 46, weight="ExtraBold", px=26, py=8, r=20)
    lo, hi = (min(want), max(want)) if want is not None else (0, N); vi = bi = -1; cp = gp = gp1 = None; last = None
    for i in range(N):
        if i > hi: break
        t = i / FPS
        while vi + 1 < len(V) and i >= FV[vi + 1]:
            vi += 1; vb, va, vk, vc, vz = V[vi]
            if cp: cp.close()
            cp = Pipe(CM, 0, va, crop={"T": (50, 28, 350, 280), "B": (105, 746, 350, 280), "L": (1030, 60, 886, 760), "hold": (50, 28, 350, 280)}[vc]) if vc != "hold" else Pipe(CM, 0, V[vi - 1][1] + (V[vi - 1][2] - 1) / FPS, crop=(50, 28, 350, 280))
        while bi + 1 < len(B_) and i >= F0[B_[bi + 1]]:
            bi += 1; bn = B_[bi]; kind, s0, sp, keys, *hl = LOW[bn]
            for p in (gp, gp1):
                if p: p.close()
            gp = Pipe(CM, 0, s0); gp1 = Pipe(CM, 0, s0 - O1) if kind == "split" else None
        if i < lo: continue
        u = t - T[bn]; g = gp.get(s0 + u * sp); g1 = gp1.get(s0 - O1 + u * sp) if gp1 else None; uv = (i - FV[vi]) / FPS
        ct = va + uv if vc != "hold" else V[vi - 1][1] + (V[vi - 1][2] - 1) / FPS; c = cp.get(ct)
        if want is not None and i not in want: continue
        out = np.zeros((H, W, 3), np.uint8); dx, dy, dz = shake(t, HIT, 16); a, b, cc = kf(keys, u)
        # ---- lower picture
        if kind == "ui":
            hh = cc * PH / W; cy = b + .085 * hh; ox, oy = a - cc / 2, cy - hh / 2; k = W / cc; gm = warp(g, a, cy, hh, W, PH, dx * .5, dy * .5); gm = cv2.LUT(sharpen(gm, .5, 1.2), LUTU)
            if a + cc / 2 > 1016: gm[:, int((1016 - ox) * k):] = (18, 16, 14)
            gm = (gm * TOP).astype(np.uint8)
            if bn == "V4a": yy = oy + np.arange(PH, dtype=np.float32) / k; gm = (gm * np.clip((690 - yy) / 60, 0, 1)[:, None, None]).astype(np.uint8)
            for t0, t1, (x0, y0, x1, y1) in hl[0]:
                if t0 <= u < t1:
                    e = outc((u - t0) / .14); gr = 1.18 - .18 * e; mx, my = (x0 + x1) / 2, (y0 + y1) / 2; w2, h2 = (x1 - x0) / 2 * gr, (y1 - y0) / 2 * gr + 3; P0 = (int((mx - w2 - ox) * k), int((my - h2 - oy) * k)); P1 = (int((mx + w2 - ox) * k), int((my + h2 - oy) * k))
                    m = np.full((PH, W), .42 + .58 * (1 - e), np.float32); cv2.rectangle(m, P0, P1, 1., -1); gm = (gm * cv2.GaussianBlur(m, (0, 0), 7)[..., None]).astype(np.uint8); cv2.rectangle(gm, P0, P1, (0, 0, 0), 14, cv2.LINE_AA); cv2.rectangle(gm, P0, P1, (0, 212, 255), 8, cv2.LINE_AA)
        else:
            lim = GX; cy = b; mk = lambda im: vivid(sharpen(warp(im, a, cy, cc * (1 - dz * .8), W, PH, dx, dy, lim=lim), .45, 1.3)); gm = mk(g)
            if kind == "split":   # right = run 2 (780), left = run 1 (90)
                L_ = mk(g1); dv = 540 + (16 * np.sin(u * 4) if bn == "V1" else 0)
                if bn == "C": dv = kf([(0, 540), (.12, 540), (.85, 170), (1.7, 910), (2.33, 540)], u)[0]
                dv = int(dv); gm[:, :dv] = L_[:, :dv]; cv2.rectangle(gm, (dv - 5, 0), (dv + 4, PH), (255, 255, 255), -1)
                if bn == "D" and t >= T["D"] + .03:   # the winner: yellow frame, the other half steps back
                    e = min(1, (t - T["D"] - .03) / .15); gm[:, :dv - 5] = (gm[:, :dv - 5] * (1 - .42 * e)).astype(np.uint8); cv2.rectangle(gm, (dv + 2, 6), (W - 8, PH - 8), (0, 212, 255), 14)
            elif kind == "card": gm = (cv2.GaussianBlur(gm, (0, 0), 9) * (1 - .5 * min(1, u / .2))).astype(np.uint8)
        for ft, fa, fd in [(x, .55, .10) for x in CUT if x not in DARK] + [(x, .16, .08) for x in DARK] + [(Y8, 1., .16), (T["D"] + .03, .9, .14)]:
            if 0 <= t - ft < fd: gm = cv2.addWeighted(gm, 1 - fa * (1 - (t - ft) / fd), np.full_like(gm, 255), fa * (1 - (t - ft) / fd), 0)
        out[SEAM:] = gm
        # ---- his camera
        sx, sy, sz = shake(t, big, 8); z = vz * (1 + .03 * uv) * (1 + sz * .5)
        if vc == "L":
            cw = 868 / z; hh = cw * SEAM / W; fx = np.clip(FACE[vb] - 1030, cw / 2, 886 - cw / 2); cm = warp(c, fx, 30 + 707 / 2 - 8 * (z - 1), hh, W, SEAM, sx, sy, lim=(0, 0, 886, 760)); cm = sharpen(cm, .5, 1.3)
        else:
            if vc == "hold": z = 1.045 + .03 * uv
            f = sr_file(vc, ct); k = 1.
            if f: c = cv2.imread(f); k = c.shape[1] / 350
            hh = 244 / z; cm = warp(c, 172 * k, (6 + 122 - 6 * (z - 1)) * k, hh * k, W, SEAM, sx, sy, lim=(0, 0, 350 * k, 280 * k), interp=cv2.INTER_AREA if f else cv2.INTER_CUBIC); cm = sharpen(cm, .35 if f else .8, 1.5)
        out[:SEAM] = cv2.LUT(cm, curve([(0, 0), (60, 66), (128, 142), (200, 216), (255, 255)])); cv2.rectangle(out, (0, SEAM - 3), (W, SEAM + 2), (255, 255, 255), -1)
        # ---- graphics
        if kind == "split":
            rv = bn == "D"; e = outc((t - T["D"] - .03) / .16) if rv else 0
            for sp_, x in ((c1, XR), (c2, XL)): put(out, sp_, x + dx * .3, 1222, 1 + .06 * np.sin(t * 6 + x))
            if not rv or t < T["D"] + .03:
                for x in (XR, XL): put(out, q, x, 1448, 1 + .05 * np.sin(t * 6 + x))
            else:
                put(out, stacked("780", YEL), XR + dx, 1448 + dy, (.6 + .4 * e) * (1 + .12 * max(0, 1 - (t - T["D"]) / .3))); put(out, stacked("90", WHITE), XL + dx, 1448 + dy, .6 + .4 * e)
        if bn in ("V2b", "V3"):
            s_ = at(1079.57); jx = 7 * np.sin(t * 71) if bn == "V3" else 0
            if t >= s_: e = outc((t - s_) / .14); put(out, number(90, WHITE, 270), 540 + jx, 1370, (.55 + .45 * e) * (1 + .1 * max(0, 1 - (t - s_) / .3)))
        if bn in ("V2a", "V2b"): put(out, tagp, 540, 1540, al=min(1, (t - T["V2a"]) / .15))
        if bn in STEP: e = outc((t - T[bn if bn[-1] != "b" or bn == "S1" else bn[:-1] + "a"]) / .16) if bn[-1] in "ab" else outc(u / .16); put(out, pills[bn], 540 + (1 - e) * 420, 1508, al=e)
        if bn == "R":
            if t < Y7: v = int(90 + 680 * ease((t - T["R"]) / (Y7 - T["R"])) ** 1.35)
            elif t < Y8: v = int(770 + 9 * (t - Y7) / (Y8 - Y7))
            else: v = 780
            pz = 1 + .16 * max(0, 1 - (t - Y8) / .35) if t >= Y8 else .86 + .1 * (t - T["R"]) / (Y8 - T["R"])
            if t >= Y87: pz += .05 * abs(np.sin((t - Y87) * 13))
            put(out, number(v, YEL if v >= 770 else WHITE, 300), 540 + dx * 1.4, 1410 + dy * 1.4, pz)
        if bn == "E":
            k = min(4, 1 + int(u / .13)); e = outc(u / .18); put(out, cards[k], 540, 1300, .8 + .2 * e, e)
            if u > .7: sc, al = pop(u, .7, 99); put(out, ask, 540, 1566, sc * (1 + .03 * np.sin(u * 9)), al)
        for a_, b_, s_ in caps:
            sc, al = pop(t, a_, b_)
            if al > 0: put(out, s_, W / 2, HY + 88 + s_.shape[0] / 2, sc, al)
        hx, hy, _ = shake(t, big, 7); put(out, hook, W / 2 + hx, HY + hy, 1 + .05 * max(0, 1 - t / .18)); sink(i, out)
if __name__ == "__main__":
    m = sys.argv[1]
    if m in ("frames", "sheet"):
        fr = []; sz, cols = ((540, 960), 5) if m == "frames" else ((270, 480), 10); want = set(map(int, sys.argv[3:])) if m == "frames" else set(range(int(sys.argv[3]), min(N, int(sys.argv[4])), int(sys.argv[5])))
        def sink(i, f): f = cv2.resize(f, sz, interpolation=cv2.INTER_AREA); cv2.putText(f, str(i), (4, 16), 0, .5, (0, 255, 0), 2); fr.append(f)
        video(sink, want)
        while len(fr) % cols: fr.append(np.zeros_like(fr[0]))
        cv2.imwrite(f"look/{sys.argv[2]}.jpg", np.vstack([np.hstack(fr[i:i + cols]) for i in range(0, len(fr), cols)]), [cv2.IMWRITE_JPEG_QUALITY, 88]); print(N, DUR, F0)
    elif m == "audio": from cambo_snd import audio; audio("cambo_mix.wav", True)
    elif m == "part": a, b = int(sys.argv[3]), min(N, int(sys.argv[4])); o = Out(sys.argv[2], None); video(lambda i, f: o.write(f), range(a, b)); o.close(); print(sys.argv[2], b - a)
