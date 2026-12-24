#!/bin/zsh
# fullpair.sh A B : Clang built by bins/clang-A and bins/clang-B at the same time, every compile counted
R=/Volumes/Storage/priroda/repeats; L=/Volumes/Storage/astra-build/stx-analysis-01a2968f
export PATH=/opt/homebrew/opt/llvm@23/bin:/opt/homebrew/bin:/usr/bin:/bin:/usr/sbin:/sbin PYTHONDONTWRITEBYTECODE=1
unset CFLAGS CXXFLAGS LDFLAGS CPATH SDKROOT MACOSX_DEPLOYMENT_TARGET
OPTS=(-DCMAKE_BUILD_TYPE=Release '-DLLVM_ENABLE_PROJECTS=clang;lld' '-DLLVM_TARGETS_TO_BUILD=AArch64;X86' '-DCMAKE_CXX_FLAGS_RELEASE=-O3 -DNDEBUG' '-DCMAKE_C_FLAGS_RELEASE=-O3 -DNDEBUG' -DLLVM_ENABLE_ASSERTIONS=OFF -DLLVM_INCLUDE_BENCHMARKS=OFF -DLLVM_INCLUDE_EXAMPLES=OFF -DLLVM_ENABLE_LIBXML2=OFF -DLLVM_ENABLE_ZSTD=OFF -DLLVM_ENABLE_ZLIB=OFF -DLLVM_PARALLEL_LINK_JOBS=1 -DCMAKE_EXPORT_COMPILE_COMMANDS=ON -DLLVM_ENABLE_WERROR=OFF -DCLANG_ENABLE_STATIC_ANALYZER=ON -DLLVM_ENABLE_BINDINGS=OFF -DLLVM_CCACHE_BUILD=OFF -DCMAKE_C_COMPILER_LAUNCHER=$R/tools/measure -DCMAKE_CXX_COMPILER_LAUNCHER=$R/tools/measure)
source $R/lock.sh; waitlock
for N in $1 $2; do
  D=$R/fb-$N; rm -rf $D; mkdir -p $D/driver/bin $D/tmp; ln $R/bins/clang-$N $D/driver/bin/clang-23; ln -s clang-23 $D/driver/bin/clang; ln -s clang-23 $D/driver/bin/clang++; ln -s $L/data/tier/stock/lib $D/driver/lib
  ( export CC=$D/driver/bin/clang CXX=$D/driver/bin/clang++ LC_ALL=C TZ=UTC TMPDIR=$D/tmp SOURCE_DATE_EPOCH=1767225600 ZERO_AR_DATE=1; cmake -G Ninja -S $L/secondsrc/llvm -B $D/tree $OPTS > $D/configure.log 2>&1 ) || { echo cfgfail $N; exit 1; }
done
source $R/lock.sh; takelock; echo "lock taken $(date)"
date; S=$(date +%s)
for N in $1 $2; do D=$R/fb-$N; ( export TMPDIR=$D/tmp LC_ALL=C TZ=UTC SOURCE_DATE_EPOCH=1767225600 ZERO_AR_DATE=1; nice -n 5 ninja -C $D/tree -j 4 clang > $D/build.log 2>&1; echo "$N exit $? $(( $(date +%s) - S ))s" >> $R/fb.done ) & done
wait; cat $R/fb.done; date
python3 - $R/fb-$1/tree $R/fb-$2/tree <<'PY'
import os,sys,hashlib
def scan(t):
    c=[0,0,0]; h={}
    for d,_,fs in os.walk(t):
        for f in fs:
            p=os.path.join(d,f)
            if f.endswith('.counter'):
                v=open(p).read().split(); c[0]+=int(v[1]); c[1]+=int(v[2]); c[2]+=1
            elif f.endswith('.o'): h[os.path.relpath(p,t)]=hashlib.sha256(open(p,'rb').read()).hexdigest()
    return c,h
(a,ha),(b,hb)=scan(sys.argv[1]),scan(sys.argv[2])
print('compiles',a[2],b[2],'objects',len(ha),len(hb),'objects differing',sum(ha[k]!=hb.get(k) for k in ha))
print('A instructions %d cycles %d'%(a[0],a[1])); print('B instructions %d cycles %d'%(b[0],b[1]))
print('B/A-1 instructions %+.3f%% cycles %+.3f%%'%(100*(b[0]/a[0]-1),100*(b[1]/a[1]-1)))
PY
cmp $R/fb-$1/tree/bin/clang-23 $R/fb-$2/tree/bin/clang-23 && echo "clang-23 identical"
