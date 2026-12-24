"""Toy check of one claim: if a name is put into transit when it is born, without holding anything,
does one lead serve every consumer, and does a longer lead ever cost? Uses the streams of flow.py.
A far item whose name is known early gets an announcement placed H positions ahead of it; the
announcement starts the transit and holds nothing. Synthetic; directional, not a measurement."""
import random, statistics as st
src=open(__file__.replace('lead.py','flow.py')).read(); exec(src[:src.index("R=random.Random(20261223)")])
def sim_s(seq,pred,lat,W,p,mis,target):
    n=len(seq); done={}; rob=[]; wait=[]; nxt=0; t=0; ret=0; head=0; block=None; staged={}
    while ret<n:
        k=0
        while head<len(rob) and done.get(rob[head],INF)<=t and k<2*p: head+=1; ret+=1; k+=1
        if block is not None and done.get(block,INF)+REFILL<=t: block=None
        k=0
        while block is None and nxt<n and len(rob)-head<W and k<p:
            o=seq[nxt]; rob.append(o); wait.append(o); nxt+=1; k+=1
            if o in mis: block=o
        k=0; keep=[]
        for j,i in enumerate(wait):
            if k==p: keep.extend(wait[j:]); break
            if all(done.get(q,INF)<=t for q in pred[i]):
                if i in target: staged[target[i]]=t; done[i]=t+1
                elif i in staged: done[i]=max(t+4,min(t+lat[i],staged[i]+lat[i]))
                else: done[i]=t+lat[i]
                k+=1
            else: keep.append(i)
        wait=keep; t+=1
    return t
def announce(n,kind,lat,pred,arr,H):
    far=[x for x in range(n) if x in arr and lat[x]>=MISS]; at={}
    for j,x in enumerate(far): at.setdefault(max(0,x-H),[]).append(n+j)
    seq=[]; P=[p[:] for p in pred]+[[] for _ in far]; L=lat+[1]*len(far); last=None; target={n+j:x for j,x in enumerate(far)}
    for i in range(n):
        for a in at.get(i,[]): P[a]=[last] if last is not None else []; seq.append(a)
        seq.append(i)
        if kind[i]=='ind': last=i
    return seq,P,L,target
R=random.Random(20261223); N=3000; streams=[stream(N,R) for _ in range(3)]; LEADS=(4,16,64,256,1024)
print("change in time when every far item with an early-known name is announced H positions ahead")
print("consumer  "+"".join(f"{'H='+str(H):>9}" for H in LEADS)+"    far items announced")
for name,W,p in YARDS:
    row=[]
    for H in LEADS:
        d=[]
        for kind,lat,pred,mis,arr in streams:
            base=sim(list(range(N)),pred,lat,W,p,mis); seq,P,L,tg=announce(N,kind,lat,pred,arr,H); d.append(100*(sim_s(seq,P,L,W,p,mis,tg)/base-1))
        row.append(st.mean(d))
    print(f"{name:8}"+"".join(f"{x:8.1f}%" for x in row)+f"    {st.mean(len([x for x in s[4] if s[1][x]>=MISS]) for s in streams):.0f} of {N}")
