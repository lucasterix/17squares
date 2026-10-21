"""area_run.py -- run the certified band-area table mu_cert on tilt intervals (family A-13).

Step 1 (plan, deterministic): the interval list and the TARGETS are fixed in
area_plan.json.  Targets were chosen from the float discovery curve
flt_mu_curve.json (HEURISTIC; only a choice of numbers):
  [1/64 rad, 1.0], then 0.2-degree steps to 5.2       : target 0.97
  0.1-degree steps 5.2 -> 9.5 and 10.2 -> 20.0          : floor_1e-3(mu_flt(hi) - 0.022)
  0.05-degree steps 9.5 -> 10.2                          : floor_1e-3(mu_flt(ceil_0.1(hi)) - 0.012)
Step 2 (certificate): every interval is certified by area_cert.certify_interval at its
target; on failure the target is lowered by 0.01 (at most 5 times) and the certified value
recorded.  The output area_cert.json lists, for every interval, the certified mu lower bound.

Replay: /opt/homebrew/bin/python3 area_run.py plan     (rewrites area_plan.json)
        /opt/homebrew/bin/python3 area_run.py run      (certifies from scratch, ~8 min; writes the
                                                        checkpoint area_cert_partial.json;
                                                        'run --resume' continues a partial run)
Expected last line of 'run': AREA_RUN PASS
"""
import json
import math
import os
import sys
from fractions import Fraction as F

here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, here)
from area_cert import certify_interval  # noqa: E402


def make_plan():
    mu = json.load(open(os.path.join(here, "flt_mu_curve.json")))

    def muf(x):
        # float curve on the 0.1 grid; for x between grid points use the next grid point up
        k = math.ceil(round(x * 10, 6)) / 10
        return mu[str(round(k, 1))]

    def fl(x):
        return math.floor(x * 1000) / 1000
    plan = [["delta", "1", "0.97"]]
    x = 1.0
    while x < 5.2 - 1e-9:
        plan.append([f"{x:.1f}", f"{x + 0.2:.1f}", "0.97"])
        x += 0.2
    x = 5.2
    while x < 9.5 - 1e-9:
        plan.append([f"{x:.1f}", f"{x + 0.1:.1f}", f"{max(0.0, fl(muf(x + 0.1) - 0.022)):.3f}"])
        x += 0.1
    x = 9.5
    while x < 10.2 - 1e-9:
        plan.append([f"{x:.2f}", f"{x + 0.05:.2f}", f"{max(0.0, fl(muf(x + 0.05) - 0.012)):.3f}"])
        x += 0.05
    x = 10.2
    while x < 20.0 - 1e-9:
        plan.append([f"{x:.1f}", f"{x + 0.1:.1f}", f"{max(0.0, fl(muf(x + 0.1) - 0.022)):.3f}"])
        x += 0.1
    json.dump(plan, open(os.path.join(here, "area_plan.json"), "w"), indent=0)
    print("plan intervals:", len(plan))


def run(resume=False):
    plan = json.load(open(os.path.join(here, "area_plan.json")))
    part_path = os.path.join(here, "area_cert_partial.json")
    done = {}
    if resume and os.path.exists(part_path):
        for r in json.load(open(part_path)):
            done[(r["lo"], r["hi"])] = r
    results = []
    for lo, hi, tgt in plan:
        key = (lo, hi)
        if key in done:
            results.append(done[key])
            continue
        lo_v = "delta" if lo == "delta" else F(lo)
        target = F(tgt)
        rec = None
        for attempt in range(6):
            if target <= 0:
                rec = {"ok": True, "lo": lo, "hi": hi, "mu_cert": "0", "trivial": True}
                break
            r = certify_interval(lo_v, F(hi), target)
            if r["ok"]:
                rec = {"ok": True, "lo": lo, "hi": hi, "mu_cert": str(target), "tau": r["tau"],
                       "eps": r["eps"], "rho": r["rho"], "evals": r["evals"], "attempt": attempt}
                break
            target -= F(1, 100)
        assert rec is not None, (lo, hi)
        results.append(rec)
        json.dump(results, open(part_path, "w"), indent=0)
        print(lo, hi, rec["mu_cert"], rec.get("evals"), flush=True)
    json.dump(results, open(os.path.join(here, "area_cert.json"), "w"), indent=0)
    print("intervals:", len(results))
    print("AREA_RUN PASS")


if __name__ == "__main__":
    if sys.argv[1:] == ["plan"]:
        make_plan()
    elif sys.argv[1:] == ["run"]:
        run()
    elif sys.argv[1:] == ["run", "--resume"]:
        run(resume=True)
    else:
        print(__doc__)
