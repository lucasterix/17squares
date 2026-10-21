"""rd_second_kernel.py -- re-runs the branch and bound of one certificate bin with an INDEPENDENT exact
area routine (exact integration of vertical chords, rd_controls.weighted_by_chords) in place of the
clipping routine.  Both routines are exact, so the accepted-leaf sequence and its hash must be
identical to the stored certificate.  Replay (about 10-30 min on a loaded machine):
  PYTHONDONTWRITEBYTECODE=1 /opt/homebrew/bin/python3 rd_second_kernel.py certs/T828_mid.json weights/W_T8.28.json"""
import sys, json, hashlib
from fractions import Fraction as Fr
from rd_cert import load_weight, certify_bin
from rd_kernel import to_float_weight, rect
import importlib.util, os

# import weighted_by_chords without running rd_controls' main body: copy the two functions' source
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "rd_controls.py")).read()
start = src.index("def chord_bounds("); end = src.index("random.seed(20260923)")
ns = {}
exec("import math\nfrom fractions import Fraction as Fr\nfrom rd_kernel import S, D, H\n" + src[start:end], ns)
weighted_by_chords = ns["weighted_by_chords"]

def exact_chords(z0, r, c, sn, lam, X):
    a = lam / 2 - r * (c + sn)
    if a <= 0:
        return 0
    return weighted_by_chords(rect(z0, c, sn, a), X)

cert = json.load(open(sys.argv[1])); wfn = sys.argv[2]
assert hashlib.sha256(open(wfn, "rb").read()).hexdigest() == cert["weight_sha256"]
X, J = load_weight(wfn); Xf = to_float_weight(X)
r = certify_bin(X, Xf, Fr(cert["a"]), Fr(cert["b"]), Fr(cert["theta"]), exact_fn=exact_chords)
same = (r["status"] == "PASS" and r["leaf_hash"] == cert["leaf_hash"] and r["leaves"] == cert["leaves"])
print(f"second kernel on {sys.argv[1]}: {r['status']}, leaves {r['leaves']}, same leaf hash as stored: {same}")
assert same
print("SECOND KERNEL AGREES")
