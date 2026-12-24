"""Toy: which not-knowing costs a plan its time? Same DAGs and yards as notice.py, every legal order enumerated.
The planner may or may not know the odds of a far haul, and may or may not know the yard. Without the odds it
believes only that a haul is equally likely at every scale from 1 to 64. Without the yard it takes the order
with the smallest worst loss over all six. Beliefs and truth use separate draws, so nobody sees the actual haul.
'one yard's plan elsewhere' is the plan made with the odds for one yard, run on the other five.
'blind reader': no odds, no yard, plan for a reader with no foresight at all (window 1).
(Result: such a reader holds one step at a time, so every order costs it the same and the row equals 'any order'.)
Rules fixed before the run. Synthetic; directional, not a measurement."""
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
    K=range(len(E)); base=lambda f:[f() if k=='f' else 3 if k=='s' else 1 for k in kind]
    odds=lambda:40 if R.random()<.2 else 4
    flat=lambda:max(1,round(math.exp(R.random()*math.log(64))))
    def table(f,yards):
        L=[base(f) for _ in range(DR)]; return {n:[sum(run(s,pred,l,W,p,2) for l in L) for s in E] for n,W,p in yards}
    true=table(odds,YARDS); O=table(odds,YARDS); F=table(flat,YARDS); B=table(flat,[('blind',1,1)])
    best={n:min(true[n]) for n in names}
    lo=lambda n,S:st.mean(100*(true[n][k]/best[n]-1) for k in S)
    arg=lambda v:[k for k in K if v[k]==min(v)]
    def hedge(T):
        b={n:min(T[n]) for n in names}; return arg([max(T[n][k]/b[n] for n in names) for k in K])
    H1=hedge(O); H0=hedge(F); own1={n:arg(O[n]) for n in names}; own0={n:arg(F[n]) for n in names}; bl=arg(B['blind'])
    return {'odds known, yard known':[lo(n,own1[n]) for n in names],
            'odds unknown, yard known':[lo(n,own0[n]) for n in names],
            'odds known, yard unknown':[lo(n,H1) for n in names],
            'odds unknown, yard unknown':[lo(n,H0) for n in names],
            "one yard's plan elsewhere":[st.mean(lo(n,own1[m]) for m in names if m!=n) for n in names],
            'blind reader':[lo(n,bl) for n in names],
            'any order':[lo(n,K) for n in names]}
if __name__=='__main__':
    D=90
    with Pool(4) as pool: res=pool.map(one,range(7000,7000+D),chunksize=3)
    print(f"{D} DAGs, mean loss against each yard's true best order"); print(f"{'planner':28}"+"".join(f"{n:>8}" for n in names)+"    mean   +-se")
    for r in res[0]:
        v=[st.mean(x[r][i] for x in res) for i in range(6)]; per=[st.mean(x[r]) for x in res]
        print(f"{r:28}"+"".join(f"{x:7.1f}%" for x in v)+f"{st.mean(per):7.1f}%{st.stdev(per)/D**.5:7.1f}")
