"""Mandatory regressions for myR.py (exact, fractions.Fraction).

1. PAIR-WITNESS (master's reflected pair): centre (4556719/3364000, 112277907/33640000),
   frame (21/29, 20/29); partner reflected in x = V/2 (frame (21/29, -20/29));
   r = 3; kappa = 1 on (d, (s+d)/2), 2 on ((s+d)/2, s).
   Expected: exactly one violated atom, the row C_2 full sum, excess 5157563/8400000.
2. The s' witness (core side 12303/12500): all atoms <= 0 (family-C altscale_witness.json).
3. N1 near-miss: exactly four violated atoms with the recorded values and total
   310885575257/2353338951000000.
Replay: /opt/homebrew/bin/python3 regressions.py   (writes regressions.json, prints summary)
"""
import json
import os
from fractions import Fraction as Fr
import myR

HERE = os.path.dirname(os.path.abspath(__file__))
V, s, d = myR.L0, myR.S0, myR.D0
results = {}
ok_all = True


def record(name, ok, info):
    global ok_all
    ok_all = ok_all and ok
    results[name] = {"pass": ok, **info}
    print(("PASS " if ok else "FAIL ") + name)
    for k, v in info.items():
        print("   ", k, ":", v)


# --- 1. PAIR-WITNESS -------------------------------------------------------
z = (Fr(4556719, 3364000), Fr(112277907, 33640000))
u = (Fr(21, 29), Fr(20, 29))
z2 = (V - z[0], z[1])
u2 = (u[0], -u[1])
cut = (s + d) / 2
out = myR.evaluate((z, u), (z2, u2), 3, (d, cut, s))
bad = myR.violated(out)
exp = Fr(5157563, 8400000)
ok = (len(bad) == 1 and bad[0]["name"].startswith("row C2 full sum") and bad[0]["excess"] == exp)
record("PAIR-WITNESS fails exactly the row C2 full sum by 5157563/8400000", ok,
       {"atoms": len(out), "violated": [(b["name"], str(b["excess"])) for b in bad],
        "expected_excess": str(exp)})

# --- 2. s' witness ---------------------------------------------------------
sp = Fr(12303, 12500)
dp = V - 4 * sp
assert dp == Fr(9233, 12500)
q1 = ((Fr(817, 500), Fr(3981, 1000)), (Fr(45, 53), Fr(28, 53)))
q2 = ((Fr(332203, 100000), Fr(667561, 200000)), (Fr(4059, 5741), Fr(4060, 5741)))
out = myR.evaluate(q1, q2, 3, (dp, sp, sp), s=sp, d=dp, L=V)
bad = myR.violated(out)
nonkappa = [t for t in out if not t["name"].startswith("kappa")]
maxsigned = max(t["signed"] for t in nonkappa)
ok = (not bad) and maxsigned == Fr(-189, 90200000)
record("s' witness passes all atoms (max non-kappa signed margin -189/90200000)", ok,
       {"atoms": len(out), "violated": len(bad), "max_nonkappa_signed": str(maxsigned)})
# control: same pair at the official scale must fail
out_off = myR.evaluate(q1, q2, 3, (d, s, s))
bad_off = myR.violated(out_off)
record("control: s' pair at the official scale FAILS (expected 3 violated atoms)", len(bad_off) == 3,
       {"violated": [(b["name"], str(b["excess"])) for b in bad_off],
        "max_excess": str(max(b["excess"] for b in bad_off))})

# --- 3. N1 near-miss -------------------------------------------------------
n1 = ((Fr(817, 500), Fr(3981, 1000)), (Fr(45, 53), Fr(28, 53)))
n2 = ((Fr(64462854031, 19404500000), Fr(16689, 5000)), (Fr(697, 985), Fr(696, 985)))
out = myR.evaluate(n1, n2, 3, (d, s, s))
bad = myR.violated(out)
expected = {
    "col C2 gap Q2": Fr(109723, 4851125000),
    "col C3 full sum": Fr(67403, 2425560000),
    "col C3 gap Q2": Fr(123389419, 3381234125000),
    "row C2 gap Q2": Fr(611393793, 13524936500000),
}
got = {}
for b in bad:
    key = " ".join(b["name"].split()[:4]) if "gap" in b["name"] else " ".join(b["name"].split()[:4])
    # names: 'col C2 full gap Q2 on (...)' -> normalise to family-C's 'col C2 gap Q2'
    parts = b["name"].split()
    if "gap" in parts:
        key = f"{parts[0]} {parts[1]} gap {parts[4]}"
    else:
        key = f"{parts[0]} {parts[1]} {parts[2]} sum"
    got[key] = b["excess"]
total = myR.total_excess(out)
ok = (len(bad) == 4 and got == expected and total == Fr(310885575257, 2353338951000000))
record("N1 fails exactly the four recorded atoms with the recorded values", ok,
       {"violated": {k: str(v) for k, v in got.items()}, "total": str(total),
        "expected_total": "310885575257/2353338951000000"})

# --- E1 control: not in the fifteen-core class (tilt multiset) --------------
# (checked separately in e1_control.py; recorded here only as a pointer)
results["_note"] = ("E1 is not a two-square relaxation input; its tilt multiset is checked in "
                    "e1_control.py. Nothing in this directory excludes E1.")

with open(os.path.join(HERE, "regressions.json"), "w") as f:
    json.dump(results, f, indent=1, default=str)
print("ALL PASS" if ok_all else "SOME FAIL")
