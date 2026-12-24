#!/bin/zsh
# variant.sh NAME : make tree/bin/clang-23 reflect overlays/NAME, copy it to bins/clang-NAME
R=/Volumes/Storage/priroda/repeats; L=/Volumes/Storage/astra-build/stx-analysis-01a2968f; N=$1; T=$R/tree2
export PATH=/opt/homebrew/opt/llvm@23/bin:/opt/homebrew/bin:/usr/bin:/bin:/usr/sbin:/sbin PYTHONDONTWRITEBYTECODE=1
unset CFLAGS CXXFLAGS LDFLAGS CPATH SDKROOT MACOSX_DEPLOYMENT_TARGET
export CC=$L/baseline/bin/clang CXX=$L/baseline/bin/clang++ LC_ALL=C TZ=UTC TMPDIR=$R/tmp SOURCE_DATE_EPOCH=1767225600 ZERO_AR_DATE=1
date
python3 - $R $N $L/secondsrc <<'PY' || exit 1
import json,sys,os,subprocess
R,N,S=sys.argv[1:]; o=f'{R}/overlays/{N}'; roots=[]
for d,_,fs in os.walk(o):
    for f in fs:
        p=os.path.join(d,f); rel=os.path.relpath(p,o); assert os.path.exists(os.path.join(S,rel)),rel
        roots.append({'type':'file','name':os.path.join(S,rel),'external-contents':p})
new={r['name'] for r in roots}
st=f"{R}/state2.json"; prev=set(json.load(open(st))) if os.path.exists(st) else None
json.dump({'version':0,'use-external-names':False,'roots':sorted(roots,key=lambda r:r['name'])},open(f'{R}/overlays/current2.json','w'),indent=1)
if prev is not None and os.path.exists(f"{R}/tree2/build.ninja"):
    touch=prev|new; out=subprocess.run(['ninja','-C',f"{R}/tree2","-t",'deps'],capture_output=True,text=True).stdout
    kill=[]; obj=None; srcs=set()
    for line in out.splitlines():
        if line and not line.startswith(' '): obj=line.split(':')[0]
        elif line.strip() in touch: kill.append(obj)
    kill=sorted(set(kill))
    for k in kill:
        p=os.path.join(R,"tree2",k)
        if os.path.exists(p): os.unlink(p)
    print(len(touch),'files changed,',len(kill),'objects removed')
json.dump(sorted(new),open(st,'w'))
print(len(roots),'overlaid files')
PY
if [ ! -f $T/build.ninja ]; then
OPTS=(-DCMAKE_BUILD_TYPE=Release '-DLLVM_ENABLE_PROJECTS=clang;lld' '-DLLVM_TARGETS_TO_BUILD=AArch64;X86' '-DCMAKE_CXX_FLAGS_RELEASE=-O3 -DNDEBUG' '-DCMAKE_C_FLAGS_RELEASE=-O3 -DNDEBUG' -DLLVM_ENABLE_ASSERTIONS=OFF -DLLVM_INCLUDE_BENCHMARKS=OFF -DLLVM_INCLUDE_EXAMPLES=OFF -DLLVM_ENABLE_LIBXML2=OFF -DLLVM_ENABLE_ZSTD=OFF -DLLVM_ENABLE_ZLIB=OFF -DLLVM_PARALLEL_LINK_JOBS=1 -DCMAKE_EXPORT_COMPILE_COMMANDS=ON -DLLVM_ENABLE_WERROR=OFF -DCLANG_ENABLE_STATIC_ANALYZER=ON -DLLVM_ENABLE_BINDINGS=OFF -DLLVM_CCACHE_BUILD=OFF "-DCMAKE_CXX_FLAGS=-falign-functions=32 -ivfsoverlay $R/overlays/current2.json")
cmake -G Ninja -S $L/secondsrc/llvm -B $T $OPTS > $R/logs/configure2.log 2>&1 || { echo cfgfail; exit 1; }
fi
nice -n 5 ninja -C $T -j 8 clang > $R/logs/$N-a32.build 2>&1 || { echo buildfail; tail -20 $R/logs/$N-a32.build; exit 1; }
grep -c "Building" $R/logs/$N-a32.build
cp $T/bin/clang-23 $R/bins/clang-$N-a32; shasum -a 256 $R/bins/clang-$N-a32 | tee -a $R/logs/shas; date
