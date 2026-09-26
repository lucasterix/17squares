"""p2-s12b-types (impl A2 = impl A primitives + adaptive subdivision of the core rho-box in the discard test,
env CDEPTH, default 3; the proximity pre-filter only skips core squares whose centre is >= 1.6 away in x or y, for
which overlap can never be certified anyway): STRUT-13 margin refinement on the certified final bins of square 13 (stage 5b).

The final bins of label 13 are certified by both SLOT checkers (stage 4 recomputes them and compares with the
certificate).  This script re-proves the STRUT hypothesis tan(|phi_13|/2) <= 1/2 - |beta_13| on every final bin, but
refines bins whose slack is < TAU: a bin is split into 8 dyadic children (halving x, y, theta) up to depth MAXD; a
child is discarded if square 13 with its pose in the child certainly overlaps some core square (for all core poses in
the rho boxes) or certainly leaves the container; otherwise its own slack is used.  The reported minimum slack is the
minimum over all unrefined bins and all non-discarded leaves.  Soundness: every pose of square 13 lies in a final bin,
hence in a non-discarded leaf of its refinement tree (discarded children contain no feasible pose).
Two implementations (same logic, the geometric primitives of the respective SLOT checker):
  --impl A : primitives of check_slotA.py (python-flint arb; support-form certain-overlap test; first-order STRUT
             enclosure of checker A);
  --impl B : primitives of check_slotB.py (arb natural interval extension, vertex-form overlap with 6-D bisection;
             STRUT slack by natural interval extension).
Usage: refine_strut13.py --impl A|B <tag> <rho> <dL> [TAU] [MAXD]      (run in the data directory)"""
import sys, os, time, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
impl = sys.argv[sys.argv.index("--impl") + 1]
args = [a for a in sys.argv[1:] if a not in ("--impl", impl)]
tag, rho_s, dL_s = args[0], args[1], args[2]
TAU = float(args[3]) if len(args) > 3 else 0.02
MAXD = int(args[4]) if len(args) > 4 else 3
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "..", "inputs"))
t00 = time.time()
fin = np.load("cert_slot_%s.npz" % tag)["final_13"]          # certified final bins of 13 (both checkers)
if os.environ.get("TAMPER13_BIN"):   # negative control only: append one bin (i,j,k) of square 13
    fin = np.vstack([fin, np.array([[int(v) for v in os.environ["TAMPER13_BIN"].split(",")]], dtype=fin.dtype)])
from flint import arb, fmpq

if impl in ("A", "A2"):
    sys.argv = ["check_slotA.py", "cert_bb_%s.npz" % tag, "cert_slot_%s.npz" % tag, rho_s, dL_s]
    import check_slotA as M
    S = M.S; PI = M.PI; RHO = M.RHO; HALF = M.HALF
    TB = M.SQ[0]["th"]; CH = M.CD[3]; CK = M.CD[12]
    P = (CK.x + (-CK.c - CK.s) / 2, CK.y + (-CK.s + CK.c) / 2)
    rP = RHO * (1 + M.SQ2H)

    def slack(cell):
        xc, hx, yc, hy, t2, ht = M.cell_parts(cell)
        thc = M.ex(t2, 2 * S)
        k = round(float((TB - thc).mid()) / (float(PI.mid()) / 2))
        thS = thc + k * PI / 2
        phiub = abs(thS - CH.th) + arb(ht) + RHO
        if not (phiub < PI / 4):
            return None
        uS = (thS.cos(), thS.sin())
        dx = P[0] - xc; dy = P[1] - yc
        rx = arb(hx) + rP; ry = arb(hy) + rP
        Dn = ((abs(dx) + rx) ** 2 + (abs(dy) + ry) ** 2).sqrt()
        bc = uS[0] * dx + uS[1] * dy
        eb = abs(uS[0]) * rx + abs(uS[1]) * ry + arb(ht) * Dn
        sl = HALF - (abs(bc) + eb) - (phiub / 2).tan()
        return float(sl.mid() - sl.rad())

    CDEPTH = int(os.environ.get("CDEPTH", "3"))

    def core_overlap_sub(cell, i, ox, oy, ot, rq, rt):
        """support-form certain overlap: all poses in cell vs all poses of core square i with centre in
        (x_i+ox, y_i+oy) +- rq and angle th_i + ot +- rt (ox, oy, ot, rq, rt: fmpq)."""
        xc, hx, yc, hy, t2, ht = M.cell_parts(cell)
        C = M.CD[i]
        rx = arb(hx + rq); ry = arb(hy + rq); hta = arb(ht); rta = arb(rt)
        dx = xc - (C.x + ox); dy = yc - (C.y + oy)
        Dn = ((abs(dx) + rx) ** 2 + (abs(dy) + ry) ** 2).sqrt()
        if Dn < 1:
            return True
        th = C.th + ot
        c, s_ = th.cos(), th.sin()
        AC = (abs(c * dx + s_ * dy) + abs(c) * rx + abs(s_) * ry).max(abs(c * dy - s_ * dx) + abs(s_) * rx + abs(c) * ry) + rta * Dn
        cq, sq = M.cs(t2)
        AQ = (abs(cq * dx + sq * dy) + abs(cq) * rx + abs(sq) * ry).max(abs(cq * dy - sq * dx) + abs(sq) * rx + abs(cq) * ry) + hta * Dn
        cph = cq * c + sq * s_; sph = sq * c - cq * s_
        wl = (abs(cph) + abs(sph)) / 2 - M.SQ2H * (hta + rta)
        return bool((AC.max(AQ) - M.HALF - wl) < 0)

    def core_rec(cell, i, ox, oy, ot, rq, d):
        if core_overlap_sub(cell, i, ox, oy, ot, rq, rq):
            return True
        if d >= CDEPTH:
            return False
        h = rq / 2
        return all(core_rec(cell, i, ox + a * h, oy + b * h, ot + e * h, h, d + 1)
                   for a in (-1, 1) for b in (-1, 1) for e in (-1, 1))

    RQ = fmpq(*[int(v) for v in rho_s.split("/")])
    Z = fmpq(0)

    def discarded(cell):
        if M.container_out(cell):
            return True
        xc = float(M.cell_parts(cell)[0].mid()); yc = float(M.cell_parts(cell)[2].mid())
        near = [i for i in M.CD if abs(xc - float(M.CD[i].x.mid())) < 1.6 and abs(yc - float(M.CD[i].y.mid())) < 1.6]
        return any(core_rec(cell, i, Z, Z, Z, RQ, 0) for i in near)
else:
    sys.argv = ["check_slotB.py", tag, rho_s, dL_s]
    import check_slotB as M
    S = M.SU; PI = M.PI; HALF = M.HALF
    TB = M.E[0][2]

    def slack(cell):
        qb = M.cellbox(cell)
        Qx, Qy, Qt = (M.B(*v) for v in qb)
        kk = round((float(TB.mid()) - float(Qt.mid())) / (np.pi / 2))
        thS = Qt + kk * PI / 2
        phi = abs(thS - M.B(*M.COREBOX[3][2]))
        Kx, Ky, Kt = (M.B(*v) for v in M.COREBOX[12])
        cK, sK = Kt.cos(), Kt.sin()
        Px = Kx + (-cK - sK) / 2; Py = Ky + (-sK + cK) / 2
        beta = thS.cos() * (Px - Qx) + thS.sin() * (Py - Qy)
        sl = HALF - abs(beta) - (phi / 2).tan()
        if not (phi < PI / 4):
            return None
        return float(sl.mid() - sl.rad())

    def discarded(cell):
        if M.container_out(cell):
            return True
        cb = M.cellbox(cell)
        return any(M.overlap_sub(cb, M.COREBOX[i]) for i in M.CORE)


def children(c):
    x0, x1, y0, y1, t0, t1 = (int(v) for v in c)
    xm, ym, tm = (x0 + x1) // 2, (y0 + y1) // 2, (t0 + t1) // 2
    return [(a, b, cc, d, e, f) for (a, b) in ((x0, xm), (xm, x1)) for (cc, d) in ((y0, ym), (ym, y1)) for (e, f) in ((t0, tm), (tm, t1))]


stats = dict(bins=0, refined=0, leaves=0, discarded=0, failed=0)


def refine(cell, depth):
    s = slack(cell)
    if s is not None and s >= TAU:
        stats["leaves"] += 1
        return s
    if depth > 0 and discarded(cell):
        stats["discarded"] += 1
        return float("inf")
    if depth >= MAXD:
        stats["leaves"] += 1
        if s is None or s < 0:
            stats["failed"] += 1
            return -1.0 if s is None else s
        return s
    return min(refine(ch, depth + 1) for ch in children(cell))


if os.environ.get("GENUINE13"):   # negative control: the MAXD-level child containing a genuine pose of 13 must not be discarded
    import math
    poses = json.load(open(os.environ["GENUINE13"])); nd = 0
    for x, y, th in poses:
        t = ((th + 1.0) % (math.pi / 2) - 1.0)
        h = 512 >> MAXD
        X, Y, T = int(x * 65536 // h) * h, int(y * 65536 // h) * h, int(t * 65536 // h) * h
        if discarded((X, X + h, Y, Y + h, T, T + h)):
            nd += 1; print("GENUINE POSE DISCARDED", x, y, th)
    print({"impl": impl, "genuine13": len(poses), "discarded": nd})
    sys.exit(1 if nd else 0)


RES = 512
boxes = [(int(i) * RES, (int(i) + 1) * RES, int(j) * RES, (int(j) + 1) * RES, int(k) * RES - 65536, (int(k) + 1) * RES - 65536) for i, j, k in fin.tolist()]
mins = []; unref = None
for b in boxes:
    stats["bins"] += 1
    s = slack(b)
    if s is not None and s >= TAU:
        unref = s if unref is None else min(unref, s)
        mins.append(s)
        continue
    stats["refined"] += 1
    mins.append(refine(b, 0))
out = dict(impl=impl, tag=tag, rho=rho_s, dL=dL_s, TAU=TAU, MAXD=MAXD, **stats, min_slack_unrefined_bins=unref,
           min_slack_after_refinement=min(mins), PASS=(stats["failed"] == 0 and min(mins) >= 0), seconds=round(time.time() - t00, 1))
json.dump(out, open("refine_strut13_%s_%s%s.json" % (impl, tag, "_TAMPER13" if os.environ.get("TAMPER13_BIN") else ""), "w"), indent=1)
print(out)
print("RESULT", "PASS" if out["PASS"] else "FAIL")
sys.exit(0 if out["PASS"] else 1)
