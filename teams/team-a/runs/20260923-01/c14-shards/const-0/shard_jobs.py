"""shard_jobs.py -- shard const-0 helper: build job argument lists for `c14x_run.py batch`
exactly as c14x_run.main builds them with --labels --fdomain (initial boxes = product of the
singles' open leaves), for an explicit list of (si, region codes, signs).
Usage: python3 shard_jobs.py LEVEL DEPTH SPEC [SPEC ...]   SPEC = si:REG1-REG2[-REG3]:signs
  e.g. 3:0000-0001:pp   (region code = c14x_run.reg_code of a labelled region)
Prints the JSON list for `c14x_run.py batch`."""
import itertools, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import c14x_run as R
import c14x_tile as TT
level, depth = sys.argv[1], int(sys.argv[2])
sts = TT.load_structures()
jobs = []
for spec in sys.argv[3:]:
    si, codes, sg = spec.split(":")
    si = int(si)
    regs = {R.reg_code(r): r for r in R.labeled_regions(sts[si])}
    rs = tuple(regs[c] for c in codes.split("-"))
    signs = tuple(1 if ch == "p" else -1 for ch in sg)
    fl = [R.fleaves("", si, rs[q], signs[q]) for q in range(len(rs))]
    assert all(fl), "some single is complete: no job needed"
    ib = [list(p) for p in itertools.product(*fl)]
    init = {"pairs": 4, "cpairs": 4, "triples": 2, "ctriples": 2}[level]
    jobs.append(json.loads(R.job_args_str((level, si, rs, signs, init, depth, 20000, ib))))
print(json.dumps(jobs))
