#!/bin/bash
# checks.sh: step 3. Objects into checks/, tests into checks/tests.
. /Volumes/Storage/priroda/requests/env.sh
C=$W/checks; rm -rf $C; mkdir -p $C/tests
IX=/Volumes/Storage/priroda/boot/work/feedback/index.bin
D="STX_SHAPING=demands STX_READY=live STX_NESTED=$IX STX_SHAPE_STATS=@ST"
echo "== stock clang, and the new shaper with no switch"
python3 files.py $C stock -- $STOCK/bin/clang-23
python3 files.py $C bare -- $W/shaper/clang-23
echo "== d by the base shaper (27bffd6) and by the new one without STX_REQUESTS"
python3 files.py $C dbase $D -- $W/shaper-base/clang-23
python3 files.py $C d $D -- $W/shaper/clang-23
echo "== d with STX_REQUESTS=on, twice, and with the machine verifier"
python3 files.py $C on1 $D STX_REQUESTS=on -- $W/shaper/clang-23
python3 files.py $C on2 $D STX_REQUESTS=on -- $W/shaper/clang-23
python3 files.py $C verify $D STX_REQUESTS=on -- $W/shaper/clang-23 -mllvm -verify-machineinstrs
python3 files.py $C sanverify $D STX_REQUESTS=on -- $W/shaper-san/clang-23 -mllvm -verify-machineinstrs
echo "== static counts: d and d+on with the register report and the request table"
python3 files.py $C dstat $D STX_REGISTERS_STATS=1 -- $W/shaper/clang-23
python3 files.py $C onstat $D STX_REQUESTS=on STX_REQUESTS_TABLE=1 STX_REGISTERS_STATS=1 -- $W/shaper/clang-23
echo "== generated programs, plain and sanitized"
for s in plain san; do
  if [ $s = san ]; then export SHAPER=$W/shaper-san/clang-23 ASAN_OPTIONS=detect_container_overflow=0; else unset SHAPER; fi
  python3 tree/tests/requests/programs.py $W/cc.sh $IX $C/tests/req-$s-23 40 23 > $C/tests/req-$s-23.log 2>&1; echo "requests $s 23 rc $?"
  python3 tree/tests/requests/programs.py $W/cc.sh $IX $C/tests/req-$s-5 40 5 > $C/tests/req-$s-5.log 2>&1; echo "requests $s 5 rc $?"
  python3 tree/tests/registers/programs.py $W/cc.sh $C/tests/reg-$s > $C/tests/reg-$s.log 2>&1; echo "registers/programs $s rc $?"
  python3 tree/tests/registers/loops.py $W/cc.sh $C/tests/loops-$s > $C/tests/loops-$s.log 2>&1; echo "registers/loops $s rc $?"
done
echo done
