"""Collect the certified numbers of a2-radius (chart B') into a2_results.json (with sha256 of every source file)."""
import json, os, hashlib
from fractions import Fraction
HERE = os.path.dirname(os.path.abspath(__file__))


def sha(p):
    return hashlib.sha256(open(os.path.join(HERE, p), "rb").read()).hexdigest()


chk = json.load(open(os.path.join(HERE, "check_a2_result.json")))["summary"]
res = dict(chart="Bp (a1b-chartBprime)", checker_checks=chk["checks"], checker_failures=chk["failures"],
           negative_controls_rejected="%d/%d" % (sum(1 for n, r in chk["negative_controls"] if r), len(chk["negative_controls"])),
           hess_bounds={}, bootstrap={}, face={})
for r in ("1_200", "7_1000", "1_125", "1_100", "17_1000"):
    p = "hess_bounds_%s.json" % r
    d = json.load(open(os.path.join(HERE, p)))
    res["hess_bounds"][r] = dict(K_max=float(Fraction(d["K_max"])), sha256=sha(p))
for fn in sorted(os.listdir(HERE)):
    if fn.startswith("bootstrap_") and fn.endswith(".json"):
        d = json.load(open(os.path.join(HERE, fn)))
        res["bootstrap"][fn] = dict(eps=d["eps"], eps_float=float(Fraction(d["eps"])), delta_max=d["delta_max"],
                                    r_cap=d["r_cap"], all_success=d["all_success"], n_classes=len(d["classes"]),
                                    producer_max_beta=max(c["exact_max_beta"] for c in d["classes"]),
                                    checker=[v for k, v in chk.items() if isinstance(v, dict) and v.get("sha256") == sha(fn)],
                                    sha256=sha(fn))
rf = json.load(open(os.path.join(HERE, "radius_face_1_125.json")))["summary"]
res["face"] = dict(producer=rf, checker_fixed=chk.get("face_fixed"), checker_side=chk.get("face_side"),
                   sha256=sha("radius_face_1_125.json"))
json.dump(res, open(os.path.join(HERE, "a2_results.json"), "w"), indent=1)
print(json.dumps({k: v for k, v in res.items() if k != "face"}, indent=1)[:3000])
