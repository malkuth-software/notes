#!/bin/bash
# build.sh: the private shaping clang from tree/ into shaper/.
. /Volumes/Storage/priroda/requests/env.sh
cd $W/tree/bootstrap
exec nice -n 5 python3 -B tools/compiler.py $STOCK $W/tree/scheduler $W/core $W/engine $W/shaper --reuse
