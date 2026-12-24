import sys,glob,collections
from pathlib import Path
d=Path(sys.argv[1]); tag=sys.argv[2]
rows=[]
for f in sorted(glob.glob(str(d/f"st-*.{tag}/requests-*.tsv"))):
    unit=Path(f).parent.name[3:].split('.cpp')[0]
    for line in open(f):
        c=line.rstrip("\n").split("\t")
        rows.append((unit,c[0],c[1],int(c[2]),int(c[3]),c[4],int(c[5]),c[6],int(c[7]),int(c[8])))
W=sum(r[3] for r in rows)
last=[r for r in rows if r[2]!='enclosed' and r[6]>0 and (r[8] or r[9])]
last.sort(key=lambda r:-r[3])
print("top lasting loads: unit fn origin weight/256 lead legal stop blocks call")
for r in last[:25]: print(r[0],r[1][:70],r[2],round(r[3]/256,1),r[4],r[6],r[7],r[8],r[9])
by=collections.Counter()
for r in last: by[r[0]]+=r[3]
print({k:round(100*v/W,2) for k,v in by.most_common()})
print("by blocks/call:",collections.Counter((min(r[8],3),r[9]) for r in last))
