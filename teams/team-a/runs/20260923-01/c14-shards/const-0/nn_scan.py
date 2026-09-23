"""nn_scan.py -- timing scan (information only): run each N-N cross pair job of si 3 with
sign pp for at most T seconds (the tiler's own deadline) and report the fraction of its
initial boxes certified; results are discarded (no files written)."""
import itertools, json, os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import c14x_run as R
import c14x_tile as TT
T = float(sys.argv[1]); sg = [1 if c == "p" else -1 for c in sys.argv[2]]
si = 3
st = TT.load_structures()[si]
regs = R.labeled_regions(st)
N = [r for r in regs if R.reg_code(r) not in ("0000", "0101")]
TT.ABORT_FEASIBLE = True
for a, b in itertools.combinations(N, 2):
    fl = [R.fleaves("", si, a, sg[0]), R.fleaves("", si, b, sg[1])]
    ib = [list(p) for p in itertools.product(*fl)]
    TT.DEADLINE = time.time() + T
    t0 = time.time()
    certs, opens = TT.tile(st, [a, b], sg, depth=14, max_nodes=20000, init_boxes=ib)
    ot = sum(1 for o in opens if o[-1] == "T")
    print(R.reg_code(a) + "-" + R.reg_code(b), "init", len(ib), "certboxes", len(certs), "open", len(opens), "T", ot,
          "F", sum(1 for o in opens if o[-1] == "F"), round(time.time() - t0, 1), "s", flush=True)
