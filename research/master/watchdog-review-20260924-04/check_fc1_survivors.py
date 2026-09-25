"""Offline exact FC1-RANK comparison on 339 pinned cut3 U-level points.

These are angle-space points, not actual packings or full-relaxation witnesses.
The separate open-membership checker binds their summary-level status.
"""
from fractions import Fraction as Q
from pathlib import Path
import hashlib
import json

BASE = Path(__file__).resolve().parent


def main():
    raw = (BASE / "inputs/cut3-result.json").read_bytes()
    provenance = json.loads((BASE / "PROVENANCE.json").read_text())["inputs"]
    pin = next(row for row in provenance if row["local_path"].endswith("/cut3-result.json"))
    if hashlib.sha256(raw).hexdigest() != pin["sha256"]:
        raise ValueError("Wrong point collection")
    data = json.loads(raw)
    lower, upper = Q(461300, 99853), Q(11689, 2500)
    rows = []
    for key, orbit in data["orbits"].items():
        bounds = []
        for name, item in orbit["classes"].items():
            m = [Q(x) for x in item["U_all_residual_jobs"]["witness_m"]]
            if len(m) != 3 or not all(x > 0 and x*x+2*x < 1 for x in m):
                raise ValueError("Angle domain")
            widths = sorted(((1+2*x-x*x)/(1+x*x) for x in m), reverse=True)
            if not (widths[0] > Q(2289, 2000) and widths[1] > Q(5479, 5000)
                    and widths[2] > Q(21, 20) > Q(65, 64)):
                raise ValueError("Separate rank threshold or top-three identification fails")
            # Every near-axis width is <= 1+1/64, so these are the true top
            # three for EVERY allowed completion of the fourteen narrow tilts.
            bound = 2 + sum(1/w for w in widths)
            if not bound < lower < upper:
                raise ValueError("FC1 may reject a point in the unresolved L interval")
            bounds.append(bound)
        rows.append(dict(orbit=key, points=len(bounds), points_rejected_at_V=0,
                         points_rejected_for_any_L_above_accepted_lower_bound=0,
                         largest_FC1_lower_bound=str(max(bounds)),
                         minimum_margin_below_accepted_lower_bound=str(lower-max(bounds))))
    if sum(r["points"] for r in rows) != 339:
        raise ValueError("Wrong collection size")
    print(json.dumps(dict(status="FC1_FIXED_COLLECTION_NO_GAIN", points=339,
                          L_interval="(461300/99853,11689/2500]",
                          separate_rank_conditions_pass=True,
                          actual_packing_feasibility_asserted=False,
                          new_class_exclusion_asserted=False, orbits=rows),
                     indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
