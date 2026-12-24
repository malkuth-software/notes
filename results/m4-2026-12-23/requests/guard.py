# guard.py LOG CMD...: run CMD in its own process group, stopped while
# /Volumes/Storage/priroda/measure.lock exists and continued after.
import os,signal,subprocess,sys,time
LOCK="/Volumes/Storage/priroda/measure.lock"
log=open(sys.argv[1],"wb")
p=subprocess.Popen(sys.argv[2:],stdout=log,stderr=log,start_new_session=True)
stopped=False
while p.poll() is None:
    held=os.path.exists(LOCK)
    if held and not stopped:
        os.killpg(p.pid,signal.SIGSTOP); stopped=True; print(time.strftime("%T"),"lock held: stopped",flush=True)
    elif not held and stopped:
        os.killpg(p.pid,signal.SIGCONT); stopped=False; print(time.strftime("%T"),"lock free: continued",flush=True)
    time.sleep(5)
print("exit",p.returncode,flush=True)
sys.exit(p.returncode)
