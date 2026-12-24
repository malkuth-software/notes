#!/bin/zsh
# startjudge.sh NAME "COMPILERS" ROUNDS SEED : wait until no foreign compile for 180 s and no lock, take the M4 measure lock, measure, release.
R=/Volumes/Storage/priroda/repeats; LOCK=/Volumes/Storage/priroda/measure.lock; cd $R
export PATH=/opt/homebrew/opt/llvm@23/bin:/opt/homebrew/bin:/usr/bin:/bin:/usr/sbin:/sbin PYTHONDONTWRITEBYTECODE=1 TMPDIR=$R/tmp
foreign() { ps -axo command | grep -E "ninja|clang|ld64" | grep -v grep | grep -v /priroda/repeats/ | grep -v /opt/homebrew/ | grep -v "^(" | grep -q .; }
while true; do
  quiet=0
  while [ $quiet -lt 180 ]; do
    if [ -e $LOCK ] || foreign; then quiet=0; echo "$(date) waiting: lock=$([ -e $LOCK ] && cat $LOCK)" >> logs/wait.log; else quiet=$((quiet+15)); fi
    sleep 15
  done
  ( set -o noclobber; echo "repeats $R $(date)" > $LOCK ) 2>/dev/null && break
done
trap 'rm -f $LOCK' EXIT INT TERM HUP
echo "$(date) lock taken, starting $1" >> logs/wait.log
S=/Volumes/Storage/astra-build/stx-analysis-01a2968f/data/tier/stock/bin/clang-23
C=(stock=$S); for n in ${=2}; do C+=($n=$R/bins/clang-$n); done
python3 judge.py logs/$1.jsonl $3 $4 $C > logs/$1.out 2>&1
python3 stats.py logs/$1.jsonl > logs/$1.txt; echo done > logs/$1.done
echo "$(date) lock released" >> logs/wait.log
