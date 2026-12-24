"""Stock and reshaped builds of each program on both cores. Prints cycles."""
import subprocess,sys,re,os
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
home=Path.home(); G=home/'priroda/gem5/src/build/ARM_X86/gem5.opt'; S=home/'priroda/sim'
where=Path(sys.argv[1]).resolve(); names=sys.argv[2].split(','); jobs=int(sys.argv[3]); out=S/'pairs'
def one(k):
    n,v,c=k; d=out/f'{n}-{v}-{c}'; d.mkdir(parents=True,exist_ok=True)
    p=subprocess.run(['nice',str(G),'-d',str(d),'-r',str(S/'run.py'),'arm',c,str(where/f'{n}-{v}')],capture_output=True,text=True,cwd=d)
    s=(d/'stats.txt').read_text() if (d/'stats.txt').exists() else ''
    g=lambda key:int(float((re.search(r'^'+key+r'\s+(\S+)',s,re.M) or [0,0])[1]))
    text=(d/'simout.txt').read_text() if (d/'simout.txt').exists() else p.stdout
    ok=p.returncode==0 and 'last active thread context code 0' in text
    return k,ok,g('simInsts'),g('system.cpu.numCycles')
keys=[(n,v,c) for n in names for c in ('inorder','ooo') for v in ('stock','live')]
with ThreadPoolExecutor(jobs) as x: r={k:(ok,i,cy) for k,ok,i,cy in x.map(one,keys)}
for n in names:
    for c in ('inorder','ooo'):
        a,b=r[(n,'stock',c)],r[(n,'live',c)]
        if not(a[0] and b[0]): print(n,c,'FAILED',a,b); continue
        print(f"{n:10} {c:8} insts {a[1]:>11} {100*(b[1]/a[1]-1):+7.3f}%  cycles {a[2]:>11} {100*(b[2]/a[2]-1):+7.3f}%")
