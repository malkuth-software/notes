#!/bin/bash
# build2.sh: the sanitized private clang from tree/ into shaper-san/, then
# the base (27bffd6) private clang from tree-base/ into shaper-base/.
. /Volumes/Storage/priroda/requests/env.sh
set -e
cd $W/tree/bootstrap
nice -n 5 python3 -B tools/compiler.py $STOCK $W/tree/scheduler $W/core $W/engine $W/shaper-san --reuse --sanitize --sanitizer-resources /opt/homebrew/opt/llvm@23/lib/clang/23
cd $W/tree-base/bootstrap
nice -n 5 python3 -B tools/compiler.py $STOCK $W/tree-base/scheduler $W/core $W/engine $W/shaper-base --reuse
