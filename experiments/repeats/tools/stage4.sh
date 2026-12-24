#!/bin/zsh
# ASan+UBSan unit tests with the surviving fixes overlaid
R=/Volumes/Storage/priroda/repeats; L=/Volumes/Storage/astra-build/stx-analysis-01a2968f; cd $R; source $R/lock.sh
export PATH=/opt/homebrew/opt/llvm@23/bin:/opt/homebrew/bin:/usr/bin:/bin:/usr/sbin:/sbin PYTHONDONTWRITEBYTECODE=1 TMPDIR=$R/tmp
unset CFLAGS CXXFLAGS LDFLAGS CPATH SDKROOT MACOSX_DEPLOYMENT_TARGET
V=${1:-survivors}; T=$R/san
python3 - $R/overlays/$V $L/secondsrc $R/overlays/san.json <<'PY'
import json,sys,os
o,s,j=sys.argv[1:]; roots=[]
for d,_,fs in os.walk(o):
    for f in fs:
        p=os.path.join(d,f); rel=os.path.relpath(p,o); roots.append({'type':'file','name':os.path.join(s,rel),'external-contents':p})
json.dump({'version':0,'use-external-names':False,'roots':roots},open(j,'w'))
PY
waitlock
cmake -G Ninja -S $L/secondsrc/llvm -B $T -DCMAKE_BUILD_TYPE=Release -DLLVM_ENABLE_PROJECTS=clang -DLLVM_TARGETS_TO_BUILD=AArch64 -DLLVM_ENABLE_ASSERTIONS=ON '-DLLVM_USE_SANITIZER=Address;Undefined' -DLLVM_ENABLE_LIBXML2=OFF -DLLVM_ENABLE_ZSTD=OFF -DLLVM_ENABLE_ZLIB=OFF -DLLVM_INCLUDE_BENCHMARKS=OFF -DLLVM_INCLUDE_EXAMPLES=OFF -DCMAKE_C_COMPILER=/opt/homebrew/opt/llvm@23/bin/clang -DCMAKE_CXX_COMPILER=/opt/homebrew/opt/llvm@23/bin/clang++ "-DCMAKE_CXX_FLAGS=-ivfsoverlay $R/overlays/san.json" > logs/san-configure.log 2>&1 || { echo cfgfail; exit 1; }
waitlock; nice -n 5 ninja -C $T -j 8 ADTTests > logs/san-adt.build 2>&1 || { echo adt build fail; tail -20 logs/san-adt.build; exit 1; }
export ASAN_OPTIONS=detect_leaks=0:abort_on_error=0:halt_on_error=1 UBSAN_OPTIONS=print_stacktrace=1:halt_on_error=1
$T/unittests/ADT/ADTTests > logs/san-adt.test 2>&1; echo "ADTTests exit $?"; tail -3 logs/san-adt.test
waitlock; nice -n 5 ninja -C $T -j 8 AllClangUnitTests > logs/san-ast.build 2>&1 || { echo ast build fail; tail -20 logs/san-ast.build; exit 1; }
$T/tools/clang/unittests/AllClangUnitTests > logs/san-ast.test 2>&1; echo "AllClangUnitTests exit $?"; tail -3 logs/san-ast.test
du -sh $T
