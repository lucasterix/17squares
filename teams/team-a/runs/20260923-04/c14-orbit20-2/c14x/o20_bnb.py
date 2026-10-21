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
import o20_strong
from c14x_geom import Problem, farkas_exact

TOL = 1e-9
INCREMENTAL = True      # [c14-orbit20-2 change] incremental child problems (child_problem); False = original


class _LazyDead:
    """[c14-orbit20-2 change] dead options, confirmed exactly on first use.  An option is dead if one of
    its rows is infeasible over the whole variable box by an exact one-row Farkas test (as in the
    original prep, which confirmed every float-dead option eagerly).  (name, on) in dead  <=>  some
    float-dead row of the option passes farkas_exact; dead[(name, on)] is that row's name."""

    def __init__(self, fdead, hw):
        self.fdead, self.hw, self.conf = fdead, hw, {}

    def _get(self, k):
        if k not in self.fdead:
            return None
        if k not in self.conf:
            self.conf[k] = None
            for rn, r in self.fdead[k]:
                if farkas_exact([(r, F(1))], self.hw) > 0:
                    self.conf[k] = rn
                    break
        return self.conf[k]

    def __contains__(self, k):
        return self._get(k) is not None

    def __getitem__(self, k):
        rn = self._get(k)
        if rn is None:
            raise KeyError(k)
        return rn

    def fcount(self, name, ons):
        return sum(1 for on in ons if (name, on) in self.fdead)


def flin(row, n, hwf):
    """[c14-orbit20-2 change] float version of c14x_tile.lin (discovery only): midpoint coefficients
    and rho.hi plus the interval widening, from float conversions of the exact endpoints."""
    coef, rho = row
    a = [0.0] * n
    extra = 0.0
    for j, c in coef.items():
        lo, hi = float(c.lo), float(c.hi)
        a[j] = (lo + hi) * 0.5
        extra += (hi - lo) * 0.5 * hwf[j]
    return (a, float(rho.hi) + extra)


def _varsets(P):
    if getattr(P, "_vs", None) is None:
        P._vs = {}
        for name, opts in P.disj:
            s = set()
            for on, rows in opts:
                for rn, r in rows:
                    s |= set(r[0].keys())
            P._vs[name] = s
        P._bvs = set()
        for rn, r in P.base:
            P._bvs |= set(r[0].keys())
    return P._vs


def child_problem(P, j, c, side):
    """[c14-orbit20-2 change] the Problem of a spatial split z_j <= c ('lo') or z_j >= c ('hi'), built
    INCREMENTALLY: rows are centred at zeta and depend only on the zeta of their own variables, so every
    disjunction (and the base rows) not involving variable j is taken over unchanged from the parent;
    the others are rebuilt by the original builders (c14x_geom / o20_strong) on the child box.  The
    result equals make_problem(..., zsplits + [(j, c, side)]) up to relevance filters of disjunctions
    not involving j (unchanged, since those filters only read the bounds of their own variables).
    Producer only: every certificate leaf is checked exactly here and by o20_verify.py."""
    Q = Problem.__new__(Problem)
    for attr in ("N", "coupled", "ckeys", "cvar", "n", "T", "regions", "cx", "cy", "cores", "ends", "base_lo", "base_hi"):
        setattr(Q, attr, getattr(P, attr))
    Q.Zlo, Q.Zhi = list(P.Zlo), list(P.Zhi)
    if side == "lo":
        Q.Zhi[j] = min(Q.Zhi[j], c)
    else:
        Q.Zlo[j] = max(Q.Zlo[j], c)
    Q.empty = any(l > h for l, h in zip(Q.Zlo, Q.Zhi))
    Q.disj, Q.base = [], []
    if Q.empty:
        return Q
    Q.zeta, Q.hw = list(P.zeta), list(P.hw)
    Q.zeta[j] = (Q.Zlo[j] + Q.Zhi[j]) / 2
    Q.hw[j] = (Q.Zhi[j] - Q.Zlo[j]) / 2
    vs = _varsets(P)
    affected = set(name for name, s in vs.items() if j in s)
    if j in P._bvs:
        Q._chains()
        base_new = True
    else:
        Q.base = P.base
        base_new = False
    Q.disj = []
    Ti = set(int(nm.split(":")[1]) for nm in affected if nm.startswith("pk:"))
    for i in sorted(Ti):
        Q._pokes(i)
    for nm in affected:
        p = nm.split(":")
        if p[0] == "tt":
            Q._tt(int(p[1]), int(p[2]))
        elif p[0] == "tc":
            Q._tc(int(p[1]), p[2])
    o20_strong.add_rows(Q, only=set(nm for nm in affected if nm.split(":")[0] in ("aa", "ta")))
    built = dict(Q.disj)
    Q.disj = [(name, built[name] if name in affected else opts) for name, opts in P.disj
              if name not in affected or name in built]
    Q._reuse = (P, affected, base_new)
    return Q


def bnb2(st, regions, boxes, max_nodes=200000, zw=F(1, 32), zmax=40, deadline=None, want_point=False,
         core_zw=None):
    nodes = [0]
    feas = [None]

    def mk(zs):
        return TT.make_problem(st, regions, boxes, zs)

    def prep(P):
        # [c14-orbit20-2 change] float linearisation (flin) computed once per row, dead-option test
        # over the row's own variables; identical logic to the original prep (o20_bnb_orig.py), which
        # used Fraction arithmetic for these discovery-only floats.  Dead options are still confirmed
        # by the exact one-row Farkas test.
        if getattr(P, "_prep2", None) is not None:
            return P._prep2
        n = P.n
        hwf = [float(h) for h in P.hw]
        boxrows = []
        for j in range(n):
            e = [0.0] * n
            e[j] = 1.0
            boxrows.append((e, hwf[j]))
            e = [0.0] * n
            e[j] = -1.0
            boxrows.append((e, hwf[j]))
        TT.HWF = P.hw
        L = {}
        names = []
        fdead = {}          # [c14-orbit20-2 change] float-dead rows per option; exact confirmation is lazy
        reuse = getattr(P, "_reuse", None)
        pprep = getattr(reuse[0], "_prep2", None) if reuse is not None else None
        for name, opts in P.disj:
            if pprep is not None and name not in reuse[1] and name in pprep[1]:
                # [c14-orbit20-2 change] unchanged disjunction of the parent: reuse its linearisation
                L[name] = pprep[1][name]
                for on, _rows in L[name]:
                    if (name, on) in pprep[3].fdead:
                        fdead[(name, on)] = pprep[3].fdead[(name, on)]
                names.append(name)
                continue
            lst = []
            for on, rows in opts:
                rl = [(rn, r, flin(r, n, hwf)) for rn, r in rows]
                lst.append((on, rl))
                fd = [(rn, r) for rn, r, (ra, rb) in rl if -sum(abs(ra[j]) * hwf[j] for j in r[0]) - rb > 1e-12]
                if fd:
                    fdead[(name, on)] = fd
            L[name] = lst
            names.append(name)
        dead = _LazyDead(fdead, P.hw)
        if pprep is not None:
            for k, v in pprep[3].conf.items():
                if k[0] not in reuse[1]:
                    dead.conf[k] = v          # exact confirmations of unchanged rows stay valid (same rows, same hw)
        if pprep is not None and not reuse[2]:
            Lb = pprep[4]
        else:
            Lb = [(rn, r, flin(r, n, hwf)) for rn, r in getattr(P, "base", [])]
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
            if all((dn, on) in dead.fdead for on, _ in L[dn]) and all((dn, on) in dead for on, _ in L[dn]):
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
            viable = len(L[dn]) - dead.fcount(dn, [on for on, _ in L[dn]])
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
            sub = rec(child_problem(P, j, mid, side) if INCREMENTAL else mk(zs2), zs2, chosen, zdepth + 1)
            if sub is None:
                return None
            out[side] = sub
        return out

    tree = rec(mk([]), [], [], 0)
    if tree is not None:
        return "cert", tree, nodes[0], None
    return ("feasible" if feas[0] is not None else "open"), None, nodes[0], feas[0]
