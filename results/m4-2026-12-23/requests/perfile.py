"""perfile.py OUT.jsonl A B: per file, median retired instructions and cycles of A against B."""
import json,sys,statistics as st,collections
rows=[json.loads(l) for l in open(sys.argv[1]) if json.loads(l).get("clean",True)]; A,B=sys.argv[2],sys.argv[3]
F=collections.defaultdict(list)
for r in rows: F[(r['cc'],r['file'])].append((r['ins'],r['cyc']))
for f in sorted({r['file'] for r in rows}):
    a=F[(A,f)]; b=F[(B,f)]
    print('%-30s ins %+7.3f%%  cyc %+7.3f%%  ins %d'%(f,100*(st.median(x for x,_ in a)/st.median(x for x,_ in b)-1),100*(st.median(y for _,y in a)/st.median(y for _,y in b)-1),st.median(x for x,_ in b)))
