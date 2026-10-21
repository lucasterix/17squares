"""E1 negative control, targeted and certified (exact rationals; no kernel routine is used for any
decision here except in the final CLI run of the kernel under test).

Input: E1 = archive/legacy_workspace/candidate_data.json (17 squares at L = U, 60-digit decimals read
as exact rationals).  Shifted certificate controls/E1_shift_L76604.txt at L'' = 19151/4096 > U.
Step 1: scale the E1 centres by lambda = L''/U (Theorem W's dilation), take the rational slope
m = sin/cos of each square (normalised to |m| <= 1), check EXACTLY that each resulting closed unit
square lies in [0,L'']^2 and compute its exact weight.  Any square with weight < W0 is a certified
counterexample to (a) for the shifted certificate.
Step 2: map that placement into the kernel's fundamental domain (Lemma R), recheck its weight, find
the top task(s) containing it, and run the kernel there: it MUST NOT report CLOSED."""
import json, os, subprocess, sys
from fractions import Fraction as F
HERE = os.path.dirname(os.path.abspath(__file__)); KDIR = os.path.dirname(HERE)
ROOT = os.path.abspath(os.path.join(KDIR, "..", "..", "..", "..", ".."))
E1 = os.path.join(ROOT, "archive", "legacy_workspace", "candidate_data.json")
CERT = os.path.join(KDIR, "controls", "E1_shift_L76604.txt")

def load_cert(path):
    t = [int(v) for v in open(path).read().split()]
    K, Lint, W0, n = t[:4]
    return K, Lint, W0, [(F(t[4+3*i], 2**K), F(t[5+3*i], 2**K), t[6+3*i]) for i in range(n)]

def inside(px, py, cx, cy, m):          # any real slope m (cos > 0): |d.(1,m)|, |d.(-m,1)| <= n/2
    dx, dy = px - cx, py - cy
    n2 = 1 + m * m
    return 4 * (dx + m * dy) ** 2 <= n2 and 4 * (dy - m * dx) ** 2 <= n2

def admissible(cx, cy, m, L):          # half-extent (1+|m|)/(2n) on both axes
    h = (1 + abs(m)) ** 2
    return all(v >= 0 and 4 * v * v * (1 + m * m) >= h for v in (cx, cy, L - cx, L - cy))

def main():
    K, Lint, W0, pts = load_cert(CERT)
    L2 = F(Lint, 2 ** K)
    d = json.load(open(E1))
    U = F(d["L"])
    lam = L2 / U
    rows = []
    for s in d["squares"]:
        cx, cy = lam * F(s["x"]), lam * F(s["y"])
        co, si = F(s["cos"]), F(s["sin"])
        m = si / co if co != 0 else None
        if m is None or abs(m) > 1:
            m = -co / si                   # rotate by -pi/2: same square
        adm = admissible(cx, cy, m, L2)
        wt = sum(w for (px, py, w) in pts if inside(px, py, cx, cy, m))
        rows.append((wt, s["i"], cx, cy, m, adm))
    print("E1 squares scaled to L'' (weight/W0, admissible):",
          " ".join("%d:%.4f%s" % (i, wt / W0, "" if adm else "(!)") for (wt, i, cx, cy, m, adm) in rows))
    good = [r for r in rows if r[5] and r[0] < W0]
    assert good, "no certified E1 witness"
    sys.path.insert(0, KDIR)
    import wp_indep as W
    W.setup(K, Lint, W0, [], {})
    S, T = W._G["S"], W._G["T"]
    ok = True
    for (wt, i, cx, cy, m, adm) in sorted(good, key=lambda r: r[1]):
        # reduce to the fundamental domain (Lemma R) and re-evaluate exactly
        if cx > L2 / 2: cx, m = L2 - cx, -m
        if cy > L2 / 2: cy, m = L2 - cy, -m
        if m < 0: cx, cy, m = cy, cx, -m
        wt2 = sum(w for (px, py, w) in pts if inside(px, py, cx, cy, m))
        assert admissible(cx, cy, m, L2) and wt2 == wt and 0 <= m <= 1
        X, Y, M = cx * 2 ** S, cy * 2 ** S, m * 2 ** T
        tasks = [t for t in range(W.n_top_tasks({})) if (lambda b: b[0] <= X <= b[1] and b[2] <= Y <= b[3]
                 and b[4] <= M <= b[5])(W.top_box(t))]
        print("certified counterexample to (a): E1 square %d, weight %d < W0 (%.6f W0); reduced "
              "cx=%.9f cy=%.9f m=%.9f; top tasks %s" % (i, wt, wt / W0, cx, cy, m, tasks))
        for t in tasks:
            out = os.path.join(KDIR, "out", "E1_targeted_task%d.json" % t)
            r = subprocess.run([sys.executable, os.path.join(KDIR, "wp_indep.py"), "run", CERT, "--tasks",
                                str(t), str(t), "--out", out, "--procs", "1"], capture_output=True, text=True)
            res = json.load(open(out))
            st = res["per_task"][0][1]
            print("   kernel on task %d: %s" % (t, st))
            ok = ok and r.returncode == 1 and st != "CLOSED"
    print("E1-TARGETED-CONTROL", "PASS" if ok else "FAIL")
    return 0 if ok else 1

if __name__ == "__main__":
    sys.exit(main())
