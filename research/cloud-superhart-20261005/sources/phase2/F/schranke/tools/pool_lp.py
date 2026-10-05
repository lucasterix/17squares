"""Spaltenpool für Knoten-LPs (F/schranke, 03.10.2026).  NUMERISCH; ändert nur die Suche, nicht die Gültigkeit.

Das LP enthält nur eine Teilmenge `keep` der Bahnen des vollen Systems S_full (Basis | Punkte | Regeln).  Fehlende
Spalten mit negativen reduzierten Kosten unter der aktuellen Dualen werden nachgeladen (Neuaufbau mit allen Zeilen).
Jede Einschränkung der Spalten bleibt ein gültiges Gewicht (fehlende Spalten haben Gewicht 0); gespeichert wird w im
vollen Spaltenlayout, so dass Export und exakte Prüfer unverändert bleiben.
"""
import numpy as np


def reduced_system(S_full, keep):
    from kopt import OrbitSystem
    keep = np.asarray(sorted(set(int(i) for i in keep)), dtype=np.int64)
    S = OrbitSystem(S_full.xy, [S_full.orbits[i] for i in keep])
    S.full_index = keep; S.K_full = len(S_full.orbits)
    return S


def reduced_costs(lp, S_full):
    """rc aller Spalten des vollen Systems unter der Dualen des LP (Zeilen lp.placements, Duale lp.mu, Kappe lam)"""
    sol = lp.h.getSolution(); lam = float(abs(sol.row_dual[0]))
    acc = np.zeros(len(S_full.orbits))
    mu = lp.mu
    for r in np.nonzero(mu > 1e-9)[0]:
        ci, p, b = lp.placements[r]
        idx, vals = S_full.row_sparse(p, b)
        acc[idx] += mu[r] * vals
    return S_full.cost * (1 + lam) - acc


def missing(lp, S_full, keep, tol=1e-6):
    rc = reduced_costs(lp, S_full)
    inpool = np.zeros(len(S_full.orbits), bool); inpool[np.asarray(keep, dtype=np.int64)] = True
    neg = np.nonzero((~inpool) & (rc < -tol))[0]
    return neg, (float(rc[neg].min()) if len(neg) else 0.0)


def rebuild(make_lp, S_full, keep, rows):
    S = reduced_system(S_full, keep)
    lp = make_lp(S)
    lp.add_rows(list(rows))
    M = lp.solve()
    return lp, S, M


def close_pool(make_lp, S_full, keep, lp, passes=3, log=print):
    """nach einem Solve: fehlende Spalten nachladen, neu aufbauen und lösen, bis keine fehlt (höchstens passes)"""
    added = []; S = lp.S; M = None
    for _ in range(passes):
        neg, rmin = missing(lp, S_full, keep)
        if len(neg) == 0:
            break
        keep = sorted(set(keep) | set(int(i) for i in neg)); added.append(int(len(neg)))
        rows = list(lp.placements)
        del lp
        lp, S, M = rebuild(make_lp, S_full, keep, rows)
        if log:
            log('  Pool: +%d Spalten (rc min %.4f), M %.6f, Spalten %d' % (added[-1], rmin, M, len(keep)))
    return lp, S, keep, added


def full_w(S, w):
    if getattr(S, 'full_index', None) is None:
        return np.asarray(w).copy()
    out = np.zeros(S.K_full); out[S.full_index] = w
    return out
