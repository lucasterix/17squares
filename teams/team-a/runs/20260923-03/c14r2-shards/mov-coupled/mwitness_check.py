"""mwitness_check.py FILE... -- EXACT replay (no floats) of witness files written by mwitness.py:
rebuilds the byte-identical verifier's instance for the stored pattern, cells, signs and point
tilts, and re-checks the stored absolute centres with mwitness.check (box, chain rows in coupled
mode, every disjunction satisfied by some option, all intervals degenerate)."""
import json, os, sys
from fractions import Fraction as Q
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import c14x_run as R
import c14x_tile as TT
from mwitness import check
ok_all = True
for p in sys.argv[1:]:
    w = json.load(open(p))
    st = TT.load_patterns()[w["si"]]
    regs = {R.reg_code(r): r for r in R.elabeled_regions(st)}
    rs = [regs[c] for c in w["cells"]]
    res = check(w["si"], rs, [Q(m) for m in w["m"]], w["signs"], w["coupled"], [Q(z) for z in w["centres_abs"]])
    ok = res["EXACT_WITNESS"] and res["options"] == w["options"]
    ok_all &= ok
    print(os.path.basename(p), "WITNESS PASS" if ok else "WITNESS FAIL", "min option slack", float(Q(res["min_option_slack"])))
print("ALL PASS" if ok_all else "SOME FAIL")
