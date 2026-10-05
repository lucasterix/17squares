"""Probe: schließen jlevys verbotene Teilmuster (n17, 24-Zellen-Überdeckung) Knoten des gebundenen Klassenmodells?
(Cloud-Lauf 05.10.2026; Suche/Prüfung exakt rational, Ergebnis BEDINGT auf jlevys Zertifikate.)

Quelle: github.com/jlevy/squares, PR #307, Kopf 1525d4e03.  Zellen: Design 'ring-3-voronoi-8-tabbed-unique'
(packing/devtools/check_n17_capacity_one_cover.py, abgelegt als jl_cells.json), Behälter [0,U]^2 mit U = 1169/250,
Zentrenbox [1/2, U-1/2]^2, jede abgeschlossene Zelle fasst höchstens ein Zentrum (Autorenbeweis).  Zugelassene
verbotene Teilmuster (certified-sub-patterns.yaml, status admitted): W7, A, SW9, N1.  Semantik (TUTORIAL.md,
'Sub-pattern exclusion by containment'): k Quadrate, jedes mit Zentrum in seiner eigenen Zelle des Musters, im
Behälter der Seite U, beliebige Neigung, können nicht disjunkt liegen; ebenso für jedes D4-Bild.

Übertragung.  Eine Packung in [0,T]^2 (T < U) wird konzentrisch in [0,U]^2 gelegt (Verschiebung (U-T)/2); D4 des
T-Quadrats ist dann D4 des U-Quadrats.  Gebundene Klasse k (Box b_k, n_k Quadrate): jedes ihrer Quadrate hat ein
D4-Bild mit Zentrum in b_k, physisch also Zentrum in der Vereinigung der 8 Bilder von b_k ∩ [1/2,T-1/2]^2.
Kandidatenzellen der Klasse: alle Zellen, deren abgeschlossenes Polygon eines dieser Rechtecke trifft (Obermenge,
also sicher).  Jede Packung des Knotens hat einen Zustand (17 verschiedene Zellen, je Quadrat eine Kandidatenzelle
der eigenen Klasse).  Enthält JEDER solche Zustand ein D4-Bild eines verbotenen Musters, ist der Knoten leer –
unter der Bedingung, dass jlevys Zellkapazität und Musterzertifikate stimmen (von uns nicht nachgerechnet).

usage: python3 jlevy_cell_probe.py jl_cells.json TREE.json [NODE_ID ...]   (ohne IDs: alle offenen Knoten + Wurzel)
"""
import json, sys, itertools
from fractions import Fraction as Q

T = Q(4675530093604551, 10**15)
PATTERNS = {
    'W7': ['corner-SW', 'side-N0', 'side-W0', 'side-W1', 'side-W2', 'interior-SW', 'interior-W'],
    'A': ['interior-SW', 'interior-NW', 'interior-W', 'interior-S', 'interior-N', 'interior-SE'],
    'SW9': ['corner-SW', 'side-S0', 'side-N0', 'side-W0', 'side-W1', 'side-W2', 'interior-SW', 'interior-NW', 'interior-S'],
    'N1': ['corner-SW', 'corner-SE', 'corner-NW', 'side-S0', 'side-N0', 'side-W0', 'side-E0', 'side-S1', 'side-W1',
           'side-S2', 'side-N2', 'side-W2', 'side-E2', 'interior-W', 'interior-S', 'interior-N', 'interior-E'],
}


def d4(U):
    c = U / 2
    def mk(f):
        return lambda p: (c + f(p[0] - c, p[1] - c)[0], c + f(p[0] - c, p[1] - c)[1])
    fs = [lambda x, y: (x, y), lambda x, y: (-y, x), lambda x, y: (-x, -y), lambda x, y: (y, -x),
          lambda x, y: (-x, y), lambda x, y: (x, -y), lambda x, y: (y, x), lambda x, y: (-y, -x)]
    return [mk(f) for f in fs]


def rect_meets_poly(r, poly):
    """abgeschlossenes achsenparalleles Rechteck r=(x0,x1,y0,y1) gegen abgeschlossenes konvexes Polygon: Trennachsen."""
    x0, x1, y0, y1 = r
    rv = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    axes = [(Q(1), Q(0)), (Q(0), Q(1))]
    n = len(poly)
    for i in range(n):
        (ax, ay), (bx, by) = poly[i], poly[(i + 1) % n]
        axes.append((by - ay, ax - bx))
    for (nx, ny) in axes:
        pr = [nx * x + ny * y for x, y in rv]; pp = [nx * x + ny * y for x, y in poly]
        if max(pr) < min(pp) or max(pp) < min(pr):
            return False
    return True


def main():
    cj = json.load(open(sys.argv[1])); U = Q(cj['U'])
    cells = [(c['name'], [(Q(x), Q(y)) for x, y in c['vertices']]) for c in cj['cells']]
    names = [c[0] for c in cells]; idx = {nm: i for i, nm in enumerate(names)}
    G = d4(U)
    # D4-Permutation der Zellen (exakt über Eckpunktmengen)
    key = {frozenset(v): i for i, (_, v) in enumerate(cells)}
    perms = [[key[frozenset(g(p) for p in v)] for _, v in cells] for g in G]
    forb = set()
    for nm, pat in PATTERNS.items():
        for pm in perms:
            forb.add((nm, frozenset(pm[idx[c]] for c in pat)))
    forb_sets = [(nm, s) for nm, s in forb]
    tree = json.load(open(sys.argv[2])); N = tree['nodes']
    ids = sys.argv[3:] or ([tree['root']] + sorted(k for k, n in N.items() if n['status'] in ('pending', 'running')))
    sh = (U - T) / 2
    lo, hi = Q(1, 2), T - Q(1, 2)
    out = []
    for nid in ids:
        cls = [c for c in N[nid]['classes'] if c['n'] >= 1]
        cand = []
        for c in cls:
            x0, x1, y0, y1 = [Q(v) for v in c['box']]
            x0, y0 = max(x0, lo), max(y0, lo); x1, y1 = min(x1, hi), min(y1, hi)
            if x0 > x1 or y0 > y1:
                cand.append(set()); continue
            imgs = set()
            for g in G:
                a = g((x0 + sh, y0 + sh)); b = g((x1 + sh, y1 + sh))
                imgs.add((min(a[0], b[0]), max(a[0], b[0]), min(a[1], b[1]), max(a[1], b[1])))
            cand.append({i for i, (_, v) in enumerate(cells) if any(rect_meets_poly(r, v) for r in imgs)})
        need = [c['n'] for c in cls]
        sig = tuple(sorted((tuple(sorted(cs)), n) for cs, n in zip(cand, need)))
        if sig in MEMO:
            rec = dict(MEMO[sig], id=nid, classes=[(c['name'], c['n']) for c in cls]); out.append(rec)
            print(json.dumps({k: rec[k] for k in ('id', 'cand_sizes', 'states', 'surviving', 'excluded_conditionally')}), flush=True)
            continue
        # alle 17-Teilmengen der Zellen, die eine Zuordnung zulassen (Fluss: Klasse k braucht n_k Zellen aus cand_k)
        surv = []; nstates = 0
        for S in itertools.combinations(range(len(cells)), sum(need)):
            if not feasible(S, cand, need):
                continue
            nstates += 1
            Sset = frozenset(S)
            if not any(fs <= Sset for _, fs in forb_sets):
                surv.append(S)
        rec = dict(id=nid, classes=[(c['name'], c['n']) for c in cls], cand_sizes=[len(x) for x in cand],
                   states=nstates, surviving=len(surv), excluded_conditionally=(nstates > 0 and not surv) or nstates == 0,
                   example_surviving=[names[i] for i in surv[0]] if surv else None)
        MEMO[sig] = rec
        out.append(rec)
        print(json.dumps({k: rec[k] for k in ('id', 'cand_sizes', 'states', 'surviving', 'excluded_conditionally')}), flush=True)
    return out


MEMO = {}


def feasible(S, cand, need):
    """bipartite Zuordnung: jede Zelle aus S genau einer Klasse k mit Zelle in cand_k, Klasse k genau n_k Zellen."""
    # kleines Max-Flow über Augmentierung (Klassen mit Vielfachheit)
    slots = [k for k, n in enumerate(need) for _ in range(n)]
    match = {}
    def aug(s, seen):
        for c in S:
            if c in cand[slots[s]] and c not in seen:
                seen.add(c)
                if c not in match or aug(match[c], seen):
                    match[c] = s; return True
        return False
    for s in range(len(slots)):
        if not aug(s, set()):
            return False
    return True


if __name__ == '__main__':
    main()
