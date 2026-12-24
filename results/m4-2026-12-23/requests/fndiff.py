"""fndiff.py CHECKS A B: per-function non-nop instruction counts of two builds of the twelve files, and what kinds changed."""
import sys,subprocess,collections,re
from pathlib import Path
C=Path(sys.argv[1]); A,B=sys.argv[2],sys.argv[3]
names=sorted({p.name.split('.cpp.')[0] for p in C.glob('*.cpp.stock.o')})
def per(t):
    fn=collections.defaultdict(collections.Counter)
    for n in names:
        out=subprocess.check_output(["llvm-objdump","-d","--no-show-raw-insn","--no-leading-addr",str(C/f"{n}.cpp.{t}.o")],text=True)
        cur=None
        for line in out.splitlines():
            m=re.match(r"^<(.+)>:$",line)
            if m: cur=(n,m.group(1)); continue
            if line.startswith(" ") and "\t" in line and line.strip():
                op=line.split()[0]
                if op!="nop" and cur: fn[cur][op]+=1
    return fn
a,b=per(A),per(B)
rows=[]
for k in set(a)|set(b):
    da=sum(a[k].values()); db=sum(b[k].values())
    if da!=db: rows.append((db-da,k,{o:b[k][o]-a[k][o] for o in set(a[k])|set(b[k]) if b[k][o]!=a[k][o]}))
rows.sort(key=lambda r:-abs(r[0]))
print("total",sum(r[0] for r in rows),"functions changed in count",len(rows))
kinds=collections.Counter()
for r in rows:
    for o,v in r[2].items(): kinds[o]+=v
print("by kind:",dict(kinds.most_common()))
for r in rows[:12]: print(r[0],r[1][0],r[1][1][:70],r[2])
