"""Node-wise column generation (CG) with targeted point sites for the tied B&B tbnb.py (cg-impl, 30.09.2026).

Switched off by default (CG_ROUNDS=0: tbnb.evaluate is unchanged).  With CG_ROUNDS=R > 0, a node whose LP ends
on its last chain with lp status 'not_excluded' or 'split' and CG_GAP_MIN <= M - need <= CG_GAP (defaults 0 and 0.15)
gets up to R rounds:
  0. an early split (EARLY_SPLIT) is first continued to convergence (the dual of the converged LP is priced);
  1. pricing (fa-weights prototype fw_cg/fw_price): coverage of the fractional solution mu (row duals) on a
     468 x 468 grid, D4-symmetrised; a point orbit can lower the LP value only if its mean coverage exceeds 1
     (reduced cost < 0); candidates = local maxima (window CG_MINDIST) with coverage > 1 in the fundamental domain
     x <= y <= T/2, the CG_POINTS largest;
  2. each candidate is rounded to Kleddamag's native integer grid 1/D (D = coordinate_denominator), its exact
     D4 orbit is formed; orbits that hit an existing site (base or earlier extra) are dropped;
  3. the LP is rebuilt with the extended orbit system (base orbits + all extra orbits so far, new columns in the
     existing rows: all placements of the previous LP are added again) and converged with the production
     run_capped (separation sweeps and true checks with the extended FeatureSystem), time limit CG_TBUDGET s;
     an early split at M >= need + CG_GAP (intermediate rounds) or need + EARLY_SPLIT (last round) ends CG.
The float LP only proposes; exclusion is certified exactly per leaf (tbnb_certify.py: base orbits unchanged as a
prefix, extra point orbits appended; verify_classprofile*.py check the prefix, the extra orbits and the budget;
verify_box.js reads the orbits self-describingly).
Library files: lib/<fname(id)>.npy (NB + K weights) and lib/<fname(id)>.cg.json (cg_cert.py).
"""
import os, json, math, time, hashlib
from collections import OrderedDict
from fractions import Fraction as F
import numpy as np
import cg_cert

T = F(4675530093604551, 10**15)
LF = float(T)
LNAT = F(4613, 1000)
A = LNAT / T                   # native units per T-unit
_BASE = {}


def rounds():
    return int(os.environ.get('CG_ROUNDS', '0'))


def gap_max():
    return float(os.environ.get('CG_GAP', '0.15'))


def gap_min():
    """lower end of the CG window (default 0: 0 <= M - need <= CG_GAP); a negative value also admits nodes whose LP
    value is marginally below the need but whose weights fail the float true check (status not_excluded)"""
    return float(os.environ.get('CG_GAP_MIN', '0'))


def tbudget():
    return float(os.environ.get('CG_TBUDGET', '1800'))


def trigger(status, M, need, last_width):
    """CG for this node?  status/M of the LP after the chain loop; last_width: the loop ended on the last chain
    of TB_WIDTHS (with CG_LAST_WIDTH_ONLY=1 only then; default: on whatever chain the loop ended, e.g. a
    COARSE_FAR exit on 1/1500)."""
    if rounds() <= 0 or status not in ('not_excluded', 'split') or M is None:
        return False
    if os.environ.get('CG_LAST_WIDTH_ONLY', '0') == '1' and not last_width:
        return False
    return gap_min() <= M - need <= gap_max()


def base():
    """Kleddamag's base certificate dict and its exact geometry (D, LD, base sites, NB), cached per process"""
    if not _BASE:
        c = json.load(open(os.path.join(os.environ['KLEDDAMAG_SRC'], '..', 'certificate.json')))
        _BASE['cert'] = c
        _BASE['geom'] = cg_cert.base_geometry(c)
    return _BASE['cert'], _BASE['geom']


# ------------------------------------------------------------------------------------------------ pricing
def coverage_grid(pl, mu, N=468, thr=1e-9):
    """C[i, j] = sum of mu_p over placements p whose strict core contains the grid point (g_i, g_j);
    returned D4-symmetrised (mean over the 8 images), T-units (fa-weights fw_price.coverage_grid)"""
    h = LF / N
    C = np.zeros((N, N))
    g = (np.arange(N) + 0.5) * h
    for (ci, p, b), m in zip(pl, mu):
        if m <= thr:
            continue
        x, y, th = p
        c, s = math.cos(th), math.sin(th)
        R = b * math.sqrt(2) + h
        i0 = max(0, int((x - R) / h)); i1 = min(N, int((x + R) / h) + 2)
        j0 = max(0, int((y - R) / h)); j1 = min(N, int((y + R) / h) + 2)
        X = g[i0:i1][:, None] - x; Y = g[j0:j1][None, :] - y
        u = c * X + s * Y; v = -s * X + c * Y
        C[i0:i1, j0:j1] += m * ((np.abs(u) <= b) & (np.abs(v) <= b))
    S = np.zeros_like(C)
    for Q in (C, C.T):
        S += Q + Q[::-1, :] + Q[:, ::-1] + Q[::-1, ::-1]
    return S / 8.0, g


def price_points(pl, mu, ntop, mindist=0.03, N=468):
    """candidate point sites (x, y, coverage), T-units, fundamental domain x <= y <= T/2, largest coverage first"""
    from scipy.ndimage import maximum_filter
    cov, g = coverage_grid(pl, mu, N)
    X, Y = np.meshgrid(g, g, indexing='ij')
    size = max(3, int(round(mindist / (LF / N)))) | 1
    mx = maximum_filter(cov, size=size, mode='nearest')
    cand = np.argwhere((cov >= mx - 1e-12) & (cov > 1 + 1e-6) & (X <= Y + 1e-12) & (Y <= LF / 2 + 1e-9))
    vals = cov[cand[:, 0], cand[:, 1]]
    o = np.argsort(-vals, kind='stable')[:ntop]
    pts = [(float(g[cand[q, 0]]), float(g[cand[q, 1]]), float(vals[q])) for q in o]
    return pts, float(cov.max()), int(len(cand))


def new_orbits(pts, existing):
    """exact D4 orbits (sorted lists of native integer points) of the candidates rounded to the grid 1/D;
    candidates whose orbit meets `existing` (set of integer sites) or an earlier candidate are dropped"""
    _, (D, LD, _, _) = base()
    out = []; taken = set()
    for x, y, v in pts:
        X = round(F(x) * A * D); Y = round(F(y) * A * D)
        orb = cg_cert.d4_orbit(X, Y, LD)
        if any(s_ in existing or s_ in taken for s_ in orb):
            continue
        taken.update(orb)
        out.append(orb)
    return out


def ext_system(S_base, orbits):
    """kopt.OrbitSystem = base orbits (unchanged order) + one point orbit (budget 1 per image) per extra orbit;
    site coordinates in T-units computed exactly from the native integers (x_T = X / (D A))"""
    from kopt import OrbitSystem
    _, (D, LD, _, _) = base()
    xy = []; orbs = []; i0 = len(S_base.xy)
    for orb in orbits:
        ims = []
        for (X, Y) in orb:
            xy.append((float(F(X, D) / A), float(F(Y, D) / A)))
            ims.append((i0,)); i0 += 1
        orbs.append(dict(kind='pt', images=ims, k=1, coeffs=(1,), masks=(), budget=1, extra=True))
    allxy = np.vstack([S_base.xy, np.array(xy, float)]) if xy else S_base.xy.copy()
    return OrbitSystem(allxy, list(S_base.orbits) + orbs)


# ------------------------------------------------------------------------------------------------ CG driver
def run(lp, status, M, info, need, make_lp, run_lp, S_base, early_eps, orbits0=None):
    """CG at one node.  lp/status/M/info: node LP after the chain loop (base system).
    make_lp(S, placements) -> new LP (same classes/chain) with these rows; run_lp(lp, eps_split) -> run_capped(...)
    with the production parameters and t_budget CG_TBUDGET (may raise capped_lp.LPTimeout).
    Returns dict(lp, status, M, info, orbits, M0, hist, wall, cpu): status 'excluded' (lp = extended LP with the
    excluding weights, orbits = its extra orbits) or the last CONVERGED non-excluding state (base or extended),
    whose dual may be used for the split; an unconverged CG LP (early split, budget, LP timeout) is discarded."""
    from capped_lp import LPTimeout
    R = rounds(); gmax = gap_max(); gmin = gap_min()
    npts = int(os.environ.get('CG_POINTS', '300')); mind = float(os.environ.get('CG_MINDIST', '0.03'))
    t0, c0 = time.time(), time.process_time()
    hist = []
    out = dict(lp=lp, status=status, M=M, info=info, orbits=list(orbits0 or []), M0=M, hist=hist)

    def fin():
        out['wall'] = round(time.time() - t0, 1); out['cpu'] = round(time.process_time() - c0, 1)
        out['rounds'] = sum(1 for h in hist if 'round' in h)
        return out

    if status == 'split':
        # early split: continue the same LP to convergence (only here), its dual is priced
        tt, cc = time.time(), time.process_time()
        try:
            s2, M2, i2 = run_lp(lp, None)
        except LPTimeout:
            hist.append(dict(step='converge', status='lp_timeout', wall=round(time.time() - tt, 1),
                             cpu=round(time.process_time() - cc, 1)))
            return fin()
        hist.append(dict(step='converge', status=s2, M=M2, it=i2.get('it'), wall=round(time.time() - tt, 1),
                         cpu=round(time.process_time() - cc, 1)))
        out.update(status=s2, M=M2, info=i2, M0=M2)
        if s2 != 'not_excluded':
            return fin()
    _, (D, LD, base_sites, NB) = base()
    assert len(S_base.orbits) == NB, 'base orbit system and base certificate differ'
    conv = dict(lp=out['lp'], M=out['M'], info=out['info'], orbits=list(orbits0 or []))
    existing = set(base_sites)
    for orb in (orbits0 or []):              # EXPERIMENT (degen-norm C'): inherited orbits are columns of lp already
        existing.update(tuple(pt) for pt in orb)
    for rnd in range(1, R + 1):
        gap = conv['M'] - need
        if not (gmin <= gap <= gmax):
            hist.append(dict(step='stop', gap=round(gap, 6)))
            break
        if rnd >= 2 and os.environ.get('CG_MIN_GAIN', '') != '' and _m_prev - conv['M'] < float(os.environ['CG_MIN_GAIN']):
            # fork (adaptive rounds): stop once a round lowered M by less than CG_MIN_GAIN
            hist.append(dict(step='stop', reason='gain', gain=round(_m_prev - conv['M'], 6)))
            break
        _m_prev = conv['M']
        if rnd >= 2:
            # CG_R2_RULE=a: no further round after a round that ended exactly degenerate (|M - need| < CG_R2_DEGTOL, default
            # 1e-6: the corner count bound at c = 4 gives M = need to ~1e-9, a corner-normalized LP never exceeds need and the
            # extra round does not move M; small true gaps such as -5e-4 or +1e-3 keep their second round); CG_R2_MAXGAP
            # (default: no limit): a further round only if the remaining gap M - need is at most this value.
            # Both unset: unchanged.
            if os.environ.get('CG_R2_RULE', '') == 'a' and abs(gap) < float(os.environ.get('CG_R2_DEGTOL', '1e-6')):
                hist.append(dict(step='stop', reason='degenerate', gap=round(gap, 9)))
                break
            if os.environ.get('CG_R2_MAXGAP', '') != '' and gap > float(os.environ['CG_R2_MAXGAP']):
                hist.append(dict(step='stop', reason='gap', gap=round(gap, 6)))
                break
        tt, cc = time.time(), time.process_time()
        cur = conv['lp']
        n = min(len(cur.placements), len(cur.mu))
        pts, covmax, ncand = price_points(cur.placements[:n], np.asarray(cur.mu)[:n], npts, mind)
        new = new_orbits(pts, existing)
        t_price = time.time() - tt
        rec = dict(round=rnd, cov_max=round(covmax, 5), n_viol=ncand, n_new=len(new))
        if not new:
            rec.update(status='no_candidates', wall=round(time.time() - tt, 1), cpu=round(time.process_time() - cc, 1))
            hist.append(rec)
            break
        orbits = conv['orbits'] + new
        S = ext_system(S_base, orbits)
        lp2 = make_lp(S, cur.placements)
        t_build = time.time() - tt - t_price
        try:
            M_first = lp2.solve()        # lower bound of the converged extended LP value (more rows only raise it)
            eps = gmax if rnd < R else early_eps
            print('CG round %d: %d new point orbits (%d extra), rows %d, first solve on the old rows M=%.5f (was %.5f)'
                  % (rnd, len(new), len(orbits), lp2.nrows, M_first, conv['M']), flush=True)
            s2, M2, i2 = run_lp(lp2, -eps)
        except LPTimeout:
            rec.update(status='lp_timeout', wall=round(time.time() - tt, 1), cpu=round(time.process_time() - cc, 1))
            hist.append(rec)
            break
        rec.update(status=s2, M_first=round(M_first, 6), M=M2, it=i2.get('it'), n_extra=len(orbits), rows=lp2.nrows,
                   t_price=round(t_price, 1), t_build=round(t_build, 1), wall=round(time.time() - tt, 1),
                   cpu=round(time.process_time() - cc, 1))
        hist.append(rec)
        print('CG round %d: %s' % (rnd, json.dumps(rec)), flush=True)
        if s2 == 'excluded':
            out.update(lp=lp2, status='excluded', M=M2, info=i2, orbits=orbits)
            return fin()
        if s2 != 'not_excluded':
            break                          # early split / budget: keep the last converged LP
        conv = dict(lp=lp2, M=M2, info=i2, orbits=orbits)
        for orb in new:
            existing.update(orb)
    out.update(lp=conv['lp'], status='not_excluded', M=conv['M'], info=conv['info'], orbits=conv['orbits'])
    return fin()


# ------------------------------------------------------------------------------------------------ library files
def cg_path(npy_path):
    return npy_path[:-4] + '.cg.json'


def save_lib(npy_path, w, orbits, meta=None):
    """write lib/<id>.cg.json (exact extra orbits, binding hashes) and lib/<id>.npy (NB + K weights), atomically;
    the cg file is validated exactly before it is written"""
    cert, geom = base()
    w = np.ascontiguousarray(np.asarray(w, dtype=np.float64))
    wb = w.tobytes()
    D, LD, _, NB = geom
    doc = dict(format=cg_cert.FORMAT, nbase=NB, n_extra=len(orbits), coordinate_denominator=D, L=str(cert['L']),
               target=str(T), base_certificate_sha256=cg_cert.BASE_SHA,
               orbits=[[[int(a), int(b)] for a, b in orb] for orb in orbits],
               weights_sha256=hashlib.sha256(wb).hexdigest(), binding_sha256=cg_cert.binding_sha(wb, orbits))
    if meta:
        doc.update({k: v for k, v in meta.items() if k not in doc})
    cg_cert.check_doc(doc, wb, len(w), cert)
    cgp = cg_path(npy_path)
    with open(cgp + '.tmp', 'w') as fh:
        json.dump(doc, fh)
    os.replace(cgp + '.tmp', cgp)
    with open(npy_path + '.tmp', 'wb') as fh:
        np.save(fh, w)
    os.replace(npy_path + '.tmp', npy_path)


class _SW:
    pass


def lib_system(G, npy_path, w, cache_max=4):
    """(S_ext, sw_ext, salt) for an extended library vector w (length NB + K) with a valid cg file, else None
    (missing / inconsistent cg file: the library entry is skipped, never used with the wrong orbits)"""
    cert, geom = base()
    try:
        doc = json.load(open(cg_path(npy_path)))
        wb = np.ascontiguousarray(np.asarray(w, dtype=np.float64)).tobytes()
        cg_cert.check_doc(doc, wb, len(w), cert)
    except Exception:
        return None
    key = doc['binding_sha256']
    cache = G.setdefault('cg_sys', OrderedDict())
    if key not in cache:
        S = ext_system(G['S'], [[tuple(p) for p in orb] for orb in doc['orbits']])
        sw = _SW(); sw.S = S; sw.L = G['sw'].L
        cache[key] = (S, sw)
        while len(cache) > cache_max:
            cache.popitem(last=False)
    cache.move_to_end(key)
    S, sw = cache[key]
    return S, sw, key.encode()
