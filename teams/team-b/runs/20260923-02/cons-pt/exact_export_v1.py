"""cons-pt exact export and independent exact check, version exact_export_v1.

usage:
  python exact_export_v1.py NUMERIC.json OUTPREFIX [--target 1e-13] [--no-dilate]
  python exact_export_v1.py --batch JOBS.json [RESULTS.json] [--target 1e-13]

NUMERIC.json: {"L": <str|float>, "squares": [{"x":..,"y":..,"theta":..}, ...17]} (floats or decimal
strings; a numeric original, never modified).  Writes
  OUTPREFIX_exact.json      master CANDIDATE_FORMAT (L, squares x, y, cos, sin as exact fraction strings)
  OUTPREFIX_check.json      own exact check + master verifier result (stdout JSON, exit codes)

Reconstruction (exact rational arithmetic, fractions.Fraction; floats only as input data):
  * theta is folded to [-pi/4, pi/4] by a multiple of pi/2 (R_{theta+k pi/2} Q = R_theta Q for the
    square Q = [-1/2,1/2]^2), t = rational approximation of tan(theta/2) (denominator <= 10^15),
    cos = (1-t^2)/(1+t^2), sin = 2t/(1+t^2) (so cos^2 + sin^2 = 1 exactly);
  * centres and L: rational approximations of the float values (denominator <= 10^15);
  * unless --no-dilate: uniform dilation about the origin, centres and L multiplied by a rational
    k >= 1 chosen from the exact residuals g_pair, g_wall so that (proof in the report)
        new pair gap >= k g + (k-1)   (H = h_i + h_j >= 1 on every edge normal),
        new wall slack >= k w + (k-1)/2,
    then EVERY residual is recomputed exactly (the formula only chooses k; the recomputation decides).
Own exact check: all 68 vertices against the 4 walls; all 136 pairs on the 4 edge normals
u_i, v_i, u_j, v_j (separating-axis theorem for convex polygons; weak separation = disjoint
interiors); pair residual = max over the 4 axes of max(min B - max A, min A - max B).
Own comparison with U: Sturm sequence of the degree-18 polynomial of reference_U.json proves exactly
one root in the isolating interval (9351/2000, 11689/2500); the root is bracketed by exact bisection
to width < 10^-40 and L is compared with the bracket (inconclusive only if L lies inside it).
"""
import json, sys, math, subprocess, os, hashlib
from fractions import Fraction as F

HERE = os.path.dirname(os.path.abspath(__file__))
DEN = 10 ** 15
NL = chr(10)


def frac(v):
    if isinstance(v, str):
        return F(v)  # exact decimal string -> Fraction
    return F(v)      # float -> exact binary value


def fold(theta):
    k = round(theta / (math.pi / 2))
    return theta - k * (math.pi / 2)


def reconstruct(num):
    Lf = frac(num['L']).limit_denominator(DEN)
    sq = []
    for s in num['squares']:
        th = float(s['theta']) if not isinstance(s['theta'], float) else s['theta']
        th = fold(th)
        t = F(math.tan(th / 2)).limit_denominator(DEN)
        c = (1 - t * t) / (1 + t * t)
        si = 2 * t / (1 + t * t)
        x = frac(s['x']).limit_denominator(DEN)
        y = frac(s['y']).limit_denominator(DEN)
        sq.append([x, y, c, si])
    return Lf, sq


def vertices(s):
    x, y, c, si = s
    h = F(1, 2)
    return [(x + c * p - si * q, y + si * p + c * q) for p in (-h, h) for q in (-h, h)]


def exact_residuals(L, sq):
    V = [vertices(s) for s in sq]
    wmin = None
    for vs in V:
        for (vx, vy) in vs:
            for r in (vx, L - vx, vy, L - vy):
                if wmin is None or r < wmin:
                    wmin = r
    pmin, wp = None, None
    for i in range(len(sq)):
        for j in range(i + 1, len(sq)):
            best = None
            for (ax, ay) in ((sq[i][2], sq[i][3]), (-sq[i][3], sq[i][2]), (sq[j][2], sq[j][3]), (-sq[j][3], sq[j][2])):
                pa = [vx * ax + vy * ay for (vx, vy) in V[i]]
                pb = [vx * ax + vy * ay for (vx, vy) in V[j]]
                g = max(min(pb) - max(pa), min(pa) - max(pb))
                if best is None or g > best:
                    best = g
            if pmin is None or best < pmin:
                pmin, wp = best, [i, j]
    return wmin, pmin, wp


# ---------------------------------------------------------------- U comparison (own implementation)
def poly_eval(p, x):
    r = F(0)
    for c in p:
        r = r * x + c
    return r


def poly_rem(a, b):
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


def sturm(p):
    d = [c * (len(p) - 1 - k) for k, c in enumerate(p[:-1])]
    seq = [p, d]
    while True:
        r = poly_rem(seq[-2], seq[-1])
        if not r:
            break
        seq.append([-c for c in r])
    return seq


def sign_changes(seq, x):
    vals = [poly_eval(q, x) for q in seq]
    vals = [v for v in vals if v != 0]
    return sum(1 for a, b in zip(vals, vals[1:]) if (a > 0) != (b > 0))


def u_bracket(width=F(1, 10 ** 40)):
    ref = json.load(open(os.path.join(HERE, 'inputs', 'reference_U.json')))
    p = [F(c) for c in ref['coefficients_descending']]
    a, b = (F(x) for x in ref['isolating_interval'])
    seq = sturm(p)
    nroots = sign_changes(seq, a) - sign_changes(seq, b)
    if poly_eval(p, a) == 0 or poly_eval(p, b) == 0 or nroots != 1:
        raise SystemExit('U isolation failed: roots in interval = %d' % nroots)
    fa = poly_eval(p, a)
    while b - a > width:
        m = (a + b) / 2
        fm = poly_eval(p, m)
        if fm == 0:
            return m, m, nroots
        if (fm > 0) == (fa > 0):
            a, fa = m, fm
        else:
            b = m
    return a, b, nroots


_UB = None


def compare_U(L):
    global _UB
    if _UB is None:
        _UB = u_bracket()
    a, b, n = _UB
    if L < a:
        return 'less', a, b, n
    if L > b:
        return 'greater', a, b, n
    return 'inconclusive(inside bracket)', a, b, n


def export_one(num, src_label, src_sha, prefix, target, dilate):
    L, sq = reconstruct(num)
    w0, p0, wp0 = exact_residuals(L, sq)
    k = F(1)
    if dilate:
        if p0 < target:
            k = max(k, (1 + target) / (1 + p0))
        if w0 < target:
            k = max(k, (F(1, 2) + target) / (F(1, 2) + w0))
        if k > 1:
            k = F(math.ceil(k * 10 ** 20), 10 ** 20)  # rounded up: still >= the required k
        L = L * k
        sq = [[s[0] * k, s[1] * k, s[2], s[3]] for s in sq]
    w1, p1, wp1 = exact_residuals(L, sq)
    for s in sq:
        assert s[2] * s[2] + s[3] * s[3] == 1
    feasible = (w1 >= 0 and p1 >= 0)
    cmp, ua, ub, nroots = compare_U(L)
    cand = {'L': str(L), 'squares': [{'x': str(s[0]), 'y': str(s[1]), 'cos': str(s[2]), 'sin': str(s[3])} for s in sq]}
    ex_path = prefix + '_exact.json'
    with open(ex_path, 'w', encoding='utf-8', newline=NL) as f:
        json.dump(cand, f, indent=1)
    ver = {}
    for flag in ([], ['--require-improvement']):
        pr = subprocess.run([sys.executable, os.path.join(HERE, 'inputs', 'verify_rational_packing.py'), ex_path] + flag, capture_output=True, text=True)
        try:
            out = json.loads(pr.stdout)
            out.pop('pair_witnesses', None)
        except Exception:
            out = {'raw_stdout': pr.stdout[:2000], 'stderr': pr.stderr[:2000]}
        ver['require_improvement' if flag else 'geometry_only'] = {'exit_code': pr.returncode, 'output': out}
    res = {
        'tool': 'exact_export_v1.py', 'tool_sha256': hashlib.sha256(open(os.path.abspath(__file__), 'rb').read()).hexdigest(),
        'numeric_source': src_label, 'numeric_source_sha256': src_sha,
        'exact_file': os.path.relpath(ex_path, HERE).replace(os.sep, '/'), 'exact_file_sha256': hashlib.sha256(open(ex_path, 'rb').read()).hexdigest(),
        'dilation_k': str(k), 'dilated': dilate, 'target_margin': str(target),
        'before_dilation': {'min_wall': float(w0), 'min_pair': float(p0), 'worst_pair': wp0},
        'own_exact_check': {'feasible': feasible, 'min_wall_exact': str(w1), 'min_pair_exact': str(p1), 'min_wall_float': float(w1), 'min_pair_float': float(p1), 'worst_pair': wp1,
                            'L_exact': str(L), 'L_float': float(L), 'comparison_to_U': cmp, 'U_bracket': [str(ua), str(ub)], 'sturm_roots_in_isolating_interval': nroots},
        'master_verifier': ver,
    }
    with open(prefix + '_check.json', 'w', encoding='utf-8', newline=NL) as f:
        json.dump(res, f, indent=1)
    return {'exact': os.path.relpath(ex_path, HERE).replace(os.sep, '/'), 'feasible_own': feasible, 'L': float(L), 'L_exact': str(L), 'cmp_own': cmp, 'dilation_k': str(k),
            'min_wall_own': float(w1), 'min_pair_own': float(p1),
            'verifier_geometry_exit': ver['geometry_only']['exit_code'], 'verifier_geometry': ver['geometry_only']['output'].get('geometry'),
            'verifier_cmp': ver['geometry_only']['output'].get('comparison_to_reference_U'),
            'verifier_require_improvement_exit': ver['require_improvement']['exit_code']}


def main():
    args = sys.argv[1:]
    target = F(args[args.index('--target') + 1]) if '--target' in args else F(1, 10 ** 13)
    if args[0] == '--batch':
        # --batch JOBS.json : [{"numeric": {...} | "numeric_path": p, "label": str, "prefix": p, "dilate": bool}]
        jobs = json.load(open(args[1]))
        out = []
        for jb in jobs:
            if 'numeric_path' in jb:
                num = json.load(open(jb['numeric_path']))
                sha = hashlib.sha256(open(jb['numeric_path'], 'rb').read()).hexdigest()
            else:
                num = jb['numeric']
                sha = hashlib.sha256(json.dumps(num, sort_keys=True).encode()).hexdigest()
            r = export_one(num, jb['label'], sha, os.path.join(HERE, jb['prefix']), target, jb.get('dilate', True))
            r['label'] = jb['label']
            out.append(r)
            print(json.dumps(r), flush=True)
        if len(args) > 2:
            json.dump(out, open(args[2], 'w', encoding='utf-8', newline=NL), indent=1)
        return
    src, prefix = args[0], args[1]
    dilate = '--no-dilate' not in args
    num = json.load(open(src))
    r = export_one(num, src, hashlib.sha256(open(src, 'rb').read()).hexdigest(), prefix, target, dilate)
    print(json.dumps(r))


if __name__ == '__main__':
    main()
