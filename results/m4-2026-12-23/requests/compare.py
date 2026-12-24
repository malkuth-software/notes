"""compare.py CHECKS: the step-3 comparisons over the twelve judge files."""
import sys,glob,json,subprocess,re,collections
from pathlib import Path
C=Path(sys.argv[1])
names=sorted({p.name.split('.cpp.')[0] for p in C.glob('*.cpp.stock.o')})
def obj(n,t): return C/f"{n}.cpp.{t}.o"
def same(a,b):
    return [n for n in names if obj(n,a).read_bytes()!=obj(n,b).read_bytes()]
for a,b,what in [("stock","bare","new shaper, no switch, against stock clang"),("dbase","d","d by the new shaper against d by the base shaper"),
                 ("on1","on2","d+on, two runs"),("on1","verify","d+on against d+on with the verifier"),("d","dstat","d against d with the register report"),
                 ("on1","onstat","d+on against d+on with table and register report"),("on1","sanverify","d+on against the sanitized shaper with the verifier")]:
    diff=same(a,b); print(f"{what}: {len(names)-len(diff)} of {len(names)} identical"+(f", differ: {diff}" if diff else ""))
print("d+on against d: objects that differ:",len(same("d","on1")),"of",len(names))
def text(p):
    out=subprocess.check_output(["llvm-size","-m",str(p)],text=True)
    m=re.search(r"Section \(__TEXT, __text\): (\d+)",out); return int(m.group(1))
def real(p):
    # Instructions in __text without the nops that align loops and functions.
    out=subprocess.check_output(["llvm-objdump","-d","--no-show-raw-insn","--no-leading-addr",str(p)],text=True)
    n=k=0
    for line in out.splitlines():
        if line.startswith(" ") and "\t" in line and line.strip():
            n+=1; k+=line.split()[0]=="nop"
    return n,k
for t in ("d","on1"):
    r=[real(obj(n,t)) for n in names]; print(f"{t}: instructions {sum(x for x,_ in r)}, of them nops {sum(y for _,y in r)}")
ti={t:sum(text(obj(n,t)) for n in names) for t in ("d","on1")}
print(f"static instructions (__text/4): d {ti['d']//4}  d+on {ti['on1']//4}  change {100*(ti['on1']-ti['d'])/ti['d']:+.3f}%")
for n in names:
    a,b=text(obj(n,"d")),text(obj(n,"on1"))
    if a!=b: print(f"   {n}: {a//4} -> {b//4} ({b//4-a//4:+d})")
def alloc(t):
    s=collections.Counter()
    for n in names:
        for line in (C/f"{n}.cpp.{t}.err").read_text().splitlines():
            if line.startswith("STX-ALLOC "):
                f=line.split()
                for k,v in zip(["copies","spills","reloads","fspills","freloads","wcopies","wspills","wreloads"],f[3:11]): s[k]+=int(v)
    return s
a,b=alloc("dstat"),alloc("onstat")
for k in ["copies","spills","reloads","fspills","freloads","wcopies","wspills","wreloads"]:
    print(f"  {k:9} d {a[k]:10}  d+on {b[k]:10}  {b[k]-a[k]:+d}")
tot=collections.Counter(); stops=collections.Counter()
for u in glob.glob(str(C/"st-*.onstat/unit-*.json")):
    r=json.load(open(u))["requests"]
    for k in ("loads","moved","moved_blocks","moved_calls","moved_carried","moved_lead","speculated","local","lasting","unknown_lives"): tot[k]+=r[k]
    for k,v in r["stops"].items(): stops[k]+=v["loads"]
print("requests:",dict(tot)); print("legal stops (all loads):",dict(stops))
