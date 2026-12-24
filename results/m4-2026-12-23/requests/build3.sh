#!/bin/bash
# build3.sh: the private clang and its sanitized twin from tree/.
. /Volumes/Storage/priroda/requests/env.sh
set -e
cd $W/tree/bootstrap
nice -n 5 python3 -B tools/compiler.py $STOCK $W/tree/scheduler $W/core $W/engine $W/shaper --reuse
nice -n 5 python3 -B tools/compiler.py $STOCK $W/tree/scheduler $W/core $W/engine $W/shaper-san --reuse --sanitize --sanitizer-resources /opt/homebrew/opt/llvm@23/lib/clang/23
