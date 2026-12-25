# upscale the facecam frames one clip needs (x4, blended with the original so the face stays true). srcam.py OUTDIR x y w h THREADS file:offset:start:frames ...
import sys, os, subprocess, numpy as np, cv2, onnxruntime as ort, time
out, x, y, w, h, th = sys.argv[1], *map(int, sys.argv[2:7]); os.makedirs(out, exist_ok=True)
so = ort.SessionOptions(); so.intra_op_num_threads = th; s = ort.InferenceSession("models/sr/model.onnx", so, providers=["CPUExecutionProvider"]); t0 = time.time(); n = 0
for a in sys.argv[7:]:
    f, off, st, k = a.split(":"); off, st, k = float(off), float(st), int(k)
    p = subprocess.Popen(["ffmpeg", "-v", "quiet", "-ss", f"{st-off:.4f}", "-i", f, "-an", "-vf", f"crop={w}:{h}:{x}:{y}", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE, bufsize=10**7)
    for i in range(k * 2):
        d = p.stdout.read(w * h * 3)
        if len(d) < w * h * 3: break
        if i % 2: continue
        t = st + i / 60; name = f"{out}/{f[2:4]}_{int(round((t - off) * 60)):06d}.jpg"
        if os.path.exists(name): continue
        im = np.frombuffer(d, np.uint8).reshape(h, w, 3); q = s.run(None, {"input": im[..., ::-1].astype(np.float32).transpose(2, 0, 1)[None] / 255})[0][0]
        q = np.clip(q.transpose(1, 2, 0)[..., ::-1] * 255, 0, 255); big = cv2.resize(im, (w * 4, h * 4), interpolation=cv2.INTER_LANCZOS4)
        cv2.imwrite(name + ".tmp.jpg", np.clip(.66 * q + .34 * big, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 93]); os.rename(name + ".tmp.jpg", name); n += 1
    p.stdout.close(); p.kill(); p.wait(); print(a, n, f"{time.time()-t0:.0f}s", flush=True)
print("done", n)
