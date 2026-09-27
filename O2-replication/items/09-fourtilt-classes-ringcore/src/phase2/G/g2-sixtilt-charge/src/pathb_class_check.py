# pathb_class_check.py -- PATH B class-level check for a g2 class certificate (format g2-class-charge-v1).
#
# Independent of path A (src/verify_class_a.py):
#   * static part: S8 path-B parser + static_checks (src/s8copy/pathb.py; FLINT rationals, own parser, D4 closure of
#     sites / point weights / every rule orbit as a multiset of rule functions, budget recomputed from the rules,
#     interval chain from 0, |delta|<=pi/4, strict cores, angle coverage).  The universal line '17*min > budget' of
#     static_checks is the LAST statement there; it is not part of a class claim, so we call static_checks with
#     minimum_units=0 and require that exactly this last check (and nothing earlier) fails.
#   * minima: path-B interval minima (pathb.py main, direct rule evaluation) read from one or more jsonl files;
#     every header must carry the SHA-256 of the certificate; every interval 0..N-1 must be present (duplicates must
#     agree).
#   * class split: u_alpha must satisfy u_alpha > x/(1-x^2/2) >= tan(x) with x = alpha/2 rational (elementary bound:
#     sin x <= x, cos x >= 1-x^2/2 > 0 for 0<x<1); J_s = {j : a_j <= u_alpha}.
#   * inequality: n_small*Gamma_s + n_all*Gamma_all > budget with Gamma_s = min_{J_s} m_j, Gamma_all = min_j m_j,
#     n_small + n_all = 17, n_small >= 1.
# Exit 0 = PASS, 3 = REJECTED, 4 = exception.
import sys, os, json, hashlib
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, 's8copy'))
import pathb  # noqa: E402


def rej(msg):
    print(json.dumps(dict(status='REJECTED', reason=msg)))
    sys.exit(3)


def main():
    args = [a for a in sys.argv[1:] if a != '--static']
    static_only = '--static' in sys.argv[1:]
    cert_path = args[0]
    minima_files = args[1:]
    raw = open(cert_path, 'rb').read()
    sha = hashlib.sha256(raw).hexdigest()
    cert = json.loads(raw)
    if cert.get('format') != 'g2-class-charge-v1':
        rej('format')
    # ---- static (S8 path B)
    try:
        P = pathb.parse(cert)
        c2 = dict(cert)
        c2['minimum_units'] = 0
        try:
            pathb.static_checks(c2, P)
            rej('static_checks did not reach the (vacuous) universal line')
        except pathb.Bad as e:
            if str(e) != '17*min <= budget':
                rej('static: ' + str(e))
    except pathb.Bad as e:
        rej('parse: ' + str(e))
    M = P['budget']
    if M != cert['budget_units']:
        rej('budget')
    ent = cert['entries']
    N = len(ent)
    # ---- class split
    cs = cert['class_split']
    ns, na = int(cs['n_small']), int(cs['n_all'])
    if ns + na != 17 or ns < 1 or na < 0:
        rej('multiplicities')
    alpha = Fr(cs['alpha_rad'])
    if not (0 < alpha < 1):
        rej('alpha range')
    x = alpha / 2
    tan_ub = x / (1 - x * x / 2)
    ua = Fr(cs['u_alpha'])
    if not (ua > tan_ub):
        rej('u_alpha <= elementary upper bound of tan(alpha/2)')
    Js = [j for j in range(N) if Fr(ent[j][0]) <= ua]
    if not Js or Js != list(range(len(Js))):
        rej('J_s not an initial segment')
    if static_only:
        print(json.dumps(dict(status='STATIC_PASS', sha=sha, budget=M, n_small_intervals=len(Js), u_alpha=str(ua),
                              tan_bound=str(tan_ub))))
        sys.exit(0)
    # ---- path-B minima
    mins = {}
    for f in minima_files:
        hdr = None
        for line in open(f):
            d = json.loads(line)
            if d.get('kind') == 'header':
                hdr = d
                if d['sha'] != sha:
                    rej('minima file %s computed for another certificate' % f)
                if d['budget'] != M:
                    rej('header budget')
            elif d.get('kind') == 'interval':
                if hdr is None:
                    rej('interval line before header in %s' % f)
                k, m = int(d['idx']), int(d['min'])
                if k in mins and mins[k] != m:
                    rej('inconsistent duplicate minimum at %d' % k)
                mins[k] = m
    missing = [k for k in range(N) if k not in mins]
    if missing:
        # partial data can still REFUTE the class inequality: Gamma_s <= m_j (j in J_s available), Gamma_all <= m_j
        avs = [mins[j] for j in Js if j in mins]
        if avs and mins:
            ub = ns * min(avs) + na * min(mins.values())
            if ub <= M:
                rej('class inequality fails already on the %d available intervals (upper bound %d <= budget %d)'
                    % (len(mins), ub, M))
        rej('%d intervals without path-B minimum (first %d)' % (len(missing), missing[0]))
    Gs = min(mins[j] for j in Js)
    Ga = min(mins.values())
    js = min(Js, key=lambda j: mins[j])
    ja = min(range(N), key=lambda j: mins[j])
    lhs = ns * Gs + na * Ga
    dec = cs.get('declared_by_designer', {})
    out = dict(sha=sha, budget=M, n_intervals=N, n_small_intervals=len(Js), Gamma_s=Gs, argmin_s=js,
               Gamma_all=Ga, argmin_all=ja, n_small=ns, n_all=na, surplus=lhs - M,
               declared_match=(dec.get('Gamma_cond') == Gs and dec.get('Gamma_all') == Ga),
               tan_bound=str(tan_ub), u_alpha=str(ua))
    if not (lhs > M):
        out['status'] = 'REJECTED'
        out['reason'] = 'class inequality fails'
        print(json.dumps(out))
        sys.exit(3)
    out['status'] = 'PASS'
    print(json.dumps(out))
    sys.exit(0)


if __name__ == '__main__':
    try:
        main()
    except SystemExit:
        raise
    except Exception as e:
        print(json.dumps(dict(status='REJECTED_EXCEPTION', reason=repr(e)[:300])))
        sys.exit(4)
