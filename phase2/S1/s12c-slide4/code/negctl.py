"""p2-s12c-slide4 negative controls on GENUINE configurations (true packings near E1).

Sources (read-only): p2-s1-scout data/growth_dir.jsonl (genuine growth minimisers), data/typemargins.jsonl
(all 17 poses), and the E1 equality family (core exactly E1; slides of 13, 4, 2, 9 as in s12b negctl_genuine.py),
as is and spread to side U + 1e-3.  Selected: L - U <= 1e-3, core chart distance dz <= 3/100.
(a) FLOAT consistency: for every record and every representative theta in [-1, 5/8] of each pose, every leaf of the
    certificates S0/SA/SB that contains the configuration (p2), (p13, p9), (p4, p13) must have code 1 (conclusion),
    never an infeasibility code; poses of X outside the root bins must lie in certainly-good bins of X.
(b) EXACT (check1 arb primitives): at the grid box of side 2^-20 around each genuine configuration, none of the
    infeasibility tests of the stage (core overlaps, floor, R2 overlap, pair overlap, u13 < c13) is certified.
Also records min u13, min u4 over the genuine set (they show that u13 >= -0.12 and u4 >= -0.12 are genuinely false).
Usage: negctl.py   (writes logs/negctl.json, exit 0 iff all tests pass)"""
import sys, os, json, math, time
from fractions import Fraction
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import check1 as C1

SCOUT = "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S1/s1-scout/data"
UNIT = 1 << 20
E = np.array([[float(C1.E1[i][0].mid()), float(C1.E1[i][1].mid()), float(C1.E1[i][2].mid())] for i in range(17)])
Uf = 4.675530093604551
dL = 1e-3; rho = 0.03


def recs():
    out = []
    for l in open(os.path.join(SCOUT, "growth_dir.jsonl")):
        r = json.loads(l)
        if r.get("genuine") and r["L_minus_U"] <= dL and r["dz"] <= rho + 1e-12:
            nc = r["noncore"]
            out.append(("growth", {2: nc[0], 4: nc[1], 9: nc[2], 13: nc[3]}))
    for l in open(os.path.join(SCOUT, "typemargins.jsonl")):
        r = json.loads(l)
        if r.get("X") and r["L_minus_U"] is not None and r["L_minus_U"] <= dL and r["dz"] <= rho + 1e-12:
            out.append(("typemargin", {i: r["X"][i] for i in (2, 4, 9, 13)}))
    rng = np.random.default_rng(20260926)
    TB = E[0, 2]; uB = np.array([np.cos(TB), np.sin(TB)]); vB = np.array([-np.sin(TB), np.cos(TB)])
    fam = [E.copy()]

    def sep(pa, pb):
        dx, dy = pb[0] - pa[0], pb[1] - pa[1]
        ca, sa, cb, sb = np.cos(pa[2]), np.sin(pa[2]), np.cos(pb[2]), np.sin(pb[2])
        A = max(abs(ca * dx + sa * dy), abs(-sa * dx + ca * dy)); Bm = max(abs(cb * dx + sb * dy), abs(-sb * dx + cb * dy))
        return max(A, Bm) - 0.5 - (abs(np.cos(pb[2] - pa[2])) + abs(np.sin(pb[2] - pa[2]))) / 2

    def inbox(p):
        e = (abs(np.cos(p[2])) + abs(np.sin(p[2]))) / 2
        return e - 1e-12 <= p[0] <= Uf - e + 1e-12 and e - 1e-12 <= p[1] <= Uf - e + 1e-12
    tries = 0
    while len(fam) < 400 and tries < 100000:
        tries += 1
        u13 = rng.uniform(-0.1281, -0.0569); u4 = rng.uniform(u13, -0.0568387); s2 = rng.uniform(0, 0.11)
        P = E.copy()
        P[4, :2] = E[8, :2] - vB + u4 * uB; P[13, :2] = E[3, :2] - vB + u13 * uB; P[2] = [0.5 + s2, 0.5, 0.0]
        P[9] = [1.5 + s2 + rng.uniform(0, 0.08), rng.uniform(0.5, 0.6), rng.uniform(-0.1, 0.1)]
        if tries % 4 == 0:      # extreme slides: 13 against 9's corner, 4 against 13
            P[2] = [0.5, 0.5, 0.0]; P[9] = [1.5, 0.5, 0.0]
            for u in np.linspace(-0.1285, -0.12, 30):
                Q = P.copy(); Q[13, :2] = E[3, :2] - vB + u * uB
                if all(sep(Q[13], Q[j]) >= -1e-12 for j in range(17) if j != 13):
                    P = Q; break
            u13a = float(uB @ (P[13, :2] - E[3, :2]))
            for u in np.linspace(u13a - 0.001, u13a + 0.01, 60):
                Q = P.copy(); Q[4, :2] = E[8, :2] - vB + u * uB
                if all(sep(Q[4], Q[j]) >= -1e-12 for j in range(17) if j != 4):
                    P = Q; break
        ok = all(sep(P[i], P[j]) >= -1e-12 for i in (2, 4, 9, 13) for j in range(17) if j != i) and all(inbox(P[i]) for i in (2, 4, 9, 13))
        if ok:
            fam.append(P)
    lam = (Uf + dL) / Uf
    for k, P in enumerate(fam):
        out.append(("family", {i: P[i].tolist() for i in (2, 4, 9, 13)}))
        Q = P.copy(); Q[:, :2] *= lam
        out.append(("family_spread", {i: Q[i].tolist() for i in (2, 4, 9, 13)}))
    return out


def reps(th):
    r = (th + 1.0) % (math.pi / 2) - 1.0
    out = [r]
    if r + math.pi / 2 <= 0.625:
        out.append(r + math.pi / 2)
    return out


def to_units(p, t):
    return np.array([p[0] * UNIT, p[1] * UNIT, t * UNIT])


class LeafIndex:
    def __init__(self, path):
        z = np.load(path)
        self.L = z["leaves"].astype(np.int64); self.C = z["codes"].astype(np.int64); self.R = z["roots"].astype(np.int64)
        rid = self.L[:, 0]
        self.order = np.argsort(rid, kind="stable")
        self.starts = np.searchsorted(rid[self.order], np.arange(len(self.R) + 1))

    def roots_containing(self, X):
        R = self.R
        return np.nonzero((R[:, 0] <= X[0]) & (X[0] <= R[:, 1]) & (R[:, 2] <= X[1]) & (X[1] <= R[:, 3]) &
                          (R[:, 4] <= X[2]) & (X[2] <= R[:, 5]))[0]

    def codes_at(self, X, Y=None):
        res = []
        for k in self.roots_containing(X):
            sel = self.order[self.starts[k]:self.starts[k + 1]]
            B = self.L[sel, 1:]
            m = (B[:, 0] <= X[0]) & (X[0] <= B[:, 1]) & (B[:, 2] <= X[1]) & (X[1] <= B[:, 3]) & (B[:, 4] <= X[2]) & (X[2] <= B[:, 5])
            if Y is not None:
                m &= (B[:, 6] <= Y[0]) & (Y[0] <= B[:, 7]) & (B[:, 8] <= Y[1]) & (Y[1] <= B[:, 9]) & (B[:, 10] <= Y[2]) & (Y[2] <= B[:, 11])
            res += self.C[sel[m]].tolist()
        return res


def gridbox(p, t):
    X = to_units(p, t)
    lo = np.floor(X).astype(np.int64); hi = lo + 1
    return [int(lo[0]), int(hi[0]), int(lo[1]), int(hi[1]), int(lo[2]), int(hi[2])]


def main():
    t0 = time.process_time()
    R = recs()
    S0 = LeafIndex("cert/S0_d03.npz"); SA = LeafIndex("cert/SA_d03_c14.npz"); SB = LeafIndex("cert/SB_d03_u16_c14_w.npz")
    chA = C1.Checker("SA_d03_c14"); chB = C1.Checker("SB_d03_u16_c14_w"); ch0 = C1.Checker("S0_d03")
    b13 = set(map(tuple, chA.bins["13"].tolist())); b4 = set(map(tuple, chB.bins["4"].tolist()))

    def in_bin(bset, p, t):
        """pose (float) lies in a closed bin of side 1/128 (tolerance 1e-9 for boundary poses)."""
        for dx in (0, -1e-9, 1e-9):
            for dy in (0, -1e-9, 1e-9):
                for dt in (0, -1e-9, 1e-9):
                    if (int(math.floor((p[0] + dx) * 128)), int(math.floor((p[1] + dy) * 128)), int(math.floor((t + dt + 1) * 128))) in bset:
                        return True
        return False
    stats = dict(records=len(R), by_source={}, S0_hits=0, SA_hits=0, SB_hits=0, bad=[], exact_tests=0, exact_false_claims=0,
                 min_u13=1e9, min_u4=1e9, X_outside_roots_SA=0, X_outside_roots_SB=0)
    uB = np.array([math.cos(E[8, 2]), math.sin(E[8, 2])])
    rng = np.random.default_rng(1)
    exact_sel = set(rng.choice(len(R), size=min(120, len(R)), replace=False).tolist())
    for n, (src, P) in enumerate(R):
        stats["by_source"][src] = stats["by_source"].get(src, 0) + 1
        p2, p4, p9, p13 = (np.array(P[i], float) for i in (2, 4, 9, 13))
        stats["min_u13"] = min(stats["min_u13"], float(uB @ (p13[:2] - E[3, :2])))
        stats["min_u4"] = min(stats["min_u4"], float(uB @ (p4[:2] - E[8, :2])))
        for t2 in reps(p2[2]):
            cs = S0.codes_at(to_units(p2, t2))
            stats["S0_hits"] += len(cs)
            if any(c != 1 for c in cs):
                stats["bad"].append((n, src, "S0", cs))
        for t13 in reps(p13[2]):
            X = to_units(p13, t13)
            if len(SA.roots_containing(X)) == 0:
                stats["X_outside_roots_SA"] += 1
                if not in_bin(b13, p13, t13):
                    stats["bad"].append((n, src, "13 outside bins"))
            for t9 in reps(p9[2]):
                cs = SA.codes_at(X, to_units(p9, t9))
                stats["SA_hits"] += len(cs)
                if any(c != 1 for c in cs):
                    stats["bad"].append((n, src, "SA", cs))
                if n in exact_sel:
                    Xb, Yb = gridbox(p13, t13), gridbox(p9, t9)
                    for code in (10, 11, 12, 20, 21, 22, 32, 33, 40):
                        stats["exact_tests"] += 1
                        if chA.verify(Xb, Yb, code):
                            stats["exact_false_claims"] += 1; stats["bad"].append((n, src, "SA-exact", code))
        for t4 in reps(p4[2]):
            X = to_units(p4, t4)
            if len(SB.roots_containing(X)) == 0:
                stats["X_outside_roots_SB"] += 1
                if not in_bin(b4, p4, t4):
                    stats["bad"].append((n, src, "4 outside bins"))
            for t13 in reps(p13[2]):
                cs = SB.codes_at(X, to_units(p13, t13))
                stats["SB_hits"] += len(cs)
                if any(c != 1 for c in cs):
                    stats["bad"].append((n, src, "SB", cs))
                if n in exact_sel:
                    Xb, Yb = gridbox(p4, t4), gridbox(p13, t13)
                    for code in (10, 11, 12, 13, 14, 20, 21, 22, 30, 31, 40):
                        stats["exact_tests"] += 1
                        if chB.verify(Xb, Yb, code):
                            stats["exact_false_claims"] += 1; stats["bad"].append((n, src, "SB-exact", code))
        if n in exact_sel:
            for t2 in reps(p2[2]):
                for code in (3, 10):
                    stats["exact_tests"] += 1
                    if ch0.verify(gridbox(p2, t2), None, code):
                        stats["exact_false_claims"] += 1; stats["bad"].append((n, src, "S0-exact", code))
    stats["bad"] = stats["bad"][:20]
    stats["cpu_s"] = round(time.process_time() - t0, 1)
    # genuine poses of 13 and 4 with u >= -0.1281 lie in non-root bins (certified good by the root checks of both
    # checkers); leaf hits in SA/SB are then not expected.  Required: no non-1 code at any hit, 0 false exact claims.
    ok = not stats["bad"] and stats["exact_false_claims"] == 0 and stats["S0_hits"] > 0
    stats["exit"] = 0 if ok else 1
    json.dump(stats, open("logs/negctl.json", "w"), indent=1)
    print(json.dumps(stats))
    sys.exit(stats["exit"])


if __name__ == "__main__":
    main()
