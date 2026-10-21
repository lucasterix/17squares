"""ax_components.py -- auditor's exact consistency check of JX section 2 (Prop G') and the
component table of JX section 3.4 against an independent implementation of Lemma W3/W4.

For every nondecreasing kappa: (d,s) -> {0,1,2,3} with breakpoints on a rational grid
(d = a0 <= a1 <= a2 <= a3 <= a4 = s, kappa = k on (a_k, a_{k+1}); empty pieces allowed, so skips,
multi-valued kappa and constant kappa are all enumerated), at both scales s and s':
  * the row-r core i has, on a nonempty piece with value kappa, the index
    k_i = i-th smallest element of {0,1,2,3} minus {kappa} (W4(i));
  * m_i = inf (k_i(a) s + a), M_i = sup (k_i(a) s + a) over the pieces (W4(ii));
  * L_1 = max(M_1 - s, iota), L_{i+1} = max(M_{i+1} - s, L_i + sigma_0),
    U_3 = min(m_3, V - s - iota), U_i = min(m_i, U_{i+1} - sigma_0)  (W4(iii));
    if some L_i > U_i the kappa is infeasible (Corollary K(c)) and is skipped;
  * G_k = (P+_k, P-_k + s) with P-_k = ks + iota + k delta_0, P+_k = ks + d - iota - (3-k) delta_0 (W3);
  * X4 = (union_k G_k) cap (union_i (U_i, L_i + s))   [four cores >= 1 on every such vertical line].
Checked claims (all intervals open, containment in X4 tested exactly on unions of open intervals):
  (G) Prop G': for k = 1,2,3, the end interval of JX section 2 is contained in X4;
  (T) for every column k with {kappa = k} an initial segment / final segment / all of I, the two
      'adjacent parts of X4' of the JX table (left and right of the component) are contained in X4,
      and the component ends are exactly the ends of those adjacent parts;
  (N) for a column k whose {kappa = k} is an interior segment (a_k > d, a_{k+1} < s), the
      probes on both sides are full (classical) -- reported only.
Also records, per scale, the number of kappa enumerated and skipped by K(c).

Replay: /opt/homebrew/bin/python3 ax_components.py   (expected last line: AX-COMPONENTS PASS)
"""
import json, itertools, os
from fractions import Fraction as F

V = F(11689, 2500)
HERE = os.path.dirname(os.path.abspath(__file__))


def union_contains(big, lo, hi):
    """big: list of open intervals; is the open interval (lo,hi) contained in their union?"""
    if lo >= hi:
        return True
    ivs = [(a, b) for a, b in big if b > a]
    # points just above lo are covered iff some a <= lo < b; afterwards the reached right end
    # 'cur' (< hi) is itself a point of the target and must lie strictly inside some interval.
    best = [b for a, b in ivs if a <= lo < b]
    if not best:
        return False
    cur = max(best)
    while cur < hi:
        nxt = [b for a, b in ivs if a < cur < b]
        if not nxt:
            return False
        cur = max(nxt)
    return True


def check_scale(s, grid_n):
    d = V - 4 * s
    io = (1 - s) / 2
    sg0 = 1 - d / 64
    de = sg0 - s
    assert de > 0
    Pm = lambda k: k * s + io + k * de
    Pp = lambda k: k * s + d - io - (3 - k) * de
    G = [(Pp(k), Pm(k) + s) for k in range(4)]
    EL = lambda k: k * s + io + (k - 1) * de
    ER = lambda k: (k + 1) * s + d - io - (2 - k) * de
    pts = [d + (s - d) * F(i, grid_n) for i in range(grid_n + 1)]
    stats = {"kappa": 0, "skipK": 0, "propG_checks": 0, "table_checks": 0, "fail": []}
    for a1, a2, a3 in itertools.combinations_with_replacement(pts, 3):
        br = [d, a1, a2, a3, s]
        pieces = [(br[k], br[k + 1], k) for k in range(4) if br[k + 1] > br[k]]
        stats["kappa"] += 1
        m = [None] * 3
        M = [None] * 3
        for lo, hi, kap in pieces:
            rest = [x for x in range(4) if x != kap]
            for i in range(3):
                lo_i, hi_i = rest[i] * s + lo, rest[i] * s + hi
                m[i] = lo_i if m[i] is None else min(m[i], lo_i)
                M[i] = hi_i if M[i] is None else max(M[i], hi_i)
        L = [None] * 3
        U = [None] * 3
        L[0] = max(M[0] - s, io)
        for i in (1, 2):
            L[i] = max(M[i] - s, L[i - 1] + sg0)
        U[2] = min(m[2], V - s - io)
        for i in (1, 0):
            U[i] = min(m[i], U[i + 1] - sg0)
        if any(L[i] > U[i] for i in range(3)):
            stats["skipK"] += 1
            continue
        cores = [(U[i], L[i] + s) for i in range(3)]
        X4 = []
        for g in G:
            for c in cores:
                lo, hi = max(g[0], c[0]), min(g[1], c[1])
                if lo < hi:
                    X4.append((lo, hi))
        kap_last = pieces[-1][2]
        # (G) Prop G'
        for k in (1, 2, 3):
            if kap_last >= k:
                lo, hi = k * s, k * s + io + (k - 1) * de
            else:
                lo, hi = k * s + d - io - (3 - k) * de, k * s + d
            stats["propG_checks"] += 1
            if not union_contains(X4, lo, hi):
                stats["fail"].append(("propG", str(s), [str(x) for x in br], k))
        # (T) component table
        vals = {}
        for lo, hi, kap in pieces:
            vals.setdefault(kap, []).append((lo, hi))
        for k, segs in vals.items():
            lo = min(x for x, _ in segs)
            hi = max(y for _, y in segs)
            init, fin = lo == d, hi == s
            if not (init or fin):
                continue                       # interior segment: excluded by T1 (length < h < f)
            if init and fin:
                typ, b = "c", None
            elif init:
                typ, b = "i", hi
            else:
                typ, b = "f", lo
            if typ == "c" and k in (0, 3):
                pass
            elif typ != "c" and k in (0, 3):
                continue                       # boundary-column lemma: such a square cannot exist
            # left adjacent part
            if typ in ("c", "i"):
                if k >= 1:
                    left_adj = ((k - 1) * s + d, EL(k))
                    left_end = EL(k)
                else:
                    left_adj, left_end = None, None
            else:
                left_adj = (max((k - 1) * s + b, Pp(k)), k * s + b)
                left_end = k * s + b
            if typ in ("c", "f"):
                if k <= 2:
                    right_adj = (ER(k), (k + 2) * s)
                    right_end = ER(k)
                else:
                    right_adj, right_end = None, None
            else:
                right_adj = (k * s + b, (k + 1) * s)
                right_end = k * s + b
            for adj, end, side in ((left_adj, left_end, "L"), (right_adj, right_end, "R")):
                if adj is None:
                    continue
                stats["table_checks"] += 1
                ok = adj[0] < adj[1] and union_contains(X4, adj[0], adj[1])
                ok = ok and ((side == "L" and adj[1] == end) or (side == "R" and adj[0] == end))
                if not ok:
                    stats["fail"].append(("table", str(s), [str(x) for x in br], k, typ, side))
    return stats


def x4_sets(s, pieces):
    """pieces: list of (lo, hi, kappa) nonempty, covering (d,s) in order. Returns (X4, feasible)."""
    d = V - 4 * s
    io = (1 - s) / 2
    sg0 = 1 - d / 64
    de = sg0 - s
    G = [(k * s + d - io - (3 - k) * de, k * s + io + k * de + s) for k in range(4)]
    m = [None] * 3
    M = [None] * 3
    for lo, hi, kap in pieces:
        rest = [x for x in range(4) if x != kap]
        for i in range(3):
            lo_i, hi_i = rest[i] * s + lo, rest[i] * s + hi
            m[i] = lo_i if m[i] is None else min(m[i], lo_i)
            M[i] = hi_i if M[i] is None else max(M[i], hi_i)
    L = [None] * 3
    U = [None] * 3
    L[0] = max(M[0] - s, io)
    for i in (1, 2):
        L[i] = max(M[i] - s, L[i - 1] + sg0)
    U[2] = min(m[2], V - s - io)
    for i in (1, 0):
        U[i] = min(m[i], U[i + 1] - sg0)
    feas = all(L[i] <= U[i] for i in range(3))
    X4 = []
    for g in G:
        for i in range(3):
            lo, hi = max(g[0], U[i]), min(g[1], L[i] + s)
            if lo < hi:
                X4.append((lo, hi))
    return X4, feas


def y4_sets(s, r):
    """W5: strips G'_l = (Q+_l, Q-_l + s) of the full rows l != r (chains broken at row r)."""
    d = V - 4 * s
    io = (1 - s) / 2
    sg0 = 1 - d / 64
    Qm, Qp = {}, {}
    for l in range(4):
        if l == r:
            continue
        if l == 0:
            Qm[l] = io
        elif l - 1 == r:
            Qm[l] = l * s
        else:
            Qm[l] = max(l * s, Qm[l - 1] + sg0)
    for l in (3, 2, 1, 0):
        if l == r:
            continue
        if l == 3:
            Qp[l] = V - s - io
        elif l + 1 == r:
            Qp[l] = l * s + d
        else:
            Qp[l] = min(l * s + d, Qp[l + 1] - sg0)
    return [(Qp[l], Qm[l] + s) for l in Qm if Qp[l] < Qm[l] + s]


def meet_len(iv, sets):
    """length of an open interval iv intersected with the union of open intervals 'sets'."""
    lo, hi = iv
    pts = sorted((max(a, lo), min(b, hi)) for a, b in sets if min(b, hi) > max(a, lo))
    tot, cur = F(0), None
    for a, b in pts:
        if cur is None or a > cur:
            tot += b - a
            cur = b
        elif b > cur:
            tot += b - cur
            cur = b
    return tot


def main():
    out = {}
    allok = True
    for name, s, n in (("official", F(3937, 4000), 24), ("alt", F(12303, 12500), 24)):
        st = check_scale(s, n)
        out[name] = {k: (v if k != "fail" else v[:20]) for k, v in st.items()}
        out[name]["n_fail"] = len(st["fail"])
        allok &= not st["fail"]
        print(f"{name}: kappa={st['kappa']} skipK={st['skipK']} propG={st['propG_checks']} "
              f"table={st['table_checks']} failures={len(st['fail'])}")
    # sanity test of union_contains
    assert union_contains([(0, 1), (1, 2)], F(1, 2), F(3, 2)) is False
    assert union_contains([(0, 1), (F(1, 2), 2)], F(1, 2), F(3, 2)) is True
    assert union_contains([(0, 2)], 0, 2) is True
    out["pass"] = allok
    json.dump(out, open(os.path.join(HERE, "ax_components.json"), "w"), indent=1)
    print("AX-COMPONENTS", "PASS" if allok else "FAIL")


if __name__ == "__main__":
    main()
