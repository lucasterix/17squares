"""o20_bnb.py -- NEW (worker c14-orbit20): producer B&B with a SPATIAL-FIRST policy for the
strengthened relaxation.  Same certificate format as c14x_tile.bnb (nodes 'e', 'f', 'b', 'z');
floats only propose Farkas multipliers, every leaf is checked exactly here (farkas_exact) and
again by the independent verifier ../o20_verify.py.

Policy at a node:
  1. empty variable box -> leaf 'e';
  2. a disjunction whose options are ALL single-row infeasible over the box -> branch over it with
     one-row leaves (no LP);
  3. LP over the chosen options' rows (+ base rows): infeasible -> exact Farkas leaf;
  4. if some T-centre variable has half-width > ZW and the z-depth budget allows: bisect the widest
     T-centre variable (a valid case split);
  5. otherwise branch on the violated disjunction with the fewest viable options (as the producer);
  6. if the LP point satisfies every disjunction: full LP; feasible -> 'feasible' (with the point) if
     the box is small, else spatial split of the widest variable.
"""
import time
from fractions import Fraction as F

import c14x_tile as TT
from c14x_geom import farkas_exact

TOL = 1e-9


def bnb2(st, regions, boxes, max_nodes=200000, zw=F(1, 32), zmax=40, deadline=None, want_point=False,
         core_zw=None):
    nodes = [0]
    feas = [None]

    def mk(zs):
        return TT.make_problem(st, regions, boxes, zs)

    def prep(P):
        if getattr(P, "_prep2", None) is not None:
            return P._prep2
        n = P.n
        boxrows = []
        for j in range(n):
            e = [0.0] * n
            e[j] = 1.0
            boxrows.append((e, float(P.hw[j])))
            e = [0.0] * n
            e[j] = -1.0
            boxrows.append((e, float(P.hw[j])))
        TT.HWF = P.hw
        L = {}
        names = []
        dead = {}
        for name, opts in P.disj:
            L[name] = [(on, [(rn, r, TT.lin(r, n)) for rn, r in rows]) for on, rows in opts]
            names.append(name)
            for on, rows in opts:
                for rn, r in rows:
                    ra, rb = TT.lin(r, n)
                    if -sum(abs(a) * float(h) for a, h in zip(ra, P.hw)) - rb > 1e-12:
                        if farkas_exact([(r, F(1))], P.hw) > 0:
                            dead[(name, on)] = rn
                            break
        Lb = [(rn, r, TT.lin(r, n)) for rn, r in getattr(P, "base", [])]
        P._prep2 = (boxrows, L, names, dead, Lb)
        return P._prep2

    def farkas_leaf(P, act, y):
        cand = []
        for (rn, r, _), yy in zip(act, y[:len(act)]):
            if yy > 1e-12:
                cand.append((rn, r, F(yy).limit_denominator(10 ** 12)))
        marg = farkas_exact([(r, q) for rn, r, q in cand], P.hw)
        if marg > 0:
            return {"f": [[rn, str(q)] for rn, r, q in cand]}
        return None

    def rec(P, zs, chosen, zdepth):
        nodes[0] += 1
        if nodes[0] > max_nodes or (deadline is not None and time.time() > deadline):
            return None
        if P.empty:
            return {"e": 1}
        boxrows, L, names, dead, Lb = prep(P)
        n = P.n
        # 2. a disjunction with every option dead
        for dn in names:
            if all((dn, on) in dead for on, _ in L[dn]):
                return {"b": dn, "c": {on: {"f": [[dead[(dn, on)], "1"]]} for on, _ in L[dn]}}
        active = []
        for dn, on in chosen:
            if dn not in L:
                continue
            for oname, rows in L[dn]:
                if oname == on:
                    active += rows
        val, z, y, act = TT.solve_compressed(P, active, Lb, boxrows, full=False)
        if val is None:
            return None
        if val > TOL:
            lf = farkas_leaf(P, act, y)
            if lf is not None:
                return lf
            val2, z2, y2, act2 = TT.solve_compressed(P, active, Lb, boxrows, full=True)
            if val2 is not None and val2 > TOL:
                lf = farkas_leaf(P, act2, y2)
                if lf is not None:
                    return lf
        # 4. spatial split of a wide T-centre variable
        tv = list(range(2 * P.N))
        if core_zw is not None:
            tv = list(range(n))
        jw = max(tv, key=lambda k: P.hw[k])
        lim = zw if jw < 2 * P.N else core_zw
        if P.hw[jw] > lim and zdepth < zmax:
            return split(P, zs, chosen, zdepth, jw)
        if val is not None and val > TOL:
            # numerical trouble with a small box: split the widest variable if possible
            if zdepth < zmax:
                return split(P, zs, chosen, zdepth, max(range(n), key=lambda k: P.hw[k]))
            return None
        fixed = set(dn for dn, on in chosen)
        best, wi = None, None
        for dn in names:
            if dn in fixed:
                continue
            v = min(max(sum(ai * zi for ai, zi in zip(x[2][0], z)) - x[2][1] for x in rows_) for on, rows_ in L[dn])
            if v <= TOL:
                continue
            viable = sum(1 for on, rows_ in L[dn] if (dn, on) not in dead)
            key_ = (viable, -v)
            if best is None or key_ < best:
                best, wi = key_, dn
        if wi is None:
            val2, z2, y2, act2 = TT.solve_compressed(P, active, Lb, boxrows, full=True)
            if val2 is not None and val2 > TOL:
                lf = farkas_leaf(P, act2, y2)
                if lf is not None:
                    return lf
            # the linearised relaxation is feasible here
            if feas[0] is None:
                feas[0] = {"z_centred": z2 if z2 is not None else z, "zeta": [float(q) for q in P.zeta],
                           "chosen": chosen, "zsplits": [(j, str(c), sd) for j, c, sd in zs]}
            if want_point:
                return None
            if zdepth < zmax:
                return split(P, zs, chosen, zdepth, max(range(n), key=lambda k: P.hw[k]))
            return None
        ch = {}
        for on, rows_ in L[wi]:
            if (wi, on) in dead:
                ch[on] = {"f": [[dead[(wi, on)], "1"]]}
                continue
            sub = rec(P, zs, chosen + [(wi, on)], zdepth)
            if sub is None:
                return None
            ch[on] = sub
        return {"b": wi, "c": ch}

    def split(P, zs, chosen, zdepth, j):
        mid = (P.Zlo[j] + P.Zhi[j]) / 2
        out = {"z": [j, str(mid)]}
        for side in ("lo", "hi"):
            zs2 = zs + [(j, mid, side)]
            sub = rec(mk(zs2), zs2, chosen, zdepth + 1)
            if sub is None:
                return None
            out[side] = sub
        return out

    tree = rec(mk([]), [], [], 0)
    if tree is not None:
        return "cert", tree, nodes[0], None
    return ("feasible" if feas[0] is not None else "open"), None, nodes[0], feas[0]
