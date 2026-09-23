"""rd_negctl.py -- negative control for rd_cert (information on the certifier's honesty).
The float minimum of I_W for W_T8.28 at tilt 8.28 deg is about 0.9094, attained near the centre
(0.3798, 0.3823) mod s (flt_check_weight.py).  On the tilt bin [8.27, 8.28] and the centre strip
x in [s + 0.37, s + 0.39] (y over one full period), certifying theta = 0.912 must FAIL (a leaf at the
size limit near the minimiser cannot be accepted), while theta = 0.9005 must PASS.
Replay:  PYTHONDONTWRITEBYTECODE=1 /opt/homebrew/bin/python3 rd_negctl.py"""
import json
from fractions import Fraction as Fr
from rd_cert import load_weight, certify_bin
from rd_kernel import to_float_weight, S
X, J = load_weight("weights/W_T8.28.json"); Xf = to_float_weight(X)
pin = (S + Fr(37, 100), S + Fr(39, 100))
r1 = certify_bin(X, Xf, Fr(827, 100), Fr(828, 100), Fr(912, 1000), pin=pin, max_leaves=200000)
print("theta 0.912:", r1["status"], "(expected FAIL); first unresolved leaf:", r1["fails"][:1])
r2 = certify_bin(X, Xf, Fr(827, 100), Fr(828, 100), Fr(9005, 10000), pin=pin)
print("theta 0.9005:", r2["status"], "(expected PASS), leaves", r2["leaves"])
json.dump({"theta_0.912": {k: r1[k] for k in ("status", "leaves", "fails")},
           "theta_0.9005": {k: r2[k] for k in ("status", "leaves", "leaf_hash")}},
          open("rd_negctl.json", "w"), indent=1)
assert r1["status"] == "FAIL" and r2["status"] == "PASS"
print("NEGATIVE CONTROL BEHAVED")
