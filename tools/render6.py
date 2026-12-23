"""Week-6 split renderer: a cropped speaker/cam on top, gameplay below (same or other file, any time),
hook on the seam for the whole clip, optional captions (ASS inline colour tags allowed, e.g. speaker labels).
usage: render6.py clips.json OUTDIR [ids]
clip: {"id","src","start","end","top":[x,y,w,h], "gsrc": file (default src), "gstart": sec (default start),
       "bot":[x,y,w,h], "hook":"line1|line2", "hookstyle":"box"|"s:<style>", "color":"bw"|"wb",
       "caps":[[s,e,text],...], "capsize":64, "cas":0.5, "style":"split"|"wide"|"boxcam"}
split : top crop -> 1080x960, bottom crop -> 1080x960, hook centred on the seam, captions under it.
wide  : "top" region zoomed on black (full width), hook above it, captions below it.
boxcam: cam crop shown as a bordered box (yellow edge) on black at the top, hook under it, gameplay below.
"""
import json, os, re, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hookimg import render as render_hook
from hookstyles import render as render_style

cpath, outdir = sys.argv[1:3]
only = set(sys.argv[3:])
os.makedirs(outdir, exist_ok=True)
W, H, HALF = 1080, 1920, 960
EMO = r"\s+(?=[\U0001F000-\U0001FAFF☀-➿⬀-⯿])"
COL = {"bw": ((0, 0, 0, 255), (255, 255, 255, 255)), "wb": ((255, 255, 255, 255), (0, 0, 0, 255))}
ENC = ["-c:v", "libx264", "-profile:v", "high", "-level", "4.1", "-preset", "medium", "-crf", "18",
       "-maxrate", "14M", "-bufsize", "28M", "-g", "60", "-bf", "2", "-pix_fmt", "yuv420p",
       "-c:a", "aac", "-b:a", "192k", "-ac", "2", "-ar", "48000", "-movflags", "+faststart"]


def ts(t):
    t = max(t, 0); h, r = divmod(t, 3600); m, s = divmod(r, 60)
    return f"{int(h)}:{int(m):02d}:{s:05.2f}"


def ass(caps, y, path, size):
    out = ["[Script Info]", "ScriptType: v4.00+", f"PlayResX: {W}", f"PlayResY: {H}", "WrapStyle: 2",
           "ScaledBorderAndShadow: yes", "", "[V4+ Styles]",
           "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
           f"Style: Cap,Vazirmatn,{size},&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,1,0,0,0,100,100,0,0,1,4.5,1.5,5,60,60,0,1",
           "", "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
    for a, b, t in caps:
        t = t.replace("<y>", "{\\c&H00D6FF&}").replace("</y>", "{\\c&HFFFFFF&}")
        out.append(f"Dialogue: 1,{ts(a)},{ts(b)},Cap,,0,0,0,,{{\\pos({W // 2},{y})}}{t}")
    open(path, "w", encoding="utf-8").write("\n".join(out) + "\n")


for c in json.load(open(cpath, encoding="utf-8")):
    if only and c["id"] not in only:
        continue
    base = os.path.join(outdir, c["id"])
    if c.get("segs"):   # jump cuts: concat the listed [a, b] ranges of src into a temp file first
        segs = c["segs"]; n = len(segs)
        args = []
        for a, b in segs:
            args += ["-ss", f"{a:.3f}", "-t", f"{b - a:.3f}", "-i", c["src"]]
        fcat = "".join(f"[{i}:v][{i}:a]" for i in range(n)) + f"concat=n={n}:v=1:a=1[v][a]"
        subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", *args, "-filter_complex", fcat, "-map", "[v]", "-map", "[a]",
                        "-c:v", "libx264", "-preset", "veryfast", "-crf", "12", "-c:a", "pcm_s16le", base + ".src.mkv"], check=True)
        c = dict(c, src=base + ".src.mkv", start=0.0, end=sum(b - a for a, b in segs))
        if "gstart" not in c: c.pop("gsrc", None)
    s0, dur = c["start"], c["end"] - c["start"]
    assert 12 <= dur <= 62, c
    hs = c.get("hookstyle", "box")
    if hs.startswith("s:"):
        hw, hh = render_style(re.sub(EMO, "", c["hook"]), base + ".hook.png", hs[2:], size=c.get("hooksize", 58), max_w=c.get("hookmaxw", 900))
    else:
        fg, bg = COL[c.get("color", "bw")]
        hw, hh = render_hook(re.sub(EMO, "", c["hook"]), base + ".hook.png", size=c.get("hooksize", 58), max_w=c.get("hookmaxw", 900), single=True, fg=fg, bg=bg, gap=-6)
    style = c.get("style", "split")
    src = c["src"]; gsrc = c.get("gsrc", src); g0 = c.get("gstart", s0)
    tx, ty, tw, th = c["top"]
    sharp = c.get("cas", 0.5)
    if style == "split":
        bx, by, bw, bh = c["bot"]
        hook_y = HALF - hh // 2
        cap_y = hook_y + hh + 58
        fc = (f"[0:v]fps=30,crop={tw}:{th}:{tx}:{ty},scale={W}:{HALF}:flags=lanczos,cas={sharp},setsar=1[top];"
              f"[1:v]fps=30,crop={bw}:{bh}:{bx}:{by},scale={W}:{HALF}:flags=lanczos,setsar=1[bot];"
              f"[top][bot]vstack[st];[2:v]format=rgba[hk];[st][hk]overlay=0:{hook_y}:format=auto[v1]")
    elif style == "boxcam":
        bx, by, bw, bh = c["bot"]
        cw = c.get("camw", 640); ch = int(cw * th / tw) // 2 * 2
        cy0 = 250
        hook_y = cy0 + ch + 30
        gy = hook_y + hh + 30
        gh = H - gy
        gw_src = int(bh * W / gh) // 2 * 2 if bw * gh > bh * W else bw
        cap_y = gy + 110
        fc = (f"color=c=black:s={W}x{H}:r=30[bg];"
              f"[0:v]fps=30,crop={tw}:{th}:{tx}:{ty},scale={cw}:{ch}:flags=lanczos,cas={sharp},pad={cw+12}:{ch+12}:6:6:color=0xFFD600,setsar=1[cam];"
              f"[1:v]fps=30,crop={bw}:{bh}:{bx}:{by},scale={W}:{gh}:force_original_aspect_ratio=increase,crop={W}:{gh},setsar=1[bot];"
              f"[bg][cam]overlay={(W - cw - 12) // 2}:{cy0 - 6}:shortest=1[b1];[b1][bot]overlay=0:{gy}[st];"
              f"[2:v]format=rgba[hk];[st][hk]overlay=0:{hook_y}:format=auto[v1]")
    else:  # wide
        vh = int(W * th / tw) // 2 * 2
        vy = (H - vh) // 2 + c.get("wideshift", 60)
        hook_y = vy - 30 - hh
        assert hook_y > 230, hook_y
        cap_y = vy + vh + 100
        fc = (f"color=c=black:s={W}x{H}:r=30[bg];"
              f"[0:v]fps=30,crop={tw}:{th}:{tx}:{ty},scale={W}:{vh}:flags=lanczos,setsar=1[vid];"
              f"[bg][vid]overlay=0:{vy}:shortest=1[st];[2:v]format=rgba[hk];[st][hk]overlay=0:{hook_y}:format=auto[v1]")
    if c.get("caps"):
        ass(c["caps"], c.get("capy", cap_y), base + ".ass", c.get("capsize", 64))
        fc += f";[v1]subtitles={base}.ass:fontsdir=/usr/share/fonts/truetype/vazirmatn,format=yuv420p[v]"
    else:
        fc += ";[v1]format=yuv420p[v]"
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
                    "-ss", f"{s0:.2f}", "-t", f"{dur:.2f}", "-i", src,
                    "-ss", f"{g0:.2f}", "-t", f"{dur:.2f}", "-i", gsrc,
                    "-loop", "1", "-t", f"{dur:.2f}", "-i", base + ".hook.png",
                    "-filter_complex", fc, "-map", "[v]", "-map", "0:a:0",
                    "-af", "loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000",
                    *ENC, "-t", f"{dur:.2f}", base + ".mp4"], check=True)
    print("rendered", base + ".mp4", style, flush=True)
