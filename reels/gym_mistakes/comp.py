import json,subprocess,sys,numpy as np
from PIL import Image,ImageDraw,ImageFilter
d=json.load(open('tl.json')); sc=[]; W={w[3]:w for w in d['words']}
R='/home/user/probable-bassoon/reels/'; RAW='../bd/raw/'
SH=120
fade=np.ones((1920,1,1),np.float32); y=np.arange(1920); fade[:,0,0]=np.clip(1-(y-1500)/220,0,1)
def rd(cmd,w,h):
    p=subprocess.Popen(cmd,stdout=subprocess.PIPE); n=w*h*3
    while True:
        b=p.stdout.read(n)
        if len(b)<n: break
        yield Image.frombuffer('RGB',(w,h),b,'raw','RGB',0,1)
def clip(f,ss,t,vf,w,h): return list(rd(['ffmpeg','-v','error','-ss',str(ss),'-t',f'{t:.3f}','-i',f,'-vf',f'fps=30,{vf},scale={w}:{h}','-f','rawvideo','-pix_fmt','rgb24','-'],w,h))
VR=[1e9,1e9]
cuts=[]; last=-9; z=0; pb=None
for p in d['P']:
    if p[4]!=pb: z=0;last=p[2];pb=p[4]
    elif p[2]-last>1.5: z^=1;last=p[2]
    cuts.append((p[2],z,last))
def zoom(t):
    c=[c for c in cuts if c[0]<=t+1e-6][-1]; return (1.09 if c[1] else 1.0)+min(.03,.012*(t-c[2]))
def full(im,t):
    k=zoom(t); w,h=1080/k,(1920-SH)/k; cx=540-(540-500)*(k-1)*3; x=max(0,min(cx-w/2,1080-w)); yy=SH+max(0,(1920-SH-h)*.45); w=min(w,1080-x); h=min(h,1920-yy)
    q=im.resize((1080,1920-SH),Image.BILINEAR,box=(x,yy,x+w,yy+h)); a=np.asarray(q); H=1920-SH; m=np.concatenate([a,np.asarray(q.resize((1080,SH),Image.BILINEAR,box=(0,H-24,1080,H)))]); bl=np.asarray(Image.fromarray(m[H-160:]).filter(ImageFilter.GaussianBlur(26))); al=np.clip(np.arange(SH+160)/160,0,1)[:,None,None]
    m=m.astype(np.float32); m[H-160:]=m[H-160:]*(1-al)+bl*al; return Image.fromarray(m.astype(np.uint8))
def frames(lo,hi,need=None):
    v=clips(lo,hi)
    for i,im in enumerate(rd(['ffmpeg','-v','error','-ss',f'{lo/30:.4f}','-i','face.mkv','-frames:v',str(hi-lo),'-f','rawvideo','-pix_fmt','rgb24','-'],1080,1920)):
        f=lo+i; t=f/30
        if need is not None and f not in need: continue
        s=next((x for x in sc if x[1]<=t<x[2]),None)
        if s:
            b=Image.new('RGB',(1080,1920)); b.paste(im.crop((0,530,1080,1610)).resize((480,480),Image.LANCZOS),(300,1010))
            if s[0]=='cols':
                for k,wi in enumerate((67,68,70)):
                    if t>=W[wi][0]: c=v[k]; b.paste(c[min(len(c)-1,int((t-W[wi][0])*30))],(45+k*335,345))
        elif VR[0]<=t<VR[1]: b=v[3][min(len(v[3])-1,int((t-VR[0])*30))]
        else: b=full(im,t)
        o=Image.open(f'fr/{f:05d}.png').convert('RGBA'); b=b.copy(); b.paste(o.convert('RGB'),(0,0),o.getchannel('A')); yield f,b
def clips(lo,hi):
    v=[[],[],[],[]]; return v
    if c[1]*30<hi and c[2]*30>lo:
        v[0]=clip(R+'squat_setup/out/squat_setup_v1.mp4',39.1,4,'crop=1080:1586:0:150',320,470)
        v[1]=clip(RAW+'8760.mov',73.4,5,'crop=iw*0.68:iw*0.68*470/320:0:ih*0.33',320,470)
        v[2]=clip(R+'deadlift_back/out/deadlift_back_v1.mp4',47.4,3.8,'crop=784:1151:110:769',320,470)
    if VR[0]*30<hi and VR[1]*30>lo: v[3]=clip(RAW+'8760.mov',73.4,VR[1]-VR[0]+.2,'crop=iw*0.85:ih*0.85:0:ih*0.12',1080,1920)
    return v
if sys.argv[1]=='list':
    L=[round(float(x)*30) for x in sys.argv[2].split(',')]; ims=[]
    for f in L: ims+= [b.resize((400,711)) for _,b in frames(f,f+1)]
    S=Image.new('RGB',(400*7,711*-(-len(ims)//7)))
    for i,b in enumerate(ims): S.paste(b,(i%7*400,i//7*711))
    S.save(sys.argv[3])
else:
    lo,hi=int(sys.argv[2]),int(sys.argv[3])
    e=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-c:v','libx264','-preset','medium','-crf','17','-pix_fmt','yuv420p','-threads','2',f'c_{lo:05d}.mkv'],stdin=subprocess.PIPE)
    n=0
    for f,b in frames(lo,hi): e.stdin.write(b.tobytes()); n+=1
    e.stdin.close(); e.wait(); print(lo,n)
