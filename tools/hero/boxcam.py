# Box style (from the viral North Korea examples): facecam box on top, FULL 16:9 game with its subtitles below,
# hook on the seam for the whole clip, dim blurred game behind. Story scenes only. Fahd source.
# boxcam.py CONFIG.json OUT.mp4 [v|a|all]   run in a work dir. Sound = horiz.py (same keys: stems, mute, bed, ...).
# config: hook, color yellow|white|black, frame "white"|"yellow"|"none", seg [[start,end,gamma],...], size,
#         zin [s, z] = opening zoom-out (first s seconds start at zoom z), crop [x,y,w,h] of the game (story scenes with black bars: [366,128,1554,822])
import sys, json, os, subprocess
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, "/home/user/clips/tools")
C = json.load(open(sys.argv[1])); OUT = sys.argv[2]; what = sys.argv[3] if len(sys.argv) > 3 else "all"
name = os.path.splitext(os.path.basename(OUT))[0]; S = "/home/user/src/fahd.mp4"; F = 30
SEG = C["seg"]; NF = [round((s[1] - s[0]) * F) for s in SEG]; N = sum(NF)
CX, CY, CW, CH = C.get("crop", [366, 206, 1554, 874]); GH = round(1080 * CH / CW / 2) * 2
BW, BH = C.get("cam", [640, 600]); BY = C.get("camy", 150); GY = BY + BH + C.get("gap", 96); FLIP = C.get("flip", 0)   # flip: hook on top, game, camera below
if FLIP: GY = C.get("gamey", 400); BY = GY + GH + 24
COL = {"yellow": ((0, 0, 0, 255), (255, 214, 10, 255)), "white": ((0, 0, 0, 255), (255, 255, 255, 255)), "black": ((255, 255, 255, 255), (0, 0, 0, 255))}
def hook():
    import hookimg as h; h.FONT = "/usr/share/fonts/truetype/vazirmatn/Vazirmatn-Black.ttf"; fg, bg = COL[C.get("color", "yellow")]
    h.render(C["hook"], f"{name}_hook.png", max_w=1030, size=C.get("size", 62), pad_x=32, pad_y=6, radius=26, single=True, fg=fg, bg=bg, gap=-14)
def part(i):
    (a, b, g), n = SEG[i], NF[i]; fr = C.get("frame", "white"); t = 5 if fr != "none" else 0; fc = "0xFFD60A" if fr == "yellow" else "white"
    y = f"16+219*pow(clip((val-16)/219\\,0\\,1)\\,{1/g:.4f})"; dn = "hqdn3d=1.5:1.2:3:3," if g > 1.2 else ""
    z = C.get("zin"); zm = ""
    if i == 0 and z:
        e = f"({z[1]}-({z[1]}-1)*min(on/{z[0]*F:.0f}\\,1)*(2-min(on/{z[0]*F:.0f}\\,1)))"
        zm = f",scale=3240:{GH*3}:flags=bicubic,zoompan=z='{e}':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d=1:s=1080x{GH}:fps={F}"
    cw, ch = (338, round(338 * BH / BW / 2) * 2) if 338 * BH / BW <= 328 else (round(328 * BW / BH / 2) * 2, 328)   # inside the cam border
    f = (f"[0:v]fps={F},trim=end_frame={n},setpts=PTS-STARTPTS,split[a][c];"
         f"[c]crop={cw}:{ch}:{19 + (338 - cw) // 2}:19,hqdn3d=1:1:2:2,scale={BW}:{BH}:flags=lanczos,unsharp=5:5:0.7:3:3:0,cas=0.35{f',pad={BW+2*t}:{BH+2*t}:{t}:{t}:{fc}' if t else ''}[cam];"
         f"[a]crop={CW}:{CH}:{CX}:{CY},{dn}lutyuv=y='{y}',eq=saturation={1.1 if g > 1.2 else 1.04},split[g0][b0];"
         f"[g0]scale=1080:{GH}:flags=lanczos,cas=0.4{zm},format=yuv420p[g];"
         f"[b0]scale=96:54,gblur=sigma=5,scale=1080:1920:force_original_aspect_ratio=increase:flags=bicubic,crop=1080:1920,gblur=sigma=20,eq=brightness=-0.02:saturation=0.9,lutyuv=y='16+(val-16)*0.28',format=yuv420p[bg];"
         f"[bg][g]overlay=0:{GY}[x];[x][cam]overlay={C.get('camx', '(W-w)/2')}:{BY - t}[v];[v][1:v]overlay=(W-w)/2:{GY}-h+{C.get('lap', 14)},format=yuv420p[o]")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{a + .001:.3f}", "-t", f"{b - a + .2:.3f}", "-i", S, "-i", f"{name}_hook.png", "-filter_complex", f, "-map", "[o]", "-frames:v", str(n), "-r", str(F), "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-maxrate", "12M", "-bufsize", "24M", "-g", "60", "-threads", "2", f"{name}_{i:02d}.mp4"], check=True)
if what in ("v", "all"):
    # long scenes are cut into touching parts so that they render side by side
    S2, N2 = [], []
    for s in SEG:
        k = max(1, round((s[1] - s[0]) / 14)) if not (C.get("zin") and s is SEG[0]) else max(1, round((s[1] - s[0]) / 14)); q = [round((s[1] - s[0]) * F * j / k) for j in range(k + 1)]
        for j in range(k): S2.append([s[0] + q[j] / F, s[0] + q[j + 1] / F, s[2]]); N2.append(q[j + 1] - q[j])
    SEG, NF = S2, N2; hook()
    with ThreadPoolExecutor(3) as p: list(p.map(part, range(len(SEG))))
    open(f"{name}.txt", "w").write("".join(f"file '{name}_{i:02d}.mp4'\n" for i in range(len(SEG))))
if what != "v" : subprocess.run([sys.executable, "/home/user/clips/tools/hero/horiz.py", sys.argv[1], OUT, "a"], check=True)
