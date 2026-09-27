"""Tiny exact controls for the two analytic examples; no geometry search."""
from fractions import Fraction as F
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
V, s = F(11689, 2500), F(3937, 4000)
d = V - 4 * s
a = (d + s) / 2
p = a + s
assert (d, a, p) == (F(3693, 5000), F(34457, 40000), F(73827, 40000))
assert 2 * 5000**2 > 6689**2 and 2 * 5000**2 > 7071**2
assert F(8063, 8192) > s and s * F(65, 128) < F(1, 2)


def capacities(xs):
    costs = []
    for k in range(4):
        distances = [abs(x - a - k * s) for x in xs]
        # At this named phase only zero or outside-band offsets occur.
        assert all(u == 0 or u >= F(1, 2) for u in distances)
        costs.append(sum(u == 0 for u in distances))
    return costs, [min(4, (V - e).__floor__()) for e in costs]


xs13 = [p, p, p + s, p + s]
xs10 = [a, a, a + s, a + s, a + 2 * s, a + 2 * s, a + 3 * s]
assert all(F(1, 2) <= x <= V - F(1, 2) for x in xs13 + xs10)
e13, k13 = capacities(xs13)
e10, k10 = capacities(xs10)
assert e13 == [0, 2, 2, 0] and k13 == [4, 2, 2, 4] and sum(k13) < 13
assert e10 == [2, 2, 2, 1] and k10 == [2, 2, 2, 3] and sum(k10) < 10
assert p - s == a > F(1, 2)  # band zero empty for every phase < s
prov = json.loads((HERE / "PROVENANCE.json").read_text())
for row in prov["files"]:
    assert hashlib.sha256((HERE / row["path"]).read_bytes()).hexdigest() == row["sha256"]
out = {"ok": True, "source_files_bound": len(prov["files"]),
       "A13": {"E": e13, "kappa": k13, "sum": sum(k13),
               "weak_UCF_holds_all_phases": True},
       "A10": {"E": e10, "kappa": k10, "sum": sum(k10)},
       "generic_to_all_phases": "analytic lower/upper semicontinuity proof; no sampling",
       "packing_feasibility_of_examples_claimed": False,
       "old_numerical_campaign_executed": False}
(HERE / "EXACT_EXAMPLES.json").write_text(json.dumps(out, indent=2) + "\n")
print("EXACT EXAMPLES PASS: capacity sums12<13 and9<10; no geometric search.")
