import json,subprocess,os
from concurrent.futures import ThreadPoolExecutor
d=json.load(open('tl.json')); os.makedirs('p',exist_ok=True)
def f(i):
    a,b,_,n,bi=d['P'][i]; sp=d['sp'][bi]
    subprocess.run(['ffmpeg','-v','error','-y','-ss',f'{a:.4f}','-i','raw/raw1.mp4','-filter_complex',
     f"[0:v]setpts=(PTS-STARTPTS)/{sp},fps=30[v];[0:a]atrim=0:{(b-a)+.1:.4f},aresample=48000,aformat=channel_layouts=mono,rubberband=tempo={sp},apad,atrim=0:{n/30:.5f},afade=t=in:d=0.006,afade=t=out:st={n/30-.01:.4f}:d=0.01[a]",
     '-map','[v]','-map','[a]','-frames:v',str(n),'-c:v','libx264','-preset','veryfast','-crf','14','-threads','2','-c:a','pcm_s16le',f'p/{i:03d}.mkv'],check=True)
with ThreadPoolExecutor(3) as x: list(x.map(f,range(len(d['P']))))
open('p/l.txt','w').write('\n'.join(f"file '{i:03d}.mkv'" for i in range(len(d['P']))))
subprocess.run('ffmpeg -v error -y -f concat -safe 0 -i p/l.txt -c copy face.mkv',shell=True,check=True)
