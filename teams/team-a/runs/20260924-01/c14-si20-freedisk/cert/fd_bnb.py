"""fd_bnb.py -- certificate GENERATOR (floats propose, exact Fractions accept).  Discovery-side code: its output
is trusted only after fd_verify.py re-derives every row and re-checks every leaf exactly.

Tree nodes:
  {"e":1}                             the variable box is empty
  {"d":1}                             some row of the option just added is infeasible on the box by itself
  {"y": {rowname: "p/q"}}             Farkas leaf over base rows + rows of the options chosen on the path,
                                      all realised with zeta = centre of the leaf box
  {"b": disjname, "ch": [...]}        branch over ALL options of a disjunction (fd_core order)
  {"s": var, "c": "p/q", "ch": [lo, hi]}   spatial split  var <= c | var >= c
"""
from fractions import Fraction as F
import fd_core as C
import fd_lp


def box_centre(box):
    return {k: (a + b) / 2 for k, (a, b) in box.items()}


def exact_min(coefs, box):
    tot = F(0)
    for var, c in coefs.items():
        tot += c * box[var][0] if c >= 0 else c * box[var][1]
    return tot


def farkas_ok(rows, ys, box):
    S = {}; rhs = F(0)
    for (coef, r, name), y in zip(rows, ys):
        if y == 0:
            continue
        rhs += y * r
        for var, c in coef.items():
            S[var] = S.get(var, F(0)) + y * c
    return exact_min(S, box) > rhs


class Gen:
    def __init__(self, P, rho, tilts, mode, max_nodes=20000, tol=1e-9, split_min=F(1, 256), cells=None, ts=(1, 2),
                 extra=None, boxfix=None):
        self.P, self.rho, self.tilts = P, rho, tilts
        self.box0, self.base, self.disj = C.base_problem(P, rho, tilts, mode, cells, ts, extra, boxfix)
        self.order = sorted(self.disj)
        self.vars = sorted(self.box0)
        self.vidx = {v: i for i, v in enumerate(self.vars)}
        self.max_nodes = max_nodes
        self.nodes = 0; self.leaves = 0
        self.tol = tol
        self.split_min = split_min
        self.topk = 4
        fb0 = {k: (float(a), float(b)) for k, (a, b) in self.box0.items()}
        self.fl = {dn: [[self._frow(C.realise_f(sp, fb0)) for sp in opt] for opt in self.disj[dn]] for dn in self.order}

    def _frow(self, r):
        coef, rhs, name = r
        return ([(self.vidx[v], c) for v, c in coef], rhs, name)

    def violation(self, frow, v):
        cs, rhs, _ = frow
        return sum(c * v[j] for j, c in cs) - rhs

    def lp(self, fbox, frows):
        n = len(self.vars)
        A = []; b = []
        for coef, rhs, _ in frows:
            a = [0.0] * n
            for var, c in coef:
                a[self.vidx[var]] += c
            A.append(a); b.append(rhs)
        return fd_lp.solve(A, b, [fbox[v][0] for v in self.vars], [fbox[v][1] for v in self.vars])

    def run(self, box=None, chosen=(), used=frozenset(), depth=0):
        if box is None:
            box = dict(self.box0)
        self.nodes += 1
        if self.nodes > self.max_nodes:
            raise TimeoutError
        if any(box[v][0] > box[v][1] for v in box):
            return {"e": 1}
        zeta = box_centre(box)
        fbox = {k: (float(a), float(b)) for k, (a, b) in box.items()}
        specs = list(self.base) + list(chosen)
        frows = [C.realise_f(sp, fbox) for sp in specs]
        res = self.lp(fbox, frows)
        if res[0] == "infeas":
            y = res[1]
            ys = [F(round(v * 2 ** 44)) / 2 ** 44 if v > 1e-14 else F(0) for v in y]
            used_specs = [(sp, q) for sp, q in zip(specs, ys) if q != 0]
            rows = [C.realise(sp, box) for sp, q in used_specs]
            if farkas_ok(rows, [q for sp, q in used_specs], box):
                self.leaves += 1
                return {"y": {r[2]: str(q) for r, (sp, q) in zip(rows, used_specs)}}
            v = [float(zeta[x]) for x in self.vars]
        else:
            v = res[1]
        best = None; bestviol = self.tol
        tol = self.tol
        viol_list = []
        for dn in self.order:
            if dn in used:
                continue
            mv = None
            for opt in self.fl[dn]:
                w = -1e300
                for cs, rhs, _ in opt:
                    x = -rhs
                    for j, c in cs:
                        x += c * v[j]
                    if x > w:
                        w = x
                        if mv is not None and w >= mv:
                            break
                if mv is None or w < mv:
                    mv = w
                    if mv <= tol:
                        break
            if mv > tol:
                viol_list.append((mv, dn))
        if viol_list:
            viol_list.sort(reverse=True)
            cand = viol_list[:self.topk]
            bestlive = None
            for mv, dn in cand:
                live = 0
                for opt in self.disj[dn]:
                    alive = True
                    for sp in opt:
                        fc, frhs, _ = C.realise_f(sp, fbox)
                        fmin = sum(c * (fbox[v_][0] if c >= 0 else fbox[v_][1]) for v_, c in fc)
                        if fmin > frhs + 1e-9:
                            alive = False; break
                    live += alive
                if bestlive is None or live < bestlive:
                    bestlive = live; best = dn
        if best is None:
            # all disjunctions satisfied at the LP point (midpoint coefficients): split the variable with the
            # largest interval-coefficient slack rad*hw in the current rows, if any is significant
            # the realised rows depend on the box through the rotation slack: split the widest variable that
            # appears in a chosen rotated row
            cand = set()
            for sp in chosen:
                if sp[0] == "rot" and sp[2].smax > 0:
                    for v_ in (sp[4] if isinstance(sp[4][0], str) else ()) + sp[5]:
                        cand.add(v_)
            var = max(cand, key=lambda x: box[x][1] - box[x][0]) if cand else None
            if var is None or box[var][1] - box[var][0] < self.split_min:
                raise ValueError("open node: relaxation point found (depth %d)" % depth)
            c = (box[var][0] + box[var][1]) / 2
            lo = dict(box); lo[var] = (box[var][0], c)
            hi = dict(box); hi[var] = (c, box[var][1])
            return {"s": var, "c": str(c), "ch": [self.run(lo, chosen, used, depth + 1), self.run(hi, chosen, used, depth + 1)]}
        ch = []
        for opt in self.disj[best]:
            dead = False
            for sp in opt:
                fc, frhs, _ = C.realise_f(sp, fbox)
                fmin = sum(c * (fbox[v_][0] if c >= 0 else fbox[v_][1]) for v_, c in fc)
                if fmin > frhs + 1e-9:
                    coef, rhs, _ = C.realise(sp, box)       # exact confirmation
                    if exact_min(coef, box) > rhs:
                        dead = True; break
            ch.append({"d": 1} if dead else self.run(box, chosen + tuple(opt), used | {best}, depth + 1))
        return {"b": best, "ch": ch}


if __name__ == "__main__":
    import sys, time
    P = (F(sys.argv[1]), F(sys.argv[2])); rho = F(sys.argv[3])
    ts = tuple(int(x) for x in sys.argv[6].split(",")) if len(sys.argv) > 6 else (1, 2)
    cells = [tuple(int(ch) for ch in c) for c in sys.argv[7].split(",")] if len(sys.argv) > 7 else None
    if sys.argv[4] == "free":
        tilts = None
    else:
        m1, m2, s1, s2 = sys.argv[4].split(",")
        tilts = {1: C.Tilt(F(m1), F(m1), int(s1)), 2: C.Tilt(F(m2), F(m2), int(s2))}
    g = Gen(P, rho, tilts, {"aa"}, max_nodes=int(sys.argv[5]) if len(sys.argv) > 5 else 20000, cells=cells, ts=ts)
    t0 = time.time()
    try:
        tree = g.run()
        print("CERTIFIED nodes", g.nodes, "leaves", g.leaves, "time %.1f" % (time.time() - t0))
    except ValueError as e:
        print("OPEN", e, "nodes", g.nodes, "time %.1f" % (time.time() - t0))
    except TimeoutError:
        print("BUDGET", g.nodes, "time %.1f" % (time.time() - t0))
