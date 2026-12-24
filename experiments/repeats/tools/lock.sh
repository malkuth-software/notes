# source me. takelock: wait for 180 s with no lock and no foreign compile, then take the lock (released on exit). waitlock: wait while anyone holds it.
LOCK=/Volumes/Storage/priroda/measure.lock
foreign() { ps -axo command | grep -E "ninja|clang|ld64" | grep -v grep | grep -v /priroda/repeats/ | grep -v /opt/homebrew/ | grep -v "^(" | grep -q .; }
waitlock() { while [ -e $LOCK ]; do sleep 15; done; }
takelock() { while true; do q=0; while [ $q -lt 180 ]; do if [ -e $LOCK ] || foreign; then q=0; else q=$((q+15)); fi; sleep 15; done
  ( set -o noclobber; echo "repeats /Volumes/Storage/priroda/repeats $(date)" > $LOCK ) 2>/dev/null && break; done; trap "rm -f $LOCK" EXIT INT TERM HUP; }
