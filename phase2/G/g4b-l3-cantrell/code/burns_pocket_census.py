"""FLOAT census: which catalogued basins contain the BURNS POCKET sub-word of [S4]/[S42] (links L1, L6-L11 of
phase2/S4/s4-burns-scout/code/word.py, Burns's frame up to D4), with all seven contacts tight and all seven open cells
satisfied?  Relevant for M2 (4.678926), which the closed-form census finds tight for h_burns(49.499 deg).
Word (Burns's frame; block angle b, u = u(b), v = u(b + 90)):
  L1  3 -> 14  sep along u (normal of 14)       L6 14 -> 11 along u (block pair)   L7 11 -> 10 along u (block pair)
  L8  4 -> 10  along v (block pair)             L9  9 -> 4  along v (normal of 4)  L10 13 -> 9 along e2 (frame pair)
  L11 10 -> 16 along e2 (normal of 16)
Block squares 14, 11, 10, 4 at angle b (mod 90); frame squares 3, 9, 13, 16 axis-parallel."""
import sys, json, math, itertools
import numpy as np
sys.path.insert(0, '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g4b-l3-cantrell/code')
from wlib import verts, DIR, om, unit
from arch_census import B, norm, d4
TOL = 1e-6
WORD = [('L1', 3, 14, 'u', 'B'), ('L6', 14, 11, 'u', 'P'), ('L7', 11, 10, 'u', 'P'), ('L8', 4, 10, 'v', 'P'),
        ('L9', 9, 4, 'v', 'B'), ('L10', 13, 9, 'e2', 'P'), ('L11', 10, 16, 'e2', 'B')]
BLOCK = {14, 11, 10, 4}
ORDER = [3, 14, 11, 10, 4, 9, 13, 16]


def census_one(P, L, b):
    V = verts(P)
    n = len(P)
    t = [math.degrees(P[i, 2]) % 90.0 for i in range(n)]
    isblk = [abs(((t[i] - b + 45) % 90) - 45) < 1e-4 for i in range(n)]
    isfrm = [min(t[i], 90 - t[i]) < 1e-4 for i in range(n)]
    dirs = {'u': unit(math.radians(b)), 'v': unit(math.radians(b + 90)), 'e2': np.array([0.0, 1.0])}
    found = []

    def cell_margin(A, Bq, d, kind):
        # candidate normal(s) along d; transverse axes = the remaining axes of A and B
        D = P[Bq, :2] - P[A, :2]
        pA, pB = math.radians(t[A]), math.radians(t[Bq])
        rho = 0.5 * (1 + om(pA - pB))
        axes = []
        for p in (pA, pB):
            for k in range(4):
                a = unit(p + k * math.pi / 2)
                if abs(a @ d - 1) < 1e-6:
                    continue
                if abs(a @ d + 1) < 1e-6:
                    continue
                axes.append(a)
        ms = [rho - abs(a @ D) for a in axes] + [d @ D + rho]
        return min(ms)

    def rec(k, lab):
        if k == len(ORDER):
            # verify all links
            mm = []
            for (nm, A, Bq, dn, kind) in WORD:
                d = dirs[dn]
                i, j = lab[A], lab[Bq]
                g = float((V[j] @ d).min() - (V[i] @ d).max())
                if abs(g) > TOL:
                    return
                mm.append(cell_margin(i, j, d, kind))
            if min(mm) > 0:
                found.append((dict(lab), min(mm)))
            return
        q = ORDER[k]
        for i in range(n):
            if i in lab.values():
                continue
            if (q in BLOCK and not isblk[i]) or (q not in BLOCK and not isfrm[i]):
                continue
            lab[q] = i
            ok = True
            for (nm, A, Bq, dn, kind) in WORD:
                if A in lab and Bq in lab and (A == q or Bq == q):
                    d = dirs[dn]
                    g = float((V[lab[Bq]] @ d).min() - (V[lab[A]] @ d).max())
                    if abs(g) > TOL:
                        ok = False
                        break
            if ok:
                rec(k + 1, lab)
            del lab[q]
    rec(0, {})
    return found


out = []
for k, r in enumerate(B):
    if r['L'] > 4.70:
        continue
    P0, L = norm(np.array(r['sq'], float))
    hits = []
    for g in range(8):
        Q = d4(P0, L, g)
        angs = sorted(set(round(math.degrees(a) % 90.0, 7) for a in Q[:, 2]))
        for b in angs:
            if min(b, 90 - b) < 1e-3:
                continue
            for lab, m in census_one(Q, L, b):
                hits.append(dict(d4=g, b=b, margin=m, lab=lab))
    if hits:
        best = max(hits, key=lambda h: h['margin'])
        c, s = math.cos(math.radians(best['b'])), math.sin(math.radians(best['b']))
        h = 1 + (s * c + s * s + 3 * s + 2 * c * c + 2 * c) / (1 + c * s)
        out.append(dict(idx=k, L=r['L'], b=best['b'], margin=best['margin'], h=h, nhits=len(hits), lab=best['lab'], d4=best['d4']))
        print('basin %3d L=%.6f  Burns pocket word with b=%.4f, min cell margin %.4f, h(b)=%.6f, L-h=%.1e (%d embeddings)' % (
            k, r['L'], best['b'], best['margin'], h, r['L'] - h, len(hits)), flush=True)
print('basins below 4.70 containing the Burns pocket word (open cells): %d' % len(out))
json.dump(out, open(DIR + '/runs/burns_pocket_census.json', 'w'), indent=1)
