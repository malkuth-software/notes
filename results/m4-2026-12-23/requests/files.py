"""files.py OUTDIR TAG [ENV=VAL...] [-- shaper]: compile the twelve judge files with the private clang.
Each object goes to OUTDIR/<file>.<TAG>.o and its counters to OUTDIR/st-<file>.<TAG>/."""
import json,os,shlex,subprocess,sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
S=Path("/Volumes/Storage/astra-build/stx-analysis-01a2968f/data/tier/stock"); W=Path("/Volumes/Storage/priroda/requests")
WANT=["Lex/Lexer.cpp","Lex/PPExpressions.cpp","Basic/Diagnostic.cpp","Parse/ParseExpr.cpp","CodeGen/CGExpr.cpp","Support/APInt.cpp","Analysis/ValueTracking.cpp","IR/Verifier.cpp","CodeGen/MachineScheduler.cpp","AST/Decl.cpp","Sema/SemaStmt.cpp","MC/MCAssembler.cpp"]
out=Path(sys.argv[1]); tag=sys.argv[2]; rest=sys.argv[3:]
clang=Path(rest[rest.index("--")+1]) if "--" in rest else W/"shaper/clang-23"
extra=rest[rest.index("--")+2:] if "--" in rest else []
envs=dict(x.split("=",1) for x in (rest[:rest.index("--")] if "--" in rest else rest))
out.mkdir(parents=True,exist_ok=True)
db=json.loads((S/"compile_commands.json").read_text())
def one(w):
    r=[x for x in db if x["file"].endswith("/lib/"+w)][0]; n=w.replace("/","_")
    o=out/f"{n}.{tag}.o"; st=out/f"st-{n}.{tag}"; st.mkdir(exist_ok=True)
    c=shlex.split(r["command"]); c[c.index("-o")+1]=str(o); c[0]=str(clang); c[1:1]=["--driver-mode=g++","-resource-dir",str(S/"lib/clang/23")]
    e={k:v for k,v in os.environ.items() if not k.startswith("STX_")}; e.update({k:v.replace("@ST",str(st)) for k,v in envs.items()})
    e["ASAN_OPTIONS"]="detect_container_overflow=0"
    p=subprocess.run(["nice",*c,*extra],cwd=r["directory"],env=e,capture_output=True,text=True)
    (out/f"{n}.{tag}.err").write_text(p.stderr)
    return w,p.returncode,"\n".join(l for l in p.stderr.splitlines() if not l.startswith("STX-"))[-3000:]
with ThreadPoolExecutor(4) as x:
    for w,rc,err in x.map(one,WANT):
        print(w,rc,flush=True)
        if rc: print(err)
