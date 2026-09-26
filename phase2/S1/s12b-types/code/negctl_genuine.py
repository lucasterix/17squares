"""p2-s12b-types negative control (FLOAT falsification test; it can only refute, never prove):
genuine packings must never be excluded by the SLOT certificate.  Sources (read-only, p2-s1-scout):
  data/growth_dir.jsonl   growth minimisers (genuine=True), core chart distance dz <= delta, poses of 2,4,9,13;
  data/typemargins.jsonl  type-margin minimisers (all 17 poses X, side L).
Selected: genuine records with L - U <= dL and dz <= rho (+1e-12).  For each: the poses of the four non-core squares
must lie in kept stage-1 cells, and (labelled by the E1 slot they occupy) in the final bins of their label.
A tampered bin set (every second final bin of label 13 deleted) must be detected on at least one record.
Also E1 itself and 300 random members of the equality family (core exactly E1, a4b parametrisation), spread to side
U + dL (core displacement <= dL <= rho) and as is.
Usage: negctl_genuine.py <tag> <rho> <dL>"""
import sys, os, json
from fractions import Fraction
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "..", "inputs"))
from e1arb import SQ, CORE, U, fl
from combin2 import S, TH0

tag = sys.argv[1]; rho = float(Fraction(sys.argv[2])); dL = float(Fraction(sys.argv[3]))
DATA = os.path.join(HERE, "..", "data")
SCOUT = "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S1/s1-scout/data"
Uf = fl(U)
E = np.array([[fl(SQ[i]["x"]), fl(SQ[i]["y"]), fl(SQ[i]["th"])] for i in range(17)])
RES = {"2": (512, 512), "13": (512, 512), "4": (512, 512), "9": (1024, 1024)}
d = np.load(os.path.join(DATA, "cert_bb_%s.npz" % tag)); L = int(d["maxlev"])
kept_sets = []
for k in range(L + 1):
    c = d["cells%d" % k][(d["st%d" % k] == 1) | (d["st%d" % k] == 3)]
    h = 8192 >> k
    kept_sets.append((h, {(int(a), int(b), int(e)) for a, b, e in zip((c[:, 0] - 32768) // h, (c[:, 2] - 32768) // h, (c[:, 4] + 65536) // h)}))
fb = np.load(os.path.join(DATA, "final_bins_%s.npz" % tag))
bins = {s: {tuple(r) for r in fb["b" + s].tolist()} for s in ("2", "4", "9", "13")}


def rep(th):
    return (th + 1.0) % (np.pi / 2) - 1.0


def in_kept(p):
    X, Y, T = p[0] * S, p[1] * S, rep(p[2]) * S
    for h, st in kept_sets:
        # a pose on a cell boundary may belong to either neighbour: test all adjacent cells
        for dx in (0, -1e-7 * S, 1e-7 * S):
            for dy in (0, -1e-7 * S, 1e-7 * S):
                for dt in (0, -1e-7 * S, 1e-7 * S):
                    if (int((X + dx - 32768) // h), int((Y + dy - 32768) // h), int((T + dt + 65536) // h)) in st:
                        return True
    return False


def in_bins(p, s, B=None):
    B = B or bins
    bxy, bt = RES[s]
    X, Y, T = p[0] * S, p[1] * S, rep(p[2]) * S
    for dx in (0, -1e-7 * S, 1e-7 * S):
        for dy in (0, -1e-7 * S, 1e-7 * S):
            for dt in (0, -1e-7 * S, 1e-7 * S):
                if (int((X + dx) // bxy), int((Y + dy) // bxy), int((T + dt - TH0) // bt)) in B[s]:
                    return True
    return False


recs = []
for l in open(os.path.join(SCOUT, "growth_dir.jsonl")):
    r = json.loads(l)
    if r.get("genuine") and r["L_minus_U"] <= dL and r["dz"] <= rho + 1e-12:
        recs.append(("growth %s d=%g" % (r["face"], r["delta"]), {2: r["noncore"][0], 4: r["noncore"][1], 9: r["noncore"][2], 13: r["noncore"][3]}))
for l in open(os.path.join(SCOUT, "typemargins.jsonl")):
    r = json.loads(l)
    if r.get("X") and r["L_minus_U"] is not None and r["L_minus_U"] <= dL and r["dz"] <= rho + 1e-12:
        X = r["X"]
        recs.append(("typemargin %s d=%g" % (r["target"], r["delta"]), {i: X[i] for i in (2, 4, 9, 13)}))
# equality family (a4b parametrisation), as is and spread to U + dL
rng = np.random.default_rng(20260926)
TB = E[0, 2]; uB = np.array([np.cos(TB), np.sin(TB)]); vB = np.array([-np.sin(TB), np.cos(TB)])
fam = [dict(E=E.copy())]
while len(fam) < 300:
    u13 = rng.uniform(-0.1281, -0.0569); u4 = rng.uniform(u13, -0.0568387); s2 = rng.uniform(0, 0.11)
    P = E.copy()
    P[4, :2] = E[8, :2] - vB + u4 * uB; P[13, :2] = E[3, :2] - vB + u13 * uB; P[2] = [0.5 + s2, 0.5, 0.0]
    P[9] = [1.5 + s2 + rng.uniform(0, 0.08), rng.uniform(0.5, 0.6), rng.uniform(-0.1, 0.1)]
    # float feasibility of the moved squares (support form)
    def sep(pa, pb):
        dx, dy = pb[0] - pa[0], pb[1] - pa[1]
        ca, sa, cb, sb = np.cos(pa[2]), np.sin(pa[2]), np.cos(pb[2]), np.sin(pb[2])
        A = max(abs(ca * dx + sa * dy), abs(-sa * dx + ca * dy)); Bm = max(abs(cb * dx + sb * dy), abs(-sb * dx + cb * dy))
        return max(A, Bm) - 0.5 - (abs(np.cos(pb[2] - pa[2])) + abs(np.sin(pb[2] - pa[2]))) / 2
    def inbox(p):
        e = (abs(np.cos(p[2])) + abs(np.sin(p[2]))) / 2
        return e - 1e-12 <= p[0] <= Uf - e + 1e-12 and e - 1e-12 <= p[1] <= Uf - e + 1e-12
    ok = all(sep(P[i], P[j]) >= -1e-12 for i in (2, 4, 9, 13) for j in range(17) if j != i) and all(inbox(P[i]) for i in (2, 4, 9, 13))
    if ok:
        fam.append(dict(E=P))
lam = (Uf + dL) / Uf
for k, f in enumerate(fam):
    P = f["E"]
    recs.append(("family %d" % k, {i: P[i].tolist() for i in (2, 4, 9, 13)}))
    Q = P.copy(); Q[:, :2] *= lam
    recs.append(("family %d spread" % k, {i: Q[i].tolist() for i in (2, 4, 9, 13)}))
bad_kept = 0; bad_bins = 0; first = []
tam = {s: set(v) for s, v in bins.items()}
tam["13"] = set(sorted(tam["13"])[::2])
det = 0
for name, P in recs:
    for i in (2, 4, 9, 13):
        p = np.array(P[i], float)
        if not in_kept(p):
            bad_kept += 1; first.append((name, i, "kept"))
        if not in_bins(p, str(i)):
            bad_bins += 1; first.append((name, i, "bins"))
    if not in_bins(np.array(P[13], float), "13", tam):
        det += 1
json.dump([[float(v) for v in P[13]] for name, P in recs], open(os.path.join(DATA, "genuine13_%s.json" % tag), "w"))
out = dict(tag=tag, rho=sys.argv[2], dL=sys.argv[3], records=len(recs), bad_kept=bad_kept, bad_bins=bad_bins,
           first_bad=first[:10], tampered_detected=det, status="FLOAT falsification test")
json.dump(out, open(os.path.join(DATA, "negctl_genuine_%s.json" % tag), "w"), indent=1)
print(out)
ok = bad_kept == 0 and bad_bins == 0 and det > 0
print("RESULT", "PASS" if ok else "FAIL")
sys.exit(0 if ok else 1)
