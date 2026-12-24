"""Toy: does sliding one step at a time find the hedged plan without trying every plan? Same DAGs as ignorance.py.
Judge 'doubt': mean log time over all six yards, with hauls believed equally likely at every scale 1..64.
Judge 'certain': time on one yard, every haul believed near (averaged over which yard is assumed).
Moves: 'neighbours' swaps two adjacent steps; 'slide' moves one step any legal distance. Take the best move until
none improves. Start: the order as written. Scored on true hauls against each yard's own best order.
Fixed before the run. Synthetic; directional, not a measurement."""
import math, random, statistics as st
from multiprocessing import Pool
here=__file__.rsplit('/',1)[0]
a=open(here+'/ladder.py').read(); exec(a[:a.index("names=[y[0]")])
names=[y[0] for y in YARDS]; N=9; CAP=700; DR=8
def one(seed):
    global R
    R=random.Random(seed)
    while True:
        pred,_=dag(N); kind=['f' if (k:=R.random())<.35 else 's' if k<.45 else 'o' for _ in range(N)]
        if not any(kind[j]=='f' for p in pred for j in p): continue
        E=extensions(pred,N,CAP)
        if 20<=len(E)<=CAP: break
    K=range(len(E)); at={tuple(s):k for k,s in enumerate(E)}; base=lambda f:[f() if k=='f' else 3 if k=='s' else 1 for k in kind]
    odds=lambda:40 if R.random()<.2 else 4
    flat=lambda:max(1,round(math.exp(R.random()*math.log(64))))
    def table(f,d):
        L=[base(f) for _ in range(d)]; return {n:[sum(run(s,pred,l,W,p,2) for l in L) for s in E] for n,W,p in YARDS}
    true=table(odds,DR); F=table(flat,DR); C=table(lambda:4,1); best={n:min(true[n]) for n in names}
    doubt=[sum(math.log(F[n][k]) for n in names) for k in K]
    def moves(k,far):
        s=E[k]
        for i in range(N):
            for j in range(N):
                if i!=j and (far or j==i+1):
                    t=s[:i]+s[i+1:]; t.insert(j,s[i]); m=at.get(tuple(t))
                    if m is not None: yield m
    def climb(v,far):
        k=at[tuple(range(N))]; steps=0
        while True:
            m=min(moves(k,far),key=lambda x:v[x],default=k)
            if v[m]>=v[k]-1e-12: return k,steps
            k=m; steps+=1
    lo=lambda k:[100*(true[n][k]/best[n]-1) for n in names]
    avg=lambda ks:[st.mean(x) for x in zip(*map(lo,ks))]
    a1,s1=climb(doubt,False); a2,s2=climb(doubt,True); m=min(doubt)
    return {'as written':lo(at[tuple(range(N))]),'neighbours, certain':avg([climb(C[n],False)[0] for n in names]),
            'slide, certain':avg([climb(C[n],True)[0] for n in names]),'neighbours, doubt':lo(a1),'slide, doubt':lo(a2),
            'every plan tried, doubt':avg([k for k in K if doubt[k]<=m+1e-12])},(doubt[a2]<=m+1e-12,s2,len(E))
if __name__=='__main__':
    D=90
    with Pool(4) as pool: out=pool.map(one,range(7000,7000+D),chunksize=3)
    res=[o[0] for o in out]
    print(f"{D} DAGs, mean loss against each yard's true best order"); print(f"{'planner':26}"+"".join(f"{n:>8}" for n in names)+"    mean   +-se")
    for r in res[0]:
        v=[st.mean(x[r][i] for x in res) for i in range(6)]; per=[st.mean(x[r]) for x in res]
        print(f"{r:26}"+"".join(f"{x:7.1f}%" for x in v)+f"{st.mean(per):7.1f}%{st.stdev(per)/D**.5:7.1f}")
    d=[st.mean(x['slide, certain'])-st.mean(x['slide, doubt']) for x in res]
    print(f"certain minus doubt, same moves, paired: {st.mean(d):.2f} +-{st.stdev(d)/D**.5:.2f}")
    print(f"slide+doubt reached the best doubt score in {sum(o[1][0] for o in out)} of {D}; {st.mean(o[1][1] for o in out):.1f} slides on average; {st.mean(o[1][2] for o in out):.0f} legal orders on average")
