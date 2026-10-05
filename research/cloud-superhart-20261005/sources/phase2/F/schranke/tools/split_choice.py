"""Teilungswahl über eine Vorprüfung auf festen Zeilen (F/schranke, 03.10.2026).  Ändert nur die WAHL der Teilung.

probe(st, ...): Kandidaten-Teilungen (i, dim, cut) eines Knotenzustands (Median der fraktionalen Dualmasse je Klasse und
Achse x, y, t).  Je Kandidat werden die Kinder um die fraktionale Anzahl f (floor/ceil ±1) als LP auf den FESTEN
Stützzeilen des Elternknotens gelöst (Zeilen je Drehung jeder passenden Kinderklasse zugeordnet, Spalten = die im
Eltern-LP aktiven).  Mehr Zeilen erhöhen M nur, also ist der Wert eine untere Schranke des Kind-LP; liegt ein Kind schon
dort bei der Elternlücke, ist die Teilung für dieses Kind entartet.  Rang: Gewinn des schlechtesten geprüften Kindes.
Die Kinder selbst sind gewöhnliche gebundene Teilungen (tbnb.split_children_tied), die tbnb_certify exakt nachspielt.
Befund (tmp/rr_pool/split_probe2_r.2.4.3.1.4.log): an f10_c2 r.2.4.3.1.4 war die Produktionswahl (x-Teilung mid) entartet
(+0,0005), die beste Probe-Teilung (Neigung int.ring.x1) bringt alle 4 Kinder auf festen Zeilen unter 0.
"""
import os, math, time
import numpy as np


def child_rows(tbnb, classes, order, fcs, placements):
    fbo = [tbnb.fbox(classes[i]) for i in order]
    seen = set(); batch = []
    for (ci0, p0, b0) in placements:
        for p in tbnb.rot_points(p0):
            for j, i in enumerate(order):
                if tbnb.contains(classes[i], fbo[j], p):
                    bb, th = tbnb._b_of(fcs[j], p[2])
                    if bb is None:
                        continue
                    key = (j, round(float(p[0]), 12), round(float(p[1]), 12), round(float(th), 12))
                    if key not in seen:
                        seen.add(key); batch.append((j, (float(p[0]), float(p[1]), float(th)), float(bb)))
    return batch


def node_order(classes):
    iscorner = [str(x.get('name', '')).startswith('corner') for x in classes]
    avoid = any(iscorner) and any((not z) and x['n'] >= 1 for z, x in zip(iscorner, classes))
    return sorted(range(len(classes)), key=lambda q: (1 if avoid and iscorner[q] else 0, -classes[q]['n']))


def candidates(tbnb, classes, per, ncut=1):
    """05.10. 02:00 (Übernahme, PROBE_CAND_V2=1 Standard): keine x/y-Kandidaten auf einer Achse, auf der das Stück symmetrisch
    ist (lo + hi = T: das Kind mit allen Quadraten auf der größeren Seite enthält alle Packungen des Knotens, eine Kopie);
    Neigung: Bandgrenzen TILT_CUTS mit fraktionaler Masse >= 0,5 auf beiden Seiten, der Median nur mit >= 3° Abstand zu den
    Rändern des Neigungsbereichs (Median-Schnitte bei 0,1° … 1,4° trennten exakt achsparallele von minimal gekippten Lagen;
    das Kind mit der gekippten Lage war praktisch der Elternknoten; Befund f9_c4 r.0.5.3.2, f10_c3 r.2.4.3, r.2.5.2.1)."""
    v2 = os.environ.get('PROBE_CAND_V2', '1') == '1'
    if v2:
        import math
        from fractions import Fraction as _F
        from bnb import k_to_deg
        T = float(tbnb.T)
        bands = [tbnb.tilt_index(math.radians(float(d))) for d in os.environ.get('TILT_CUTS', '11.8,20,28,36,41').split(',')]
    out = []
    for i, c in enumerate(classes):
        if c['n'] < 1 or str(c.get('name', '')).startswith('corner'):
            continue
        frac = per.get(i, [])
        for dim in ('x', 'y', 't'):
            if v2 and dim in ('x', 'y'):
                b0, b1 = (float(_F(c['box'][0])), float(_F(c['box'][1]))) if dim == 'x' else (float(_F(c['box'][2])), float(_F(c['box'][3])))
                if abs(b0 + b1 - T) < 1e-3:
                    continue
            if dim == 't':
                lo, hi = c['k0'], c['k1']
                if hi - lo < 4:
                    continue
                if v2:
                    tv = [(tbnb.tilt_index(p[2]), m) for m, p in frac]
                    for bk in bands:
                        if lo + 2 < bk < hi - 2:
                            below = sum(m for v_, m in tv if v_ < bk); above = sum(m for v_, m in tv if v_ >= bk)
                            if min(below, above) >= 0.5:
                                out.append((i, 't', int(bk)))
                vals = sorted((tbnb.tilt_index(p[2]), m) for m, p in frac)
            else:
                lo, hi = tbnb.legal_range(c, dim)
                if hi - lo < 0.02:
                    continue
                vals = sorted(((p[0] if dim == 'x' else p[1]), m) for m, p in frac)
            tot = sum(m for v, m in vals)
            if tot <= 1e-9:
                continue
            for q in range(1, ncut + 1):
                target = q / (ncut + 1) * tot; acc = 0; cutv = None
                for v, m in vals:
                    acc += m
                    if acc >= target:
                        cutv = v; break
                if cutv is None:
                    continue
                if dim == 't':
                    cut = int(min(max(cutv, lo + 1), hi - 1))
                    if v2 and (k_to_deg(cut) - k_to_deg(lo) < 3.0 or k_to_deg(hi) - k_to_deg(cut) < 3.0):
                        continue
                else:
                    cut = str(tbnb.rational_cut(c, dim, float(cutv), 512))
                out.append((i, dim, cut))
    return list(dict.fromkeys(out))


def probe(st, tbnb, sysbuild, cands=None, ncut=1, kids='near', log=None, tlimit=None):
    from tied_lp import TiedCappedLP
    from fractions import Fraction as F
    t0 = time.time()
    pts = list(st['cg_orbits']) + list(st.get('new_points', [])); rules = list(st.get('rules', []))
    w = np.asarray(st['vertex']['w'])
    keep = [o for o in range(len(w)) if w[o] > 0]
    S, _, _ = sysbuild.build_system(tbnb.G['S'], pts, rules, keep=keep)
    classes = st['classes']; order0 = st['order']; width = st['width']
    mu = np.asarray(st['vertex']['mu']); pl = st['placements']
    M0 = float(st['vertex']['M']); need0 = int(st['meta']['need'])
    sup = [pl[r] for r in range(len(pl)) if r < len(mu) and mu[r] > 1e-9 * max(1.0, float(mu.max()))]
    per = {}
    for r, (ci, p, b) in enumerate(pl):
        if r < len(mu) and mu[r] > 1e-9:
            per.setdefault(order0[ci], []).append((float(mu[r]), p))
    if cands is None:
        cands = candidates(tbnb, classes, per, ncut)
    res = []
    for (i, dim, cut) in cands:
        if tlimit and time.time() - t0 > tlimit:
            break
        kidsl = tbnb.split_children_tied(classes, (i, dim, cut))
        c = classes[i]
        f = 0.0
        cv = cut if dim == 't' else float(F(cut))
        for m, p in per.get(i, []):
            v = tbnb.tilt_index(p[2]) if dim == 't' else (p[0] if dim == 'x' else p[1])
            if v < cv:
                f += m
        ks = sorted(set(k for k in (math.floor(f) - 1, math.floor(f), math.ceil(f), math.ceil(f) + 1) if 0 <= k <= c['n'])) \
            if kids == 'near' else list(range(c['n'] + 1))
        gaps = {}
        for k in ks:
            ch = kidsl[k]
            order = node_order(ch)
            fcs = [tbnb.fclass(ch[q], width) for q in order]
            need = fcs[0]['n']
            rows = child_rows(tbnb, ch, order, fcs, sup)
            if not rows:
                gaps[k] = None; continue
            lp = TiedCappedLP(S, tbnb.LF, fcs, cap=float(os.environ.get('CAP', '120')), wmax=float(os.environ.get('WMAX', '2')))
            lp.add_rows(rows)
            Mk = lp.solve()
            gaps[k] = (Mk - need) if lp.status == 'Optimal' else None
            del lp
        vals = [g for g in gaps.values() if g is not None]
        worst = max(vals) if vals else None
        gain = (M0 - need0) - worst if worst is not None else 0.0
        res.append(dict(gain=gain, i=i, dim=dim, cut=cut, f=f, gaps=gaps, name=c['name'], n=c['n']))
        if log:
            log('  Probe %-20s n=%d %s cut %-12s f=%.3f  Kinder (fest): %s  Gewinn %+.5f [%.0f s]' % (
                c['name'], c['n'], dim, cut, f, ' '.join('%d:%+.4f' % (k, g) if g is not None else '%d:-' % k for k, g in sorted(gaps.items())),
                gain, time.time() - t0))
    res.sort(key=lambda z: -z['gain'])
    return res
