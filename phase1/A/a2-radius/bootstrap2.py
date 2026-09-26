"""(3b) TWO-SIDED per-coordinate bootstrap with SIGNED Hessian box bounds (chart B', 32 classes = 128 raw branches).

CLAIM(delta_max, eps): every (z, dL) solving the 47 rows of any raw branch with 0 < |z|_inf = delta <= delta_max
(<= r_cap) has dL > eps delta.

Invariant: z_j / delta in [-BM_j, BP_j] (BP, BM >= 0 on the grid 2^-40; start 1).  Suppose dL <= eps delta.  For a
certificate (j, sigma, lam >= 0) with e = A^T lam + sigma e_j (exact in K; enclosure [elo_k, ehi_k]):
   0 <= sum_p lam_p (g_p(z) + aL_p dL) = -sigma z_j + e.z + lam.R(z) + s_L dL,
   e_k z_k / delta <= max(ehi_k BP_k, elo_k BP_k, -ehi_k BM_k, -elo_k BM_k)          (bilinear: corners)
   R_p(z) <= (delta^2/2) Q_p,  Q_p = sum_a max(Hhi_aa,0) m_a^2 + 2 sum_{a<b} max_{h in {Hlo,Hhi}, c in corners} h c,
   m_a = max(BP_a, BM_a), corners of z_a z_b / delta^2: BP_a BP_b, BM_a BM_b, -BP_a BM_b, -BM_a BP_b,
with [Hlo, Hhi] rational enclosures of the Hessian entries over the box (min/max over the raw branches of the class).
Hence sigma z_j/delta <= eps s_L + sum_k (...) + (delta/2) lam.Q =: v.  sigma = +1 updates BP_j := min(BP_j, max(0,
ceil v)), sigma = -1 updates BM_j.  Every term is nondecreasing in delta and in the box (the box always contains 0,
so Q >= 0), hence the replay at delta_max dominates every smaller delta.  Success: max(BP, BM) < 1.
Usage: bootstrap2.py hess <r_num> <r_den>                          -> hess_signed_<r>.json
       bootstrap2.py scan <r_num> <r_den> <eps_num> <eps_den> <classes|all> <d_num> <d_den>
       bootstrap2.py cert <r_num> <r_den> <eps_num> <eps_den> <d_num> <d_den> [classes]
"""
import sys, json, time, math, os
import numpy as np
from fractions import Fraction
from scipy.optimize import linprog
from a2common import *

SB, SW, SL, SE = 40, 48, 64, 64
n = NV


def make_signed(r):
    specs = sorted(SPEC.values(), key=CH.spec_str)
    out = dict(chart=CHART, r_cap=fstr(r), description="signed rational enclosures [lo, hi] (grid 2^-48, outward) of every "
               "Hessian entry of every chart-B' row over |z|_inf <= r_cap (arb, a2common.row_hess_arb)", rows={})
    for sp_ in specs:
        H = row_hess_arb(sp_, r)
        out["rows"][CH.spec_str(sp_)] = [[vname(a), vname(b), fstr(q_low(v, SW)), fstr(q_up(v, SW))] for (a, b), v in
                                         sorted(H.items(), key=lambda kv: (vkey(kv[0][0]), vkey(kv[0][1])))]
    fn = "hess_signed_%d_%d.json" % (r.numerator, r.denominator)
    blob = json.dumps(out, indent=0).encode()
    open(fn, "wb").write(blob)
    print("%s: %d rows, sha256 %s" % (fn, len(out["rows"]), hashlib.sha256(blob).hexdigest()))


def class_signed(C, HS):
    """per position: dict (ia, ib) -> (lo, hi) Fractions, min/max over the member branches"""
    out = []
    for p in range(len(C["rep"])):
        ent = {}
        for al in C["aligned"]:
            for va, vb, lo, hi in HS["rows"][al[p]]:
                ia, ib = VNAME[va], VNAME[vb]
                key = (min(ia, ib), max(ia, ib))
                lo, hi = Fraction(lo), Fraction(hi)
                if key in ent:
                    ent[key] = (min(ent[key][0], lo), max(ent[key][1], hi))
                else:
                    ent[key] = (lo, hi)
        out.append(ent)
    return out


def Qfloat(SBf, bp, bm):
    m = np.maximum(bp, bm)
    Q = np.zeros(len(SBf))
    for p, ent in enumerate(SBf):
        q = 0.0
        for (a, b), (lo, hi) in ent:
            if a == b:
                q += max(hi, 0.0) * m[a] ** 2
            else:
                c = (bp[a] * bp[b], bm[a] * bm[b], -bp[a] * bm[b], -bm[a] * bp[b])
                q += 2 * max(max(lo * x, hi * x) for x in c)
        Q[p] = q
    return Q


def float_iterate(C, SBf, delta, eps, maxit=400, keep=True):
    rep = C["rep"]; m = len(rep)
    A = np.zeros((m, n)); aL = np.zeros(m)
    for p, sid in enumerate(rep):
        for k, v in GR[sid][0].items():
            A[p, k] = float(enclose(v).mid())
        aL[p] = GR[sid][1]
    I = np.eye(n)
    Aeq = np.hstack([A.T, -I, I])
    bp = np.ones(n); bm = np.ones(n)
    hist = []
    for it in range(maxit):
        Q = Qfloat(SBf, bp, bm)
        nbp, nbm = bp.copy(), bm.copy()
        lams = {}
        for j in range(n):
            for sg in (1, -1):
                c = np.concatenate([eps * aL + (delta / 2) * Q, bp, bm])
                beq = np.zeros(n); beq[j] = -sg
                res = linprog(c, A_eq=Aeq, b_eq=beq, bounds=[(0, None)] * (m + 2 * n), method="highs")
                assert res.status == 0, res.message
                if keep:
                    lams[(j, sg)] = np.maximum(res.x[:m], 0.0)
                if sg > 0:
                    nbp[j] = min(bp[j], max(res.fun, 0.0))
                else:
                    nbm[j] = min(bm[j], max(res.fun, 0.0))
        d = max(np.max(np.abs(nbp - bp)), np.max(np.abs(nbm - bm)))
        bp, bm = nbp, nbm
        hist.append(lams)
        if d < 1e-10:
            break
    return bp, bm, hist


_ENC = {}


def grad_enc(sid):
    if sid not in _ENC:
        _ENC[sid] = {k: enclose(v) for k, v in GR[sid][0].items()}
    return _ENC[sid]


def err_signed(rep, Lam, j, sg):
    """integers (ELO_k, EHI_k) with ELO/2^64 <= (A^T lam + sg e_j)_k <= EHI/2^64"""
    old = ctx.prec; ctx.prec = 256
    acc = [arb(0) for _ in range(n)]
    for p, sid in enumerate(rep):
        if Lam[p] == 0:
            continue
        lp_ = arb(fmpq(Lam[p], 2 ** SL))
        for k, e in grad_enc(sid).items():
            acc[k] = acc[k] + lp_ * e
    acc[j] = acc[j] + sg
    lo = [int(math.floor(q_low(a, 80) * 2 ** SE)) - 1 for a in acc]
    hi = [int(math.ceil(q_up(a, 80) * 2 ** SE)) + 1 for a in acc]
    ctx.prec = old
    return lo, hi


def int_signed(SBq):
    out = []
    for ent in SBq:
        lst = []
        for (a, b), (lo, hi) in ent.items():
            Wlo, Whi = lo * 2 ** SW, hi * 2 ** SW
            assert Wlo.denominator == 1 and Whi.denominator == 1
            lst.append((a, b, int(Wlo), int(Whi)))
        out.append(lst)
    return out


def replay(IS, certs, delta, eps, maxsweep=3000):
    """exact integer two-sided replay.  certs[(j,sg)] = list of (Lam, sL, ELO, EHI)."""
    BP = [2 ** SB] * n; BM = [2 ** SB] * n
    Dn, Dd, En, Ed = delta.numerator, delta.denominator, eps.numerator, eps.denominator
    DEN = 2 * Ed * Dd * 2 ** (SL + SW + 2 * SB)
    c1 = 2 * Dd * 2 ** (SW + 2 * SB)                 # eps sL / 2^SL
    c2 = 2 * Ed * Dd * 2 ** (SL + SW + SB - SE)      # E B / 2^(SE+SB)
    sweep = 0
    for sweep in range(1, maxsweep + 1):
        M = [max(BP[a], BM[a]) for a in range(n)]
        QP = []
        for lst in IS:
            q = 0
            for (a, b, Wlo, Whi) in lst:
                if a == b:
                    q += max(Whi, 0) * M[a] * M[a]
                else:
                    cs = (BP[a] * BP[b], BM[a] * BM[b], -BP[a] * BM[b], -BM[a] * BP[b])
                    q += 2 * max(max(Wlo * x, Whi * x) for x in cs)
            QP.append(q)                              # Q_p = QP / 2^(SW + 2 SB) >= 0
        nBP, nBM = list(BP), list(BM)
        for j in range(n):
            for sg in (1, -1):
                best = None
                for Lam, sL, ELO, EHI in certs[(j, sg)]:
                    lin = sum(max(EHI[k] * BP[k], ELO[k] * BP[k], -EHI[k] * BM[k], -ELO[k] * BM[k]) for k in range(n))
                    num = En * sL * c1 + lin * c2 + Ed * Dn * sum(l * q for l, q in zip(Lam, QP) if l)
                    if best is None or num < best:
                        best = num
                ub = -((-best * 2 ** SB) // DEN)
                ub = max(ub, 0)
                if sg > 0:
                    nBP[j] = min(BP[j], ub)
                else:
                    nBM[j] = min(BM[j], ub)
        if nBP == BP and nBM == BM:
            break
        BP, BM = nBP, nBM
    mx = max(max(BP), max(BM))
    return mx < 2 ** SB, BP, BM, sweep


def certify_class(C, HS, delta, eps):
    SBq = class_signed(C, HS)
    SBf = [[((a, b), (float(lo), float(hi))) for (a, b), (lo, hi) in ent.items()] for ent in SBq]
    bp, bm, hist = float_iterate(C, SBf, float(delta), float(eps))
    rep = C["rep"]
    aLint = [int(GR[sid][1]) for sid in rep]
    certs = {}
    for j in range(n):
        for sg in (1, -1):
            lst, seen = [], set()
            for h in range(len(hist)):
                Lam = [int(round(v * 2 ** SL)) if v > 1e-15 else 0 for v in hist[h][(j, sg)]]
                if tuple(Lam) in seen:
                    continue
                seen.add(tuple(Lam))
                sL = sum(l for l, a in zip(Lam, aLint) if a)
                ELO, EHI = err_signed(rep, Lam, j, sg)
                lst.append((Lam, sL, ELO, EHI))
            certs[(j, sg)] = lst
    ok, BP, BM, sw = replay(int_signed(SBq), certs, delta, eps)
    return max(bp.max(), bm.max()), ok, BP, BM, sw, certs


if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "hess":
        make_signed(Fraction(int(sys.argv[2]), int(sys.argv[3])))
        sys.exit(0)
    r = Fraction(int(sys.argv[2]), int(sys.argv[3]))
    eps = Fraction(int(sys.argv[4]), int(sys.argv[5]))
    HPATH = "hess_bounds_%d_%d.json" % (r.numerator, r.denominator)
    SPATH = "hess_signed_%d_%d.json" % (r.numerator, r.denominator)
    HB, classes = build_classes(HPATH, need_moduli=False)
    HS = json.load(open(SPATH))
    assert HS["r_cap"] == fstr(r)
    if mode == "scan":
        cl = range(32) if sys.argv[6] == "all" else [int(x) for x in sys.argv[6].split(",")]
        delta = Fraction(int(sys.argv[7]), int(sys.argv[8]))
        assert delta <= r
        for ci in cl:
            t0 = time.time()
            SBq = class_signed(classes[ci], HS)
            SBf = [[((a, b), (float(lo), float(hi))) for (a, b), (lo, hi) in ent.items()] for ent in SBq]
            bp, bm, hist = float_iterate(classes[ci], SBf, float(delta), float(eps), keep=False)
            print("2S scan eps %.6f delta %.5f class %2d: max beta %.6f its %d  %.0fs" % (
                float(eps), float(delta), ci, max(bp.max(), bm.max()), len(hist), time.time() - t0), flush=True)
    elif mode == "cert":
        delta = Fraction(int(sys.argv[6]), int(sys.argv[7]))
        assert delta <= r
        cl = list(range(32)) if len(sys.argv) <= 8 else [int(x) for x in sys.argv[8].split(",")]
        t0 = time.time()
        out = dict(chart=CHART, method="two-sided", eps=fstr(eps), delta_max=fstr(delta), r_cap=fstr(r),
                   hess_signed=SPATH, hess_signed_sha256=sha256_file(SPATH), hess_bounds=HPATH,
                   scaling=dict(beta=SB, W=SW, lam=SL, err=SE), classes=[])
        ok_all = True
        for ci in cl:
            C = classes[ci]
            fmax, ok, BP, BM, sw, certs = certify_class(C, HS, delta, eps)
            ok_all &= ok
            mx = max(max(BP), max(BM)) / 2 ** SB
            out["classes"].append(dict(
                index=ci, members=C["members"], rows=C["rep"], member_rows=C["aligned"], float_max_beta=float(fmax),
                exact_success=ok, exact_BP=[str(b) for b in BP], exact_BM=[str(b) for b in BM], exact_max_beta=mx, sweeps=sw,
                certs=[dict(j=j, sg=sg, lams=[dict(Lam={str(p): str(l) for p, l in enumerate(Lam) if l}, sL=str(sL))
                                             for (Lam, sL, ELO, EHI) in certs[(j, sg)]]) for (j, sg) in sorted(certs)]))
            print("class %2d: float max beta %.6f  exact two-sided replay %s max beta %.6f (%d sweeps, %d lam)  %.0fs" % (
                ci, fmax, ok, mx, sw, sum(len(v) for v in certs.values()), time.time() - t0), flush=True)
        out["all_success"] = ok_all
        out["classes_certified"] = cl
        blob = json.dumps(out).encode()
        tag = "2s_eps%s_%s_d%d_%d" % (sys.argv[4], sys.argv[5], delta.numerator, delta.denominator)
        if len(sys.argv) > 8:
            tag += "_c" + sys.argv[8].replace(",", "-")
        fn = "bootstrap_%s.json" % tag
        open(fn, "wb").write(blob)
        print("%s all_success=%s sha256 %s  %.0fs" % (fn, ok_all, hashlib.sha256(blob).hexdigest(), time.time() - t0))
