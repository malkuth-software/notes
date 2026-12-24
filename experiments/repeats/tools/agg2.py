import json,collections,sys
rows=json.load(open('/Volumes/Storage/priroda/repeats/repeated.json'))
s=lambda p:p.replace('secondsrc/','').replace('/opt/homebrew/opt/llvm@23/include/','')
g=collections.defaultdict(lambda:[0,0,collections.Counter(),collections.Counter()])
for k,x in rows:
    key=(s(k[6])+':'+k[7])
    g[key][0]+=x['visits']; g[key][1]+=1; g[key][2][s(k[3])+':'+k[4]]+=x['visits']; g[key][3][x['function'][:50]]+=x['visits']
n=int(sys.argv[1]); flt=sys.argv[2] if len(sys.argv)>2 else ''
for key,v in sorted(g.items(),key=lambda kv:-kv[1][0]):
    if flt not in key: continue
    print('%11d %4d %-50s loads:%s'%(v[0],v[1],key,', '.join('%s=%d'%(a.split('/')[-1],b//1000000) for a,b in v[2].most_common(4))))
    print('      fns:', ' | '.join('%s=%d'%(a,b//1000000) for a,b in v[3].most_common(3)))
    n-=1
    if not n: break
