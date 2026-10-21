"""Make the best float class configuration(s) exact (task 4 pipeline).

Usage: /opt/homebrew/bin/python3 exactify.py <out.json> <eta_num>/<eta_den> file.jsonl ... [--tag PREFIX]
Takes the record with smallest L_feas (E_feas < 1e-20), rationalises it
(exact.rationalize: Pythagorean rotations, centres scaled by 1+eta), runs the
exact checker, and writes the exact configuration to <out.json>.
The exact checker (not the float search) is the certificate: an exact
admissible packing, its exact L, and the certified count of tilts <= 1/64.
"""
import json, sys
from fractions import Fraction as Fr
import exact

out, eta = sys.argv[1], Fr(sys.argv[2])
args = sys.argv[3:]
prefix = ""
if "--tag" in args:
    i = args.index("--tag")
    prefix = args[i + 1]
    args = args[:i] + args[i + 2:]
R = []
for f in args:
    for l in open(f):
        r = json.loads(l)
        if "x" in r and r["E_feas"] < 1e-20 and r["tag"].startswith(prefix):
            R.append(r)
R.sort(key=lambda r: r["L_feas"])
b = R[0]
print("float source:", b["tag"], b["L_feas"])
sqs, L = exact.rationalize(b["x"], eta=eta)
rep = exact.check(sqs, L)
tl = exact.tilt_lower_bounds_deg(sqs)
rep["certified_unsigned_tilt_lower_bounds_deg_top3"] = tl[:3]
print(rep)
exact.dump(sqs, L, out, "exact rational packing from float record %s, eta=%s; verified by exact.check" % (b["tag"], eta))
