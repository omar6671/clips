import subprocess, sys, numpy as np, wave
S="/home/user/src/fahd.mp4"; R=48000
# video start, end, gamma, audio start (None = same), voice dB, bed dB
SEG=[(507.0,508.2,1.05,505.7,9,3),(508.2,518.7,1.05,None,9,3),
 (531.1,534.2,1.45,None,9,3),(534.2,537.6,2.0,None,9,4),(540.2,543.6,2.0,None,-1,3),
 (546.1,548.9,1.8,None,8,3),(548.9,553.2,1.15,None,3,0),(554.9,556.6,1.0,None,0,-2),
 (564.2,568.1,1.4,None,12,0),(570.2,573.1,1.4,None,12,0),(575.4,585.3,1.4,None,11,0)]
MUTE=[tuple(map(float,m.split("-"))) for m in open("mute.txt").read().split()]
T=[0]
for s in SEG: T.append(T[-1]+round((s[1]-s[0])*30))
def video(i):
    a,b,g=SEG[i][:3]; n=round((b-a)*30)
    y=f"16+219*pow(clip((val-16)/219\\,0\\,1)\\,{1/g:.4f})"
    dark="hqdn3d=2:1.5:4:4," if g>1.2 else ""
    fade="fade=t=in:st=0:d=0.35," if a==564.2 else ""
    fc=(f"[0:v]fps=30,trim=end_frame={n},setpts=PTS-STARTPTS,split[a][c];[c]crop=348:338:14:13,setpts=PTS-STARTPTS[cam];"
        f"[a]{dark}lutyuv=y='{y}',eq=saturation={1.12 if g>1.2 else 1.05},{fade}{"curves=all='0/0 0.12/0.075 0.3/0.27 1/1',colorbalance=rs=0:gs=-0.012:bs=0.015," if g>=1.8 else ""}format=yuv420p[g];[g][cam]overlay=14:13,crop=1728:1080:0:0,scale=1080:676:flags=lanczos,cas=0.35,"
        f"pad=1080:1920:0:640:black[v];[v][1:v]overlay=0:400,format=yuv420p[o]")
    subprocess.run(["ffmpeg","-v","error","-y","-ss",f"{a}","-t",f"{b-a+.2}","-i",S,"-i","hook0.png","-filter_complex",fc,"-map","[o]","-frames:v",str(n),"-r","30","-c:v","libx264","-preset","medium","-crf","17","-maxrate","16M","-bufsize","32M","-threads","2",f"v{i:02d}.mp4"],check=True)
def rd(p): return np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",p,"-ac","2","-ar",str(R),"-f","f32le","-"],capture_output=True).stdout,np.float32).reshape(-1,2)
def audio():
    d={(p,k):rd(f"p{p}_{k}.wav") for p in(1,2) for k in("voc","bed")}; out=[]
    def get(k,a,n):
        p,o=(1,505) if a<545 else (2,545); i=round((a-o)*R); return d[(p,k)][i:i+n].copy()
    out=np.zeros((T[-1]*1600,2),np.float32)
    for i,(a,b,g,au,vg,bg) in enumerate(SEG):
        n=(T[i+1]-T[i])*1600; s=a if au is None else au; v=get("voc",s,n); bd=get("bed",s,n)
        for m0,m1 in MUTE:
            j0,j1=[round((m-s)*R) for m in(m0,m1)]
            if j1>0 and j0<n:
                e=np.ones(n,np.float32); e[max(j0,0):j1]=0; k=480; e=np.convolve(np.pad(e,k,mode="edge"),np.ones(k)/k,"same")[k:-k][:,None]; v*=e; bd*=(.35+.65*e)
        x=v*10**(vg/20)+bd*10**(bg/20); f=int(.03*R) if i not in(0,1,3,6) else 96; r=np.linspace(0,1,f)[:,None]
        if not(i in(3,6)): x[:f]*=r
        if not(i in(2,5)): x[-f:]*=r[::-1]
        out[T[i]*1600:T[i+1]*1600]=x
    out[-int(.35*R):]*=np.linspace(1,0,int(.35*R))[:,None]; out.tofile("mix.f32")
    c="acompressor=threshold=-20dB:ratio=3:attack=8:release=180:makeup=3,alimiter=limit=0.8:level=0"
    subprocess.run(f"ffmpeg -v error -y -f f32le -ar 48000 -ac 2 -i mix.f32 -af '{c}' -c:a pcm_f32le mixc.wav",shell=True,check=True)
    l=subprocess.run("ffmpeg -hide_banner -i mixc.wav -af ebur128 -f null -",shell=True,capture_output=True,text=True).stderr; I=float(l.rsplit("I:",1)[1].split()[0]); print("I",I)
    subprocess.run(f"ffmpeg -v error -y -i mixc.wav -af 'volume={-14-I+.3}dB,alimiter=limit=0.84:level=0:attack=3:release=60' -ar 48000 final.wav",shell=True,check=True)
def join(o):
    open("l.txt","w").write("".join(f"file 'v{i:02d}.mp4'\n" for i in range(len(SEG))))
    subprocess.run(["ffmpeg","-v","error","-y","-f","concat","-i","l.txt","-i","final.wav","-map","0:v","-map","1:a","-c:v","copy","-c:a","aac","-b:a","192k","-movflags","+faststart",o],check=True)
if __name__=="__main__":
    c=sys.argv[1]
    if c=="v": [video(int(i)) for i in sys.argv[2:]]
    elif c=="a": audio()
    elif c=="j": join(sys.argv[2])
    print(c,"ok",T[-1]/30)
