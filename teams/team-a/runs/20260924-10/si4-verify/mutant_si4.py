"""mutant_si4.py -- si4-verify negative control for both kernels on the si-4 certificate format (own helper).

Builds scratch views under mutants/ (never touching the frozen files) and runs both pinned kernels on them:
  M1 (tree mutant): job mtriples_04_0e111e11-0e111e22-0e111e22_mpm; in record 0 the first branching node loses
      its LAST option (a branch that no longer covers every option of its disjunction).  Every other byte of
      the decompressed certificate is unchanged; the summary record is the frozen one.
  M2 (Farkas mutant): same job; in record 0 the first Farkas leaf found gets its first multiplier replaced by 0
      (the certificate combination is no longer a contradiction unless it had redundant rows; see output).
  M3 (coverage mutant, run with argument M3): same job; the LAST certificate record is deleted (every
      remaining record is a valid Farkas tree, but the leaves no longer tile the F-domain initial boxes).
Expected: kernel A (kc_replay) verdict FAIL; kernel B rejects the job, i.e. VERIFY FAIL (M1, M2) or
'complete': false in its verify.json (M3: kernel B treats a non-tiling leaf set as INCOMPLETE, not as a
failure; an incomplete job never counts in the closure).  A mutant that is NOT
rejected is reported as such (and would have to be explained).
Usage: /opt/homebrew/bin/python3 mutant_si4.py   (uses 1 process per kernel run; runs them sequentially)
"""
import gzip
import json
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PY = "/opt/homebrew/bin/python3"
JOB = "mtriples_04_0e111e11-0e111e22-0e111e22_mpm"
SRCV = os.path.join(HERE, "views", "kB_0e111e11-0e111e22-0e111e22_mpm")


def first_branch(t):
    if "c" in t:
        return t
    if "z" in t:
        return first_branch(t["lo"])
    return None


def first_leaf(t):
    if "f" in t:
        return t
    if "c" in t:
        for k in t["c"]:
            r = first_leaf(t["c"][k])
            if r is not None:
                return r
    if "z" in t:
        return first_leaf(t["lo"]) or first_leaf(t["hi"])
    return None


def mutate(kind, rec):
    t = rec["tree"]
    if kind == "M1":
        b = first_branch(t)
        k = sorted(b["c"])[-1]
        del b["c"][k]
        return "removed option %s of branch %s" % (k, b.get("b"))
    lf = first_leaf(t)
    old = lf["f"][0][1]
    lf["f"][0][1] = "0"
    return "multiplier of %s: %s -> 0" % (lf["f"][0][0], old)


def build(kind):
    d = os.path.join(HERE, "mutants", kind)
    if os.path.exists(d):
        shutil.rmtree(d)
    os.makedirs(d)
    for f in os.listdir(SRCV):
        if f.startswith("msingles") or f == "mtriples_summary.json":
            if f.endswith(".jsonl.gz"):
                os.link(os.path.join(SRCV, f), os.path.join(d, f))
            else:
                shutil.copyfile(os.path.join(SRCV, f), os.path.join(d, f))
    with gzip.open(os.path.join(SRCV, JOB + ".jsonl.gz"), "rb") as fh:
        lines = fh.read().split(b"\n")
    if kind == "M3":
        lines = lines[:-2] + [b""]          # drop the last record (file ends with a newline)
        what = "deleted the last record"
    else:
        rec = json.loads(lines[0])
        what = mutate(kind, rec)
        lines[0] = json.dumps(rec, separators=(",", ":")).encode()
    with gzip.open(os.path.join(d, JOB + ".jsonl.gz"), "wb") as fh:
        fh.write(b"\n".join(lines))
    return d, what


def main():
    kinds = sys.argv[1:] or ["M1", "M2"]
    op = os.path.join(HERE, "mutant_si4.json")
    out = json.load(open(op)) if os.path.exists(op) else {}
    for kind in kinds:
        d, what = build(kind)
        rb = subprocess.run([PY, "-B", os.path.join(HERE, "kernels", "kernelB", "c14x_verify.py"), d],
                            capture_output=True, text=True, env=dict(os.environ, C14X_VERIFY_PROCS="1"))
        b_fail = "VERIFY FAIL" in rb.stdout
        vj = json.load(open(os.path.join(d, "verify.json")))["jobs"].get(JOB)
        b_complete = bool(vj) and bool(vj["checked"]) and bool(vj["complete"])
        tag = "mutant_" + kind
        kcdir = os.path.join(HERE, "kernels", "kc", "kc_out", tag)
        if os.path.exists(kcdir):
            shutil.rmtree(kcdir)
        subprocess.run([PY, "-B", os.path.join(HERE, "kernels", "kc", "kc_replay.py"), d, tag, "1", "--dm", "4"],
                       capture_output=True, text=True)
        v = [json.loads(x) for x in open(os.path.join(kcdir, "coupled.jsonl"))]
        a = [r for r in v if r["job"] == JOB][0]
        out[kind] = {"mutation": what, "kernelB": "VERIFY FAIL" if b_fail else
                     ("INCOMPLETE (rejected)" if not b_complete else "NOT REJECTED"),
                     "kernelB_fail_msg": [ln for ln in rb.stdout.splitlines() if ln.startswith("FAIL")][:2],
                     "kernelA_verdict": a["verdict"], "kernelA_why": a.get("why")}
        print(kind, what, "| kernel B:", out[kind]["kernelB"], out[kind]["kernelB_fail_msg"][:1],
              "| kernel A:", a["verdict"], (a.get("why") or "")[:100], flush=True)
    json.dump(out, open(op, "w"), indent=1)
    ok = all(v["kernelB"] != "NOT REJECTED" and v["kernelA_verdict"] == "FAIL" for v in out.values())
    print("MUTANTS REJECTED BY BOTH KERNELS" if ok else "MUTANT NOT REJECTED (see mutant_si4.json)")


if __name__ == "__main__":
    main()
