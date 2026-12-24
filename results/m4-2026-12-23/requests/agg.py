"""agg.py DIR TAG: totals of the request tables of the twelve files."""
import sys,glob,collections
from pathlib import Path
d=Path(sys.argv[1]); tag=sys.argv[2]
rows=[]
for f in sorted(glob.glob(str(d/f"st-*.{tag}/requests-*.tsv"))):
    unit=Path(f).parent.name[3:]
    for line in open(f):
        c=line.rstrip("\n").split("\t")
        rows.append(dict(unit=unit,fn=c[0],origin=c[1],w=int(c[2]),lead=int(c[3]),sstop=c[4],legal=int(c[5]),lstop=c[6],placed=int(c[7]),call=int(c[8]),
          calls=int(c[9]),ccl=int(c[10]),stores=int(c[11]),scl=int(c[12]),blocks=int(c[13]),uneq=int(c[14]),moved=int(c[15])))
W=sum(r["w"] for r in rows); N=len(rows)
print(f"loads {N}  weight {W/256:.1f} visits-per-entry summed")
def pct(x,t): return f"{100*x/t:5.1f}%" if t else "  -  "
B=[(0,0),(1,1),(2,3),(4,7),(8,15),(16,31),(32,63),(64,127),(128,255),(256,10**9)]
lab=["0","1","2-3","4-7","8-15","16-31","32-63","64-127","128-255","256+"]
def hist(key,sel):
    out=[]
    for lo,hi in B:
        out.append(sum(r["w"] for r in rows if sel(r) and lo<=r[key]<=hi))
    return out
print("\norigin       loads   share  weighted share")
for o in ["computed","carried","enclosed"]:
    s=[r for r in rows if r["origin"]==o]; print(f"{o:10} {len(s):7} {pct(len(s),N)} {pct(sum(r['w'] for r in s),W)}")
for key,name in [("lead","structural lead (birth to load), weighted share of all loads"),("legal","legal lead (earliest legal place to load), weighted share of all loads")]:
    print(f"\n{name}\n{'origin':10}"+"".join(f"{l:>8}" for l in lab))
    for o in ["computed","carried","enclosed"]:
        h=hist(key,lambda r:r["origin"]==o); print(f"{o:10}"+"".join(f"{pct(x,W):>8}" for x in h))
mov=lambda r:r["origin"]!="enclosed"
big=sum(r["w"] for r in rows if mov(r) and r["lead"]>=4); print(f"\ncomputed+carried with structural lead >=4: {pct(big,W)} weighted, {sum(1 for r in rows if mov(r) and r['lead']>=4)} loads")
lg=sum(r["w"] for r in rows if mov(r) and r["legal"]>=4); print(f"computed+carried with legal lead >=4: {pct(lg,W)} weighted")
last=[r for r in rows if mov(r) and r["legal"]>0 and (r["placed"] or r["call"])]
print(f"legal lead that crosses a block or a call (lasting): {pct(sum(r['w'] for r in last),W)} weighted, {len(last)} loads; of these lead>=4: {pct(sum(r['w'] for r in last if r['legal']>=4),W)}")
print("\nlasting legal lead by octave (weighted share of all loads):")
print("".join(f"{l:>8}" for l in lab)); print("".join(f"{pct(sum(r['w'] for r in last if lo<=r['legal']<=hi),W):>8}" for lo,hi in B))
print("\nwhere the legal walk stopped (computed+carried): loads, weighted share, weighted lead lost (instructions x visits per entry)")
st=collections.defaultdict(lambda:[0,0,0])
for r in rows:
    if not mov(r): continue
    s=st[r["lstop"]]; s[0]+=1; s[1]+=r["w"]; s[2]+=r["w"]*max(0,r["lead"]-r["legal"])
tl=sum(v[2] for v in st.values())
for k,v in sorted(st.items(),key=lambda kv:-kv[1][2]): print(f"  {k:10} {v[0]:7} {pct(v[1],W)}  lost {v[2]/256:10.1f} ({pct(v[2],tl)})")
print("\nstructural stops:",dict(collections.Counter(r["sstop"] for r in rows)))
c=sum(r["calls"] for r in rows); cc=sum(r["ccl"] for r in rows); s=sum(r["stores"] for r in rows); sc=sum(r["scl"] for r in rows)
b=sum(r["blocks"] for r in rows); u=sum(r["uneq"] for r in rows)
print(f"between birth and load (all loads): calls {c} cleared by AA {cc} ({pct(cc,c)}); stores {s} cleared {sc} ({pct(sc,s)}); branches {b}, of them not control-equivalent {u} ({pct(u,b)})")
ws=sorted((r["w"] for r in rows),reverse=True)
print(f"\nweight concentration: top 1% of loads hold {pct(sum(ws[:max(1,len(ws)//100)]),W)}, top 10% {pct(sum(ws[:len(ws)//10]),W)}")
print("unweighted (each load once):")
for o in ["computed","carried","enclosed"]:
    s=[r for r in rows if r["origin"]==o]
    print(f"  {o:10} lead>=4 {pct(sum(1 for r in s if r['lead']>=4),N)}  legal>=4 {pct(sum(1 for r in s if r['legal']>=4),N)}  lasting {pct(sum(1 for r in s if r['legal']>0 and (r['placed'] or r['call'])),N)}")
print("\nunweighted lead lost by legal stop (computed+carried), instructions:")
ul=collections.Counter()
for r in rows:
    if r["origin"]!="enclosed": ul[r["lstop"]]+=max(0,r["lead"]-r["legal"])
t=sum(ul.values())
for k,v in ul.most_common(): print(f"  {k:10} {v:8} ({pct(v,t)})")
