# timeline: ordered, dead space removed, per-block speed -> tl.json {pieces, words, blocks, total}
import sys,json
S='/tmp/claude-0/s/470097458207/scratchpad/coach'; R='raw1'
B=[("hook",0,20,1.06),("m1a",226,231,1.06),("m1b",232,274,1.14),("m1c",275,285,1.04),("m1d",286,313,1.14),
   ("m2a",314,318,1.06),("m2b",319,336,1.10),("m2c",337,350,1.12),("m2d",351,382,1.10),
   ("m3a",21,24,1.04),("m3b",25,42,1.10),("m3c",43,54,1.08),("m3d",55,76,1.14),
   ("m4a",100,110,1.06),("m4b",111,123,1.08),("m4c",124,133,1.06),("m4d",134,154,1.10),
   ("m5a",155,166,1.06),("m5b",167,183,1.08),("m5c",184,204,1.12),("cta",205,225,1.0)]
FIX={22:"three,",23:"ego",30:"weight,",231:"week.",285:"training."}
edl={"name":"x","style":"clean","sources":{R:S+"/raw/raw1.mp4"},"words":{R:S+"/job/raw1.json"},"max_gap":.2,"air":.06,
     "blocks":[{"src":R,"keep":[[a,b]]} for _,a,b,_ in B],"variants":{},"fix":{}}
json.dump(edl,open(S+'/e.json','w'))
sys.argv=['r',S+'/e.json',S+'/w',S+'/o']
g={'__name__':'r','__file__':'/home/user/probable-bassoon/tools/trial_reel/render.py'}
exec(open(g['__file__']).read(),g)
tl,_=g['build_timeline']({}); W=json.load(open(S+'/job/raw1.json'))
P=[];t=0
for s,a,b,bi,_ in tl:
    n=max(1,round((b-a)/B[bi][3]*30)); P.append([a,a+n/30*B[bi][3],t,n,bi]); t+=n/30
e=P[-1][1]; P.append([e,e+34/30,t,34,20]); t+=34/30   # spare frames; the final cut ends at frame 2415, right after the last word
def o(x,bi):
    c=[p for p in P if p[4]==bi]
    for a,b,ot,n,_ in c:
        if a-.03<=x<=b+.03: return ot+(min(max(x,a),b)-a)/B[bi][3]
    q=[p for p in c if p[0]>x]; return q[0][2] if q else c[-1][2]+c[-1][3]/30
words=[[round(o(W[i][0],k),3),round(o(W[i][1],k),3),FIX.get(i,W[i][2]),i,k] for k,(_,a,b,_) in enumerate(B) for i in range(a,b+1)]
bl={B[k][0]:[min(p[2] for p in P if p[4]==k),max(p[2]+p[3]/30 for p in P if p[4]==k)] for k in range(len(B))}
json.dump({"P":P,"sp":[b[3] for b in B],"words":words,"blocks":bl,"total":t},open(S+'/tl.json','w'))
print(round(t,2),len(P)); [print(k,[round(x,2) for x in v]) for k,v in bl.items()]
