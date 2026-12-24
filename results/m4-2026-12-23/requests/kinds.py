"""kinds.py A B: static instruction kinds of two linked binaries, nops apart."""
import sys,subprocess,collections
def count(p):
    c=collections.Counter()
    proc=subprocess.Popen(["llvm-objdump","-d","--no-show-raw-insn","--no-leading-addr","--section=__text",p],stdout=subprocess.PIPE,text=True)
    for line in proc.stdout:
        if line.startswith(" ") and "\t" in line and line.strip(): c[line.split()[0]]+=1
    proc.wait(); return c
a,b=count(sys.argv[1]),count(sys.argv[2])
ta=sum(a.values()); tb=sum(b.values())
print("instructions",ta,tb,f"{100*(tb/ta-1):+.4f}%","nops",a["nop"],b["nop"],"without nops",ta-a["nop"],tb-b["nop"],f"{100*((tb-b['nop'])/(ta-a['nop'])-1):+.4f}%")
d={k:b[k]-a[k] for k in set(a)|set(b) if b[k]!=a[k]}
print(sorted(d.items(),key=lambda kv:-abs(kv[1]))[:25])
