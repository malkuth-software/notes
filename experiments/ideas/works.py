"""Toy flow with a finite store, and an administrator that sees structure only.
Whether a thing is far is not drawn at random: it follows from the flow's own history. A thing is
far when its block has left a store of C blocks (least recently touched leaves first). The
administrator never sees a realised transit or a failed estimate. It sees item kinds, edges, and
for names computed from position, the block they will fall in. Names enclosed in content it cannot
see at all. Announcing a block puts it in the store early and can push another block out, so
announcements compete with everything else for the store. Synthetic; directional only."""
import random, statistics as st
from collections import OrderedDict
INF=10**9; REFILL=6; FAR=40; NEAR=4; BLK=8
FAMILY=[('reach 2',2,1,16),('reach 4',4,2,16),('reach 16',16,2,32),('reach 64',64,4,64),('reach 256',256,6,256),('reach 600',600,8,512)]
UNSEEN=('unseen',8,2,6)
def flow(n,R,walks=3):
    kind=[]; pred=[]; fail=set(); blk=[None]*n; comp=[False]*n; ind=[]; vals=[]; wi=[0]*walks
    for i in range(n):
        r=R.random(); P=[]
        if i%12==0: k='ind'; P=[ind[-1]] if ind else []
        elif r<.17: k='br'
        elif r<.42: k='ld'
        elif r<.45: k='mul'
        else: k='op'
        if k=='ld' and ind and R.random()<.4:
            w=R.randrange(walks); comp[i]=True; blk[i]=(w,wi[w]//BLK); wi[w]+=1; P=[ind[-1]]
        else:
            if k=='ld': blk[i]=('h',min(int(R.paretovariate(.9)),5000))
            if k!='ind' and vals: P=R.sample(vals[-10:],min(len(vals[-10:]),R.choice((1,1,2))))
        if k=='br' and R.random()<.05: fail.add(i)
        kind.append(k); pred.append(P)
        if k=='ind': ind.append(i)
        if k!='br': vals.append(i)
    return kind,pred,fail,blk,comp
def run(seq,pred,kind,blk,fail,W,p,C,ann=None):
    ann=ann or {}; n=len(seq); done={}; rob=[]; wait=[]; nxt=0; t=0; ret=0; head=0; block=None; store=OrderedDict(); waits=0
    def touch(b):
        if b in store: store.move_to_end(b); return store[b]
        store[b]=t+FAR
        if len(store)>C: store.popitem(last=False)
        return t+FAR
    while ret<n:
        k=0
        while head<len(rob) and done.get(rob[head],INF)<=t and k<2*p: head+=1; ret+=1; k+=1
        if block is not None and done.get(block,INF)+REFILL<=t: block=None
        k=0
        while block is None and nxt<n and len(rob)-head<W and k<p:
            o=seq[nxt]; rob.append(o); wait.append(o); nxt+=1; k+=1
            if o in fail: block=o
        k=0; keep=[]
        for j,i in enumerate(wait):
            if k==p: keep.extend(wait[j:]); break
            if all(done.get(x,INF)<=t for x in pred[i]):
                if i in ann: touch(ann[i]); done[i]=t+1
                elif kind[i]=='ld': a=touch(blk[i]); done[i]=max(t+NEAR,a); waits+=done[i]-t>NEAR
                else: done[i]=t+(3 if kind[i]=='mul' else 1)
                k+=1
            else: keep.append(i)
        wait=keep; t+=1
    return t,waits
def administer(kind,comp,known,Cmin,Cmax,cap,cause=True,budget=None):
    """Structure only. known[i] is the block of a computed name, None for an enclosed one."""
    n=len(kind); acts=[]; last={}; c=dict(names=0,enclosed=0,never=0,always=0,straddle=0)
    def distinct(a,b,skip):
        s=set(); unk=0
        for x in range(a+1,b):
            if kind[x]!='ld': continue
            if known[x] is None: unk+=1
            elif known[x]!=skip: s.add(known[x])
        return len(s),len(s)+unk
    def safe_lead(x):
        s=set(); cnt=0; y=x-1
        while y>=0 and x-y<cap:
            if kind[y]=='ld':
                if known[y] is None: cnt+=1
                elif known[y] not in s: s.add(known[y]); cnt+=1
                if cnt>(budget or Cmin//2): break
            y-=1
        return x-y-1
    for i in range(n):
        if kind[i]!='ld': continue
        c['names']+=1
        if not comp[i]: c['enclosed']+=1; continue
        b=known[i]
        if not cause: acts.append((i,b,safe_lead(i),cap)); continue
        if b in last:
            lo,hi=distinct(last[b],i,b)
            if hi<Cmin: c['never']+=1
            elif lo>=Cmax: c['always']+=1; acts.append((i,b,safe_lead(i),cap))
            else: c['straddle']+=1
        else: c['always']+=1; acts.append((i,b,safe_lead(i),cap))
        last[b]=i
    return acts,c
def build(kind,pred,acts,policy):
    n=len(kind); at={}; ann={}; P=[p[:] for p in pred]
    for i,b,safe,cap in acts:
        for lead in {'safe':(safe,),'long':(cap,),'both':(safe,cap)}[policy]:
            a=len(P); P.append([]); ann[a]=b; at.setdefault(max(0,i-lead),[]).append(a)
    seq=[]; last=None
    for i in range(n):
        for a in at.get(i,[]): P[a]=[last] if last is not None else []; seq.append(a)
        seq.append(i)
        if kind[i]=='ind': last=i
    return seq,P,ann
if __name__=='__main__':
    R=random.Random(20261223); N=3000; flows=[flow(N,R) for _ in range(3)]
    Cmin=min(m[3] for m in FAMILY); Cmax=max(m[3] for m in FAMILY); cap=FAR*max(m[2] for m in FAMILY)
    plans=[]; blind=[]
    for kind,pred,fail,blk,comp in flows:
        known=[blk[i] if comp[i] else None for i in range(N)]
        plans.append(administer(kind,comp,known,Cmin,Cmax,cap)); blind.append(administer(kind,comp,known,Cmin,Cmax,cap,cause=False))
    c={k:st.mean(p[1][k] for p in plans) for k in plans[0][1]}
    print(f"3 flows of {N} items. Per flow: {c['names']:.0f} names; {c['enclosed']:.0f} enclosed in content (no action possible);")
    print(f"of the {c['names']-c['enclosed']:.0f} computed names: {c['never']:.0f} can never be far on any store of the family (dropped), {c['always']:.0f} are always far (acted on), {c['straddle']:.0f} depend on the store (left open)")
    print(f"safe lead, mean {st.mean(a[2] for p in plans for a in p[0]):.0f} positions; long lead {cap}")
    print("\nchange in time against the flow as written                                   extra work")
    print("medium       store   safe lead   long lead   both leads   cause mark withheld   predicted cost of withholding")
    for name,W,p,C in FAMILY+[UNSEEN]:
        row={k:[] for k in ('safe','long','both','blind')}; predw=[]
        for (kind,pred,fail,blk,comp),(acts,_),(bacts,_) in zip(flows,plans,blind):
            base,_=run(list(range(N)),pred,kind,blk,fail,W,p,C)
            for pol in ('safe','long','both'):
                s,P,ann=build(kind,pred,acts,pol); row[pol].append(100*(run(s,P,kind,blk,fail,W,p,C,ann)[0]/base-1))
            s,P,ann=build(kind,pred,bacts,'safe'); row['blind'].append(100*(run(s,P,kind,blk,fail,W,p,C,ann)[0]/base-1))
            predw.append(100*(len(bacts)-len(acts))/p/base)
        print(f"{name:11} {C:5}  {st.mean(row['safe']):8.1f}%  {st.mean(row['long']):9.1f}%  {st.mean(row['both']):10.1f}%  {st.mean(row['blind']):16.1f}%  {'+'+format(st.mean(predw),'.1f')+' points at most':>28}")
    print("\nstore budget given to announcements (distinct blocks an announcement may sit behind): change in time")
    print("budget    "+"".join(f"{m[0]:>11}" for m in FAMILY)+"   mean lead")
    for bud in (2,4,8,12,16,24,48,96):
        row=[[] for _ in FAMILY]; leads=[]
        for kind,pred,fail,blk,comp in flows:
            known=[blk[i] if comp[i] else None for i in range(N)]; acts,_=administer(kind,comp,known,Cmin,Cmax,cap,budget=bud); leads+=[a[2] for a in acts]
            s_,P,ann=build(kind,pred,acts,'safe')
            for j,(name,W,p,C) in enumerate(FAMILY): row[j].append(100*(run(s_,P,kind,blk,fail,W,p,C,ann)[0]/run(list(range(N)),pred,kind,blk,fail,W,p,C)[0]-1))
        print(f"{bud:6}    "+"".join(f"{st.mean(r):10.1f}%" for r in row)+f"   {st.mean(leads):7.0f}")
