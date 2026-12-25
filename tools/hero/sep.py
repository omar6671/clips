# voice separation (own script): sep.py IN.wav(any) OUT_PREFIX [start dur] -> OUT_voc.wav (voices) + OUT_bed.wav (everything else), 44.1k stereo
import sys, subprocess, numpy as np, onnxruntime as ort, wave, time
src, out = sys.argv[1:3]; ss = sys.argv[3:5]
N, SR = 343980, 44100
cut = ["-ss", ss[0], "-t", ss[1]] if len(ss) == 2 else []
raw = subprocess.run(["ffmpeg","-v","error",*cut,"-i",src,"-vn","-ac","2","-ar",str(SR),"-f","f32le","-"],capture_output=True).stdout
x = np.frombuffer(raw, np.float32).reshape(-1, 2).T.copy(); T = x.shape[1]
so = ort.SessionOptions(); so.intra_op_num_threads = 4
s = ort.InferenceSession("models/sep/voc.onnx", so, providers=["CPUExecutionProvider"])
st = N - N // 4; w = np.ones(N, np.float32); f = np.linspace(0, 1, N // 4, dtype=np.float32); w[:N//4] = f; w[-(N//4):] = f[::-1]; w = np.maximum(w, 1e-3)
acc = np.zeros((2, T + N), np.float32); ww = np.zeros(T + N, np.float32); t0 = time.time()
ref = x.mean(0); mu, sd = ref.mean(), ref.std() + 1e-6
for i in range(0, max(T - N // 4, 1), st):
    c = np.zeros((2, N), np.float32); k = min(N, T - i); c[:, :k] = (x[:, i:i+k] - mu) / sd
    y = s.run(None, {"mix": c[None]})[0][0][3] * sd + mu
    acc[:, i:i+N] += y * w; ww[i:i+N] += w
v = (acc / np.maximum(ww, 1e-6))[:, :T]
def save(p, a):
    with wave.open(p, "wb") as o: o.setnchannels(2); o.setsampwidth(2); o.setframerate(SR); o.writeframes((np.clip(a, -1, 1).T * 32767).astype(np.int16).tobytes())
save(out + "_voc.wav", v); save(out + "_bed.wav", x - v); print(f"{T/SR:.1f}s in {time.time()-t0:.0f}s")
