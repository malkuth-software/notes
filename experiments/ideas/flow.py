"""Toy: what does a chip's time respond to? A branchy stream with misses and mispredicted branches is
run on several yards. Four probes, none of which scores an order:
  1. shuffle inside every region (our operator) and see which yards notice;
  2. add 2 cycles to one operation at a time and record how much of it the run feels (its share of time);
  3. delete one operation at a time and compare the saving with what instruction counting predicts;
  4. issue array-like loads earlier by a long distance, across fences.
Synthetic stream; directional, not a measurement."""
import random, statistics as st, sys
INF=10**9
YARDS=[('W2 p1',2,1),('W4 p2',4,2),('W16 p2',16,2),('W64 p4',64,4),('W256 p6',256,6),('W600 p8',600,8)]
REFILL=6; MISS=40
def stream(n,R):
    kind=[]; lat=[]; pred=[]; mis=set(); ind=[]; vals=[]; arr=set()
    for i in range(n):
        r=R.random(); P=[]
        if i%12==0: k='ind'; l=1; P=[ind[-1]] if ind else []
        elif r<.17: k='br'; l=1
        elif r<.42: k='ld'; l=MISS if R.random()<.03 else 4
        elif r<.45: k='mul'; l=3
        else: k='op'; l=1
        if k=='ld' and ind and R.random()<.4: P=[ind[-1]]; arr.add(i)
        elif k!='ind' and vals: P=R.sample(vals[-10:],min(len(vals[-10:]),R.choice((1,1,2))))
        if k=='br' and R.random()<.05: mis.add(i)
        kind.append(k); lat.append(l); pred.append(P)
        if k=='ind': ind.append(i)
        if k!='br': vals.append(i)
    return kind,lat,pred,mis,arr
def sim(seq,pred,lat,W,p,mis=(),times=None):
    n=len(seq); done={}; rob=[]; wait=[]; nxt=0; t=0; ret=0; head=0; block=None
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
            if all(done.get(q,INF)<=t for q in pred[i]): done[i]=t+lat[i]; k+=1
            else: keep.append(i)
        wait=keep; t+=1
    if times is not None: times.update(done)
    return t
def regions(kind):
    out=[]; cur=[]
    for i,k in enumerate(kind):
        cur.append(i)
        if k=='br': out.append(cur); cur=[]
    if cur: out.append(cur)
    return out
def shuffle_regions(kind,pred,R):
    seq=[]
    for reg in regions(kind):
        tail=[reg[-1]] if kind[reg[-1]]=='br' else []; body=reg[:len(reg)-len(tail)]; inside=set(body); placed=set(); left=body[:]
        while left:
            ready=[i for i in left if all(q in placed or q not in inside for q in pred[i])]
            i=R.choice(ready); seq.append(i); placed.add(i); left.remove(i)
        seq+=tail
    return seq
def tails(n,pred,lat):
    h=[0]*n
    for i in range(n-1,-1,-1):
        h[i]+=lat[i]
        for q in pred[i]: h[q]=max(h[q],h[i])
    return h
def sorted_regions(kind,pred,h,sign):
    seq=[]
    for reg in regions(kind):
        tail=[reg[-1]] if kind[reg[-1]]=='br' else []; body=reg[:len(reg)-len(tail)]; inside=set(body); placed=set(); left=body[:]
        while left:
            ready=[i for i in left if all(q in placed or q not in inside for q in pred[i])]
            i=max(ready,key=lambda x:(sign*h[x],-x)); seq.append(i); placed.add(i); left.remove(i)
        seq+=tail
    return seq
def chain_time(seq,pred,lat,W):
    f={}; pm=[]; best=0
    for q,i in enumerate(seq):
        a=max([f[j] for j in pred[i]],default=0)
        if q>=W: a=max(a,pm[q-W])
        f[i]=a+lat[i]; best=max(best,f[i]); pm.append(best)
    return best
def hoist(n,kind,pred,arr,H):
    key=[(i-H-.5 if i in arr else i,i) for i in range(n)]; key.sort(); seq=[i for _,i in key]; pos={v:k for k,v in enumerate(seq)}
    P=[p[:] for p in pred]; last=None
    for i in seq:
        if kind[i]=='ind': last=i
        if i in arr: P[i]=[last] if last is not None else []
    return seq,P
R=random.Random(20261223); N=1500; S=3
streams=[stream(N,R) for _ in range(S)]
names=[y[0] for y in YARDS]
# check: with unlimited width the simulator equals the longest chain through dependences and far pairs
ok=True
for kind,lat,pred,mis,arr in streams:
    for _ in range(5):
        seq=shuffle_regions(kind,pred,R)
        for W in (1,2,3,5,8,16,40,100,600): ok&=(sim(seq,pred,lat,W,INF)-1==chain_time(seq,pred,lat,W))
print("unlimited width: simulator equals longest chain over dependences and pairs W or more apart:",ok)
print(f"\n{S} streams of {N} operations; regions average {st.mean(len(r) for s in streams for r in regions(s[0])):.1f} operations\n")
print("1. shuffle inside every region, 30 legal shuffles: spread of time (max-min)/min")
for name,W,p in YARDS:
    sp=[]
    for kind,lat,pred,mis,arr in streams:
        T=[sim(shuffle_regions(kind,pred,R),pred,lat,W,p,mis) for _ in range(30)]; sp.append(100*(max(T)-min(T))/min(T))
    sy=[]
    for kind,lat,pred,mis,arr in streams:
        h=tails(N,pred,lat); a=sim(sorted_regions(kind,pred,h,1),pred,lat,W,p,mis); b=sim(sorted_regions(kind,pred,h,-1),pred,lat,W,p,mis); sy.append(100*(b/a-1))
    print(f"   {name:8} {st.mean(sp):5.1f}%      shallowest-first against deepest-first: {st.mean(sy):+5.1f}%")
print("\n2. add 2 cycles to one operation at a time; an operation 'carries time' if the run gets longer")
print("   yard      carry none   top 5% carry   of the time carried: branch-deciding  miss  other")
CARRY={}
for name,W,p in (YARDS[1],YARDS[3],YARDS[5]):
    none=[]; top=[]; cov=[]; sh={'slice':0,'miss':0,'other':0}
    for si,(kind,lat,pred,mis,arr) in enumerate(streams):
        seq=list(range(N)); base=sim(seq,pred,lat,W,p,mis); slope=[]
        anc=set()
        for b in mis:
            todo=[b]
            while todo:
                x=todo.pop()
                if x in anc or x<b-40: continue
                anc.add(x); todo+=pred[x]
        for i in range(N):
            l2=lat[:]; l2[i]+=2; slope.append(max(0,sim(seq,pred,l2,W,p,mis)-base)/2)
        CARRY[(name,si)]=slope; tot=sum(slope) or 1
        w=[s*lat[i] for i,s in enumerate(slope)]; tot=sum(w) or 1; none.append(100*sum(s==0 for s in slope)/N); top.append(100*sum(sorted(w)[-N//20:])/tot); cov.append(100*sum(w)/base)
        for i,s in enumerate(slope): sh['miss' if lat[i]>=MISS else 'slice' if i in anc else 'other']+=s*lat[i]
    tot=sum(sh.values()) or 1
    print(f"   {name:8} {st.mean(none):8.0f}%   {st.mean(top):10.0f}%   {100*sh['slice']/tot:26.0f}% {100*sh['miss']/tot:5.0f}% {100*sh['other']/tot:5.0f}%   (operations account for {st.mean(cov):.0f}% of the run)")
print("\n3. delete one ordinary operation (consumers take its inputs): cycles saved per deletion")
print("   yard      counting predicts   carries time   carries none")
for name,W,p in (YARDS[1],YARDS[3],YARDS[5]):
    A=[]; B=[]
    for si,(kind,lat,pred,mis,arr) in enumerate(streams):
        base=sim(list(range(N)),pred,lat,W,p,mis); slope=CARRY[(name,si)]
        for i in range(N):
            if kind[i] in ('br','ind') or lat[i]>=MISS: continue
            P=[[y for q in pp for y in (pred[i] if q==i else [q])] for pp in pred]
            d=base-sim([x for x in range(N) if x!=i],P,lat,W,p,mis); (A if slope[i]>0 else B).append(d)
    print(f"   {name:8} {1/p:12.2f}   {st.mean(A):14.2f}   {st.mean(B):12.2f}     ({len(A)} and {len(B)} deletions)")
print("\n4. issue array-like loads H positions earlier, across fences: change in time")
print("   yard     "+"".join(f"{'H='+str(H):>9}" for H in (30,100,300)))
for name,W,p in YARDS:
    row=[]
    for H in (30,100,300):
        d=[]
        for kind,lat,pred,mis,arr in streams:
            base=sim(list(range(N)),pred,lat,W,p,mis); seq,P=hoist(N,kind,pred,arr,H); d.append(100*(sim(seq,P,lat,W,p,mis)/base-1))
        row.append(st.mean(d))
    print(f"   {name:8}"+"".join(f"{x:8.1f}%" for x in row))
print("\n5. worst against best local order with the fetch limit, the port limit, or both removed")
def sim3(seq,pred,lat,W,fp,ip,mis=()):
    n=len(seq); done={}; rob=[]; wait=[]; nxt=0; t=0; ret=0; head=0; block=None
    while ret<n:
        k=0
        while head<len(rob) and done.get(rob[head],INF)<=t and k<2*fp: head+=1; ret+=1; k+=1
        if block is not None and done.get(block,INF)+REFILL<=t: block=None
        k=0
        while block is None and nxt<n and len(rob)-head<W and k<fp:
            o=seq[nxt]; rob.append(o); wait.append(o); nxt+=1; k+=1
            if o in mis: block=o
        k=0; keep=[]
        for j,i in enumerate(wait):
            if k==ip: keep.extend(wait[j:]); break
            if all(done.get(q,INF)<=t for q in pred[i]): done[i]=t+lat[i]; k+=1
            else: keep.append(i)
        wait=keep; t+=1
    return t
print("   yard        as built   fetch unlimited   ports unlimited   both unlimited")
for name,W,p in YARDS:
    row=[]
    for fp,ip in ((p,p),(INF,p),(p,INF),(INF,INF)):
        d=[]
        for kind,lat,pred,mis,arr in streams:
            h=tails(N,pred,lat); good=sorted_regions(kind,pred,h,1); bad=sorted_regions(kind,pred,h,-1)
            d.append(100*(sim3(bad,pred,lat,W,fp,ip,mis)/sim3(good,pred,lat,W,fp,ip,mis)-1))
        row.append(st.mean(d))
    print(f"   {name:8}"+"".join(f"{x:+15.1f}%" for x in row))
