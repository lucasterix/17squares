"""a4b-slot-exact: independent FLOAT cross-check of the D4 tables (numpy; E1 floats from the file's 'float' records).
Also negative control: g = id gives d = 0 and N = 13 (must not pass the tests)."""
import json, numpy as np
D = json.load(open("/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/shared/e1_exact.json"))
U = float(D["U_float"].strip("[]").split()[0])
CORE = [0, 1, 3, 5, 6, 7, 8, 10, 11, 12, 14, 15, 16]
F = {r["i"]: r["float"] for r in D["squares"]}
pose = {i: (float(F[i][0]), float(F[i][1]), float(np.arctan2(float(F[i][3]), float(F[i][2])))) for i in CORE}
def act(g, p):
    rot, refl = g; x, y, a = p
    if refl: x, a = U - x, -a
    for _ in range(rot): x, y, a = U - y, x, a + np.pi / 2
    return x, y, a
def dist(p, q):
    da = (p[2] - q[2] + np.pi / 4) % (np.pi / 2) - np.pi / 4
    return max(abs(p[0] - q[0]), abs(p[1] - q[1]), abs(da))
ok = True
for refl in (0, 1):
    for rot in range(4):
        g = (rot, refl)
        mins = [min(dist(act(g, pose[i]), pose[j]) for j in CORE) for i in CORE]
        d, N = max(mins), sum(m <= 0.1 for m in mins)
        passes = d > 0.99 and N <= 8
        print(g, "d=%.6f N(0.1)=%d %s" % (d, N, "pass" if passes else "FAIL"))
        ok &= passes if g != (0, 0) else (not passes)
print("RESULT", "PASS (identity correctly fails)" if ok else "FAIL"); raise SystemExit(0 if ok else 1)
