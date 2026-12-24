import json,glob,collections,sys,re
P='/Volumes/Storage/priroda/fences/out/parts/*.json'
rows=[]
for f in glob.glob(P):
    d=json.load(open(f))
    for x in d['fences']:
        k=x['key'].split('\t')
        if k[0]!='repeated_load': continue
        rows.append((k,x))
json.dump([[k,x] for k,x in rows],open('/Volumes/Storage/priroda/repeats/repeated.json','w'))
print(len(rows),'repeated loads; key sample',rows[0][0])
tot=sum(x['visits'] for _,x in rows); print('total visits',tot)
