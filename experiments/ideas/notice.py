"""Toy: can a plan be written from facts about the work alone, with nothing about the works that will run it?
Small DAGs, every legal order enumerated. Some operations are fetches whose haul the planner cannot know: near (4)
or far (40, one in five), drawn afresh for each run. Rules compared, all scored by true mean time per yard:
  notice   : no yard facts. Gap g between a fetch and its first use; haul equally likely at every scale, so the
             expected shortage is (H-g)-g*ln(H/g) with H = plan length. Ties: fewest live values.
  believed : exact best order for one yard with every fetch believed near.
  tail     : longest remaining path first, every fetch believed near.
  frugal   : fewest live values.
  best-for-all : order with the smallest worst loss over the yards, given the true odds (the ceiling).
The rule was fixed before the first run. Synthetic; directional, not a measurement."""
import math, random, statistics as st
src=open(__file__.replace('notice.py','ladder.py')).read(); exec(src[:src.index("names=[y[0]")])
R=random.Random(20261224); N=9; D=60; DRAWS=6; CAP=1200
def dag2(n):
    pred,_=dag(n); return pred,[('f' if (k:=R.random())<.35 else 's' if k<.45 else 'o') for _ in range(n)]
def shortage(g,H): return (H-g)-g*math.log(H/g)
def notice(seq,pred,kind):
    pos={v:k for k,v in enumerate(seq)}; tot=0
    for i,k in enumerate(kind):
        if k!='f': continue
        use=[pos[j] for j,p in enumerate(pred) if i in p]
        if use: tot+=shortage(min(use)-pos[i],len(seq))
    return tot
def tail_order(pred,lat):
    n=len(pred); h=lat[:]
    for i in range(n-1,-1,-1):
        for q in pred[i]: h[q]=max(h[q],lat[q]+h[i])
    seq=[]
    while len(seq)<n:
        r=[i for i in range(n) if i not in seq and all(q in seq for q in pred[i])]; seq.append(max(r,key=lambda x:(h[x],-x)))
    return seq
names=[y[0] for y in YARDS]; rules=['notice','believed W4 p2','believed W64 p4','tail','frugal','any order','best-for-all']
loss={r:{n:[] for n in names} for r in rules}; held={r:[] for r in rules}; kept=0
while kept<D:
    pred,kind=dag2(N)
    if not any(kind[j]=='f' for p in pred for j in p): continue
    E=extensions(pred,N,CAP)
    if len(E)>CAP or len(E)<20: continue
    kept+=1; K=range(len(E)); near=[4 if k=='f' else 3 if k=='s' else 1 for k in kind]
    draws=[[(40 if R.random()<.2 else 4) if k=='f' else 3 if k=='s' else 1 for k in kind] for _ in range(DRAWS)]
    T={n:[sum(run(s,pred,l,W,p) for l in draws) for s in E] for n,W,p in YARDS}; best={n:min(T[n]) for n in names}
    P=[peak(s,pred) for s in E]; pick={}
    sc=[round(notice(s,pred,kind),9) for s in E]; m=min(sc); S=[k for k in K if sc[k]==m]; q=min(P[k] for k in S); pick['notice']=[k for k in S if P[k]==q]
    for n,W,p in YARDS:
        if 'believed '+n in rules:
            B=[run(s,pred,near,W,p) for s in E]; pick['believed '+n]=[k for k in K if B[k]==min(B)]
    pick['tail']=[E.index(tail_order(pred,near))]; pick['frugal']=[k for k in K if P[k]==min(P)]; pick['any order']=list(K)
    reg=[max(T[n][k]/best[n] for n in names) for k in K]; pick['best-for-all']=[min(K,key=lambda k:(reg[k],P[k]))]
    for r in rules:
        for n in names: loss[r][n].append(st.mean(100*(T[n][k]/best[n]-1) for k in pick[r]))
        held[r].append(st.mean(P[k] for k in pick[r])-min(P))
print(f"{D} DAGs of {N}, every legal order, {DRAWS} draws of unknown hauls; mean loss against each yard's own best (ties averaged)")
print(f"{'rule':16}"+"".join(f"{n:>9}" for n in names)+"   mean  worst yard  extra live")
for r in rules:
    v=[st.mean(loss[r][n]) for n in names]; print(f"{r:16}"+"".join(f"{x:8.1f}%" for x in v)+f"{st.mean(v):6.1f}%{max(v):10.1f}%{st.mean(held[r]):10.2f}")
