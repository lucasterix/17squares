"""kc_controls_moving.py -- positive control on an ACTUAL exact configuration of the MOVING pattern
si 185 = chain ((1,1),(1,2)) (a row slider in column 1, core q in the band closure [s+d, 2s]) plus the
fixed hole (2,0); the pattern used by the round-2 mcpairs of shard mov-c.

14 axis-parallel closed unit A squares (lower-left corners below; column 3 flush with the right wall),
one T square (sign -1) in the hole region (2,0) whose rightmost vertex pokes STRICTLY past the right end
E_R = 3.683475 of its x-component into the gap between A squares (3,0) and (3,1).  A small exact search
picks (tilt, vertex height, depth).  Checked exactly: containment and interior-disjointness (clipping);
the actual cores lie in kernel A's W14 PATTERN ranges (tokens in kernel A's order: slider first, then
fixed cells column by column); typing and the e-labels; the coupled relaxation at point tilt: truth in Z,
every ch row, every disjunction has a true option, and the option of the TRUE gap index at the poke
(read from the actual chords just right of E_R) holds INCLUDING lc/hc.  Prints KC_CONTROLS_MOVING PASS/FAIL.
"""
import os
import sys
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import xa_lib as X          # noqa: E402
import kc_coupled as KC     # noqa: E402
from kc_rowtests import poly, disjoint, inside_box, line_chord, cm   # noqa: E402

V, S, D, GAM, IOTA = X.V, X.S, X.D, X.GAM, X.IOTA
SI = 185


def config():
    ll = {}
    for l in range(4):
        ll[(0, l)] = (Fr(0), Fr(6, 5) * l)
        ll[(3, l)] = (V - 1, Fr(6, 5) * l)
    ll[(1, 0)] = (Fr(6, 5), Fr(0))
    ll["slider"] = (Fr(6, 5), Fr(18, 10) - IOTA)        # core q = 9/5 in [s+d, 2s]
    ll[(1, 3)] = (Fr(6, 5), Fr(18, 5))
    ll[(2, 1)] = (Fr(12, 5), Fr(3, 2))      # raised: core q = 3/2 + iota in [s, s+d]
    ll[(2, 2)] = (Fr(12, 5), Fr(5, 2))      # core q = 5/2 + iota in [2s, 2s+d]
    ll[(2, 3)] = (Fr(12, 5), Fr(18, 5))
    return {k: (x + Fr(1, 2), y + Fr(1, 2)) for k, (x, y) in ll.items()}


def token_order(key):
    """kernel A's token order for a pattern (pattern_struct): chain sliders first, then fixed cells
    k-major; returns the list of my labels in that order."""
    groups, holes = key
    order = []
    used = set()
    for g in groups:
        used |= set(g)
        order.append("slider")          # one slider for a two-cell chain
    for k in range(4):
        for l in range(4):
            if (k, l) not in used and (k, l) not in holes:
                order.append((k, l))
    return order


def main():
    fails = []
    key = X.moving_patterns()[SI]
    assert key == ((((1, 1), (1, 2)),), ((2, 0),)), key
    st = X.pattern_struct(key)
    A = config()
    order = token_order(key)
    assert len(order) == 14
    # the pattern's W14 ranges contain the actual cores
    for i, lab in enumerate(order):
        cx0, cx1, cy0, cy1 = st.cores[str(i)]
        C = A[lab]
        if not (cx0 <= C[0] <= cx1 and cy0 <= C[1] <= cy1):
            fails.append(("actual core outside its W14 pattern range", lab))
    ER = st.cx[0][1]
    found = None
    for mnum in list(range(20, 150, 10)) + list(range(150, 420, 10)):
        m = Fr(mnum, 1000)
        c, a = cm(m)
        w = c + a
        for dnum in (1, 2, 5, 10, 20, 50):
            delta = GAM * a * c * Fr(dnum, 1000)
            for ynum in range(1005, 1200, 5):
                yv = Fr(ynum, 1000)
                # sign -1: rightmost vertex = z + ((c+a)/2, (c-a)/2)
                z = (ER + delta - w / 2, yv - (c - a) / 2)
                PT = poly(z, m, -1)
                polys = [poly(C, Fr(0), 1) for C in A.values()]
                if not inside_box(PT) or not all(inside_box(P) for P in polys):
                    continue
                if all(disjoint(PT, P) for P in polys):
                    found = (z, m)
                    break
            if found:
                break
        if found:
            break
    if not found:
        print("KC_CONTROLS_MOVING FAIL no admissible configuration found")
        return
    z, m = found
    polys = [poly(C, Fr(0), 1) for C in A.values()]
    for i in range(len(polys)):
        for j in range(i + 1, len(polys)):
            if not disjoint(polys[i], polys[j]):
                fails.append(("A squares overlap", i, j))
    c, a = cm(m)
    w = c + a
    f = w - GAM * (w * w - 1)
    # typing and e-labels
    reg = []
    for comps, zc in ((st.cx, z[0]), (st.cy, z[1])):
        lo, hi = zc - f / 2, zc + f / 2
        hit = [i for i, (e0, e1, bands) in enumerate(comps) if e0 <= lo and hi <= e1]
        if len(hit) != 1:
            fails.append(("typing fails",))
            print("KC_CONTROLS_MOVING FAIL", fails)
            return
        e0, e1, bands = comps[hit[0]]
        met = [k for k in range(4) if max(lo, k * S + D) < min(hi, (k + 1) * S)]
        reg += [hit[0], f"e{met[0]}{met[-1]}"]
    cell = (reg[0], reg[1], reg[2], reg[3])
    inst = KC.CInst(st, [cell], [[m, m]], [-1])
    zz = [z[0], z[1]]
    for k in inst.keys:
        zz += [A[order[int(k)]][0], A[order[int(k)]][1]]
    if inst.empty or any(not (inst.lo[j] <= zz[j] <= inst.hi[j]) for j in range(len(zz))):
        fails.append(("truth outside Z",))
    nch = 0
    for ax in ("x", "y"):
        for p in inst.keys:
            for q in inst.keys:
                if p == q:
                    continue
                try:
                    coef, rhi = inst.row(f"ch:{ax}:{p}:{q}")
                except AssertionError:
                    continue
                nch += 1
                if sum(cc[0] * (zz[j] - inst.zeta[j]) for j, cc in coef.items()) > rhi:
                    fails.append(("ch violated", ax, p, q))

    def rv(name):
        coef, rhi = inst.row(name)
        return sum(cc[0] * (zz[j] - inst.zeta[j]) for j, cc in coef.items()) - rhi
    dn = [f"tc:0:{k}" for k in inst.keys] + [f"pk:0:{sd}" for sd in "LRBT" if inst.end(0, sd) is not None]
    for d in dn:
        if not any(all(rv(r) <= 0 for r in rows) for rows in inst.options(d).values()):
            fails.append(("no option holds", d))
    # the strict poke at R
    E = inst.end(0, "R")
    cov = inst.covering(0, "R")
    PT = poly(z, m, -1)
    cl = E + Fr(1, 10 ** 9)
    tch = line_chord(PT, 0, cl)
    achs = sorted(ch for ch in (line_chord(P, 0, cl) for P in polys) if ch is not None)
    mt = sum(1 for ch in achs if ch[1] <= tch[0])
    rows = inst.options("pk:0:R")[f"m{mt}"]
    slacks = {r.split(":")[-1]: float(-rv(r)) for r in rows}
    if cov is None or not any(r.endswith(("lc", "hc")) for r in rows):
        fails.append(("no linked rows at the poke",))
    if any(v < 0 for v in slacks.values()):
        fails.append(("true poke option fails", slacks))
    print("pattern", key, "cell", cell, "m", m, "sign -1, centre", [float(q) for q in z])
    print("ch rows", nch, "disjunctions", len(dn), "poke at R: E", E, "true m", mt, "covering", cov,
          "A chords on line", len(achs), "slacks", slacks)
    print("KC_CONTROLS_MOVING PASS" if not fails else f"KC_CONTROLS_MOVING FAIL {fails[:5]}")


if __name__ == "__main__":
    main()
