"""p2-s1-scout: negative control + growth-certificate probe for the hybrid node test (FLOAT).
Take genuine growth minimisers X (growth_dir.jsonl, delta = 0.05 and 0.03) with side L_X = U + g_X; the P13 node at
p_X (h = 0) with fibre radius D = |w_X|_inf rounded up contains X.  With DL = 1.2 g_X (side U + DL > L_X is
feasible for X) the node MUST stay OPEN (soundness control); with DL = 0.5 g_X it may close (growth certificate).
Hessian: actual arb bounds x 1.05 at radius max(D, |p|)."""
import sys, os, json, time
import numpy as np
sys.dont_write_bytecode = True
os.environ["LINBOX"] = "1"
import fbootstrap as FB
from chartfloat import CLASS_LIST, VIDX, VAR
from fibre import CANDIDATES
from a5_model import CORE

P = CANDIDATES["P13(t0,t3,t8,t7)"]
R = [json.loads(l) for l in open("../data/growth_dir.jsonl")]
out = []
t0 = time.process_time()
for d in (0.05, 0.03):
    runs = sorted([r for r in R if r["delta"] == d and r.get("genuine")], key=lambda r: r["L_minus_U"])
    pick = [runs[0]] + [r for r in runs if r["face"].startswith("t0-")][:1] + [r for r in runs if r["face"].startswith("y1-")][:1]
    for r in pick:
        # chart vector in chartfloat VAR order ("i:c"), from growth z (order x,y,t per CORE square)
        zc = np.zeros(len(VAR))
        for a, i in enumerate(CORE):
            for c in range(3):
                zc[VIDX["%d:%s" % (i, "xyt"[c])]] = r["z"][3 * a + c]
        pX = np.array([zc[VIDX["%s:%s" % (p[1:], p[0])]] for p in P])
        D = float(np.ceil(np.max(np.abs(zc)) * 1e4) / 1e4)
        g = r["L_minus_U"]
        for fac in (1.2, 0.5):
            os.environ["DL"] = repr(fac * g)
            import importlib, hybrid2 as H2
            importlib.reload(H2)
            HB = {k: 1.05 * M for k, M in FB.actual_hess(max(D, np.abs(pX).max())).items()}
            res = H2.node(P, pX, D, list(range(len(CLASS_LIST))), HB, h=0.0)
            closed = all(o["closed"] for o in res) and len(res) == len(CLASS_LIST)
            rec = dict(delta=d, face=r["face"], g=g, DL_factor=fac, p=pX.tolist(), D=D, closed=closed,
                       expected="OPEN" if fac > 1 else "either", ok=(not closed) if fac > 1 else True)
            out.append(rec)
            print("delta %.2f face %-4s g %.3e DL=%.1f g: %s (%s)  cpu %.0fs" % (d, r["face"], g, fac,
                  "CLOSED" if closed else "OPEN", "control PASS" if rec["ok"] else "CONTROL FAIL",
                  time.process_time() - t0), flush=True)
json.dump(dict(status="FLOAT", results=out), open("../data/negctl_growth.json", "w"), indent=1)
print("controls failed:", sum(1 for o in out if not o["ok"]))
