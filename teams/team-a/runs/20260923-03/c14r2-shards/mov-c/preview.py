"""preview.py -- INFORMATION ONLY: closure preview from the driver's summary records
(no certificate is checked; the verifier's closure is the evidence)."""
import itertools, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import c14x_tile as TT, c14x_run as R
comp = {}
for lvl in ("msingles", "mpairs", "mcpairs", "mtriples"):
    p = os.path.join(HERE, "certs", lvl + "_summary.json")
    if os.path.exists(p):
        for r in json.load(open(p)):
            comp[r["job"]] = not r["open"]
use_c = "--decoupled-only" not in sys.argv
sts = TT.load_patterns()
for si in (182, 185):
    cells = R.elabeled_regions(sts[si])
    def closed(regs):
        N = len(regs); lv = {1: "msingles", 2: "mpairs", 3: "mtriples"}[N]
        for sg in itertools.product((1, -1), repeat=N):
            if comp.get(R.job_name(lv, si, regs, sg)): continue
            if N == 2 and use_c and comp.get(R.job_name("mcpairs", si, regs, sg)): continue
            if N >= 2 and any(comp.get(R.job_name("msingles", si, (regs[q],), (sg[q],))) for q in range(N)): continue
            return False
        return True
    op = []
    for ms in itertools.combinations_with_replacement(cells, 3):
        if any(closed((r,)) for r in ms): continue
        if any(closed((ms[a], ms[b])) for a, b in ((0, 1), (0, 2), (1, 2))): continue
        if closed(ms): continue
        op.append(" ".join(R.reg_code(r) for r in ms))
    print(si, "open", len(op), op[:6])
