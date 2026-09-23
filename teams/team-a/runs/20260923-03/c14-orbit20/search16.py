"""search16.py -- FLOAT DISCOVERY (HEURISTIC): can the 14 A squares and the TWO T squares of a
witness be realised as ACTUAL squares (no third T square) at L = V?  Starts from each coupled
witness (A squares at the core centres, tilt 0; T squares at the witness centres), keeps the T
tilts fixed at the witness tilts (FORCED with lo = hi), and minimises the overlap energy at fixed
L = V.  Reports the final energy; for a zero-energy result it also reports the typing data of the
T fat intervals (f = w - gamma(w^2-1)) and the core corners p,q, so that the configuration can be
compared with the relaxation's cells.  Usage: python3 search16.py OUT.json"""
import glob
import json
import math
import os
import sys
from fractions import Fraction as Q
import search as S

S.N = 16
V = S.V
s = 3937 / 4000
d = V - 4 * s
gam = V - 4
here = os.path.dirname(os.path.abspath(__file__))
out = []
for wf in sorted(glob.glob(os.path.join(here, "witness_in", "*_coupled*.json"))):
    w = json.load(open(wf))
    Z = [float(Q(v)) for v in w["centres_abs"]]
    keys = ["00", "01", "02", "03", "10", "12", "13", "20", "21", "23", "30", "31", "32", "33"]
    x = []
    for q, k in enumerate(keys):
        x += [Z[4 + 2 * q], Z[5 + 2 * q], 0.0]
    S.FORCED.clear()
    for i in range(2):
        t = 2 * math.atan(float(Q(w["m"][i])))
        S.FORCED[S.NA + i] = (t, t, float(w["signs"][i]))
        x += [Z[2 * i], Z[2 * i + 1], 0.0]
    x, E = S.feasibilize(x, V, maxit=20000)
    mv = S.maxviol(x, V)
    th = S.angles(x)
    rec = {"wfile": os.path.basename(wf), "E": E, "maxviol": mv, "x": x}
    typ = []
    for i in range(2):
        k = S.NA + i
        t = abs(th[k])
        wv = math.cos(t) + math.sin(t)
        f = wv - gam * (wv * wv - 1)
        cx, cy = x[3 * k], x[3 * k + 1]
        typ.append({"A_x": [cx - f / 2, cx + f / 2], "A_y": [cy - f / 2, cy + f / 2]})
    rec["T_fat"] = typ
    pq = {k: [x[3 * q] - s / 2, x[3 * q + 1] - s / 2] for q, k in enumerate(keys)}
    fixok = all(int(k[0]) * s - 1e-12 <= pq[k][0] <= int(k[0]) * s + d + 1e-12 and
                int(k[1]) * s - 1e-12 <= pq[k][1] <= int(k[1]) * s + d + 1e-12 for k in keys)
    rec["fix_ok"] = fixok
    rec["A_tilts_deg"] = [round(math.degrees(th[q]), 4) for q in range(14)]
    out.append(rec)
    print(os.path.basename(wf), "E=%.3e maxviol=%.3e fix_ok=%s" % (E, mv, fixok),
          "T0 A_x [%.4f,%.4f] A_y [%.4f,%.4f]" % tuple(typ[0]["A_x"] + typ[0]["A_y"]),
          "T1 A_x [%.4f,%.4f] A_y [%.4f,%.4f]" % tuple(typ[1]["A_x"] + typ[1]["A_y"]), flush=True)
json.dump(out, open(sys.argv[1], "w"))
