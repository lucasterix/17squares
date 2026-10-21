"""xk_witness.py -- positive/negative control with the const-0 si-20 witnesses (xaudit-c14-orbit20-2).

The 8 COUPLED witnesses w20_*_coupled*.json (teams/team-a/runs/20260923-03/c14-orbit20/witness_in/, copies of the
const-0 shard's exact points, produced by other code) must be
  (a) exact points of the ORIGINAL coupled relaxation (strong = [], W14 core boxes) under the auditor's own rows
      (positive control of the kernel's row conventions: pk, tt, tc, ch, typing box), and
  (b) NOT points of the strengthened relaxation used by the certificates (W+ boxes and/or S1 on 12:21 fail),
      as they must be if the certificates covering their tilts are valid.
Usage: python3 xk_witness.py"""
import glob
import json
import os
import sys
from fractions import Fraction as F

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import xk_verify as XV   # noqa: E402

WDIR = os.path.normpath(os.path.join(HERE, "../../20260923-03/c14-orbit20/witness_in"))


def best(node, dn):
    return max(min(node.row(r)[1] for r in rows) for rows in node.options(dn).values())


def evaluate(p, strong):
    m = [F(x) for x in p["m"]]
    job = XV.Job([[1, 1], [2, 2]], p["cells"], p["signs"], [(x, x) for x in m], strong)
    z = [F(x) for x in p["centres_abs"]]
    assert len(z) == job.nv
    inbox = all(a <= x <= b for a, x, b in zip(job.lo0, z, job.hi0))
    outside = sum(1 for a, x, b in zip(job.lo0, z, job.hi0) if not a <= x <= b)
    node = XV.Node(job, z, z)
    worst = None
    for i in range(job.N):
        for side in "LRBT":
            if job.end(i, side) is not None:
                v = best(node, f"pk:{i}:{side}")
                worst = v if worst is None else min(worst, v)
    worst = min(worst, best(node, "tt:0:1"))
    for i in range(job.N):
        for k in job.st.keys:
            worst = min(worst, best(node, f"tc:{i}:{k}"))
    chmin = None
    for ax in "xy":
        for a in job.st.keys:
            for b in job.st.keys:
                if a != b:
                    try:
                        v = node.row(f"ch:{ax}:{a}:{b}")[1]
                    except AssertionError:
                        continue
                    chmin = v if chmin is None else min(chmin, v)
    aa1221 = None
    if "aa" in strong:
        aa1221 = best(node, "aa:12:21")
    return inbox, outside, worst, chmin, aa1221


def main():
    files = sorted(f for f in glob.glob(os.path.join(WDIR, "w20_*.json")) if "decoupled" not in f)
    assert len(files) == 8
    for f in files:
        p = json.load(open(f))
        assert p["coupled"] and p["si"] == 20
        inbox, _, worst, chmin, _ = evaluate(p, [])
        ok_orig = inbox and worst >= 0 and (chmin is None or chmin >= 0)
        inbox2, nout, _, _, aa = evaluate(p, ["wl", "aa"])
        print("%-34s %s %s m=%s  original: in box %s, min best slack %.4e, ch min %.4e -> POINT %s | W+ box coords outside: %d, S1 12:21 best slack %.5f" % (
            os.path.basename(f), p["cells"], p["signs"], [float(F(x)) for x in p["m"]], inbox, float(worst), float(chmin), ok_orig, nout, float(aa)))
        assert ok_orig, "witness is not a point of the original relaxation under the auditor's rows"
        assert (not inbox2) and aa < 0
    print("XK WITNESS PASS (8 coupled const-0 witnesses: points of the original relaxation, excluded by W+ and by S1)")


if __name__ == "__main__":
    main()
