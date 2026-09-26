"""a4b-slot-exact: interval (arb) certification of the D4 table behind the unique-labelling lemma.

For g in D4 \\ {id} acting on [0,U]^2 (refl: (x,y,a)->(U-x,y,-a); rot: (x,y,a)->(U-y,x,a+pi/2)) and the
pose distance dist(p,q) = max(|dx|, |dy|, |da|_{pi/2}):
  (T1) A4's table   d(g) = max_{i in core} min_{j in core} dist(g Q_i, Q_j): certified lower bounds.
  (T2) count table  N(g, r) = #{ i in core : min_j dist(g Q_i, Q_j) <= r }: certified upper bounds for r = 1/10.
       (T2) is what the uniqueness proof actually needs: two admissible labellings (g,pi), (g',pi') share at
       least 13+13-17 = 9 core squares, each mapped by h = g' g^{-1} to within 2 rho + |L-U| <= 3 rho (+1e-4)
       of a core square; so N(h, 3 rho + 1e-4) <= 8 for all h != id forces g = g'.
Exit 0 iff min_g d(g) > 0.99 and max_g N(g, 1/10) <= 8."""
import sys, json
from flint import arb, fmpq, ctx
from e1arb import SQ, CORE, U

ctx.prec = 128
PI = arb.pi()
R = arb(fmpq(1, 10))


def apply(g, p):
    rot, refl = g
    x, y, a = p
    if refl:
        x, a = U - x, -a
    for _ in range(rot):
        x, y, a = U - y, x, a + PI / 2
    return (x, y, a)


def angdist(da):
    k0 = round(float(da.mid()) / (float(PI.mid()) / 2))
    cands = [abs(da - k * PI / 2) for k in (k0 - 1, k0, k0 + 1)]
    m = cands[0]
    for c in cands[1:]:
        m = m.min(c)
    return m


def dist(p, q):
    return abs(p[0] - q[0]).max(abs(p[1] - q[1])).max(angdist(p[2] - q[2]))


pose = {i: (SQ[i]["x"], SQ[i]["y"], SQ[i]["th"]) for i in CORE}
out = []; ok = True
for refl in (0, 1):
    for rot in range(4):
        if (rot, refl) == (0, 0):
            continue
        g = (rot, refl)
        mins = {}
        for i in CORE:
            gi = apply(g, pose[i])
            m = None
            for j in CORE:
                dd = dist(gi, pose[j])
                m = dd if m is None else m.min(dd)
            mins[i] = m
        # d(g) lower bound = max_i lower(min_j)
        dlow = max(float(m.mid() - m.rad()) for m in mins.values())
        dcert = any(m > fmpq(99, 100) for m in mins.values())
        # N(g, r) upper bound: count i whose min_j dist is not certainly > r
        nup = sum(1 for m in mins.values() if not (m > R))
        close = sorted(i for i, m in mins.items() if not (m > R))
        out.append(dict(g=g, d_lower=dlow, d_gt_0_99=bool(dcert), N_upper_r0_1=nup, close=close))
        ok &= dcert and nup <= 8
        print("g=(rot %d, refl %d): d(g) >= %.6f (certified > 0.99: %s);  N(g, 1/10) <= %d  close core squares %s"
              % (rot, refl, dlow, dcert, nup, close))
json.dump(dict(table=out, PASS=bool(ok)), open("d4_arb.json", "w"), indent=1)
print("RESULT", "PASS" if ok else "FAIL")
sys.exit(0 if ok else 1)
