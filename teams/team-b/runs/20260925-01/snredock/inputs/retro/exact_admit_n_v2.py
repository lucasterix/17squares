"""retro exact admission, version exact_admit_n_v2 (= v1 plus the rat:P/Q reference, verifier v2; n-generic copy, with attribution, of cons-obst
tools/exact_admit_v1.py sha256 e64ca624...; same reconstruction recipe and dilation lemma).

usage: python exact_admit_n_v1.py --n N --reference REF [--stage repaired|slp|auto] [--rediscovery X] OUTDIR FILE.json ...
  REF: 'U' (n = 17 only; algebraic U of inputs/reference_U.json), 'q2:A,B' (threshold A + B*sqrt 2, exact in Q(sqrt 2)),
  or 'rat:P/Q' (rational threshold, exact).
  FILE.json: a runner record (starts.jsonl line saved as JSON, or a retained record) holding 'config' and possibly
  'config_slp', or a bare config {"L", "squares": [{"x","y","theta"}]}. --stage auto uses config_slp when present.
  --rediscovery X: float threshold for the REDISCOVERY flag (float L <= X); recorded only, never an exact claim.
Writes OUTDIR/<name>_raw_exact.json, OUTDIR/<name>_dil_exact.json (if dilation is needed), OUTDIR/<name>_decision.json.
Reconstruction (Fractions): theta folded to [-pi/4, pi/4] modulo pi/2; t = tan(theta/2) rounded to denominator
<= 10^15; cos = (1-t^2)/(1+t^2), sin = 2t/(1+t^2) (norm exactly 1); x, y, L = the decimal strings rounded to
denominator <= 10^15. Dilation: centres and L times rational k >= max(1, (1+m)/(1+g), (1/2+m)/(1/2+w)) (g, w = exact
min pair gap / wall slack, m = 10^-13); justified by gap' = k g + (k-1) H with H >= 1 and slack' = k w + (k-1) h with
h >= 1/2 (uniform scaling about the origin of a configuration of unit squares); every residual is then RECOMPUTED
exactly (the lemma only chooses k). Own check: 4n vertices vs the 4 walls; all pairs on the 4 edge normals
(separating axis theorem; weak separation = disjoint interiors). The versioned verifier verify_rational_packing_n_v1.py
is run on every exact file (and with --require-improvement when the own comparison is 'less' or the record was FROZEN).
A HIT needs: own feasible AND verifier PASS AND own comparison 'less' AND verifier comparison 'less'.
"""
import argparse, hashlib, json, math, os, subprocess, sys
from fractions import Fraction as F

HERE = os.path.dirname(os.path.abspath(__file__))
DEN = 10 ** 15
MARGIN = F(1, 10 ** 13)
VERIFIER = os.path.join(HERE, 'verify_rational_packing_n_v2.py')


def fold(th):
    return th - round(th / (math.pi / 2)) * (math.pi / 2)


def reconstruct(cfg, n):
    L = F(str(cfg['L'])).limit_denominator(DEN)
    sq = []
    for s in cfg['squares']:
        th = fold(float(s['theta']))
        t = F(math.tan(th / 2)).limit_denominator(DEN)
        c = (1 - t * t) / (1 + t * t)
        si = 2 * t / (1 + t * t)
        if c * c + si * si != 1:
            raise ValueError('norm')
        sq.append((F(str(s['x'])).limit_denominator(DEN), F(str(s['y'])).limit_denominator(DEN), c, si))
    if len(sq) != n:
        raise ValueError(f'need {n} squares')
    return L, sq


def verts(s):
    x, y, c, si = s
    h = F(1, 2)
    return [(x + c * p - si * q, y + si * p + c * q) for p in (-h, h) for q in (-h, h)]


def residuals(L, sq):
    V = [verts(s) for s in sq]
    w = min(min(vx, vy, L - vx, L - vy) for vs in V for (vx, vy) in vs)
    pmin, wp = None, None
    n = len(sq)
    for i in range(n):
        for j in range(i + 1, n):
            best = None
            for (ax, ay) in ((sq[i][2], sq[i][3]), (-sq[i][3], sq[i][2]), (sq[j][2], sq[j][3]), (-sq[j][3], sq[j][2])):
                pa = [vx * ax + vy * ay for (vx, vy) in V[i]]
                pb = [vx * ax + vy * ay for (vx, vy) in V[j]]
                g = max(min(pb) - max(pa), min(pa) - max(pb))
                best = g if best is None or g > best else best
            if pmin is None or best < pmin:
                pmin, wp = best, [i, j]
    return w, pmin, wp


# ---- own comparisons (independent code from the verifier's) ----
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
        if not (peval(p, a) != 0 and peval(p, b) != 0 and sc(a) - sc(b) == 1):
            raise ValueError('U isolation failed')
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


def own_compare(L, ref):
    if ref == 'U':
        a, b = u_bracket()
        return 'less' if L < a else ('greater' if L > b else 'inconclusive')
    if ref[0] == 'rat':
        R = ref[1]
        return 'less' if L < R else ('equal' if L == R else 'greater')
    A, B = ref
    # A + B sqrt2 with B > 0: L < A + B sqrt2  <=>  L - A < 0  or  (L - A)^2 < 2 B^2   (never equal for rational L)
    d = L - A
    return 'less' if (d < 0 or d * d < 2 * B * B) else 'greater'


def verifier(path, n, refarg, require):
    args = [sys.executable, VERIFIER, path, '--n', str(n), '--reference', refarg] + (['--require-improvement'] if require else [])
    pr = subprocess.run(args, capture_output=True, text=True)
    try:
        o = json.loads(pr.stdout)
        o.pop('pair_witnesses', None)
    except Exception:
        o = {'raw': pr.stdout[:500], 'stderr': pr.stderr[:500]}
    comp = o.get('comparison_to_reference_U', o.get('comparison_to_reference'))
    return {'exit': pr.returncode, 'geometry': o.get('geometry'), 'comparison': comp, 'L': o.get('L'), 'reason': o.get('reason'), 'pair': o.get('pair')}


def write_exact(path, L, sq):
    with open(path, 'w', encoding='utf-8', newline='\n') as f:
        json.dump({'L': str(L), 'squares': [{'x': str(s[0]), 'y': str(s[1]), 'cos': str(s[2]), 'sin': str(s[3])} for s in sq]}, f, indent=1)
    return hashlib.sha256(open(path, 'rb').read()).hexdigest()


def decide(src, outdir, n, refarg, stage, redisc):
    d = json.load(open(src))
    if stage == 'auto':
        stage = 'slp' if 'config_slp' in d else ('repaired' if 'config' in d else 'bare')
    cfg = d['config_slp'] if stage == 'slp' else (d['config'] if 'config' in d else d)
    ref = 'U' if refarg == 'U' else (('rat', F(refarg[4:])) if refarg.startswith('rat:') else tuple(F(v) for v in refarg[3:].split(',')))
    name = os.path.splitext(os.path.basename(src))[0] + ('' if stage in ('repaired', 'bare') else '_' + stage)
    L, sq = reconstruct(cfg, n)
    w, g, wp = residuals(L, sq)
    rec = {'tool': 'exact_admit_n_v2.py', 'n': n, 'reference': refarg, 'stage': stage,
           'source': os.path.relpath(src, HERE).replace(os.sep, '/'), 'source_sha256': hashlib.sha256(open(src, 'rb').read()).hexdigest(),
           'retention_class': d.get('retention_class'), 'float_L': float(cfg['L'])}
    if redisc is not None:
        rec['rediscovery_threshold_float'] = redisc
        rec['rediscovery_float_flag'] = float(cfg['L']) <= redisc
    p_raw = os.path.join(outdir, name + '_raw_exact.json')
    rec['raw'] = {'file': os.path.relpath(p_raw, HERE).replace(os.sep, '/'), 'sha256': write_exact(p_raw, L, sq), 'L': str(L), 'L_float': float(L),
                  'own_min_wall': float(w), 'own_min_pair': float(g), 'own_worst_pair': wp, 'own_feasible': (w >= 0 and g >= 0), 'own_cmp': own_compare(L, ref)}
    req = (d.get('retention_class') == 'FROZEN') or rec['raw']['own_cmp'] == 'less'
    rec['raw']['verifier'] = verifier(p_raw, n, refarg, False)
    if req:
        rec['raw']['verifier_require_improvement'] = verifier(p_raw, n, refarg, True)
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
                          'own_min_wall': float(w2), 'own_min_pair': float(g2), 'own_worst_pair': wp2, 'own_feasible': (w2 >= 0 and g2 >= 0), 'own_cmp': own_compare(L2, ref)}
        rec['dilated']['verifier'] = verifier(p_dil, n, refarg, False)
        if req or rec['dilated']['own_cmp'] == 'less':
            rec['dilated']['verifier_require_improvement'] = verifier(p_dil, n, refarg, True)
    hit = False
    for key in ('raw', 'dilated'):
        r = rec.get(key)
        if r and r['own_feasible'] and r['own_cmp'] == 'less' and r['verifier']['geometry'] == 'PASS' and r['verifier']['comparison'] == 'less':
            hit = True
    agree = all(rec[k2]['own_feasible'] == (rec[k2]['verifier']['geometry'] == 'PASS') and (not rec[k2]['own_feasible'] or rec[k2]['own_cmp'] == rec[k2]['verifier']['comparison'])
                for k2 in ('raw', 'dilated') if k2 in rec)
    feas = [rec[k2] for k2 in ('raw', 'dilated') if k2 in rec and rec[k2]['own_feasible'] and rec[k2]['verifier']['geometry'] == 'PASS']
    rec['exact_feasible_L'] = feas[0]['L'] if feas else None
    rec['exact_feasible_L_float'] = feas[0]['L_float'] if feas else None
    rec['HIT'] = hit
    rec['own_and_verifier_agree'] = agree
    with open(os.path.join(outdir, name + '_decision.json'), 'w', encoding='utf-8', newline='\n') as f:
        json.dump(rec, f, indent=1)
    return rec


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--n', type=int, required=True)
    ap.add_argument('--reference', required=True)
    ap.add_argument('--stage', default='auto')
    ap.add_argument('--rediscovery', type=float, default=None)
    ap.add_argument('outdir')
    ap.add_argument('files', nargs='+')
    a = ap.parse_args()
    if a.reference == 'U' and a.n != 17:
        raise SystemExit('reference U only for n = 17')
    os.makedirs(a.outdir, exist_ok=True)
    for f in a.files:
        r = decide(f, a.outdir, a.n, a.reference, a.stage, a.rediscovery)
        print(json.dumps({'src': r['source'], 'stage': r['stage'], 'float_L': r['float_L'], 'raw_feasible': r['raw']['own_feasible'], 'raw_cmp': r['raw']['own_cmp'],
                          'dil_feasible': r.get('dilated', {}).get('own_feasible'), 'exact_feasible_L_float': r['exact_feasible_L_float'], 'HIT': r['HIT'], 'agree': r['own_and_verifier_agree']}))


if __name__ == '__main__':
    main()
