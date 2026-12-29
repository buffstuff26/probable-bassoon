# voice cleanup + synthesised effects -> audio.wav
import json,subprocess,numpy as np
from scipy.io import wavfile
from scipy.signal import butter,sosfilt
SR=48000; d=json.load(open('tl.json')); W={w[3]:w for w in d['words']}; B=d['blocks']; w=lambda i:W[i][0]
subprocess.run("ffmpeg -v error -y -i face.mkv -vn -af highpass=f=80,afftdn=nr=10:nf=-45,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120,loudnorm=I=-15:TP=-2:LRA=7 -ar 48000 -ac 1 -c:a pcm_f32le v.wav",shell=True,check=True)
v=wavfile.read('v.wav')[1].astype(np.float32); N=round(d['total']*SR); v=np.pad(v,(0,max(0,N-len(v))))[:N]; fx=np.zeros(N,np.float32)
rng=np.random.default_rng(1); T=lambda s:np.arange(int(s*SR))/SR
bp=lambda x,a,b:sosfilt(butter(2,[a,b],'band',fs=SR,output='sos'),x)
def whoosh(s=.35):
    t=T(s);n=rng.standard_normal(len(t));k=t/s;return (bp(n,300,1200)*(1-k)+bp(n,1200,5000)*k)*np.sin(np.pi*k)**2*1.3
def boom():
    t=T(.55);f=45+90*np.exp(-t*22);x=np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*7);x[:900]+=bp(rng.standard_normal(900),800,5000)*np.linspace(.8,0,900);return x
def popx(f=620):
    t=T(.09);return np.sin(2*np.pi*np.cumsum(f*(1+.9*t/.09))/SR)*np.exp(-t*42)*np.minimum(1,t*600)
def ding():
    t=T(.9);return sum(a*np.sin(2*np.pi*f*t)*np.exp(-t*k) for f,a,k in((1318,.6,5),(1976,.4,6),(2637,.2,9)))*np.minimum(1,t*400)
def buzz():
    t=T(.28);x=np.sign(np.sin(2*np.pi*150*t))+np.sign(np.sin(2*np.pi*113*t));return bp(x,100,1800)*.4*np.minimum(1,t*200)*np.minimum(1,(.28-t)*40)
def key():
    t=T(.03);return bp(rng.standard_normal(len(t)),1500,7000)*np.exp(-t*160)
def put(x,t,g):
    i=max(0,round(t*SR));x=x[:N-i];fx[i:i+len(x)]+=x*g
for a in (B['m1a'][0],w(314),B['m3a'][0],B['m4a'][0],B['m5a'][0],w(220)): put(whoosh(.3),a-.2,.12)
for a in (B['m1a'][0],w(314),B['m3a'][0],B['m4a'][0],B['m5a'][0],w(221)): put(popx(420),a,.22)
m=v+fx; wavfile.write('mix.wav',SR,m.astype(np.float32))
subprocess.run("ffmpeg -v error -y -i mix.wav -af alimiter=limit=0.84:level=disabled -ar 48000 -ac 2 audio.wav",shell=True,check=True)
subprocess.run("ffmpeg -hide_banner -i audio.wav -af ebur128=peak=true -f null - 2>&1 | tail -12 | grep -E 'I:|LRA:|Peak:'",shell=True)
