"""aud_selftest.py -- c14-cut3-audit: mutation tests of my OWN checkers (aud_boxes classify, aud_witness).

Unit tests of the exact classifier (aud_boxes.classify / kept_volume) and four mutants of the producer's
witness data, written ONLY to the scratch directory given as argv[1]:
  M1 a U-witness coordinate set to r3 exactly (boundary: must fail 'strictly inside the true cut');
  M2 a witness coordinate set to an endpoint of an open single leaf (must fail 'strictly inside open leaf');
  M3 a si-12 U-witness replaced by the centre of the FIRST certified box of pairs_12_0001-0002_mp
     (third slot unchanged) -- must be caught both by (c) and by the certificate-file scan (e);
  M4 two coordinates set below r2 (rank condition violated).
Usage (worktree root): /opt/homebrew/bin/python3 teams/team-a/runs/20260924-07/c14-cut3-audit/aud_selftest.py SCRATCH
"""
import gzip
import json
import os
import subprocess
import sys
from fractions import Fraction as Q

if not __debug__:
    raise SystemExit("refusing to run under python -O")
sys.dont_write_bytecode = True
ROOT = os.getcwd()
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import aud_boxes as AB  # noqa: E402

fails = []


def expect(got, want, msg):
    if got != want:
        fails.append(f"{msg}: got {got}, want {want}")


R3, R2, M, MMIN = AB.R3, AB.R2, AB.M, AB.MMIN
h = Q(1, 10 ** 15)
expect(AB.classify(((MMIN, R3 - h),)), "removed", "N1 below r3")
expect(AB.classify(((MMIN, R3),)), "reduced", "N1 touching r3 closed")
expect(AB.classify(((MMIN, R3),), strict=True), "removed", "N1 touching r3 strict")
expect(AB.classify(((R3, M),)), "unchanged", "N1 inside")
expect(AB.classify(((R3, R2 - h), (R3, R2 - h))), "removed", "N2 both below r2")
expect(AB.classify(((R3, R2), (R3, R2))), "reduced", "N2 both touching r2 closed")
expect(AB.classify(((R3, R2), (R3, R2)), strict=True), "removed", "N2 both touching r2 strict")
expect(AB.classify(((R3, R2 - h), (R2, M))), "unchanged", "N2 one >= r2")
expect(AB.classify(((MMIN, Q(1, 10)), (Q(3, 10), M))), "reduced", "N2 straddle r3")
expect(AB.classify(((R3, R2 - h), (R3, R2 - h), (R2, M))), "removed", "N3 two below r2")
expect(AB.classify(((R3, R2 - h), (R2, M), (R2, M))), "unchanged", "N3 one below r2")
expect(AB.classify(((MMIN, R3 - h), (R2, M), (R2, M)), use_r3=False), "unchanged", "rank-only ignores r3")
expect(AB.classify(((R3, R2 - h), (R3, R2 - h)), use_r2=False), "unchanged", "r3-only ignores rank")
b = ((R3, 2 * R2), (R3, 2 * R2))
expect(AB.kept_volume(b), AB.volume(b) - (R2 - R3) ** 2, "N2 kept volume")
b3 = ((R3, 2 * R2),) * 3
lo, hi = R2 - R3, R2
expect(AB.kept_volume(b3), hi ** 3 + 3 * lo * hi * hi, "N3 kept volume")
print("unit tests:", "PASS" if not fails else fails)

scratch = sys.argv[1] if len(sys.argv) > 1 else None
if scratch:
    os.makedirs(scratch, exist_ok=True)
    src = json.load(open(os.path.join(ROOT, "teams/team-a/runs/20260924-07/c14-cut3/cut3_result.json")))
    W = os.path.join(HERE, "aud_witness.py")
    muts = {}
    m1 = json.loads(json.dumps(src))
    k = sorted(m1["orbits"]["L2:moving:4"]["classes"])[0]
    m1["orbits"]["L2:moving:4"]["classes"][k]["U_all_residual_jobs"]["witness_m"][2] = str(R3)
    muts["M1_on_r3"] = (m1, None, "strictly in true cut domain")
    m2 = json.loads(json.dumps(src))
    k = sorted(m2["orbits"]["L2:moving:138"]["classes"])[0]
    m2["orbits"]["L2:moving:138"]["classes"][k]["V_singles_only"]["witness_m"][1] = "1162941/3200000"
    muts["M2_leaf_endpoint"] = (m2, None, "open single leaf")
    # M3: centre of the first certified box of pairs_12_0001-0002_mp (tokens m0001, p0002)
    cf = os.path.join(ROOT, "teams/team-a/runs/20260923-03/c14r2-merge/certs/pairs_12_0001-0002_mp.jsonl.gz")
    with gzip.open(cf, "rt") as fh:
        line = fh.readline()
    box = json.loads(line[7:line.index(',"tree"')])
    cen = [(Q(a) + Q(bb)) / 2 for a, bb in box]
    m3 = json.loads(json.dumps(src))
    cls = m3["orbits"]["L2:constant:12"]["classes"]
    target = next(c for c in sorted(cls) if "m0001" in c.split() and "p0002" in c.split())
    toks = target.split()
    wm = cls[target]["U_all_residual_jobs"]["witness_m"]
    wm[toks.index("m0001")] = str(cen[0])
    wm[toks.index("p0002")] = str(cen[1])
    muts["M3_certified_centre"] = (m3, "pairs_12_0001-0002_mp", "lies in certified box")
    m4 = json.loads(json.dumps(src))
    k = sorted(m4["orbits"]["L2:constant:12"]["classes"])[1]
    wv = m4["orbits"]["L2:constant:12"]["classes"][k]["C_with_certfile_jobs"]["witness_m"]
    wv[0] = str(R2 - Q(1, 10 ** 9))
    wv[1] = str(R2 - Q(1, 10 ** 9))
    muts["M4_rank"] = (m4, None, "strictly in true cut domain")
    for name, (d, only, needle) in muts.items():
        p = os.path.join(scratch, f"{name}.json")
        json.dump(d, open(p, "w"))
        cmd = [sys.executable, W, "--producer", p]
        cmd += ["--only-job", only] if only else ["--no-certs"]
        r = subprocess.run(cmd, capture_output=True, text=True, cwd=ROOT)
        detected = "AUD WITNESS FAIL" in r.stdout and needle in r.stdout
        print(f"mutant {name}: {'detected' if detected else 'NOT DETECTED'} ({needle!r})")
        if not detected:
            fails.append(name)
print("failures:", fails)
print("AUD SELFTEST PASS" if not fails else "AUD SELFTEST FAIL")
sys.exit(0 if not fails else 1)
