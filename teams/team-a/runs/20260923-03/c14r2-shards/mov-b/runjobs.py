"""runjobs.py -- shard mov-b launcher (NEW file; producer code unchanged).

Runs an explicit list of pair jobs SEQUENTIALLY through the producer's own entry point
`c14x_run.py batch '[job]'`, with exactly the job tuple that sched.py (moving-2) and
`c14x_run.py mpairs --fdomain` build: (level, si, regions, signs, init=4, depth=12,
max_nodes=20000, init_boxes = product of the verified single F-domains, read from
certs/msingles_summary.json).  After each job it merges the per-job summary into
certs/<level>_summary.json under the same flock protocol as sched.py.  It only chooses
which jobs run and in which order; the verifier c14x_verify.py recomputes everything.

Usage: python3 runjobs.py LEVEL SECONDS SPEC
SPEC: "si:cellA-cellB:signs,..." e.g. "168:1e330e22-1e330e22:mm"
      or "@file" with one such item per line.  Cells use the job-name codes.
Items whose job is already in the summary are skipped unless --redo is given
(then the old record is replaced by the new one).
"""
import fcntl
import itertools
import json
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
CERT = os.path.join(HERE, "certs")
sys.path.insert(0, HERE)
import c14x_run as RUN      # noqa: E402
import c14x_tile as TT      # noqa: E402

LOG = os.path.join(HERE, "runjobs.log")


def log(*a):
    s = time.strftime("%H:%M:%S ") + " ".join(str(x) for x in a)
    print(s, flush=True)
    with open(LOG, "a") as fh:
        fh.write(s + "\n")


def load(p):
    return {r["job"]: r for r in json.load(open(p))} if os.path.exists(p) else {}


def main():
    level, secs, spec = sys.argv[1], sys.argv[2], sys.argv[3]
    redo = "--redo" in sys.argv
    items = open(spec[1:]).read().split() if spec.startswith("@") else spec.split(",")
    pats = TT.load_patterns()
    singles = load(os.path.join(CERT, "msingles_summary.json"))
    summ_path = os.path.join(CERT, f"{level}_summary.json")
    env = dict(os.environ)
    env["C14X_JOB_SECONDS"] = secs
    for it in items:
        si_s, cells_s, sg_s = it.split(":")
        si = int(si_s)
        code = {RUN.reg_code(r): r for r in RUN.elabeled_regions(pats[si])}
        rs = tuple(code[c] for c in cells_s.split("-"))
        sg = tuple(1 if ch == "p" else -1 for ch in sg_s)
        assert len(rs) == len(sg) == 2
        nm = RUN.job_name(level, si, rs, sg)
        if nm in load(summ_path) and not redo:
            log("skip (done)", nm)
            continue
        fl = [[b[0] for b in singles[RUN.job_name("msingles", si, (rs[q],), (sg[q],))]["open"]] for q in range(2)]
        if any(not f for f in fl):
            log("skip (a single is complete)", nm)
            continue
        ib = [list(p) for p in itertools.product(*fl)]
        jt = (level, si, rs, sg, 4, 12, 20000, ib)
        gz = os.path.join(CERT, nm + ".jsonl.gz")
        if os.path.exists(gz):
            assert os.stat(gz).st_nlink == 1, ("refusing to overwrite a hard-linked file", gz)
        arg = "[" + RUN.job_args_str(jt) + "]"
        rc = subprocess.call([sys.executable, os.path.join(HERE, "c14x_run.py"), "batch", arg], env=env)
        sp = os.path.join(CERT, nm + ".summary.json")
        if not os.path.exists(sp):
            log("JOB FAILED", nm, rc)
            continue
        r = json.load(open(sp))
        os.remove(sp)
        tag = "".join(sorted(set(b[-1] for b in r["open"] if len(b) > 2)))
        log(r["job"], "leaves", r["farkas_leaves"], "open", len(r["open"]), tag, r["secs"], "s")
        with open(summ_path + ".lock", "a") as lk:
            fcntl.flock(lk, fcntl.LOCK_EX)
            cur = load(summ_path)
            cur[r["job"]] = r
            tmp = summ_path + f".tmp{os.getpid()}"
            with open(tmp, "w") as fh:
                json.dump(sorted(cur.values(), key=lambda q: q["job"]), fh, indent=0)
            os.replace(tmp, summ_path)
            fcntl.flock(lk, fcntl.LOCK_UN)


if __name__ == "__main__":
    main()
