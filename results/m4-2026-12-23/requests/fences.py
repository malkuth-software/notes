"""fences.py DIR TAG: the fences that block the most lead (computed and carried loads), by kind and function."""
import sys,glob,collections,subprocess
from pathlib import Path
d=Path(sys.argv[1]); tag=sys.argv[2]
lost=collections.defaultdict(collections.Counter); count=collections.defaultdict(collections.Counter); total=0
for f in sorted(glob.glob(str(d/f"st-*.{tag}/requests-*.tsv"))):
    unit=Path(f).parent.name[3:].split('.cpp')[0]
    for line in open(f):
        c=line.rstrip("\n").split("\t")
        if c[1]=="enclosed": continue
        g=int(c[2])*max(0,int(c[3])-int(c[5])); total+=g
        lost[c[6]][(unit,c[0])]+=g; count[c[6]][(unit,c[0])]+=1
names=[fn for k in lost for (_,fn),_ in lost[k].most_common(4)]
dem=dict(zip(names,subprocess.run(["c++filt"],input="\n".join(names),capture_output=True,text=True).stdout.splitlines()))
for k in sorted(lost,key=lambda k:-sum(lost[k].values())):
    s=sum(lost[k].values()); print(f"{k}: {100*s/total:.1f}% of the blocked lead")
    for (u,fn),g in lost[k].most_common(4): print(f"   {100*g/total:5.1f}%  {count[k][(u,fn)]:4} loads  {u}: {dem.get(fn,fn)[:110]}")
