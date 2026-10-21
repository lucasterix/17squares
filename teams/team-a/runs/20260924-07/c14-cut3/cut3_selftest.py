"""cut3_selftest.py -- worker c14-cut3: synthetic unit tests of the box classifier and mutation tests of the
witness re-check (the mutants are written to the session scratchpad passed as argv[1], never into the repo).
Usage (worktree root): /opt/homebrew/bin/python3 teams/team-a/runs/20260924-07/c14-cut3/cut3_selftest.py SCRATCHDIR
"""
import json
import os
import subprocess
import sys
from fractions import Fraction as F

if not __debug__:
    raise SystemExit("refusing to run under python -O")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
from cut3_compare import R3, RR2, MMAX, MMIN, classify, classify_strict, kept_volume, vol  # noqa: E402

fails = []


def expect(got, want, msg):
    if got != want:
        fails.append(f"{msg}: got {got}, want {want}")


h = F(1, 10 ** 12)
# N = 1
expect(classify([(MMIN, R3 - h)]), "removed", "single below r3")
expect(classify([(MMIN, R3)]), "reduced", "single touching r3 (closed convention)")
expect(classify_strict([(MMIN, R3)]), "removed", "single touching r3 (strict convention)")
expect(classify([(R3, MMAX)]), "unchanged", "single on [r3,M]")
expect(classify([(R3 - h, R3 + h)]), "reduced", "single straddling r3")
# N = 2 (at least one >= r2)
expect(classify([(R3, RR2 - h), (R3, RR2 - h)]), "removed", "pair both below r2")
expect(classify([(R3, RR2 - h), (RR2, MMAX)]), "unchanged", "pair one >= r2")
expect(classify([(R3, RR2 + h), (R3, RR2 + h)]), "reduced", "pair both straddling r2")
expect(classify([(MMIN, F(1, 10)), (F(3, 10), MMAX)]), "reduced", "pair straddling r3")
# N = 3 (all >= r3, at least two >= r2)
expect(classify([(R3, RR2 - h), (R3, RR2 - h), (RR2, MMAX)]), "removed", "triple two below r2")
expect(classify([(R3, RR2 - h), (RR2, MMAX), (RR2, MMAX)]), "unchanged", "triple one below r2")
expect(classify([(R3, MMAX), (R3, MMAX), (RR2, MMAX)]), "reduced", "triple generic")
# kept volume checks (exact)
b = [(R3, RR2 + h), (R3, RR2 + h)]
expect(kept_volume(b), vol(b) - (RR2 - R3) ** 2, "pair L-shape volume")
b3 = [(R3, 2 * RR2), (R3, 2 * RR2), (R3, 2 * RR2)]
lo, hi = RR2 - R3, RR2          # lengths below / above r2 on each axis
expect(kept_volume(b3), hi ** 3 + 3 * lo * hi ** 2, "triple kept volume = {>=2 above r2}")
# rank-only / third-angle-only switches
expect(classify([(MMIN, R3 - h), (F(3, 10), MMAX)], r3=MMIN), "unchanged", "rank-only ignores r3")
expect(classify([(R3, RR2 - h), (R3, RR2 - h)], r2=MMIN), "unchanged", "r3-only ignores rank")

# mutation tests of witness_recheck.py
scratch = sys.argv[1] if len(sys.argv) > 1 else None
if scratch:
    os.makedirs(scratch, exist_ok=True)
    src = json.load(open(os.path.join(HERE, "cut3_result.json")))
    muts = {}
    # M1: push one witness coordinate below r3
    m1 = json.loads(json.dumps(src))
    k = sorted(m1["orbits"]["L2:moving:138"]["classes"])[0]
    m1["orbits"]["L2:moving:138"]["classes"][k]["U_all_residual_jobs"]["witness_m"][0] = str(R3 / 2)
    muts["below_r3"] = m1
    # M2: move a witness onto a single-leaf grid endpoint (should not be inside an open single leaf)
    m2 = json.loads(json.dumps(src))
    k = sorted(m2["orbits"]["L2:constant:12"]["classes"])[0]
    m2["orbits"]["L2:constant:12"]["classes"][k]["V_singles_only"]["witness_m"][1] = "1162941/3200000"
    muts["on_leaf_endpoint"] = m2
    # M3: move the si 4 U-witness far outside every open box of its residual jobs (low corner, inside the cut)
    m3 = json.loads(json.dumps(src))
    k = sorted(m3["orbits"]["L2:moving:4"]["classes"])[0]
    m3["orbits"]["L2:moving:4"]["classes"][k]["U_all_residual_jobs"]["witness_m"] = ["3/10", "3/10", "3/10"]
    muts["into_certified_region"] = m3
    for name, d in muts.items():
        p = os.path.join(scratch, f"mut_{name}.json")
        json.dump(d, open(p, "w"))
        r = subprocess.run([sys.executable, os.path.join(HERE, "witness_recheck.py"), p], capture_output=True,
                           text=True)
        detected = "WITNESS RECHECK FAIL" in r.stdout
        print(f"mutant {name}: {'detected' if detected else 'NOT DETECTED'}")
        if not detected:
            fails.append(f"mutant {name} not detected")
print("failures:", fails)
print("CUT3 SELFTEST PASS" if not fails else "CUT3 SELFTEST FAIL")
sys.exit(0 if not fails else 1)
