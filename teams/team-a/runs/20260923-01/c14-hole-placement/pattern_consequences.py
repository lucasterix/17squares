"""Exact consequences for C14 per locality class of the hole pattern (PLACEMENT.txt, Sec. 5).
Inputs: bga_curve.json (M: global), line_cert.json (ML: line-restricted), home_cert.json (HOME),
holes_classify.json (class counts).  Each certificate file is checked to be all-PASS and to match
its bin file.  Rules (h2 = h^2):
  GLOBAL   : M(t1)+M(t2)+M(t3) <= 2 h2                                  (Thm BGA)
  LINE-near: ML(t1)+ML(t2)+ML(t3) <= 2 h2                               (Thm BGA + Lemma LINE)
  LINE-far : additionally, if all t_i <= 27.5 deg (ML > 0 there), some pair has ML(ti)+ML(tj) <= h2
  HOME     : at most two tilts <= 28 deg, i.e. t_max > 28 deg          (Lemma HOME, 603/10000 > h2/2)
usage: python3 pattern_consequences.py"""
import json
from fractions import Fraction as Fr
H2 = Fr(4913, 20000) ** 2

def load(certfile, binfile):
    cur = json.load(open(certfile))['bins']
    order = [l.split('#')[0].split() for l in open(binfile) if l.split('#')[0].strip()]
    got = {(r['a_deg'], r['b_deg'], r['theta']): r for r in cur}
    out = []
    for o in order:
        r = got[tuple(o)]
        assert r['status'] == 'PASS' and r['n_unresolved'] == 0, (certfile, o)
        out.append((Fr(o[0]), Fr(o[1]), Fr(o[2])))
    return out

def step(bins):
    def M(a, b):          # lower bound valid for every tilt in [a,b] (a,b elementary)
        return max([t for (x, y, t) in bins if x <= a and b <= y] or [Fr(0)])
    return M

def main():
    G = load('bga_curve.json', 'bga_bins.txt')
    Lb = load('line_cert.json', 'line_bins.txt')
    Hb = load('home_cert.json', 'home_bins.txt')
    # HOME covers [0,28] with theta = 603/10000 > h2/2
    hpts = sorted({a for a, b, t in Hb} | {b for a, b, t in Hb})
    assert hpts[0] == 0 and hpts[-1] == 28 and all(t > H2 / 2 for a, b, t in Hb)
    for i in range(len(hpts) - 1):
        assert any(a <= hpts[i] and hpts[i + 1] <= b for a, b, t in Hb)
    pts = sorted({a for a, b, t in G + Lb} | {b for a, b, t in G + Lb} | set(hpts) | {Fr(45)})
    E = [(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]
    MG, ML = step(G), step(Lb)
    mg = [MG(a, b) for a, b in E]; ml = [ML(a, b) for a, b in E]
    n = len(E)
    def excluded(cls, i, j, k):          # elementary indices i<=j<=k of t_min,t_mid,t_max
        if cls == 'GLOBAL':
            return mg[i] + mg[j] + mg[k] > 2 * H2
        if cls in ('LINE-near', 'LINE-far'):
            if ml[i] + ml[j] + ml[k] > 2 * H2:
                return True
            if cls == 'LINE-far' and E[k][1] <= Fr(55, 2) and min(ml[i] + ml[j], ml[i] + ml[k], ml[j] + ml[k]) > H2:
                return True
            return False
        if cls == 'HOME':
            return E[k][1] <= 28
    out = {}
    for cls in ('GLOBAL', 'LINE-near', 'LINE-far', 'HOME'):
        # (a) all tilts <= tau excluded: largest endpoint b such that every triple inside [0,b] is excluded
        tau = Fr(0)
        for k in range(n):
            if all(excluded(cls, i, j, k) for i in range(k + 1) for j in range(i, k + 1)):
                tau = E[k][1]
            else:
                break
        # (b) t_mid <= 5 deg  => t_max >= ?
        k5 = [i for i in range(n) if E[i][1] <= 5]
        tb = None
        for k in range(n):
            if not all(excluded(cls, i, j, k) for i in k5 for j in k5 if i <= j and j <= k):
                tb = E[k][0]; break
        # (c) coarse table: t_min, t_mid on 1-degree grid points (upper ends), minimal allowed t_max
        grid = [Fr(g) for g in (2, 4, 6, 8, 10, 12, 14, 16, 18, 20, 24)]
        def idx(t):
            return max(i for i in range(n) if E[i][0] < t)
        tab = {}
        for a in grid:
            for b in grid:
                if b < a: continue
                i, j = idx(a), idx(b)
                # t_min in elementary interval i (worst case), t_mid in j; smallest t_max elementary k>=j not excluded
                k = j
                while k < n and excluded(cls, i, j, k):
                    k += 1
                tab[f'{a},{b}'] = str(E[k][0]) if k < n else 'none'
        out[cls] = dict(all_tilts_le_excluded_deg=str(tau), tmid_le_5_forces_tmax_ge=str(tb), table=tab)
        print(f'{cls:10s} all tilts <= {float(tau):6.2f} deg impossible;  t_mid <= 5 deg => t_max >= {float(tb):6.2f} deg')
    cls_counts = json.load(open('holes_classify.json'))['counts']
    out['class_counts_D4_orbits'] = cls_counts
    json.dump(out, open('pattern_consequences.json', 'w'), indent=0)
    print('PATTERN_CONSEQUENCES PASS')

if __name__ == '__main__':
    main()
