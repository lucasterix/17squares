"""xk_verify.py -- auditor's OWN exact certificate checker (xaudit-c14-orbit20-2).

Checks o20-format certificate trees against the auditor's own derivation of the rows (xk_core.py).
Imports only xk_core and the standard library.  Nothing from the producer is imported.

Job = (holes, cells, signs, strong) from a header; record = (tilt box, tree).
Tree nodes:  {"e":1} empty variable box;  {"f": [[row, y], ...]} Farkas leaf;  {"z": [j, c], "lo":..., "hi":...}
spatial split z_j <= c | z_j >= c;  {"b": disjunction, "c": {option: subtree}} branch that must list ALL options.
A leaf may use rows of options chosen on its path, plus unconditional ch rows (whose preconditions are checked).

Usage: python3 xk_verify.py OUT.json BASE [BASE ...]      (BASE without .header.json/.jsonl.gz)
       python3 xk_verify.py --point CERT.json               (single-record point certificate)
Env XK_SAMPLE=k:r  -> verify only records with index % k == r (sampling); default all records."""
import gzip
import hashlib
import json
import os
import sys
import time
from fractions import Fraction as F

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from xk_core import (V, S, D, GAM, SIG0, EPS, HALF, Structure, Tilt, P, add, neg, sub, mul, scal, absv, dot)  # noqa: E402

_STRUCT = {}


def structure(holes, wplus):
    k = (tuple(tuple(h) for h in holes), wplus)
    if k not in _STRUCT:
        _STRUCT[k] = Structure(holes, wplus)
    return _STRUCT[k]


class Job:
    """static data of one (job, tilt box): structure, tilts, base variable box."""

    def __init__(self, holes, cells, signs, box, strong):
        self.strong = set(strong)
        for x in self.strong:
            assert x in ("wl", "aa", "ta"), x
        self.st = structure(holes, "wl" in self.strong)
        self.N = len(cells)
        assert self.N in (1, 2, 3) and len(signs) == self.N and len(box) == self.N
        self.T = [Tilt(F(b[0]), F(b[1]), g) for b, g in zip(box, signs)]
        self.cvar = {k: 2 * self.N + 2 * q for q, k in enumerate(self.st.keys)}
        lo, hi, self.ends = [], [], []
        for i, code in enumerate(cells):
            assert len(code) == 4
            T = self.T[i]
            ends_i = []
            for axis, (ci, lab) in enumerate(((int(code[0]), code[1]), (int(code[2]), code[3]))):
                eL, eR = self.st.live[axis][ci]
                L, H = T.w[0] / 2, V - T.w[0] / 2                     # B1: w/2 <= z <= V - w/2
                if eL > 0:
                    L = max(L, eL + T.f[0] / 2)                        # B2: z - f/2 >= eL
                if eR < V:
                    H = min(H, eR - T.f[0] / 2)                        # B2: z + f/2 <= eR
                bands = [k for k in self.st.holebands[axis] if max(eL, k * S + D) < min(eR, (k + 1) * S)]
                if lab != "*":
                    assert len(bands) == 2 and bands[1] == bands[0] + 1, ("label needs two adjacent hole bands", bands)
                    k = bands[0]
                    g = (k + 1) * S
                    # exhaustiveness pieces (checked exactly): J minus C_{k+1} beyond it, J minus C_k before it
                    # label k: the piece of J beyond C_{k+1} is [(k+2)s, eR]; label k+1: the piece before C_k is
                    # [eL, ks + d]; each must be too short to hold A (length < sqrt2 - gamma <= f)
                    assert max(F(0), eR - (k + 2) * S) < F(1414213562, 10 ** 9) - GAM
                    assert max(F(0), k * S + D - eL) < F(1414213562, 10 ** 9) - GAM
                    if lab == str(k):          # A misses C_{k+1}:  z + f/2 <= g + d
                        H = min(H, g + D - T.f[0] / 2)
                    elif lab == str(k + 1):    # A misses C_k:      z - f/2 >= g
                        L = max(L, g + T.f[0] / 2)
                    else:                      # meets both:  z - f/2 <= g,  z + f/2 >= g + d
                        assert lab == "B", lab
                        H = min(H, g + T.f[1] / 2)
                        L = max(L, g + D - T.f[1] / 2)
                else:
                    assert len(bands) <= 1
                lo.append(L)
                hi.append(H)
                ends_i.append((eL, eR))
            self.ends.append(ends_i)
        for k in self.st.keys:
            b = self.st.cbox[k]
            lo += [b[0], b[2]]
            hi += [b[1], b[3]]
        self.lo0, self.hi0 = lo, hi
        self.nv = len(lo)

    def end(self, i, side):
        ex, ey = self.ends[i]
        E = {"L": ex[0], "R": ex[1], "B": ey[0], "T": ey[1]}[side]
        if not (0 < E < V):
            return None
        # E must be an end of an X4 interval (lines just outside E are 4-covered)
        op = self.st.X4[0 if side in "LR" else 1]
        if side in "LB":
            assert any(b == E for (a, b) in op)
        else:
            assert any(a == E for (a, b) in op)
        return E

    def covering(self, E, side):
        """the cores guaranteed (with the job's core boxes) to cover the lines just outside E; sorted along the
        other axis with disjoint centre boxes; None unless exactly four."""
        ax = 0 if side in "LR" else 1
        o = 1 - ax
        out = []
        for k in self.st.keys:
            b = self.st.cbox[k]
            cmin, cmax = b[2 * ax], b[2 * ax + 1]          # centre range along ax
            pplus, pminus_s = cmax - S / 2, cmin + S / 2  # P+ and P- + s
            if side in "LB":
                ok = pplus < E <= pminus_s                # lines x in (E - eta, E)
            else:
                ok = pplus <= E < pminus_s                # lines x in (E, E + eta)
            if ok:
                out.append(k)
        if len(out) != 4:
            return None
        out.sort(key=lambda k: self.st.cbox[k][2 * o])
        for p_, q_ in zip(out, out[1:]):
            if not self.st.cbox[p_][2 * o + 1] <= self.st.cbox[q_][2 * o]:
                return None
        return out


class Node:
    def __init__(self, job, lo, hi):
        self.job, self.lo, self.hi = job, lo, hi
        self.empty = any(a > b for a, b in zip(lo, hi))
        if not self.empty:
            self.zeta = [(a + b) / 2 for a, b in zip(lo, hi)]
            self.hw = [(b - a) / 2 for a, b in zip(lo, hi)]

    def split(self, j, c, side):
        lo, hi = list(self.lo), list(self.hi)
        if side == "lo":
            hi[j] = min(hi[j], c)
        else:
            lo[j] = max(lo[j], c)
        return Node(self.job, lo, hi)

    # ---- GE rows as TERMS:  sum_t a_t * L_t(z) >= beta, where a_t is an interval containing the true
    # (tilt-dependent) coefficient and L_t is an EXACT affine form {var: rational, None: constant}.  The same true
    # a_t multiplies the whole form, so centring gives  sum_t a_t L_t(delta) >= beta - sum_t a_t L_t(zeta)
    # (L_t(delta) = linear part), i.e. the centred LE row  sum_j (-sum_t a_t L_t[j]) delta_j <= hi(sum_t a_t L_t(zeta) - beta).
    def ge(self, terms, beta):
        tot = neg(beta)
        coef = {}
        z = self.zeta
        for a, L in terms:
            val = L.get(None, 0)
            for j, e in L.items():
                if j is None:
                    continue
                val += e * z[j]
                c = scal(-e, a)
                coef[j] = add(coef[j], c) if j in coef else c
            tot = add(tot, mul(a, P(val)))
        return coef, tot[1]

    def row(self, name):
        job = self.job
        p = name.split(":")
        fam = p[0]
        one = P(1)
        if fam == "pk":
            return self.row_pk(int(p[1]), p[2], p[3], p[4] if len(p) > 4 else None)
        if fam == "tt":
            i, j, code = int(p[1]), int(p[2]), p[3]
            assert 0 <= i < j < job.N
            o, k, g = int(code[0]), code[1], int(code[2:])
            assert o in (i, j) and k in "uv" and g in (1, -1) and code[2:] in ("+1", "-1")
            To, Tq = job.T[o], job.T[j if o == i else i]
            n = To.u if k == "u" else To.v
            K = add(P(HALF), scal(HALF, add(absv(dot(n, Tq.u)), absv(dot(n, Tq.v)))))
            # g n.(z_j - z_i) >= 1/2 + (|n.u_q| + |n.v_q|)/2   (SAT, owner o's normal n)
            return self.ge([(scal(g, n[0]), {2 * j: 1, 2 * i: -1}), (scal(g, n[1]), {2 * j + 1: 1, 2 * i + 1: -1})], K)
        if fam == "tc":
            i, key, opt = int(p[1]), p[2], p[3]
            T = job.T[i]
            X, Y, CX, CY = 2 * i, 2 * i + 1, job.cvar[key], job.cvar[key] + 1
            K1 = scal(HALF, add(T.w, P(S)))                  # (w + s)/2: T half-width w/2 + core half-width s/2
            if opt == "xr":
                return self.ge([(one, {X: 1, CX: -1})], K1)   # T right of core:  x - Xc >= (w+s)/2
            if opt == "xl":
                return self.ge([(one, {CX: 1, X: -1})], K1)
            if opt == "yu":
                return self.ge([(one, {Y: 1, CY: -1})], K1)
            if opt == "yd":
                return self.ge([(one, {CY: 1, Y: -1})], K1)
            assert opt in ("u+", "u-", "v+", "v-"), opt
            n = T.u if opt[0] == "u" else T.v
            g = 1 if opt[1] == "+" else -1
            K = add(P(HALF), scal(S / 2, T.w))              # 1/2 + s(|n_x|+|n_y|)/2 = 1/2 + s w/2
            return self.ge([(scal(g, n[0]), {CX: 1, X: -1}), (scal(g, n[1]), {CY: 1, Y: -1})], K)   # g n.(C - z) >= K
        if fam == "ch":
            ax, a_, b_ = p[1], p[2], p[3]
            assert ax in "xy" and a_ != b_ and len(p) == 4
            A, B = job.st.cbox[a_], job.st.cbox[b_]
            i = 0 if ax == "x" else 1
            o = 1 - i
            assert max(A[2 * o + 1], B[2 * o + 1]) - min(A[2 * o], B[2 * o]) <= D, "ch: |dother| <= d not guaranteed"
            assert A[2 * i + 1] <= B[2 * i], "ch: order not guaranteed"
            return self.ge([(one, {job.cvar[b_] + i: 1, job.cvar[a_] + i: -1})], P(SIG0))
        if fam == "aa":
            assert "aa" in job.strong and len(p) == 4
            a_, b_, opt = p[1], p[2], p[3]
            assert a_ < b_ and a_ in job.cvar and b_ in job.cvar and len(opt) == 3
            prim, s1, s2 = opt[0], (1 if opt[1] == "+" else -1), (1 if opt[2] == "+" else -1)
            assert prim in "xy" and opt[1] in "+-" and opt[2] in "+-"
            kx, ky = (F(s1), F(s2) * EPS) if prim == "x" else (F(s2) * EPS, F(s1))
            # Lemma S1: kx (Xb - Xa) + ky (Yb - Ya) >= 1
            return self.ge([(one, {job.cvar[b_]: kx, job.cvar[a_]: -kx, job.cvar[b_] + 1: ky, job.cvar[a_] + 1: -ky})], one)
        if fam == "ta":
            assert "ta" in job.strong and len(p) == 4
            i, key, opt = int(p[1]), p[2], p[3]
            T = job.T[i]
            X, Y, CX, CY = 2 * i, 2 * i + 1, job.cvar[key], job.cvar[key] + 1
            K = P((1 + T.W) / 2)                               # Lemma S2
            if opt[0] in "uv":
                assert len(opt) == 2 and opt[1] in "+-"
                n = T.u if opt[0] == "u" else T.v
                g = 1 if opt[1] == "+" else -1
                return self.ge([(scal(g, n[0]), {CX: 1, X: -1}), (scal(g, n[1]), {CY: 1, Y: -1})], K)
            assert len(opt) == 3 and opt[0] in "xy" and opt[1] in "+-" and opt[2] in "+-"
            s1, s2 = (1 if opt[1] == "+" else -1), (1 if opt[2] == "+" else -1)
            kx, ky = (F(s1), F(s2) * EPS) if opt[0] == "x" else (F(s2) * EPS, F(s1))
            return self.ge([(one, {CX: kx, X: -kx, CY: ky, Y: -ky})], K)
        raise ValueError(name)

    def row_pk(self, i, side, opt, part):
        job = self.job
        T = job.T[i]
        E = job.end(i, side)
        assert E is not None
        X, Y = 2 * i, 2 * i + 1
        z = X if side in "LR" else Y
        hw = scal(HALF, T.w)
        one = P(1)
        if opt == "np":
            assert part is None
            if side in "LB":
                return self.ge([(one, {z: 1})], add(P(E), hw))           # z - w/2 >= E
            return self.ge([(one, {z: -1})], sub(hw, P(E)))              # z + w/2 <= E
        assert opt[0] == "m" and opt[1:] in ("0", "1", "2", "3", "4")
        m = int(opt[1:])
        if part == "p":
            if side in "LB":
                return self.ge([(one, {z: -1})], neg(add(P(E), hw)))     # z - w/2 <= E
            return self.ge([(one, {z: 1})], sub(P(E), hw))               # z + w/2 >= E
        nlo, nhi = T.ext[side]
        if part in ("lo", "hi"):
            n = nlo if part == "lo" else nhi
            t = F(m) if part == "lo" else F(m) + GAM
            Pt = (E, t) if side in "LR" else (t, E)
            # n.(Pt - z) >= 1/2
            return self.ge([(n[0], {X: -1, None: Pt[0]}), (n[1], {Y: -1, None: Pt[1]})], P(HALF))
        assert part in ("lc", "hc"), part
        cov = job.covering(E, side)
        assert cov is not None
        if part == "lc":
            assert m >= 1
            key, n, sh = cov[m - 1], nlo, S / 2        # far edge of core m-1 (below / left of the T chord)
        else:
            assert m <= 3
            key, n, sh = cov[m], nhi, -S / 2           # near edge of core m (above / right of the T chord)
        if side in "LR":
            vc = job.cvar[key] + 1
            # n.((E, Yc + sh) - z) >= 1/2
            return self.ge([(n[0], {X: -1, None: E}), (n[1], {Y: -1, vc: 1, None: sh})], P(HALF))
        vc = job.cvar[key]
        return self.ge([(n[0], {X: -1, vc: 1, None: sh}), (n[1], {Y: -1, None: E})], P(HALF))

    def options(self, dname):
        job = self.job
        p = dname.split(":")
        if p[0] == "pk":
            assert len(p) == 3
            i, side = int(p[1]), p[2]
            assert 0 <= i < job.N and side in "LRBT"
            E = job.end(i, side)
            assert E is not None
            cov = job.covering(E, side)
            out = {"np": [dname + ":np"]}
            for m in range(5):
                rows = [f"{dname}:m{m}:p", f"{dname}:m{m}:lo", f"{dname}:m{m}:hi"]
                if cov is not None:
                    if m >= 1:
                        rows.append(f"{dname}:m{m}:lc")
                    if m <= 3:
                        rows.append(f"{dname}:m{m}:hc")
                out[f"m{m}"] = rows
            return out
        if p[0] == "tt":
            assert len(p) == 3
            i, j = int(p[1]), int(p[2])
            assert 0 <= i < j < job.N
            out = {}
            for o in (i, j):
                for k in "uv":
                    for g in (1, -1):
                        out[f"{o}{k}{'+' if g > 0 else '-'}"] = [f"tt:{i}:{j}:{o}{k}{'+1' if g > 0 else '-1'}"]
            return out
        if p[0] == "tc":
            assert len(p) == 3 and 0 <= int(p[1]) < job.N and p[2] in job.cvar
            return {o: [f"{dname}:{o}"] for o in ("xr", "xl", "yu", "yd", "u+", "u-", "v+", "v-")}
        if p[0] == "aa":
            assert "aa" in job.strong and len(p) == 3 and p[1] < p[2] and p[1] in job.cvar and p[2] in job.cvar
            return {f"{pr}{a}{b}": [f"{dname}:{pr}{a}{b}"] for pr in "xy" for a in "+-" for b in "+-"}
        if p[0] == "ta":
            assert "ta" in job.strong and len(p) == 3 and 0 <= int(p[1]) < job.N and p[2] in job.cvar
            ops = [k + g for k in "uv" for g in "+-"] + [pr + a + b for pr in "xy" for a in "+-" for b in "+-"]
            return {o: [f"{dname}:{o}"] for o in ops}
        raise ValueError(dname)

    def margin(self, pairs):
        """exact Farkas margin -(sum y rhs_hi + sum max|S_j| hw_j); > 0 excludes the whole node box."""
        Slo, Shi = {}, {}
        rhs = F(0)
        for name, y in pairs:
            coef, r = self.row(name)
            rhs += y * r
            for j, c in coef.items():
                Slo[j] = Slo.get(j, 0) + y * c[0]
                Shi[j] = Shi.get(j, 0) + y * c[1]
        slack = F(0)
        for j in Slo:
            slack += max(abs(Slo[j]), abs(Shi[j])) * self.hw[j]
        return -(rhs + slack)


def check(node, tree, allowed, st):
    if "e" in tree:
        assert node.empty, "empty-box leaf on a nonempty box"
        st["leaves"] += 1
        st["empty"] += 1
        return
    assert not node.empty, "non-empty node expected"
    if "f" in tree:
        pairs = []
        for name, y in tree["f"]:
            assert name in allowed or name.startswith("ch:"), ("row not on path", name)
            y = F(y)
            assert y > 0
            pairs.append((name, y))
            fam = name.split(":")[0]
            st["fam"][fam] = st["fam"].get(fam, 0) + 1
        mg = node.margin(pairs)
        assert mg > 0, ("Farkas margin not positive", float(mg))
        st["leaves"] += 1
        nm = mg / sum(y for _, y in pairs)
        if nm < st["minmarg"]:
            st["minmarg"] = nm
        return
    if "z" in tree:
        j, c = int(tree["z"][0]), F(tree["z"][1])
        assert 0 <= j < node.job.nv and set(tree.keys()) == {"z", "lo", "hi"}
        check(node.split(j, c, "lo"), tree["lo"], allowed, st)
        check(node.split(j, c, "hi"), tree["hi"], allowed, st)
        st["z"] += 1
        return
    dn = tree["b"]
    opts = node.options(dn)
    assert set(tree["c"].keys()) == set(opts.keys()), ("options incomplete", dn)
    st["b"] += 1
    st["disj"][dn.split(":")[0]] = st["disj"].get(dn.split(":")[0], 0) + 1
    for on, subt in tree["c"].items():
        check(node, subt, allowed | frozenset(opts[on]), st)


def verify_record(holes, cells, signs, box, strong, tree, st=None):
    if st is None:
        st = new_stats()
    job = Job(holes, cells, signs, box, strong)
    check(Node(job, job.lo0, job.hi0), tree, frozenset(), st)
    return st


def new_stats():
    return {"leaves": 0, "empty": 0, "z": 0, "b": 0, "minmarg": F(10 ** 9), "fam": {}, "disj": {}}


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def main():
    if sys.argv[1] == "--point":
        for path in sys.argv[2:]:
            c = json.load(open(path))
            st = verify_record(c["holes"], c["cells"], c["signs"], c["box"], c["strong"], c["tree"])
            print(os.path.basename(path), c["cells"], c["signs"], c["box"], "leaves", st["leaves"], "minmarg %.3e" % float(st["minmarg"]), "XK CERT OK")
        print("XK POINT PASS")
        return
    out, bases = sys.argv[1], sys.argv[2:]
    samp = os.environ.get("XK_SAMPLE")
    kmod, rmod = (int(samp.split(":")[0]), int(samp.split(":")[1])) if samp else (1, 0)
    res = json.load(open(out)) if os.path.exists(out) else {}
    for base in bases:
        name = os.path.basename(base)
        if name in res and res[name].get("ok") and res[name].get("sample") == [kmod, rmod]:
            print(name, "already done", flush=True)
            continue
        t0 = time.time()
        hdr = json.load(open(base + ".header.json"))
        st = new_stats()
        boxes, nrec, nchk = [], 0, 0
        with gzip.open(base + ".jsonl.gz", "rt") as fh:
            for idx, line in enumerate(fh):
                r = json.loads(line)
                boxes.append(r["box"])
                nrec += 1
                if idx % kmod != rmod:
                    continue
                verify_record(hdr["holes"], hdr["cells"], hdr["signs"], r["box"], hdr["strong"], r["tree"], st)
                nchk += 1
        res[name] = {"cells": hdr["cells"], "signs": hdr["signs"], "holes": hdr["holes"], "strong": sorted(hdr["strong"]),
                     "sym01": hdr.get("sym01", False), "derived_from": hdr.get("derived_from"),
                     "records": nrec, "records_checked": nchk, "sample": [kmod, rmod], "leaves": st["leaves"], "empty": st["empty"],
                     "z": st["z"], "b": st["b"], "minmarg": "%.4e" % float(st["minmarg"]), "fam": st["fam"], "disj": st["disj"],
                     "cert_sha256": sha(base + ".jsonl.gz"), "header_sha256": sha(base + ".header.json"), "ok": True,
                     "secs": round(time.time() - t0, 1)}
        print(name, hdr["cells"], hdr["signs"], "records", nrec, "checked", nchk, "leaves", st["leaves"],
              "minmarg %.3e" % float(st["minmarg"]), "%.0fs" % (time.time() - t0), flush=True)
        json.dump(res, open(out + ".tmp", "w"), indent=1, sort_keys=True)
        os.replace(out + ".tmp", out)
    print("XK VERIFY PASS (all checked records valid under the auditor's own rows)")


if __name__ == "__main__":
    main()
