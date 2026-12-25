"""sound for the Cambotar clip: his voice, an own synthesised beat, and effects tied to the picture"""
import numpy as np
from herolib import *
from cambo import V, C, T, FV, N, DUR, CLICK, CUT, Y7, Y8, Y87, at, END
BEAT = .5; G0 = Y8 % BEAT            # 120 BPM, a beat lands exactly on "780"
A2 = 110.0
def nt(semi, base=A2): return base * 2 ** (semi / 12)
def kick():
    t = tt(.32); f = 47 + 95 * np.exp(-t / .028); return st(np.tanh(2.2 * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / .11)) * .8)
def hat(o=False):
    t = tt(.16 if o else .06); n = rng.standard_normal(len(t)); return st(band(n, 7500, 15000) * np.exp(-t / (.05 if o else .014)) * .5)
def clap():
    t = tt(.24); n = rng.standard_normal(len(t)); e = np.exp(-t / .055) + .6 * np.exp(-np.abs(t - .011) / .003) + .5 * np.exp(-np.abs(t - .022) / .003); return st(band(n, 900, 5200) * e * .45)
def bass(f, d=.24):
    t = tt(d); x = sum(np.sin(2 * np.pi * f * k * t) / k * np.exp(-((f * k) / 520) ** 2) for k in range(1, 12)); return st(np.tanh(1.6 * x) * np.minimum(1, t / .004) * np.exp(-t / .16) * .6)
def pluck(f, d=.5):
    t = tt(d); x = sum(np.sin(2 * np.pi * f * k * (1 + .0006 * k) * t) / k ** 1.25 * np.exp(-t * (5 + 3.2 * k)) for k in range(1, 9)); return st(x * np.minimum(1, t / .002) * .4)
def pad(fs, d, cut=900):
    t = tt(d); x = 0
    for f in fs:
        for det in (-.4, 0, .43): x = x + sum(np.sin(2 * np.pi * (f + det) * k * t + k * f) / k * np.exp(-((f * k) / cut) ** 2) for k in range(1, 9))
    return st(np.tanh(.25 * x) * np.minimum(1, t / .15) * np.minimum(1, (d - t) / .15) * .5)
def click():
    t = tt(.05); return st((np.sin(2 * np.pi * 2300 * t) * np.exp(-t / .004) + .8 * np.sin(2 * np.pi * 760 * t) * np.exp(-t / .012) + .35 * rng.standard_normal(len(t)) * np.exp(-t / .002)) * .7)
def blip(f, d=.07, dec=.02):
    t = tt(d); return st((np.sin(2 * np.pi * f * t) + .3 * np.sin(4 * np.pi * f * t)) * np.exp(-t / dec) * np.minimum(1, t / .0015) * .5)
def bell(fs, d=1.6):
    t = tt(d); x = 0
    for i, f in enumerate(fs):
        for m, a, q in ((1, 1, .55), (2.76, .45, .22), (5.4, .22, .09)): x = x + a * np.sin(2 * np.pi * f * m * t) * np.exp(-t / q)
    return st(x / len(fs) * .55 * np.minimum(1, t / .002))
def level(x, v):
    e = env(x, 40); e = e[e > 10 ** (-42 / 20)]; r = 20 * np.log10(np.sqrt((e ** 2).mean())) if len(e) > 2000 else v; return x * 10 ** (np.clip(v - r, -3, 11) / 20)
CH = [(0, 3, 7), (-4, 0, 3), (3, 7, 10), (-2, 2, 5)]; RT = [0, -4, 3, -2]   # Am F C G
def music():
    m = Mix(DUR); q0, q1, q2, q3, q4 = T["S1"], T["V4a"], Y8 - .5, Y8, T["C"]; k = 0
    n0 = int(np.floor((0 - G0) / BEAT)); n8 = int((DUR - G0) / (BEAT / 2)) + 1
    for e in range(n0 * 2, n8):
        t = G0 + e * BEAT / 2
        if t < -.01 or t > DUR - .06: continue
        ch = ((e // 8) % 4); f = CH[ch]; on = e % 2 == 0; bt = (e // 2) % 4
        part = "a" if t < q0 - .02 else "b" if t < q1 - .02 else "c" if t < q2 else "x" if t < q3 - .02 else "d" if t < q4 - .02 else "e" if t < T["D"] - .02 else "f"
        if part == "x": continue
        full = part in "bdf"
        if on and part != "e": m.add(kick(), t, -4 if full else -8)
        if full and on and bt % 2 == 1: m.add(clap(), t, -10)
        if not on: m.add(hat(part in "df"), t, -13 if full else -17)
        elif part in "df": m.add(hat(), t, -19)
        if part in "abdf" and (e % 8) in (0, 3, 4, 6, 7): m.add(bass(nt(RT[ch], 55.)), t, -7 if full else -11)
        ar = [f[0], f[1], f[2], f[1], f[0] + 12, f[2], f[1], f[2]][e % 8]
        if part in "bdf": p = pluck(nt(ar, 440. if part in "df" else 220.)); m.add(p, t, -13); m.add(p, t + .375, -21)
        elif part in "ce": p = pluck(nt(ar, 440.)); m.add(p, t, -17 + (3 if part == "c" else 0)); m.add(p, t + .375, -24)
    for b in range(int(DUR / 2) + 1):
        t = G0 - BEAT * 4 + b * 2.0 + (BEAT * 4 if G0 > 0 else 0); c = CH[int(round((t - G0) / 2.0)) % 4]
        if t < q2 - .2 or t >= q3 - .1: d = 2.05 if not (t < q2 < t + 2.05) else q2 - t; m.add(pad([nt(s, 110.) for s in c], d), t, -17)
    return m.get()
def audio(path, rep=False):
    x = np.load("cb/voice.npy"); mv, fx = Mix(DUR), Mix(DUR); i = 0
    while i < len(V):   # neighbouring cuts of one phrase are levelled together
        b = V[i][0]; g = [k for k in range(i, len(V)) if V[k][0] == b and V[k][3] != 'hold']; i0 = i; seg = [x[int(round((V[k][1] - 1060) * SR)):int(round((V[k][1] - 1060 + V[k][2] / FPS) * SR))] for k in g]; y = level(np.concatenate(seg), -16.); p = 0
        for k, s in zip(g, seg): mv.add(y[p:p + len(s)], FV[k] / FPS, 0, .006, .012); p += len(s)
        i = g[-1] + 1
        while i < len(V) and V[i][3] == 'hold': i += 1   # last second: only the beat, his next sentence stays out
    for c in CUT: fx.add(whoosh(.34), c - .2, -19)
    fx.add(impact(.8), 0, -13); fx.add(boom(1.5), T["V2a"] + .02, -11); fx.add(impact(.8), at(1079.57), -13)
    for c in CLICK: fx.add(click(), c, -5)
    fx.add(riser(Y8 - T["V4a"]), T["V4a"], -10)
    k, t = 0, T["R"]                           # counter: ticks get faster and higher up to 780
    while t < Y8 - .02: u = (t - T["R"]) / (Y8 - T["R"]); fx.add(blip(900 + 1300 * u, .05, .012), t, -20 + 4 * u); t += .11 - .055 * u
    fx.add(impact(1.25, 44), Y8 - .01, -5); fx.add(boom(2.0), Y8, -11); fx.add(bell([880, 1108.7, 1318.5]), Y8, -17)
    fx.add(impact(.8), Y87, -14)
    for a, b in ((T["C"] + .12, .7), (T["C"] + .9, .8)): fx.add(whoosh(b, 300, 2600), a, -20)
    fx.add(riser(1.2), T["D"] - 1.19, -20); fx.add(impact(1.1, 46), T["D"] + .02, -8); fx.add(bell([1046.5, 1318.5, 1568]), T["D"] + .03, -12)
    for j, n in enumerate((0, 2, 4, 7)): fx.add(blip(nt(n, 659.3), .16, .045), T["E"] + .02 + .13 * j, -13)
    fx.add(blip(1318.5, .3, .08), T["E"] + .7, -13)
    Vv = comp(band(mv.get(), 75), -18, 2.4); B = sidechain(music(), Vv, -7); F = sidechain(fx.get(), Vv, -4); B *= 10 ** (-7.5 / 20)
    e = int(.05 * SR); B[-e:] *= np.linspace(1, 0, e)[:, None]; l, p = master(path, Vv + B + F); print("mix", l, "LUFS, peak", p)
    if rep:
        for a, z, tx, _ in C:
            i, j = int(max(0, a) * SR), int(min(z, DUR) * SR); print(f"{a:6.2f}-{min(z, DUR):5.2f}  voice {lvl(Vv[i:j]):6.1f}  music {lvl(B[i:j]):6.1f}  fx {lvl(F[i:j]):6.1f}   {re.sub('<.*?>', '', tx)}")
        e = env(Vv + B + F, 400)[::SR // 2]; print("half-second levels:", *[f"{20 * np.log10(v):.0f}" for v in e])
if __name__ == "__main__": audio("cambo_mix.wav", True)
