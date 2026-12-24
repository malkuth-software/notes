import json,sys
r=json.load(open('/Volumes/Storage/priroda/fences/out/ranked.json'))
rl=[x for x in r if x['kind']=='repeated_load']
rl.sort(key=lambda x:-x['visits'])
a,b=int(sys.argv[1]),int(sys.argv[2])
for x in rl[a:b]:
  print('%10d %-44s vs %-44s [%s] %s'%(x['visits'],x['place'],x['against'],x['detail'][:28],x['function'][:120]))
