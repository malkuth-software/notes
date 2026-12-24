"""clangs.py NAME [ENV=VAL...]: Clang built by the private shaping clang under d (and the extra switches),
into bins/clang-NAME, with three layout controls (bins/clang-NAME-p16, -p2064, -rev). The tree is removed after."""
import json,os,shlex,shutil,subprocess,sys
from pathlib import Path
H=Path('/Volumes/Storage/priroda/requests'); L=Path('/Volumes/Storage/astra-build/stx-analysis-01a2968f'); S=L/'data/tier/stock'
sys.path.insert(0,str(H/'tree/bootstrap/tools'))
from rounds import OPTIONS
name=sys.argv[1]; extra=dict(x.split('=',1) for x in sys.argv[2:])
B=H/'bins'; B.mkdir(exist_ok=True)
clean={k:v for k,v in os.environ.items() if not k.startswith(('STX_','CMAKE_'))}
drv=H/'driver/bin'
if not drv.exists():
    drv.mkdir(parents=True); shutil.copy2(H/'shaper/clang-23',drv/'clang-23'); (H/'driver/lib').symlink_to(S/'lib')
    for n in('clang','clang++'): (drv/n).symlink_to('clang-23')
t=H/('tree-'+name); shutil.rmtree(t,ignore_errors=True); st=H/('stats-'+name); shutil.rmtree(st,ignore_errors=True); st.mkdir()
e=dict(clean,CC=str(drv/'clang'),CXX=str(drv/'clang++'),SOURCE_DATE_EPOCH='1767225600',ZERO_AR_DATE='1',
       STX_SHAPING='demands',STX_READY='live',STX_NESTED='/Volumes/Storage/priroda/boot/work/feedback/index.bin',STX_SHAPE_STATS=str(st),**extra)
with open(H/(name+'-build.log'),'wb') as log:
    subprocess.run(['cmake','-G','Ninja','-S',L/'secondsrc/llvm','-B',t,*OPTIONS],env=e,stdout=log,stderr=log,check=True)
    subprocess.run(['nice','-n','5','ninja','-C',t,'-j','6','clang'],env=e,stdout=log,stderr=log,check=True)
shutil.copy2(t/'bin/clang-23',B/('clang-'+name))
# Layout controls: a pad of 16 or 2064 bytes in front of the code, and the objects in reverse order.
link=subprocess.check_output(['ninja','-t','commands','bin/clang-23'],cwd=t,text=True).strip().splitlines()[-1]
if link.startswith(': && '): link=link[5:]
if link.endswith(' && :'): link=link[:-5]
a=shlex.split(link); drvobj='tools/clang/tools/driver/CMakeFiles/clang.dir/driver.cpp.o'
for P in (16,2064):
    s=H/f'tmp/pad{P}.s'; o=H/f'tmp/pad{P}.o'
    s.write_text(f'.text\n.globl _priroda_layout_pad\n_priroda_layout_pad:\n.space {P}\n')
    subprocess.run(['/usr/bin/cc','-c',s,'-o',o],check=True)
    b=list(a); b.insert(b.index(drvobj),str(o)); b[b.index('-o')+1]=str(B/f'clang-{name}-p{P}')
    subprocess.run(b,cwd=t,check=True)
b=list(a); idx=[i for i,x in enumerate(b) if x.endswith('.o') or (x.startswith('lib/lib') and x.endswith('.a'))]
vals=[b[i] for i in idx][::-1]
for i,v in zip(idx,vals): b[i]=v
b[b.index('-o')+1]=str(B/f'clang-{name}-rev'); subprocess.run(b,cwd=t,check=True)
units=list(st.glob('unit-*.json')); tot={}
for u in units:
    r=json.loads(u.read_text()).get('requests',{})
    for k in ('loads','moved','moved_blocks','moved_calls','speculated'): tot[k]=tot.get(k,0)+r.get(k,0)
print('built',name,'units',len(units),tot,flush=True)
shutil.rmtree(t); shutil.rmtree(st)
