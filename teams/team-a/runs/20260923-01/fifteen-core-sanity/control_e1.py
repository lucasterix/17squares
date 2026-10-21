"""Control (DISCOVERY, floats): unconstrained optimiser started near E1 must
return L close to U ~ 4.67553.  Replay:
  /opt/homebrew/bin/python3 control_e1.py
"""
import json, math, random, sys, time
import sq

ROOT = "../../../../../"
d = json.load(open(ROOT + "archive/legacy_workspace/candidate_data.json"))
U = float(d["L"])
E1 = []
for s in d["squares"]:
    E1 += [float(s["x"]), float(s["y"]), float(s["theta"])]

res = []
for trial, sig in enumerate([0.0, 0.01, 0.03, 0.05, 0.1, 0.1, 0.2]):
    random.seed(1000 + trial)
    x = [v + random.gauss(0, sig) for v in E1]
    L0 = U + 0.25 if sig > 0 else U
    t = time.time()
    x, L = sq.minimize_L(x, L0, 0)
    E, mv, _ = sq.max_viol(x, L, 0)
    # feasibility at L*(1+1e-6)
    L2 = L * (1 + 1e-6)
    x2, E2 = sq.feasibilize(x, L2, 0)
    res.append({"trial": trial, "sigma": sig, "L": L, "E": E, "maxviol": mv,
                "L_feas": L2, "E_feas": E2, "L_minus_U": L - U, "sec": round(time.time() - t, 1)})
    print(res[-1], flush=True)
json.dump({"U": U, "runs": res}, open("out/control_e1.json", "w"), indent=1)
