import sys, time
from fractions import Fraction as Fr
from bb_pair import certify, vol
from cpx_exact import V
r = int(sys.argv[1]); jb = sys.argv[2] == "jb"; N = int(sys.argv[3])
root1 = (Fr(0), Fr(1), Fr(1, 2), V / 2, Fr(1, 2), V - Fr(1, 2))
root2 = (Fr(0), Fr(1), Fr(1, 2), V - Fr(1, 2), Fr(1, 2), V - Fr(1, 2))
out = certify(root1, root2, r, jb=jb, max_nodes=N)
tot = vol(root1) * vol(root2)
print("nodes", out["nodes"], "killed volume fraction %.4f" % (out["stats"].get("vol", 0) / tot), "unresolved", len(out["unresolved"]), "t=%.1f" % out["time"])
