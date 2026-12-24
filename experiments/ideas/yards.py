"""Toy: one instruction order, many yards. How much is order worth as the window grows,
and does one order suit every window? Synthetic DAGs only; directional, not a measurement."""
import random, math, statistics as st
R=random.Random(20261223)
def dag(n):
    pred=[[] for _ in range(n)]; lat=[]
    for i in range(n):
        k=R.random()
        lat.append(1 if k<.6 else 3 if k<.7 else (40 if R.random()<.2 else 4))
        if i:
            for j in R.sample(range(max(0,i-12),i),min(i,R.choice((1,1,2)))): pred[i].append(j)
    return pred,lat
def order(pred,n):
    left=[len(p) for p in pred]; succ=[[] for _ in range(n)]
    for i,p in enumerate(pred):
        for j in p: succ[j].append(i)
    ready=[i for i in range(n) if not left[i]]; out=[]
    while ready:
        i=ready.pop(R.randrange(len(ready))); out.append(i)
        for s in succ[i]:
            left[s]-=1
            if not left[s]: ready.append(s)
    return out
def run(seq0,pred0,lat0,W,p,reps=6):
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
def tails(pred,lat,n):
    tail=lat[:]
    for i in range(n-1,-1,-1):
        for j in pred[i]: tail[j]=max(tail[j],lat[j]+tail[i])
    return tail
def feats(seq,pred,lat,tail):
    pos={v:k for k,v in enumerate(seq)}; last={}
    for i,p in enumerate(pred):
        for j in p: last[j]=max(last.get(j,0),pos[i])
    gaps=[last[j]-pos[j] for j in last]
    live=[0]*(len(seq)+1)
    for j in last:
        for x in range(pos[j],last[j]): live[x]+=1
    return dict(sum_gap=sum(gaps),sum_log_gap=sum(math.log2(1+g) for g in gaps),peak_live=max(live),
                long_tail_first=sum(pos[i]*tail[i] for i in range(len(seq))),
                misses_early=sum(pos[i] for i in range(len(seq)) if lat[i]==40))
def rho(a,b):
    def rk(v):
        s=sorted(range(len(v)),key=v.__getitem__); r=[0]*len(v)
        for k,i in enumerate(s): r[i]=k
        return r
    ra,rb=rk(a),rk(b); ma=st.mean(ra); mb=st.mean(rb)
    den=math.sqrt(sum((x-ma)**2 for x in ra)*sum((y-mb)**2 for y in rb))
    return sum((x-ma)*(y-mb) for x,y in zip(ra,rb))/den if den else 0.0
yards=[('in-order W2 p1',2,1),('W4 p2',4,2),('W16 p2',16,2),('W64 p4',64,4),('W256 p8',256,8)]
N=48; D=20; O=100
spread={y[0]:[] for y in yards}; corr={y[0]:[] for y in yards}; fc={y[0]:{} for y in yards}; flips=[]; regret={y[0]:[] for y in yards}
for d in range(D):
    pred,lat=dag(N); tail=tails(pred,lat,N); seqs=[order(pred,N) for _ in range(O)]
    T={y[0]:[run(s,pred,lat,y[1],y[2]) for s in seqs] for y in yards}; F=[feats(s,pred,lat,tail) for s in seqs]
    for name,_,_ in yards:
        v=T[name]; spread[name].append(100*(max(v)-min(v))/min(v)); corr[name].append(rho(T[yards[0][0]],v))
        for f in F[0]: fc[name].setdefault(f,[]).append(rho([x[f] for x in F],v))
    # one order for every yard: the order with the best worst-case regret, against each yard's own best
    best=min(range(O),key=lambda k:max(T[y[0]][k]/min(T[y[0]]) for y in yards))
    for name,_,_ in yards: regret[name].append(100*(T[name][best]/min(T[name])-1))
    a,b=T[yards[0][0]],T[yards[-1][0]]; pairs=[(i,j) for i in range(O) for j in range(i)]
    flips.append(100*sum((a[i]-a[j])*(b[i]-b[j])<0 for i,j in pairs)/len(pairs))
print(f"{D} DAGs of {N} operations, each order repeated 6 times as a stream, {O} random legal orders each\n")
print("yard             order is worth   agrees with in-order   regret of the one best-for-all order")
for name,_,_ in yards: print(f"{name:16} {st.mean(spread[name]):8.1f}%   {st.mean(corr[name]):+14.2f}   {st.mean(regret[name]):18.1f}%")
print(f"\npairs of orders ranked opposite ways by the smallest and largest yard: {st.mean(flips):.1f}%")
print("\nrank correlation of a chip-free feature with time (positive = lower feature, faster)")
print("feature            "+"  ".join(f"{y[0]:>14}" for y in yards))
for f in fc[yards[0][0]]: print(f"{f:18} "+"  ".join(f"{st.mean(fc[y[0]][f]):+14.2f}" for y in yards))
