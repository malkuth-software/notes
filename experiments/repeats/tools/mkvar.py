"""mkvar.py NAME SET... : overlays/NAME holds the unedited files with the named edit sets applied."""
import sys,os,shutil
sys.path.insert(0,'/Volumes/Storage/priroda/repeats')
from edits_clang import E
S='/Volumes/Storage/astra-build/stx-analysis-01a2968f/secondsrc'; R='/Volumes/Storage/priroda/repeats'
name,sets=sys.argv[1],sys.argv[2:]
o=f'{R}/overlays/{name}'; shutil.rmtree(o,ignore_errors=True); text={}
for s in sets:
    for f,old,new in E[s]:
        t=text.setdefault(f,open(f'{S}/{f}').read())
        assert t.count(old)==1,(s,f,t.count(old)); text[f]=t.replace(old,new)
for f,t in text.items():
    os.makedirs(os.path.dirname(f'{o}/{f}'),exist_ok=True)
    with open(f'{o}/{f}','w') as h: h.write(t)
print(name,sorted(text))
