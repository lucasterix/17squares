"""A8b: largest pairwise interior-disjoint family of Corollary 8 features on E1V / E1R, with the clean
corners taken in the LITERAL sense of VOID2.tex (holders of R1, R2 may be tilted squares meeting the box)
and, for comparison, in the REPAIRED sense (holders off the box).

Candidates (all exact; values as in the displayed sum of Cor. 8, k = 0 on E1):
  clean triangles (v0 / ve), qualifying contacts (pi_c each), Cor. 5 pockets (|Pi| - (|M|^2+g^2)/4),
  clean corners (kappa with region K', or kappa_s with region Tri(phi) cap {x,y>eps0}).
Conflict graph by exact positive-area intersection; exact max-weight independent set per connected
component (branch and bound).  Any family printed is re-verified exactly (pairwise interior-disjoint,
every corner re-checked against the literal definition).
Replay: python teams/team-b/runs/20260922-01/struct-void2-adv/adv_cor8_family.py
"""
from fractions import Fraction as F
import sys
import time
from adv_kernel import (load_e1v, load_e1r, verts, tan_tilt, inter_area, area, ccw, V, fl, rect,
                        inside_convex)
from adv_regions import (clean_triangles, qualifying_contacts, all_pockets, KPL, to_glob,
                         local_orientation, tri_region, KAPPA, KAPPA_S, EPS0)
import adv_corner_scan as SCAN


def corner_candidates(sq, L, which):
    out = []
    classes = SCAN.scan(sq, L, 'scan', verbose=False)
    for cl in classes:
        if which == 'repaired' and not cl['legit']:
            continue
        sx, sy = cl['sx'], cl['sy']
        pts = []
        allv = [p for pc in cl['pieces'] for p in pc]
        for dvec in [(1, 1), (1, -1), (-1, 1), (-1, -1), (1, 0), (-1, 0), (0, 1), (0, -1)]:
            pts.append(max(allv, key=lambda p: dvec[0] * p[0] + dvec[1] * p[1]))
        for pc in cl['pieces']:
            pts.append((sum(p[0] for p in pc) / len(pc), sum(p[1] for p in pc) / len(pc)))
        pts = list(dict.fromkeys(pts))
        for j, c in enumerate(pts):
            ok, meet, holders_meet = verify_corner(sq, L, c, sx, sy, cl['A'], cl['B'])
            if not ok:
                continue
            if which == 'repaired' and holders_meet:
                continue
            Kg = to_glob(KPL, c, sx, sy)
            name = f'K{cl["A"]}/{cl["B"]}({sx:+d}{sy:+d})#{j}'
            out.append(dict(kind='corner', name=name, polys=[Kg], value=KAPPA, c=c, sx=sx, sy=sy,
                            A=cl['A'], B=cl['B'], legit=not holders_meet))
            ors = {local_orientation(q, sx, sy) for q in sq if q['i'] in meet}
            if len(ors) == 1 and None not in ors:
                (cp, sp) = ors.pop()
                Tg = to_glob(tri_region(cp, sp), c, sx, sy)
                if all(0 <= p[0] <= L and 0 <= p[1] <= L for p in Tg) and area(Tg) >= KAPPA_S:
                    out.append(dict(kind='corner_s', name=name + 's', polys=[Tg], value=KAPPA_S, c=c, sx=sx,
                                    sy=sy, A=cl['A'], B=cl['B'], legit=not holders_meet))
    return out


def verify_corner(sq, L, c, sx, sy, A, B):
    """literal Cor. 8 definition at corner point c (exact).  Returns (ok, squares meeting the box,
    holders meeting the box)."""
    def G(P):
        return [(c[0] + sx * p[0], c[1] + sy * p[1]) for p in P]
    R1 = G(SCAN.R1L)
    R2 = G(SCAN.R2L)

    def held(R, H):
        if H == 'wall':
            xs = [p[0] for p in R]
            ys = [p[1] for p in R]
            return max(xs) <= 0 or min(xs) >= L or max(ys) <= 0 or min(ys) >= L
        q = next(q for q in sq if q['i'] == H)
        return all(inside_convex(z, verts(q)) for z in R)
    ok = held(R1, A) and held(R2, B)
    box = ccw(G(SCAN.BOXL))
    meet = [q['i'] for q in sq if inter_area(verts(q), box) > 0]
    ok = ok and all(tan_tilt(q) >= F(3, 4) for q in sq if q['i'] in meet)
    ok = ok and all(0 <= p[0] <= L and 0 <= p[1] <= L for p in G(KPL))
    return ok, meet, [h for h in (A, B) if h in meet]


def bbox(P):
    return (min(p[0] for p in P), max(p[0] for p in P), min(p[1] for p in P), max(p[1] for p in P))


def conflict(r, s):
    for P in r['polys']:
        for Q in s['polys']:
            a, b = r['bb'], s['bb']
            if a[1] <= b[0] or b[1] <= a[0] or a[3] <= b[2] or b[3] <= a[2]:
                continue
            if inter_area(P, Q) > 0:
                return True
    return False


def mwis(nodes, adj, w):
    """exact max-weight independent set (branch and bound) on a small component"""
    nodes = sorted(nodes, key=lambda n: -w[n])
    best = [F(0), []]

    def rec(cand, cur, val):
        if not cand:
            if val > best[0]:
                best[0], best[1] = val, list(cur)
            return
        if val + sum(w[n] for n in cand) <= best[0]:
            return
        n = cand[0]
        rest = cand[1:]
        rec([m for m in rest if m not in adj[n]], cur + [n], val + w[n])
        rec(rest, cur, val)
    rec(nodes, [], F(0))
    return best


def run(sq, L, label, which):
    t = time.time()
    cands = []
    cands += clean_triangles(sq, L)
    cands += qualifying_contacts(sq)
    cands += all_pockets(sq)
    cands += corner_candidates(sq, L, which)
    for r in cands:
        allp = [p for P in r['polys'] for p in P]
        r['bb'] = bbox(allp)
    n = len(cands)
    adj = {i: set() for i in range(n)}
    for i in range(n):
        for j in range(i + 1, n):
            if conflict(cands[i], cands[j]):
                adj[i].add(j)
                adj[j].add(i)
    w = {i: cands[i]['value'] for i in range(n)}
    seen, comps = set(), []
    for i in range(n):
        if i in seen:
            continue
        stack, comp = [i], []
        seen.add(i)
        while stack:
            u = stack.pop()
            comp.append(u)
            for v in adj[u]:
                if v not in seen:
                    seen.add(v)
                    stack.append(v)
        comps.append(comp)
    total, family = F(0), []
    for comp in comps:
        val, fam = mwis(comp, adj, w)
        total += val
        family += fam
    # exact re-verification of the family
    for a in family:
        for b in family:
            if a < b:
                for P in cands[a]['polys']:
                    for Q in cands[b]['polys']:
                        assert inter_area(P, Q) == 0
    kinds = {}
    for i in family:
        k = cands[i]['kind'] + ('' if cands[i]['kind'] not in ('corner', 'corner_s') else
                                ('(valid)' if cands[i]['legit'] else '(bogus)'))
        kinds.setdefault(k, [0, F(0)])
        kinds[k][0] += 1
        kinds[k][1] += cands[i]['value']
    B = V * V - 17
    print(f'    {label} [{which} corners]: {n} candidates, {len(comps)} components, '
          f'max disjoint family value {fl(total)} vs V^2-17 = {fl(B)} -> '
          f'{"EXCEEDS (E1 inside the excluded domain)" if total > B else "below"}   ({time.time() - t:.0f} s)')
    for k, (m, v) in sorted(kinds.items()):
        print(f'      {k:18s} {m:3d}  {fl(v)}')
    return total, [cands[i] for i in family]


if __name__ == '__main__':
    for label, loader in (('E1V', load_e1v), ('E1R', load_e1r)):
        sq = loader()
        print(f'A8b {label}: maximum Cor. 8 left-hand side over pairwise disjoint feature families')
        for which in ('repaired', 'literal'):
            tot, fam = run(sq, V, label, which)
            if which == 'literal':
                for r in fam:
                    if r['kind'].startswith('corner'):
                        print(f'        {r["name"]:28s} value {fl(r["value"])}  c=({float(r["c"][0]):.5f},'
                              f'{float(r["c"][1]):.5f})  {"valid" if r["legit"] else "BOGUS"}')
            sys.stdout.flush()
