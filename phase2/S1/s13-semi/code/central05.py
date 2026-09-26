"""p2-s13-semi PRODUCER: central-box certificate.  Pose box [-9/1000, 9/1000]^4 (beta_P = 3/10), fibre D = 3/100,
side U + DL.  'cls' systems: Jacobi bootstrap sweeps until no improvement (records every sweep); claim checked by
checkA/checkB: final fibre bound max_j beta_j D <= target.  'alt' systems: closure.
Usage: central.py <name> <DL fraction> [improve]"""
import os, sys, json, time
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import numpy as np
from fractions import Fraction
import producer as P, common as C
from bb05 import Shard

name, DL = sys.argv[1], Fraction(sys.argv[2])
P.IMPROVE = float(sys.argv[3]) if len(sys.argv) > 3 else 1e-3
ctx = P.Ctx(os.path.join(HERE, "..", "data", "hess_bounds_1_20.json"))
lo, hi = np.full(4, -0.009), np.full(4, 0.009)
t0 = time.process_time()
out = {}
worst = 0.0
for si in range(128):
    r = P.node_system(si, lo, hi, 0.05, float(DL), ctx.Ms[si], maxsweeps=80)
    if C.SYSTEMS[si][0] == "cls":
        assert not r["closed"], "cls system closed in the central box: impossible (E1 feasible)"
        worst = max(worst, float(r["beta"][C.FIB].max()) * 0.05)
        r["closed"] = True      # Shard.add_leaf requires the flag; semantics for 'cls' = fibre bound (checked by checkers)
    else:
        assert r["closed"], "alt system %d not closed in the central box" % si
    out[si] = r
outdir = os.path.join(HERE, "..", "cert")
sh = Shard(outdir, 0)
sh.leaves = []
# central leaf: path "C", box [-9/1000, 9/1000]^4
li = 0
sh.add_leaf.__func__  # noqa
meta_paths = None
import bb05 as bb
bb_box = bb.box_of
bb.box_of = lambda p: ([Fraction(-9, 1000)] * 4, [Fraction(9, 1000)] * 4)
sh.add_leaf("C", DL, out)
bb.box_of = bb_box
fn = sh.flush()
os.rename(fn + ".npz", os.path.join(outdir, "central05_%s.npz" % name))
os.rename(fn + ".json", os.path.join(outdir, "central05_%s.json" % name))
print("CENTRAL %s DL=%s worst float fibre bound %.6f records %d cpu %.0fs" % (name, DL, worst, len(sh.recs),
      time.process_time() - t0))
