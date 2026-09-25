import concurrent.futures, datetime, hashlib, json, os, pathlib, subprocess, sys, time
if not __debug__:
    raise RuntimeError("Assertions must be enabled")
base=pathlib.Path(__file__).resolve().parent
spec="9/10:27/2,9/10:27/2,9/10:27/2,9/10:27/2"
started=time.monotonic()
deadline=started+4500
expected=[152355,58563,56595,152171,71793,182513,715513,76813]
env=os.environ.copy();env["XC_MINEXP"]="9";env["XC_TMIN"]="1/16000";env.pop("PYTHONOPTIMIZE",None)
source_hash={n:hashlib.sha256((base/n).read_bytes()).hexdigest() for n in ["xc_cert.py","xc_trig.py"]}
def process_root(r):
    out=base/"runs"/f"root-{r}.json"
    log=base/"runs"/f"root-{r}.log"
    if r!=2 and out.exists():
        raise RuntimeError("Fresh root output unexpectedly exists")
    while time.monotonic()<deadline:
        cp=subprocess.run([sys.executable,"-u",str(base/"xc_cert.py"),spec,str(r),str(out),"45","fold","A"],cwd=base,env=env,capture_output=True,text=True,timeout=180)
        with log.open("a") as f:f.write(cp.stdout+cp.stderr)
        if cp.returncode:raise RuntimeError(cp.stdout+cp.stderr)
        j=json.loads(out.read_text())
        assert j["root"]==r and j["box"]==spec and j["code"]==source_hash
        assert j["n_leaves"]==0 and not j["leaves"], "Unresolved leaf: stop admission"
        frontier=len(j.get("stack",[]))
        assert frontier==1+j["nodes"]-2*sum(j["stat"].values())
        print(json.dumps({"root":r,"status":j["status"],"nodes":j["nodes"],"frontier":frontier,"elapsed":round(j["elapsed"],2)}),flush=True)
        if j["status"]=="CLOSED":
            assert j["nodes"]==expected[r], (r,"tree changed",j["nodes"],expected[r])
            return r
        if j["status"]!="CHECKPOINT":raise RuntimeError(j["status"])
    raise RuntimeError("Bounded admission wall limit reached; checkpoints preserved")
def lane(roots):
    return [process_root(r) for r in roots]
with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
    futures=[pool.submit(lane,[6]),pool.submit(lane,[2,5,0,3,7,4,1])]
    done=[r for f in futures for r in f.result()]
assert sorted(done)==list(range(8))
print("ALL_EIGHT_ROOTS_FRESHLY_CLOSED",sum(expected),"wall",round(time.monotonic()-started,2),flush=True)
