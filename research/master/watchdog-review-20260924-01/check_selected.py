"""Bounded master checks; NOT a geometric certificate or full cut3 replay.

Read immutable Git objects only. Standard library, exact rational arithmetic.
Run from anywhere within this repository; assertions must remain enabled.
"""
from collections import Counter
from fractions import Fraction as F
import hashlib
import json
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[3]
A = "64473d66b6b5ccd0f0995e8fc90182e3c5beded7"


def read(path):
    data = subprocess.check_output(["git", "show", A + ":" + path], cwd=ROOT)
    print("INPUT", hashlib.sha256(data).hexdigest(), path)
    return json.loads(data)


def main():
    if not __debug__:
        raise RuntimeError("Do not use python -O")
    r3, r2 = F(110276394, 2**32), F(54310919, 2**30)
    w = lambda m: (1 + 2*m - m*m)/(1 + m*m)
    assert F(65, 64) < F(21, 20) < F(5479, 5000)
    assert 0 < r3 < r2 and r2*r2 + 2*r2 < 1
    assert w(r3) < F(21, 20) and w(r2) < F(5479, 5000)
    print("CUT CONSTANTS PASS")
    data = read("teams/team-a/runs/20260924-07/c14-cut3/cut3_result.json")
    counts = Counter()
    n = 0
    for orbit, rec in data["orbits"].items():
        counts[orbit] = len(rec["classes"])
        for label, cl in rec["classes"].items():
            assert len(label.split()) == 3
            for level in ("V_singles_only", "C_with_certfile_jobs", "U_all_residual_jobs"):
                m = list(map(F, cl[level]["witness_m"]))
                assert len(m) == 3
                assert all(r3 < x and x*x+2*x < 1 for x in m)
                assert sum(x > r2 for x in m) >= 2
                n += 1
    assert dict(counts) == {
        "L1:moving:111": 8, "L1:moving:120": 48, "L1:moving:185": 72,
        "L2:constant:12": 137, "L2:moving:4": 7, "L2:moving:138": 67}
    assert n == 1017
    print("POINTS STRICTLY INSIDE CUT PASS", n, dict(counts))
    print("NOT CHECKED: open-leaf membership, certified-box avoidance, geometry, class exhaustiveness")

    # Analytic endpoint correction to the audit's unsupported '<=>' wording.
    h = F(1, 100)
    c, s = (1-h*h)/(1+h*h), 2*h/(1+h*h)
    width = c+s
    ell = 1+width-width*width
    v = ell/2
    lo = max((-F(1, 2)-v*c)/s, (-F(1, 2)+v*s)/c)
    hi = min((F(1, 2)-v*c)/s, (F(1, 2)+v*s)/c)
    assert c*c+s*s == 1 and 0 < s < c and width <= F(21, 20)
    assert v > (c-s)/2 and v < width/2
    assert hi-lo == 1
    assert not abs(v) < ell/2
    print("CHORD ENDPOINT COUNTEREXAMPLE PASS", json.dumps({
        "h": str(h), "c": str(c), "s": str(s), "width": str(width),
        "ell": str(ell), "v": str(v), "open_chord_low": str(lo),
        "open_chord_high": str(hi), "length": str(hi-lo)}))
    print("SELECTED MASTER CHECKS PASS")


if __name__ == "__main__":
    main()
