#!/bin/zsh
# relink.sh NAME : layout controls of tree/bin/clang-23 -> bins/clang-NAME-{p16,p32,p48,rev}
R=/Volumes/Storage/priroda/repeats; T=$R/tree; N=$1; cd $T
export PATH=/opt/homebrew/opt/llvm@23/bin:/opt/homebrew/bin:/usr/bin:/bin:/usr/sbin:/sbin
ninja -t commands bin/clang-23 | tail -1 | sed -e 's/^: && //' -e 's/ && :$//' > $R/link.cmd
for P in 16 2064; do
  printf '.text\n.globl _priroda_layout_pad\n_priroda_layout_pad:\n.space %d\n' $P > $R/tmp/pad$P.s
  /usr/bin/cc -c $R/tmp/pad$P.s -o $R/tmp/pad$P.o
  cmd=$(sed -e "s| tools/clang/tools/driver/CMakeFiles/clang.dir/driver.cpp.o| $R/tmp/pad$P.o tools/clang/tools/driver/CMakeFiles/clang.dir/driver.cpp.o|" -e "s| -o bin/clang-23 | -o $R/bins/clang-$N-p$P |" $R/link.cmd)
  eval "$cmd" || exit 1
done
python3 - $R/link.cmd $R/bins/clang-$N-rev > $R/tmp/rev.cmd <<'PY'
import sys,shlex
a=open(sys.argv[1]).read().split(' ')
objs=[i for i,x in enumerate(a) if x.endswith('.o') or (x.startswith('lib/lib') and x.endswith('.a'))]
vals=[a[i] for i in objs][::-1]
for i,v in zip(objs,vals): a[i]=v
o=a.index('-o'); a[o+1]=sys.argv[2]
print(' '.join(a))
PY
eval "$(cat $R/tmp/rev.cmd)" || exit 1
for v in "" -p16 -p2064 -rev; do f=$R/bins/clang-$N$v; [ -z "$v" ] && f=$T/bin/clang-23; echo "$v $(nm $f | grep ' T _main$') $(nm $f | grep ' _ZN5clang4Sema15ActOnCallExprEPNS_5ScopeEPNS_4ExprENS_14SourceLocationEN4llvm15MutableArrayRefIS4_EES5_S4_$' | cut -c1-16)"; done
