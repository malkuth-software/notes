"""stats.py OUT.jsonl: per compiler against stock, and on against d at each layout, paired per round, totals over the twelve files."""
import json,sys,statistics as st,collections
rows=[json.loads(l) for l in open(sys.argv[1])]; n0=len(rows); rows=[r for r in rows if r.get("clean",True)]
print("records",n0,"clean",len(rows))
sha=collections.defaultdict(set); T=collections.defaultdict(lambda:[0,0,0])
for r in rows:
    sha[r['file']].add(r['sha']); t=T[(r['cc'],r['round'])]; t[0]+=r['ins']; t[1]+=r['cyc']; t[2]+=1
print('outputs identical across compilers:',all(len(s)==1 for s in sha.values()))
nf=len(sha); rounds=sorted({k for _,k in T}); ccs=sorted({c for c,_ in T})
se=lambda v:st.stdev(v)/len(v)**.5
def pair(a,b):
    di=[];dc=[]
    for k in rounds:
        x=T[(a,k)]; y=T[(b,k)]
        if x[2]==nf and y[2]==nf: di.append(100*(x[0]/y[0]-1)); dc.append(100*(x[1]/y[1]-1))
    return di,dc
print('%-12s %-8s %8s %6s %8s %6s %s'%('compiler','against','ins%','se','cyc%','se','rounds'))
for a,b in [(c,'stock') for c in ccs if c!='stock']+[('on'+l,'d'+l) for l in ('','-p16','-p2064','-rev')]:
    di,dc=pair(a,b)
    if len(di)>1: print('%-12s %-8s %+8.3f %6.3f %+8.3f %6.3f %d'%(a,b,st.mean(di),se(di),st.mean(dc),se(dc),len(di)))
L=['','-p16','-p2064','-rev']; m=[pair('on'+l,'d'+l) for l in L]
ok=[x for x in m if len(x[0])>1]
if ok:
    print('mean over layouts: ins %+.3f%%  cyc %+.3f%%'%(st.mean(st.mean(x[0]) for x in ok),st.mean(st.mean(x[1]) for x in ok)))
