#!/bin/zsh
# measure.sh OUT ROUNDS: take the lock atomically once nobody holds it, run the timed rounds, release.
. /Volumes/Storage/priroda/requests/env.sh
LOCK=/Volumes/Storage/priroda/measure.lock
until ( set -o noclobber; echo "requests $W $(date)" > $LOCK ) 2>/dev/null; do sleep 15; done
trap "rm -f $LOCK" EXIT INT TERM HUP
sleep 20
B=$W/bins
python3 judge.py $1 $2 23 stock=$STOCK/bin/clang-23 twin=$B/clang-twin d=$B/clang-d on=$B/clang-on \
  d-p16=$B/clang-d-p16 on-p16=$B/clang-on-p16 d-p2064=$B/clang-d-p2064 on-p2064=$B/clang-on-p2064 d-rev=$B/clang-d-rev on-rev=$B/clang-on-rev
