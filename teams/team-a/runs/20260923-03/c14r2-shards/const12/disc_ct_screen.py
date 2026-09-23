"""disc_ct_screen.py (NEW; FLOAT DISCOVERY ONLY, not evidence): coupled LP relaxation at the
centre tilt of every F-domain initial box of the ctriples jobs listed in plan_uncovered.json.
Prints per job: number of initial boxes, number of feasible centres (first few listed)."""
import itertools, json, os, sys, time
from fractions import Fraction as F
import c14x_tile as TT
import c14x_run as R
TT.COUPLED = True
HERE = os.path.dirname(os.path.abspath(__file__))
st = TT.load_structures()[12]
ss = {r["job"]: r for r in json.load(open(os.path.join(HERE, "certs", "singles_summary.json")))}
unc = json.load(open(os.path.join(HERE, "plan_uncovered.json")))
only = sys.argv[1].split(",") if len(sys.argv) > 1 else None
for key, sgs in unc.items():
    regs = [(int(r[0]), r[1], int(r[2]), r[3]) for r in key.split("-")]
    for sgc in sgs:
        sg = [1 if c == "p" else -1 for c in sgc]
        name = R.job_name("ctriples", 12, regs, sg)
        if only and name not in only:
            continue
        fl = [[b[0] for b in ss[R.job_name("singles", 12, (regs[q],), (sg[q],))]["open"]] for q in range(3)]
        ib = list(itertools.product(*fl))
        t0 = time.time(); feas = []; capped = 0
        for b in ib:
            box = [(F(x[0]), F(x[1])) for x in b]
            mids = [(x[0] + x[1]) / 2 for x in box]
            status, tree, nn = TT.solve_box(st, regs, [(m, m, sg[i]) for i, m in enumerate(mids)], 20000, 0, stop_at_feasible=True)
            if status == "feasible":
                feas.append([round(float(m), 5) for m in mids])
            elif status != "cert":
                capped += 1
        print(name, "ib", len(ib), "feas", len(feas), "capped", capped, feas[:3], round(time.time() - t0, 1), "s", flush=True)
