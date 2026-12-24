"""Toy: what must cross the boundary of a solved region so the level above never reopens it?
Two summaries are built per region of the flow in works.py and composed across regions.
  store:  the blocks first touched in the region, each with the count of distinct blocks touched
          before it inside the region; the region's blocks in recency order at exit; and one count
          per store size of interior re-touches that find their block gone.
  timing: for one reach and rate, a table of longest interior chains from each thing entering the
          region (live values, intake clock, gate, latest completion so far) to each thing leaving.
The composed answer is compared with the answer from the whole flow. Synthetic; directional only."""
import random, statistics as st
from works import flow, FAMILY, FAR, NEAR, REFILL
NEG=-10**12
# ---------- store ----------
def far_direct(touches,C):
    stack=[]; far=set()
    for i,b in touches:
        if b in stack:
            if stack.index(b)>=C: far.add(i)
            stack.remove(b)
        else: far.add(i)
        stack.insert(0,b)
    return far
def store_summary(touches,sizes):
    first=[]; seen=[]; inner={C:0 for C in sizes}; stack=[]
    for i,b in touches:
        if b in stack:
            d=stack.index(b)
            for C in sizes: inner[C]+=d>=C
            stack.remove(b)
        else: first.append((b,len(seen))); seen.append(b)
        stack.insert(0,b)
    return first,stack,inner
def store_compose(summaries,sizes):
    stack=[]; far={C:0 for C in sizes}
    for first,exit_,inner in summaries:
        before=set()
        for b,dk in first:
            if b in stack:
                d=dk+sum(1 for x in stack[:stack.index(b)] if x not in before)
                for C in sizes: far[C]+=d>=C
            else:
                for C in sizes: far[C]+=1
            before.add(b)
        for C in sizes: far[C]+=inner[C]
        ex=set(exit_); stack=(exit_+[x for x in stack if x not in ex])[:max(sizes)]
    return far
# ---------- timing ----------
def fmax(a,b):
    out=dict(a)
    for k,v in b.items():
        if v>out.get(k,NEG): out[k]=v
    return out
def fadd(a,s): return {k:v+s for k,v in a.items()}
def ledger(n,pred,e,reach,rate,fail):
    f=[0.0]*n; pm=[]; best=0.0; gate=0.0; c=0.0
    for x in range(n):
        c=max(c+1.0/rate,gate,pm[x-reach] if x>=reach else 0.0)
        f[x]=max([f[j] for j in pred[x]]+[c])+e[x]; best=max(best,f[x]); pm.append(best)
        if x in fail: gate=max(gate,f[x]+REFILL)
    return best
def timing_summary(a,b,pred,e,reach,rate,fail,live_out):
    c={'c':0.0}; g={'g':0.0}; F={}; Mp=[]; M={}
    for x in range(a,b):
        c=fmax(fadd(c,1.0/rate),g); y=x-reach
        if y>=a: c=fmax(c,fmax({'m':0.0},Mp[y-a]))
        elif y>=0: c=fmax(c,{'mo':0.0})           # a completion before the boundary: only its bounds cross
        s=dict(c)
        for j in pred[x]: s=fmax(s,F[j] if j>=a else {('v',j):0.0})
        F[x]=fadd(s,e[x]); M=fmax(M,F[x]); Mp.append(M)
        if x in fail: g=fmax(g,fadd(F[x],REFILL))
    out={('v',j):F[j] for j in range(a,b) if j in live_out}
    out['c']=c; out['g']=g; out['m']=fmax({'m':0.0},M)
    return out
LAGS=[0]+[2**k for k in range(10)]
def timing_summary2(a,b,pred,e,reach,rate,fail,live_out,upper):
    # as above, but the completions before the boundary cross as samples at lags 0,1,2,4,...,512
    def look(lag):
        if upper: return {('s',max(l for l in LAGS if l<=lag)):0.0}
        c=[l for l in LAGS if l>=lag]; return {('s',min(c)):0.0} if c else {}
    c={'c':0.0}; g={'g':0.0}; F={}; Mp=[]; M={}
    for x in range(a,b):
        c=fmax(fadd(c,1.0/rate),g); y=x-reach
        if y>=a: c=fmax(c,fmax({('s',0):0.0},Mp[y-a]))
        elif y>=0: c=fmax(c,look(a-1-y))
        s=dict(c)
        for j in pred[x]: s=fmax(s,F[j] if j>=a else {('v',j):0.0})
        F[x]=fadd(s,e[x]); M=fmax(M,F[x]); Mp.append(M)
        if x in fail: g=fmax(g,fadd(F[x],REFILL))
    out={('v',j):F[j] for j in range(a,b) if j in live_out}; out['c']=c; out['g']=g
    for L in LAGS:
        pos=b-1-L; out[('s',L)]=fmax({('s',0):0.0},Mp[pos-a]) if pos>=a else look(a-1-pos)
    return out
def timing_compose2(summaries):
    state={'c':0.0,'g':0.0}; state.update({('s',L):0.0 for L in LAGS})
    for out in summaries:
        new={k:max([state.get(pin,NEG)+off for pin,off in form.items()],default=NEG) for k,form in out.items()}
        state.update(new)
    return state[('s',0)]
def timing_compose(summaries,upper):
    state={'c':0.0,'g':0.0,'m':0.0}
    for out in summaries:
        state['mo']=state['m'] if upper else NEG
        new={k:max(state.get(pin,NEG)+off for pin,off in form.items()) for k,form in out.items()}
        state.update(new)
    return state['m']
if __name__=='__main__':
    R=random.Random(20261223); N=3000; LEN=100; flows=[flow(N,R) for _ in range(3)]; sizes=sorted({m[3] for m in FAMILY})
    ok=True; sz=[]; tc=[]
    for kind,pred,fail,blk,comp in flows:
        touches=[(i,blk[i]) for i in range(N) if kind[i]=='ld']
        parts=[store_summary([t for t in touches if a<=t[0]<a+LEN],sizes) for a in range(0,N,LEN)]
        got=store_compose(parts,sizes)
        for C in sizes: ok&=(got[C]==len(far_direct(touches,C)))
        sz+=[len(p[0])+min(len(p[1]),max(sizes))+len(sizes) for p in parts]; tc+=[sum(1 for t in touches if a<=t[0]<a+LEN) for a in range(0,N,LEN)]
    print(f"store: composed summaries give the same count of far touches as the whole flow, for every store size: {ok}")
    for L2 in (100,500,1500):
        e1=[];t1=[]
        for kind,pred,fail,blk,comp in flows:
            touches=[(i,blk[i]) for i in range(N) if kind[i]=='ld']
            for a in range(0,N,L2):
                f_,x_,i_=store_summary([t for t in touches if a<=t[0]<a+L2],sizes); e1.append(sum(1 for b,dk in f_ if dk<max(sizes))+min(len(x_),max(sizes))+len(sizes)); t1.append(sum(1 for t in touches if a<=t[0]<a+L2))
        print(f"       region of {L2} items: {st.mean(t1):.0f} touches, summary {st.mean(e1):.0f} entries")
    print(f"       a region of {LEN} items has {st.mean(tc):.0f} touches and a summary of {st.mean(sz):.0f} entries; the same summaries served {len(sizes)} store sizes\n")
    print("timing: time of the whole flow against the two bounds composed from region summaries")
    print("medium       whole flow   lower bound   upper bound   width    table entries per region (items per region)")
    for name,W,p,C in FAMILY+[('no limit',10**6,8,512)]:
        full=[];lo=[];hi=[];ent=[];lo2=[];hi2=[];ent2=[]
        for kind,pred,fail,blk,comp in flows:
            far=far_direct([(i,blk[i]) for i in range(N) if kind[i]=='ld'],C)
            e=[(FAR if i in far else NEAR) if kind[i]=='ld' else 3 if kind[i]=='mul' else 1 for i in range(N)]
            live={j for i in range(N) for j in pred[i] if j//LEN!=i//LEN}
            parts=[timing_summary(a,min(N,a+LEN),pred,e,W,p,fail,live) for a in range(0,N,LEN)]
            full.append(ledger(N,pred,e,W,p,fail)); lo.append(timing_compose(parts,False)); hi.append(timing_compose(parts,True)); ent+=[sum(len(f) for f in o.values()) for o in parts]
            pl=[timing_summary2(a,min(N,a+LEN),pred,e,W,p,fail,live,False) for a in range(0,N,LEN)]; pu=[timing_summary2(a,min(N,a+LEN),pred,e,W,p,fail,live,True) for a in range(0,N,LEN)]
            lo2.append(timing_compose2(pl)); hi2.append(timing_compose2(pu)); ent2+=[sum(len(f) for f in o.values()) for o in pu]
        print(f"{name:11} {st.mean(full):10.0f} {st.mean(lo):13.0f} {st.mean(hi):13.0f} {100*(st.mean(hi)-st.mean(lo))/st.mean(full):7.1f}%   {st.mean(ent):6.0f} ({LEN})    with 11 samples: {st.mean(lo2):6.0f} to {st.mean(hi2):6.0f}, width {100*(st.mean(hi2)-st.mean(lo2))/st.mean(full):5.1f}%, {st.mean(ent2):4.0f} entries")
