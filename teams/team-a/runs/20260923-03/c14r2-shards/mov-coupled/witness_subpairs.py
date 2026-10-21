"""witness_subpairs.py -- EXACT (Fractions, byte-identical verifier kernel via mwitness.check).
For every DECOUPLED triple witness in witness/w*_tri_*_decoupled.json, restrict the stored point
to each of its three sub-pairs (T-square variables 2i, 2i+1 of the verifier's Inst) and to each
single, and re-check that restriction as an exact point of the decoupled relaxation of that
sub-multiset (same cells, signs, point tilts).  Consequence (the rows of a sub-multiset are the
rows of the triple that involve only its members): no decoupled job of any sub-multiset of that
multiset with those signs can be complete, so the multiset cannot be closed by decoupled jobs of
R14 ^ X14 at any depth; it needs the coupled rows.  These are relaxation points, NOT packings."""
import glob, json, os, sys, itertools
from fractions import Fraction as Q
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import c14x_run as R
import c14x_tile as TT
from mwitness import check
ok_all = True
for p in sorted(glob.glob(os.path.join(HERE, "witness", "w*_tri_*_decoupled.json"))):
    w = json.load(open(p))
    assert not w["coupled"]
    st = TT.load_patterns()[w["si"]]
    regs = {R.reg_code(r): r for r in R.elabeled_regions(st)}
    Z = [Q(z) for z in w["centres_abs"]]
    ms = [Q(m) for m in w["m"]]
    res = []
    for sub in [(0, 1, 2), (0, 1), (0, 2), (1, 2), (0,), (1,), (2,)]:
        rs = [regs[w["cells"][i]] for i in sub]
        z = [c for i in sub for c in Z[2 * i:2 * i + 2]]
        r = check(w["si"], rs, [ms[i] for i in sub], [w["signs"][i] for i in sub], False, z)
        res.append(r["EXACT_WITNESS"])
    ok = all(res)
    ok_all &= ok
    print(os.path.basename(p), w["si"], "+".join(w["cells"]), w["signs"], "sub-multisets", res, "PASS" if ok else "FAIL")
print("ALL SUB-MULTISET RESTRICTIONS PASS" if ok_all else "SOME FAIL")
