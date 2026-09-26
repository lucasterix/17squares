"""p2-s13-semi: rigorous Hessian bounds (python-flint arb, 256 bits) of all node-system rows over the chart box
B(r) = {|z|_inf <= r}, r = 3/100 (the whole SEMI-E1 domain).  Adapted from a2-radius/hessbox.py (closed forms of
a2_radius_Bp.tex Lemma 2.1), extended to the 12 alternative-line rows pair:6:0:3:k, pair:15:0:3:k, pair:7:3:8:k.

For each row g: rational numbers on the 2^-48 grid, rounded UP,
    Hd[a]   >= sup_{B(r)} max(H[a,a], 0),     Ho[a,b] >= sup_{B(r)} |H[a,b]|  (a < b),
so that for z, z0 in B(r) with |z_a - z0_a| <= beta_a D:  g(z) - g(z0) - grad g(z0).(z - z0) <= (D^2/2) q(beta),
q(beta) = sum_a Hd[a] beta_a^2 + 2 sum_{a<b} Ho[a,b] beta_a beta_b   (Taylor, integral remainder, segment in B(r)).
Check: at r = 0 the enclosures contain the EXACT Hessians of rows_exact_Bprime.json (chart rows).
Usage: hess_arb.py [num den]  -> ../data/hess_bounds_<num>_<den>.json
"""
import sys, os, json, time, hashlib
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from fractions import Fraction
from flint import arb, fmpq, ctx
import kfield as KF
from kfield import K, SQ, EK, enclose
import common as C

WORKPREC = 256


def q_up(x, den_bits=48):
    u = x.upper()
    m, e = u.man_exp()
    v = Fraction(int(m)) * (Fraction(2) ** int(e))
    Dn = 2 ** den_bits
    return Fraction(-((-v.numerator * Dn) // v.denominator), Dn)


def pose_box(i, r):
    x, y, c0, s0 = (enclose(v) for v in SQ[i])
    if r == 0 or i not in C.SQUARES:
        return x, y, c0, s0
    rq = fmpq(r.numerator, r.denominator)
    ph = arb(0, rq)
    cp, sp = ph.cos(), ph.sin()
    return x + arb(0, rq), y + arb(0, rq), c0 * cp - s0 * sp, s0 * cp + c0 * sp


def hess(rid, r):
    old = ctx.prec
    ctx.prec = WORKPREC
    f = rid.split(":")
    H = {}
    if f[0] in ("wall", "shelfmid"):
        if f[0] == "wall":
            i, k, w = int(f[1]), int(f[2]), f[3]
            e1, e2 = EK[k]
            p, q = Fraction(e1, 2), Fraction(e2, 2)
        else:
            i, w = 6, "shelfmid"
            p, q = Fraction(0), Fraction(-1, 2)
        X, Y, Cc, S = pose_box(i, r)
        P, Q = arb(fmpq(p.numerator, p.denominator)), arb(fmpq(q.numerator, q.denominator))
        ox, oy = Cc * P - S * Q, S * P + Cc * Q
        H[("%d:t" % i, "%d:t" % i)] = {"x>=0": -ox, "y>=0": -oy, "x<=L": ox, "y<=L": oy, "shelfmid": -oy}[w]
    else:
        o, m, q, k = int(f[1]), int(f[2]), int(f[3]), int(f[4])
        Xo, Yo, Co, So = pose_box(o, r)
        Xq, Yq, Cq, Sq = pose_box(q, r)
        nx, ny = [(Co, So), (-So, Co), (-Co, -So), (So, -Co)][m]
        e1, e2 = EK[k]
        hp = arb(fmpq(1, 2))
        ox, oy = (Cq * e1 - Sq * e2) * hp, (Sq * e1 + Cq * e2) * hp
        dPo = (Xq - Xo + ox, Yq - Yo + oy)
        to, tq = "%d:t" % o, "%d:t" % q
        H[(to, to)] = -(nx * dPo[0] + ny * dPo[1])
        H[(to, "%d:x" % o)] = ny
        H[(to, "%d:y" % o)] = -nx
        H[(to, "%d:x" % q)] = -ny
        H[(to, "%d:y" % q)] = nx
        H[(to, tq)] = nx * ox + ny * oy
        H[(tq, tq)] = -(nx * ox + ny * oy)
    ctx.prec = old
    out = {}
    for (a, b), v in H.items():
        if a not in C.VIDX or b not in C.VIDX:
            continue
        key = (a, b) if C.VIDX[a] <= C.VIDX[b] else (b, a)
        out[key] = out[key] + v if key in out else v
    return out


if __name__ == "__main__":
    t0 = time.time()
    num, den = (int(sys.argv[1]), int(sys.argv[2])) if len(sys.argv) > 2 else (3, 100)
    r = Fraction(num, den)
    RE = json.load(open(os.path.join(HERE, "rows_exact_Bprime.json")))["rows"]
    out = dict(r_cap="%d/%d" % (num, den), description=__doc__, rows={},
               rows_exact_sha256=hashlib.sha256(open(os.path.join(HERE, "rows_exact_Bprime.json"), "rb").read()).hexdigest())
    nchk = 0
    for rid in C.ALLROWS:
        if rid in RE:            # exactness check at E1
            H0 = hess(rid, Fraction(0))
            for kk, lst in RE[rid]["hess"].items():
                va, vb = kk.split("|")
                key = (va, vb) if C.VIDX[va] <= C.VIDX[vb] else (vb, va)
                e = enclose(K.from_json(lst))
                assert key in H0 and H0[key].overlaps(e), (rid, kk)
                nchk += 1
            for (a, b), v in H0.items():
                if "%s|%s" % (a, b) not in RE[rid]["hess"] and "%s|%s" % (b, a) not in RE[rid]["hess"]:
                    assert v.contains(0), (rid, a, b)
        Hb = hess(rid, r)
        ents = []
        Ks = Fraction(0)
        for (a, b), v in sorted(Hb.items(), key=lambda kv: (C.VIDX[kv[0][0]], C.VIDX[kv[0][1]])):
            if a == b:
                bd = max(q_up(v), Fraction(0)); Ks += bd
            else:
                bd = q_up(arb(v.abs_upper())); Ks += 2 * bd
            ents.append([a, b, "%d/%d" % (bd.numerator, bd.denominator)])
        out["rows"][rid] = dict(entries=ents, K="%d/%d" % (Ks.numerator, Ks.denominator), K_float=float(Ks))
    out["n_rows"] = len(out["rows"])
    out["n_checked_vs_rows_exact"] = nchk
    fn = os.path.join(HERE, "..", "data", "hess_bounds_%d_%d.json" % (num, den))
    blob = json.dumps(out, indent=0).encode()
    open(fn, "wb").write(blob)
    print("%s rows=%d checked=%d maxK=%.6f sha256=%s %.1fs" % (fn, len(out["rows"]), nchk,
          max(v["K_float"] for v in out["rows"].values()), hashlib.sha256(blob).hexdigest(), time.time() - t0))
