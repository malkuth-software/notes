"""Toy administrator. It reads labels on a flow, never runs a medium, and emits typed actions with a
ledger. A simulator is used afterwards only to check the actions on six media. Streams from flow.py.
Labels: edge kind (shape, name, content); U[v][k], the chance the thing v names sits in distance
class k; q[f], the chance the estimate of fork f fails. Envelope[k]: the lead, in positions, that
hides class k across the whole family of media, as octave bins. Synthetic; directional only."""
import random, statistics as st, math
src=open(__file__.replace('administer.py','flow.py')).read(); exec(src[:src.index("R=random.Random(20261223)")])
TRANSIT=(1,4,MISS)                       # distance classes: in hand, near, far
ENVELOPE=({0:1.0},{2:.5,5:.5},{5:.2,6:.2,7:.2,8:.4})   # class -> octave bin -> mass, over the family
RATE_HI=8
OMEGA=1.0                                # price of one added item of work, in the worst medium
def labels(n,kind,lat,pred,mis,arr):
    U=[]; q={}; ek=[]
    for i in range(n):
        if kind[i]=='ld': far=(1.0 if lat[i]>=MISS else 0.0) if i in arr else .03; U.append((0,1-far,far))   # computed names: first touch is structural
        else: U.append((1,0,0))
        ek.append('name' if kind[i]=='ld' else 'shape' if kind[i]=='br' else 'content')
        if kind[i]=='br': q[i]=.5 if i in mis else .01
    return U,q,ek
def administer(n,kind,pred,arr,U,q,ek):
    exp=[3 if kind[i]=='mul' else sum(u*t for u,t in zip(U[i],TRANSIT)) for i in range(n)]
    # need wave, backward: how much expected time hangs behind each item
    tail=[0.0]*n
    for i in range(n-1,-1,-1):
        tail[i]+=exp[i]
        for p in pred[i]: tail[p]=max(tail[p],tail[i])
    # supply wave, forward: expected depth of the content each item waits on, within its stretch
    depth=[0.0]*n
    for i in range(n): depth[i]=exp[i]+max([depth[p] for p in pred[i] if p>i-40],default=0)
    acts=[]; ledger={'work':0,'wait_lo':0.0,'wait_hi':0.0}
    for i in range(n):
        if ek[i]!='name': continue
        L={}
        for k,u in enumerate(U[i]):
            for b,m in ENVELOPE[k].items(): L[b]=L.get(b,0)+u*m          # contraction: required lead of i, in octaves
        avail=math.inf if i in arr else i-max(pred[i],default=i)          # lead the flow has: unbounded for a computed name
        gain=U[i][2]*TRANSIT[2]
        if avail>=2**5 and gain>=OMEGA:
            lead=min(avail,2**max(b for b,m in L.items() if m>0))         # nothing is held, so take the top of the support
            acts.append(('announce',i,int(lead))); ledger['work']+=1; ledger['wait_lo']+=gain; ledger['wait_hi']+=gain
    g=[0.0]*n
    for i in range(n): g[i]=exp[i]+max([max(0,g[p]-(i-p)/RATE_HI) for p in pred[i]],default=0)
    inv=[('shape<-content',f,q[f]*(REFILL+g[f])) for f in q if q[f]>.1]
    inv+=[('name<-content',i,U[i][2]*TRANSIT[2]) for i in range(n) if ek[i]=='name' and i not in arr]
    return tail,acts,inv,ledger
def ledger_time(seq,pred,e,reach,rate,fail):
    # waits do not add: they sum along a thread and take the maximum across threads. One pass, no medium run.
    f={}; pm=[]; best=0.0; gate=0.0; c=0.0
    for x,i in enumerate(seq):
        c=max(c+1.0/rate,gate,pm[x-reach] if x>=reach else 0.0)
        a=max([f[j] for j in pred[i]]+[c]); f[i]=a+e[i]; best=max(best,f[i]); pm.append(best)
        if i in fail: gate=max(gate,f[i]+REFILL)
    return best
def build(n,kind,pred,lat,tail,acts):
    seq=sorted_regions(kind,pred,tail,1); pos={v:k for k,v in enumerate(seq)}; at={}; target={}
    P=[p[:] for p in pred]; Lt=lat[:]
    for j,(_,x,lead) in enumerate(acts): a=n+j; target[a]=x; at.setdefault(max(0,pos[x]-lead),[]).append(a); P.append([]); Lt.append(1)
    out=[]; last=None
    for k,i in enumerate(seq):
        for a in at.get(k,[]): P[a]=[last] if last is not None else []; out.append(a)
        out.append(i)
        if kind[i]=='ind': last=i
    return out,P,Lt,target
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
            if all(done.get(x,INF)<=t for x in pred[i]):
                if i in target: staged[target[i]]=t; done[i]=t+1
                elif i in staged: done[i]=max(t+4,min(t+lat[i],staged[i]+lat[i]))
                else: done[i]=t+lat[i]
                k+=1
            else: keep.append(i)
        wait=keep; t+=1
    return t
def spearman(a,b):
    def rk(v):
        o=sorted(range(len(v)),key=lambda i:v[i]); r=[0]*len(v); i=0
        while i<len(o):
            j=i
            while j+1<len(o) and v[o[j+1]]==v[o[i]]: j+=1
            for k in range(i,j+1): r[o[k]]=(i+j)/2
            i=j+1
        return r
    x,y=rk(a),rk(b); mx,my=st.mean(x),st.mean(y); sx=sum((u-mx)**2 for u in x); sy=sum((u-my)**2 for u in y)
    return sum((u-mx)*(v-my) for u,v in zip(x,y))/math.sqrt(sx*sy) if sx and sy else float('nan')
R=random.Random(20261223); N=3000; streams=[stream(N,R) for _ in range(3)]
plans=[]
for kind,lat,pred,mis,arr in streams:
    U,q,ek=labels(N,kind,lat,pred,mis,arr); plans.append(administer(N,kind,pred,arr,U,q,ek))
print(f"3 flows of {N} items. The administrator saw labels only.")
print(f"actions per flow: {st.mean(len(p[1]) for p in plans):.0f} announcements, work added {st.mean(p[3]['work'] for p in plans):.0f} items; inversions listed: {st.mean(sum(1 for x in p[2] if x[0]=='shape<-content') for p in plans):.0f} of shape, {st.mean(sum(1 for x in p[2] if x[0]=='name<-content') for p in plans):.0f} of names")
print("\nmedium     local priority alone   with announcements   wait removed: measured / ledger")
for name,W,p in YARDS:
    a=[];b=[];r=[]
    for (kind,lat,pred,mis,arr),(tail,acts,inv,led) in zip(streams,plans):
        base=sim(list(range(N)),pred,lat,W,p,mis)
        s0,P0,L0,t0=build(N,kind,pred,lat,tail,[]); t1=sim_s(s0,P0,L0,W,p,mis,t0)
        s1,P1,L1,tg=build(N,kind,pred,lat,tail,acts); t2=sim_s(s1,P1,L1,W,p,mis,tg)
        a.append(100*(t1/base-1)); b.append(100*(t2/base-1)); r.append((t1-t2)/led['wait_lo'] if led['wait_lo'] else float('nan'))
    print(f"{name:8} {st.mean(a):16.1f}% {st.mean(b):20.1f}% {st.mean(r):22.2f}")
print("\nledger against simulator: time of the flow as written, and gain of the announcements alone")
print("medium    simulated   ledger, true labels   ledger, uncertain labels     gain simulated   gain by ledger")
for name,W,p in YARDS:
    S=[];Pt=[];Pl=[];gs=[];gl=[]
    for (kind,lat,pred,mis,arr),(tail,acts,inv,led) in zip(streams,plans):
        U,q,ek=labels(N,kind,lat,pred,mis,arr); e=[3 if kind[i]=='mul' else sum(u*t for u,t in zip(U[i],TRANSIT)) for i in range(N)]
        fail={f for f in q if q[f]>.1}; seq=list(range(N)); base=sim(seq,pred,lat,W,p,mis)
        at={}
        for _,x,lead in acts: at.setdefault(max(0,x-lead),[]).append(x)
        seq2=[];P2=[pp[:] for pp in pred];L2=lat[:];tg={};last=None
        for i in range(N):
            for x in at.get(i,[]): a=len(P2); P2.append([last] if last is not None else []); L2.append(1); tg[a]=x; seq2.append(a)
            seq2.append(i)
            if kind[i]=='ind': last=i
        e2=e+[1]*len(tg)
        for a,x in tg.items(): e2[x]=TRANSIT[1]
        S.append(base); Pt.append(ledger_time(seq,pred,lat,W,p,mis)); Pl.append(ledger_time(seq,pred,e,W,p,fail))
        gs.append(100*(sim_s(seq2,P2,L2,W,p,mis,tg)/base-1)); gl.append(100*(ledger_time(seq2,P2,e2,W,p,fail)/Pl[-1]-1))
    print(f"{name:8} {st.mean(S):9.0f} {st.mean(Pt):16.0f} {st.mean(Pl):22.0f} {st.mean(gs):20.1f}% {st.mean(gl):14.1f}%")
print("\ninversions of shape: does the listed cost rank the measured cost of each failed estimate?")
for name,W,p in (YARDS[1],YARDS[3],YARDS[5]):
    pr=[];ms=[]
    for (kind,lat,pred,mis,arr),(tail,acts,inv,led) in zip(streams,plans):
        base=sim(list(range(N)),pred,lat,W,p,mis)
        for typ,f,c in inv:
            if typ=='shape<-content' and f in mis: pr.append(c); ms.append(base-sim(list(range(N)),pred,lat,W,p,mis-{f}))
    print(f"{name:8} rank agreement {spearman(pr,ms):+.2f} over {len(pr)} forks")
