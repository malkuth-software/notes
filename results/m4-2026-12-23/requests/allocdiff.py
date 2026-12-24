import sys,collections,glob
from pathlib import Path
C=Path(sys.argv[1])
def per(t):
    d={}
    for f in glob.glob(str(C/f"*.{t}.err")):
        u=Path(f).name.split('.cpp')[0]
        for line in open(f):
            if line.startswith("STX-ALLOC "):
                x=line.split(); d[(u,x[2])]=[int(v) for v in x[3:11]]
    return d
a,b=per("dstat"),per("onstat")
rows=[]
for k in set(a)|set(b):
    p=a.get(k,[0]*8); q=b.get(k,[0]*8)
    if p!=q: rows.append((q[7]-p[7]+q[6]-p[6],k,[y-x for x,y in zip(p,q)]))
rows.sort(key=lambda r:-abs(r[0]))
print("functions with changed allocation:",len(rows))
for r in rows[:15]: print(r[1][0],r[1][1][:80],"d(copies,spills,reloads,fs,fr,wcopies,wspills,wreloads)=",r[2])
