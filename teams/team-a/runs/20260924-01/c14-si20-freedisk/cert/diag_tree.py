import sys, time, collections, json
from fractions import Fraction as F
import fd_core as C, fd_run as R
P = (F(sys.argv[1]), F(sys.argv[2])); rho = F(sys.argv[3]); a, b = F(sys.argv[4]), F(sys.argv[5])
cells = sorted(set(R.near_cells(P)) | set(R.NB_T1))
t = time.time()
cert, st, n = R.run_job(P, rho, cells, (1,), {1: C.Tilt(a, b, 1)}, 20000)
print(st, n, round(time.time() - t, 1))
cnt = collections.Counter(); live = collections.Counter(); depthc = collections.Counter()
def walk(nd, d):
    if "b" in nd:
        cnt[nd["b"].split(":")[0] + ":" + nd["b"].split(":")[1]] += 1
        L = sum(1 for c in nd["ch"] if "d" not in c)
        live[(nd["b"], L)] += 1
        depthc[d] += 1
        for c in nd["ch"]:
            walk(c, d + 1)
    elif "s" in nd:
        cnt["split:" + nd["s"]] += 1
        for c in nd["ch"]:
            walk(c, d + 1)
if cert:
    walk(cert["tree"], 0)
    print(cnt.most_common(12)); print(sorted(depthc.items())); print(live.most_common(12))
