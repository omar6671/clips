# Horizontal style (16:9 on black, 2-line black-on-yellow hook above, whole clip).
# horiz.py CONFIG.json OUT.mp4 [v|a|all]   run in a work dir
# config: hook, seg [[start,end,gamma],...], stems [[prefix, source_start],...] (prefix_voc.wav/_bed.wav from sep.py),
#         mute [[a,b],...], bed (dB), cw (crop width), target (voice dBFS), vg [[t,dB],...] extra voice gain, fadein/out
import subprocess, sys, json, os, numpy as np
from concurrent.futures import ThreadPoolExecutor
S="/home/user/src/fahd.mp4"; F=30; R=48000; W,H=1080,676
C=json.load(open(sys.argv[1])); OUT=sys.argv[2]; what=sys.argv[3] if len(sys.argv)>3 else "all"
name=os.path.splitext(os.path.basename(OUT))[0]; SEG=C["seg"]; CW=C.get("cw",1632); CH=round(CW*H/W/2)*2
NF=[round((s[1]-s[0])*F) for s in SEG]; N=sum(NF)
def hook():
    sys.path.insert(0,"/home/user/clips/tools"); import hookimg as h
    h.FONT="/usr/share/fonts/truetype/vazirmatn/Vazirmatn-Black.ttf"
    h.render(C["hook"],f"{name}_hook.png",max_w=1040,size=C.get("size",66),pad_x=34,pad_y=6,radius=26,single=True,fg=(255,255,255,255) if C.get("color")=="black" else (0,0,0,255),bg={"white":(255,255,255,255),"black":(0,0,0,255)}.get(C.get("color"),(255,214,10,255)),gap=-14)
def part(k,f0,f1):
    o=f"{name}_{k}.mp4"; n=f1-f0; hy=C.get("hy",400); g0=[]
    e=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","yuv444p","-s",f"{W}x{H}","-r",str(F),"-i","-","-i",f"{name}_hook.png","-filter_complex",f"[0]pad=1080:1920:0:640:black[v];[v][1]overlay=0:{hy},format=yuv420p","-c:v","libx264","-preset","medium","-crf","18","-maxrate","14M","-bufsize","28M","-g","60","-threads","2",o],stdin=subprocess.PIPE)
    x=(np.arange(256)-16)/219; s=W/CW; cx0,cy0,cx1,cy1=[round(v*s) for v in(13,13,362,351)]; acc=0
    for (a,b,g),m in zip(SEG,NF):
        i0,i1=max(f0,acc),min(f1,acc+m)
        if i1>i0:
            c=i1-i0; q=max(0,g-1.45)*2; hq="hqdn3d=1.5:1.2:3:3," if g>1.2 else ""
            d=subprocess.Popen(["ffmpeg","-v","error","-threads","2","-ss",f"{a+(i0-acc)/F+.001:.4f}","-i",S,"-vf",f"fps={F},{hq}crop={CW}:{CH}:0:0,scale={W}:{H}:flags=lanczos,cas=0.4,format=yuv444p","-frames:v",str(c),"-f","rawvideo","-"],stdout=subprocess.PIPE)
            y=np.clip(x,0,1)**(1/g); y=np.clip((y-.05*q)/(1-.05*q),0,1); L=np.round(16+219*y).astype(np.uint8)
            U=np.clip(128+(np.arange(256)-128)*(1.05+.09*(g>1.2)),0,255).round().astype(np.uint8)
            for _ in range(c):
                z=np.frombuffer(d.stdout.read(W*H*3),np.uint8).reshape(3,H,W).copy(); cam=z[:,cy0:cy1,cx0:cx1].copy()
                z[0]=L[z[0]]; z[1]=U[z[1]]; z[2]=U[z[2]]; z[:,cy0:cy1,cx0:cx1]=cam; e.stdin.write(z.tobytes())
            d.kill()
        acc+=m
    e.stdin.close(); assert e.wait()==0
def video():
    hook(); cut=[round(N*i/4) for i in range(5)]
    with ThreadPoolExecutor(4) as p: list(p.map(lambda i: part(i,cut[i],cut[i+1]),range(4)))
    open(f"{name}.txt","w").write("".join(f"file '{name}_{i}.mp4'\n" for i in range(4)))
def rd(p): return np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",p,"-ac","2","-ar",str(R),"-f","f32le","-"],capture_output=True).stdout,np.float32).reshape(-1,2)
def audio():
    st=[(o,rd(p+"_voc.wav"),rd(p+"_bed.wav")) for p,o in C["stems"]]; outs=[]
    for q,((a,b,g),m) in enumerate(zip(SEG,NF)):   # segments that touch (same time) are joined without a fade
        n=m*R//F; o,v,bd=[s for s in st if s[0]<=a and s[0]+len(s[1])/R>=b-.05][-1]; i=round((a-o)*R)
        v=v[i:i+n].copy(); bd=bd[i:i+n].copy()
        if len(v)<n: v=np.pad(v,((0,n-len(v)),(0,0))); bd=np.pad(bd,((0,n-len(bd)),(0,0)))
        t=a+np.arange(n)/R; hop=R//20; k=n//hop+1
        r=np.array([np.sqrt((v[max(0,j*hop-R//5):j*hop+R//5]**2).mean()+1e-12) for j in range(k)]); db=20*np.log10(r)   # level every voice to the same loudness
        gt=np.where(db>-46,np.clip(C.get("target",-21)-db,-4,C.get("maxg",15)),np.nan); ok=~np.isnan(gt)
        gt=np.interp(np.arange(k),np.where(ok)[0],gt[ok]) if ok.any() else np.zeros(k); gt=np.convolve(np.pad(gt,4,mode="edge"),np.ones(9)/9,"valid")
        G=np.interp(np.arange(n)/hop,np.arange(k),gt)
        if C.get("vg"): G+=np.interp(t,[p[0] for p in C["vg"]],[p[1] for p in C["vg"]])
        B=np.interp(t,[p[0] for p in C["bg"]],[p[1] for p in C["bg"]]) if C.get("bg") else np.full(n,C.get("bed",0))
        e=np.ones(n,np.float32)
        for m0,m1 in C.get("mute",[]): e[(t>m0)&(t<m1)]=0
        e=np.convolve(np.pad(e,240,mode="edge"),np.ones(480)/480,"same")[240:-240][:,None]
        x=v*e*10**(G/20)[:,None]+bd*(C.get("mb",.35)+(1-C.get("mb",.35))*e)*10**(B/20)[:,None]; f=int(.02*R); z=np.linspace(0,1,f)[:,None]; 
        if q==0 or abs(SEG[q-1][1]-a)>1e-3: x[:f]*=z
        if q==len(SEG)-1 or abs(SEG[q+1][0]-b)>1e-3: x[-f:]*=z[::-1]
        if q and C.get("xf") and abs(SEG[q-1][1]-a)>1e-3:   # game sound of the previous part fades out under the new part
            pb=SEG[q-1][1]; o,_,b0=[s for s in st if s[0]<=pb][-1]; j=round((pb-o)*R); w=min(int(C["xf"]*R),n,len(b0)-j); u=np.linspace(0,1,w)[:,None]
            x[:w]+=b0[j:j+w]*np.cos(u*np.pi/2)*10**(B[:w]/20)[:,None]-bd[:w]*(1-np.sin(u*np.pi/2))*10**(B[:w]/20)[:,None]
        outs.append(x)
    m=np.concatenate(outs); f=int(C.get("fadeout",.3)*R); m[-f:]*=np.linspace(1,0,f)[:,None]; m.astype(np.float32).tofile(f"{name}.f32")
    subprocess.run(f"ffmpeg -v error -y -f f32le -ar 48000 -ac 2 -i {name}.f32 -af 'acompressor=threshold=-20dB:ratio=3:attack=8:release=180:makeup=3,alimiter=limit=0.8:level=0' -c:a pcm_f32le {name}_c.wav",shell=True,check=True)
    def I(p): return float(subprocess.run(f"ffmpeg -hide_banner -i {p} -af ebur128 -f null -",shell=True,capture_output=True,text=True).stderr.rsplit("I:",1)[1].split()[0])
    g=-14-I(f"{name}_c.wav")
    for _ in range(2):
        subprocess.run(f"ffmpeg -v error -y -i {name}_c.wav -af 'volume={g}dB,alimiter=limit=0.84:level=0:attack=3:release=60' -ar 48000 {name}_f.wav",shell=True,check=True); l=I(f"{name}_f.wav"); g+=-14-l
    print("LUFS",l)
if what in("v","all"): video()
if what in("a","all"): audio()
subprocess.run(["ffmpeg","-v","error","-y","-f","concat","-i",f"{name}.txt","-i",f"{name}_f.wav","-map","0:v","-map","1:a","-c:v","copy","-c:a","aac","-b:a","192k","-movflags","+faststart",OUT],check=True)
print(OUT,N/F,"s",round(os.path.getsize(OUT)/1e6,1),"MB")
