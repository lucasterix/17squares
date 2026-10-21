"""rd_coverage_update.py -- writes rd_coverage_update.json: the proposed change to the coverage map
(COVERAGE_A.md / coverage.json) implied by this worker's candidates.  Bookkeeping only; it re-runs
nothing and imports only rd_zone-style checks of the stored certificate files.
Replay: PYTHONDONTWRITEBYTECODE=1 /opt/homebrew/bin/python3 rd_coverage_update.py"""
import json, os, hashlib, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
def passed(T, w, certs):
    r = subprocess.run([sys.executable, "rd_zone.py", T, w] + certs, cwd=HERE, capture_output=True, text=True)
    return "ZONE THEOREM CHECK PASS" in r.stdout
res = {"producer": "Team A worker rd-area, run 20260923-01 wave 5", "status": "candidate (no independent audit yet)",
       "new_excluded_sets": [], "implied_count_rules": [], "regimes": {}}
checks = [("8.28", "weights/W_T8.28.json", ["certs/T828_lo.json", "certs/T828_mid.json", "certs/T828_hi.json"], "TEAM-A-R03-RD-EMPTY"),
          ("8.8", "weights/W10_T8.8.json", ["certs/T88_a.json", "certs/T88_b.json", "certs/T88_c.json", "certs/T88_d.json"], "TEAM-A-R03-RD-EXT"),
          ("9", "weights/W10_T9.0.json", ["certs/T90_a.json", "certs/T90_b.json", "certs/T90_c.json", "certs/T90_d.json"], "TEAM-A-R03-RD-EXT")]
best = None
for T, w, certs, cid in checks:
    if all(os.path.exists(os.path.join(HERE, c)) for c in certs) and passed(T, w, certs):
        res["new_excluded_sets"].append({"claim": cid, "excluded": f"all unsigned tilts <= {T} deg (theta_max <= {T}), every k, L <= V",
                                         "weight": w, "weight_sha256": hashlib.sha256(open(os.path.join(HERE, w), 'rb').read()).hexdigest(),
                                         "certs": certs})
        best = T
res["theta_max_lower_bound_deg"] = best
res["implied_count_rules"] = ["FC1-uniform (7.45)", "FF1 (3, 1/64 rad, 8.03)", "FF1-i05 (3, 0.5, 8.14)", "FF1-i0 (3, 0, 8.28)",
                              "RP3 C1-C12", "RP4 F1-F13", "O1 C1-C12", "MP6a/b (8.17)", "MP7a/b (7.82)"]
res["regimes"] = {"R-D": "EMPTY (RD-EMPTY)", "R-B": f"theta_max > {best} at every level", "R-C": f"theta_max > {best} at every level (and > 11.18 by C13-AREA-W, a Team-A candidate)",
                  "R-E": f"k >= 5 and theta_max > {best}", "R-A": "unchanged (theta_max > 18.19 by SC1)"}
json.dump(res, open(os.path.join(HERE, "rd_coverage_update.json"), "w"), indent=1)
print("theta_max lower bound (deg):", best)
