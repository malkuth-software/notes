"""Toy: which yard should one build be tuned for? Small DAGs, every legal order enumerated, so each
yard's best order is exact. Storage is counted too: an order's peak number of live values.
Synthetic DAGs only; directional, not a measurement."""
import random, statistics as st
R=random.Random(20261223)
N=9; REPS=3; CAP=3000; D=60
YARDS=[('W2 p1',2,1),('W2 p2',2,2),('W4 p2',4,2),('W8 p2',8,2),('W16 p3',16,3),('W64 p4',64,4)]
def dag(n):
    pred=[[] for _ in range(n)]; lat=[]
    for i in range(n):
        k=R.random(); lat.append(1 if k<.6 else 3 if k<.7 else (40 if R.random()<.2 else 4))
        if i:
            for j in R.sample(range(max(0,i-7),i),min(i,R.choice((1,1,2)))): pred[i].append(j)
    return pred,lat
def extensions(pred,n,cap):
    out=[]; left=[len(p) for p in pred]; succ=[[] for _ in range(n)]
    for i,p in enumerate(pred):
        for j in p: succ[j].append(i)
    def go(seq,ready):
        if len(out)>cap: return
        if len(seq)==n: out.append(seq[:]); return
        for k,i in enumerate(ready):
            nr=ready[:k]+ready[k+1:]
            for s in succ[i]:
                left[s]-=1
                if not left[s]: nr.append(s)
            seq.append(i); go(seq,nr); seq.pop()
            for s in succ[i]: left[s]+=1
    go([],[i for i in range(n) if not left[i]]); return out
def run(seq0,pred0,lat0,W,p,reps=REPS):
    m=len(seq0); seq=[r*m+i for r in range(reps) for i in seq0]; pred=[[r*m+j for j in pred0[i]] for r in range(reps) for i in range(m)]; lat=lat0*reps
    n=len(seq); done=[None]*n; rob=[]; nxt=0; t=0; ret=0; started=set()
    while ret<n:
        k=0
        while rob and done[rob[0]] is not None and done[rob[0]]<=t and k<2*p: rob.pop(0); ret+=1; k+=1
        k=0
        while nxt<n and len(rob)<W and k<p: rob.append(seq[nxt]); nxt+=1; k+=1
        k=0
        for i in rob:
            if k==p: break
            if i in started: continue
            if all(done[j] is not None and done[j]<=t for j in pred[i]): started.add(i); done[i]=t+lat[i]; k+=1
        t+=1
    return t
def peak(seq,pred):
    pos={v:k for k,v in enumerate(seq)}; last={}
    for i,p in enumerate(pred):
        for j in p: last[j]=max(last.get(j,0),pos[i])
    return max(sum(pos[j]<=x<last[j] for j in last) for x in range(len(seq)))
names=[y[0] for y in YARDS]
worth={n:[] for n in names}; frugal={n:[] for n in names}; mm={n:[] for n in names}; M={a:{b:[] for b in names} for a in names}; W_={a:{b:[] for b in names} for a in names}
kept=0; extra=[]; count=[]
while kept<D:
    pred,lat=dag(N); E=extensions(pred,N,CAP)
    if len(E)>CAP or len(E)<20: continue
    kept+=1; count.append(len(E))
    T={n:[run(s,pred,lat,W,p) for s in E] for n,W,p in YARDS}; P=[peak(s,pred) for s in E]; best={n:min(T[n]) for n in names}; K=range(len(E))
    for n in names:
        worth[n].append(100*(max(T[n])-best[n])/best[n])
        frugal[n].append(100*(min(T[n][k] for k in K if P[k]==min(P))/best[n]-1))
    for a in names:
        S=[k for k in K if T[a][k]==best[a]]
        for b in names:
            M[a][b].append(st.mean(100*(T[b][k]/best[b]-1) for k in S)); W_[a][b].append(max(100*(T[b][k]/best[b]-1) for k in S))
    reg=lambda k:max(T[n][k]/best[n] for n in names)
    r=min(reg(k) for k in K); k=min((k for k in K if reg(k)==r),key=lambda k:P[k])
    for n in names: mm[n].append(100*(T[n][k]/best[n]-1))
    extra.append(P[k]-min(P))
print(f"{D} DAGs of {N} operations, every legal order ({min(count)} to {max(count)}, median {int(st.median(count))}), each order run {REPS} times as a stream\n")
print("yard      order is worth   fewest-registers rule costs   best-for-all order loses")
for n in names: print(f"{n:8} {st.mean(worth[n]):10.1f}%   {st.mean(frugal[n]):18.1f}%   {st.mean(mm[n]):20.1f}%  (worst DAG {max(mm[n]):.1f}%)")
print(f"best-for-all order needs {st.mean(extra):.2f} live values more than the fewest possible on average, at most {max(extra)}")
print("\nmean loss when tuned for the row's yard alone and run on the column's yard (ties averaged)")
print("tuned for  "+"".join(f"{b:>9}" for b in names))
for a in names: print(f"{a:10} "+"".join(f"{st.mean(M[a][b]):8.1f}%" for b in names))
print("\nthe same, worst tie, worst DAG")
for a in names: print(f"{a:10} "+"".join(f"{max(W_[a][b]):8.1f}%" for b in names))
