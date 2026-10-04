"""cons-obst exact admission, version exact_admit_v1 (own code; the reconstruction recipe follows
inputs/CANDIDATE_FORMAT.md and the dilation lemma used by Team B's cons-free / cons-pt exporters).

usage: python tools/exact_admit_v1.py OUTDIR FILE.json [FILE.json ...]
  FILE.json: a numeric record holding "config": {"L": str, "squares": [{"x","y","theta"} x17]} (retained records,
  pool entries) or a bare config. The numeric original is never modified. For each input writes
  OUTDIR/<name>_raw_exact.json      rational reconstruction WITHOUT dilation
  OUTDIR/<name>_dil_exact.json      rational reconstruction dilated to exact margins >= 10^-13 (if needed)
  OUTDIR/<name>_decision.json       own exact check + master verifier (geometry, and --require-improvement for
                                    every candidate whose rational side is below U or that was retained in FROZEN)
Reconstruction (Fractions): theta folded to [-pi/4, pi/4] modulo pi/2; t = tan(theta/2) rounded to denominator
<= 10^15; cos = (1-t^2)/(1+t^2), sin = 2t/(1+t^2) (norm exactly 1); x, y, L = the decimal strings, rounded to
denominator <= 10^15. Dilation: centres and L times rational k >= max(1, (1+m)/(1+g), (1/2+m)/(1/2+w)) (g, w = exact
min pair gap / wall slack, m = 10^-13), justified by gap' = k g + (k-1) H with H >= 1 and slack' = k w + (k-1) h with
h >= 1/2; every residual is then RECOMPUTED exactly (the lemma only chooses k).
Own check: 68 vertices vs the 4 walls; 136 pairs on the 4 edge normals (separating axis theorem; weak separation =
disjoint interiors). Own U comparison: Sturm sequence of reference_U.json's polynomial, exactly one root in the
isolating interval, bisection to width < 10^-40. No assert statements are used for decisions.
"""
import json, sys, os, math, subprocess, hashlib
from fractions import Fraction as F

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEN = 10 ** 15
MARGIN = F(1, 10 ** 13)


class ExactError(Exception):
    pass


def need(c, msg):
    if not c:
        raise ExactError(msg)


def fold(th):
    return th - round(th / (math.pi / 2)) * (math.pi / 2)


def reconstruct(cfg):
    L = F(str(cfg['L'])).limit_denominator(DEN)
    sq = []
    for s in cfg['squares']:
        th = fold(float(s['theta']))
        t = F(math.tan(th / 2)).limit_denominator(DEN)
        c = (1 - t * t) / (1 + t * t)
        si = 2 * t / (1 + t * t)
        need(c * c + si * si == 1, 'norm')
        sq.append((F(str(s['x'])).limit_denominator(DEN), F(str(s['y'])).limit_denominator(DEN), c, si))
    need(len(sq) == 17, 'need 17 squares')
    return L, sq


def verts(s):
    x, y, c, si = s
    h = F(1, 2)
    return [(x + c * p - si * q, y + si * p + c * q) for p in (-h, h) for q in (-h, h)]


def residuals(L, sq):
    V = [verts(s) for s in sq]
    w = min(min(vx, vy, L - vx, L - vy) for vs in V for (vx, vy) in vs)
    pmin, wp = None, None
    for i in range(17):
        for j in range(i + 1, 17):
            best = None
            for (ax, ay) in ((sq[i][2], sq[i][3]), (-sq[i][3], sq[i][2]), (sq[j][2], sq[j][3]), (-sq[j][3], sq[j][2])):
                pa = [vx * ax + vy * ay for (vx, vy) in V[i]]
                pb = [vx * ax + vy * ay for (vx, vy) in V[j]]
                g = max(min(pb) - max(pa), min(pa) - max(pb))
                best = g if best is None or g > best else best
            if pmin is None or best < pmin:
                pmin, wp = best, [i, j]
    return w, pmin, wp


def peval(p, x):
    r = F(0)
    for c in p:
        r = r * x + c
    return r


def prem(a, b):
    a = a[:]
    while len(a) >= len(b) and any(a):
        if a[0] == 0:
            a.pop(0)
            continue
        f = a[0] / b[0]
        for k in range(len(b)):
            a[k] -= f * b[k]
        a.pop(0)
    while a and a[0] == 0:
        a.pop(0)
    return a


_UB = None


def u_bracket():
    global _UB
    if _UB is None:
        ref = json.load(open(os.path.join(HERE, 'inputs', 'reference_U.json')))
        p = [F(c) for c in ref['coefficients_descending']]
        a, b = (F(x) for x in ref['isolating_interval'])
        seq = [p, [c * (len(p) - 1 - k) for k, c in enumerate(p[:-1])]]
        while True:
            r = prem(seq[-2], seq[-1])
            if not r:
                break
            seq.append([-c for c in r])

        def sc(x):
            v = [peval(q, x) for q in seq]
            v = [t for t in v if t != 0]
            return sum(1 for s, t in zip(v, v[1:]) if (s > 0) != (t > 0))
        need(peval(p, a) != 0 and peval(p, b) != 0 and sc(a) - sc(b) == 1, 'U isolation failed')
        fa = peval(p, a)
        while b - a > F(1, 10 ** 40):
            m = (a + b) / 2
            fm = peval(p, m)
            if (fm > 0) == (fa > 0):
                a, fa = m, fm
            else:
                b = m
        _UB = (a, b)
    return _UB


def cmpU(L):
    a, b = u_bracket()
    return 'less' if L < a else ('greater' if L > b else 'inconclusive')


def verifier(path, require):
    args = [sys.executable, os.path.join(HERE, 'inputs', 'verify_rational_packing.py'), path] + (['--require-improvement'] if require else [])
    pr = subprocess.run(args, capture_output=True, text=True)
    try:
        o = json.loads(pr.stdout)
        o.pop('pair_witnesses', None)
    except Exception:
        o = {'raw': pr.stdout[:500], 'stderr': pr.stderr[:500]}
    return {'exit': pr.returncode, 'geometry': o.get('geometry'), 'comparison': o.get('comparison_to_reference_U'), 'L': o.get('L')}


def write_exact(path, L, sq):
    with open(path, 'w', encoding='utf-8', newline='\n') as f:
        json.dump({'L': str(L), 'squares': [{'x': str(s[0]), 'y': str(s[1]), 'cos': str(s[2]), 'sin': str(s[3])} for s in sq]}, f, indent=1)
    return hashlib.sha256(open(path, 'rb').read()).hexdigest()


def decide(src, outdir):
    d = json.load(open(src))
    cfg = d['config'] if 'config' in d else d
    name = os.path.splitext(os.path.basename(src))[0]
    L, sq = reconstruct(cfg)
    w, g, wp = residuals(L, sq)
    rec = {'tool': 'tools/exact_admit_v1.py', 'source': os.path.relpath(src, HERE).replace(os.sep, '/'),
           'source_sha256': hashlib.sha256(open(src, 'rb').read()).hexdigest(), 'retention_class': d.get('retention_class'),
           'float_L': float(cfg['L'])}
    p_raw = os.path.join(outdir, name + '_raw_exact.json')
    rec['raw'] = {'file': os.path.relpath(p_raw, HERE).replace(os.sep, '/'), 'sha256': write_exact(p_raw, L, sq), 'L': str(L), 'L_float': float(L),
                  'own_min_wall': float(w), 'own_min_pair': float(g), 'own_worst_pair': wp, 'own_feasible': (w >= 0 and g >= 0), 'own_cmp_U': cmpU(L)}
    req = (d.get('retention_class') == 'FROZEN') or cmpU(L) == 'less'
    rec['raw']['verifier'] = verifier(p_raw, False)
    if req:
        rec['raw']['verifier_require_improvement'] = verifier(p_raw, True)
    k = F(1)
    if g < MARGIN:
        k = max(k, (1 + MARGIN) / (1 + g))
    if w < MARGIN:
        k = max(k, (F(1, 2) + MARGIN) / (F(1, 2) + w))
    if k > 1:
        k = F(math.ceil(k * 10 ** 20), 10 ** 20)
        L2 = L * k
        sq2 = [(s[0] * k, s[1] * k, s[2], s[3]) for s in sq]
        w2, g2, wp2 = residuals(L2, sq2)
        p_dil = os.path.join(outdir, name + '_dil_exact.json')
        rec['dilated'] = {'k': str(k), 'file': os.path.relpath(p_dil, HERE).replace(os.sep, '/'), 'sha256': write_exact(p_dil, L2, sq2), 'L': str(L2), 'L_float': float(L2),
                          'own_min_wall': float(w2), 'own_min_pair': float(g2), 'own_worst_pair': wp2, 'own_feasible': (w2 >= 0 and g2 >= 0), 'own_cmp_U': cmpU(L2)}
        rec['dilated']['verifier'] = verifier(p_dil, False)
        if req or cmpU(L2) == 'less':
            rec['dilated']['verifier_require_improvement'] = verifier(p_dil, True)
    # decision summary: an exact improvement needs own feasibility AND verifier PASS AND both comparisons 'less'
    imp = False
    for key in ('raw', 'dilated'):
        r = rec.get(key)
        if r and r['own_feasible'] and r['own_cmp_U'] == 'less' and r['verifier']['geometry'] == 'PASS' and r['verifier']['comparison'] == 'less':
            imp = True
    agree = all(rec[k]['own_feasible'] == (rec[k]['verifier']['geometry'] == 'PASS') and (not rec[k]['own_feasible'] or rec[k]['own_cmp_U'] == rec[k]['verifier']['comparison'])
                for k in ('raw', 'dilated') if k in rec)
    rec['exact_improvement'] = imp
    rec['own_and_master_agree'] = agree
    with open(os.path.join(outdir, name + '_decision.json'), 'w', encoding='utf-8', newline='\n') as f:
        json.dump(rec, f, indent=1)
    return rec


def main():
    outdir = sys.argv[1]
    os.makedirs(outdir, exist_ok=True)
    rows = []
    for src in sys.argv[2:]:
        r = decide(src, outdir)
        row = {'source': r['source'], 'class': r['retention_class'], 'raw_feasible': r['raw']['own_feasible'], 'raw_min_pair': r['raw']['own_min_pair'],
               'raw_verifier': r['raw']['verifier']['geometry'], 'raw_cmp': r['raw']['own_cmp_U'],
               'dil_L': r.get('dilated', {}).get('L_float'), 'dil_feasible': r.get('dilated', {}).get('own_feasible'),
               'dil_verifier': r.get('dilated', {}).get('verifier', {}).get('geometry'), 'dil_cmp': r.get('dilated', {}).get('own_cmp_U'),
               'req_exit_raw': r['raw'].get('verifier_require_improvement', {}).get('exit'), 'req_exit_dil': r.get('dilated', {}).get('verifier_require_improvement', {}).get('exit'),
               'exact_improvement': r['exact_improvement'], 'agree': r['own_and_master_agree']}
        rows.append(row)
        print(json.dumps(row), flush=True)
    return rows


if __name__ == '__main__':
    main()
