import subprocess, sys, numpy as np
S="/home/user/src/fahd.mp4"; A,B=499.0,581.2; F=30; N=round((B-A)*F); R=48000
G=([499,521.5,524.5,534.2,534.5,548.89,548.9,556.5,560,582],[1.05,1.05,1.45,1.45,1.95,1.8,1.15,1.15,1.4,1.4])
def video(f0,f1,o):
    n=f1-f0; W,H=1080,676
    d=subprocess.Popen(["ffmpeg","-v","error","-ss",f"{A+f0/F:.4f}","-i",S,"-vf",f"fps={F},hqdn3d=1.5:1.2:3:3,crop=1728:1080:0:0,scale={W}:{H}:flags=lanczos,cas=0.35,format=yuv444p","-frames:v",str(n),"-f","rawvideo","-"],stdout=subprocess.PIPE)
    e=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","yuv444p","-s",f"{W}x{H}","-r",str(F),"-i","-","-i","hookB.png","-filter_complex","[0]pad=1080:1920:0:640:black[v];[v][1]overlay=0:400,format=yuv420p","-c:v","libx264","-preset","medium","-crf","17","-maxrate","16M","-bufsize","32M","-threads","2",o],stdin=subprocess.PIPE)
    x=(np.arange(256)-16)/219
    for k in range(n):
        b=np.frombuffer(d.stdout.read(W*H*3),np.uint8).reshape(3,H,W).copy(); g=float(np.interp(A+(f0+k)/F,*G)); q=max(0,g-1.45)*2
        cam=b[:,8:220,8:227].copy(); y=np.clip(x,0,1)**(1/g); y=np.clip((y-.05*q)/(1-.05*q),0,1)
        b[0]=np.round(16+219*y).astype(np.uint8)[b[0]]
        c=np.clip(128+(np.arange(256)-128)*(1.05+.07*(g>1.2))+1.0*q,0,255).round().astype(np.uint8); b[1]=c[b[1]]; b[2]=c[b[2]]
        b[:,8:220,8:227]=cam; e.stdin.write(b.tobytes())
    e.stdin.close(); assert e.wait()==0; d.kill()
def audio():
    rd=lambda p: np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",p,"-ac","2","-ar",str(R),"-f","f32le","-"],capture_output=True).stdout,np.float32).reshape(-1,2)
    n=N*R//F; t=A+np.arange(n)/R; j=lambda k: np.concatenate([rd(f"p0_{k}.wav")[R:7*R],rd(f"p1_{k}.wav")[:40*R],rd(f"p2_{k}.wav")])[:n].copy()
    v,b=j("voc"),j("bed")
    e=np.ones(n,np.float32); e[(t>510.75)&(t<511.38)]=0; e=np.convolve(np.pad(e,240,mode="edge"),np.ones(480)/480,"same")[240:-240][:,None]; v*=e; b*=.35+.65*e
    gv=np.interp(t,[540.0,540.2,543.6,543.8,548.5,549,554.9,556.7,561,564],[9,-1,-1,8,8,2,0,0,2,11]); gb=np.interp(t,[547,548.8,553,556,562,565],[3,0,0,-3,-1,0])
    m=v*10**(gv/20)[:,None]+b*10**(gb/20)[:,None]; m[:1440]*=np.linspace(0,1,1440)[:,None]; m[-9600:]*=np.linspace(1,0,9600)[:,None]
    m.astype(np.float32).tofile("mixB.f32")
    subprocess.run("ffmpeg -v error -y -f f32le -ar 48000 -ac 2 -i mixB.f32 -af 'acompressor=threshold=-20dB:ratio=3:attack=8:release=180:makeup=3,alimiter=limit=0.8:level=0' -c:a pcm_f32le mixBc.wav",shell=True,check=True)
    I=float(subprocess.run("ffmpeg -hide_banner -i mixBc.wav -af ebur128 -f null -",shell=True,capture_output=True,text=True).stderr.rsplit("I:",1)[1].split()[0]); print("I",I)
    subprocess.run(f"ffmpeg -v error -y -i mixBc.wav -af 'volume={-14-I}dB,alimiter=limit=0.84:level=0:attack=3:release=60' -ar 48000 finalB.wav",shell=True,check=True)
c=sys.argv[1]
if c=="v": video(int(sys.argv[2]),int(sys.argv[3]),sys.argv[4])
else: audio()
