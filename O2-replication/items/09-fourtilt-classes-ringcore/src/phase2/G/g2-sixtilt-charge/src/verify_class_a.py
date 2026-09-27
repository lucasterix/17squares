# verify_class_a.py -- PATH A verifier for class-conditioned charging certificates (g2-class-charge-v1).
# Reuses the S8 path-A parser/budget/D4/geometry checks and exact engine (copied to src/s8copy), with the
# container side taken from the certificate (unit parents, A = 1).  Exit 0 = PASS, 3 = REJECTED.
#   Theorem checked: 12*Gamma_small + 5*Gamma_all > M  (=> SIX-TILT(alpha_eff; L), Lemma class-conditioned charging)
import sys, os, json, time, hashlib, argparse
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 's8copy'))
from fractions import Fraction as Fr
import cert_a
from cert_a import need, CertError, d4_images, parse_rules, budget_and_d4, interval_rows
from engine_a import Engine, envelope_poly


def expand_sites_anyL(cert):
    D = cert['coordinate_denominator']
    need(type(D) is int and D > 0, 'bad coordinate denominator')
    L = Fr(cert['L'])
    LDf = L * D
    need(LDf.denominator == 1, 'L*D not integral')
    LD = LDf.numerator
    pts, pw, orb = [], [], []
    for oi, row in enumerate(cert['point_orbits']):
        need(isinstance(row, list) and len(row) == 3, 'bad point orbit row')
        x, y, w = row
        need(all(type(z) is int for z in (x, y, w)), 'non-integer point data')
        need(0 <= x <= LD and 0 <= y <= LD and w >= 0, 'point outside container / negative weight')
        for p in sorted(set(d4_images(x, y, LD))):
            pts.append(p); pw.append(w); orb.append(oi)
    need(len(set(pts)) == len(pts), 'duplicate site')
    return dict(D=D, LD=LD, L=L, pts=pts, pw=pw, orbit_of_site=orb)


def u_alpha_cmp(u, alpha_deg, want, alpha_rad=None):
    """rigorous comparison of u with tan(alpha/2) (flint arb ball arithmetic); want in {'>=', '<='}.
    alpha given in degrees (rational) or, if alpha_rad is given, in radians (rational)."""
    import flint
    flint.ctx.prec = 200
    if alpha_rad is not None:
        ar = Fr(alpha_rad)
        ta = flint.arb.tan(flint.arb(ar.numerator) / flint.arb(ar.denominator) / 2)
    else:
        ta = flint.arb.tan(flint.arb.pi() * flint.arb(Fr(alpha_deg).numerator) / flint.arb(Fr(alpha_deg).denominator) / 360)
    uu = flint.arb(u.numerator) / flint.arb(u.denominator)
    return bool(uu > ta) if want == '>=' else bool(uu < ta)   # arb comparisons are True only if certain


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('cert')
    ap.add_argument('--out', default=None)
    ap.add_argument('--only', default=None)
    a = ap.parse_args()
    raw = open(a.cert, 'rb').read()
    sha = hashlib.sha256(raw).hexdigest()
    t0 = time.time()
    try:
        cert = json.loads(raw)
        need(cert.get('format') == 'g2-class-charge-v1', 'format')
        need(Fr(cert['A']) == 1, 'unit parents expected')
        S = expand_sites_anyL(cert)
        images = parse_rules(cert, S)
        bud = budget_and_d4(cert, S, images)
        need(bud['M'] == cert['budget_units'], 'budget mismatch: %d vs declared %d' % (bud['M'], cert['budget_units']))
        M = bud['M']
        rows = interval_rows(cert, A=Fr(1))
        need(all(r['t_is_mid'] for r in rows), 't not midpoint')
        need(all(r['B_is_formula'] for r in rows), 'B not (A-eps)/gmax')
        cs = cert['class_split']
        u_al = Fr(cs['u_alpha'])
        mode = cs.get('mode', 'A')
        ns, na = int(cs['n_small']), int(cs['n_all'])
        need(ns + na == 17 and ns >= 0 and na >= 0, 'class multiplicities')
        if mode == 'A':   # conditioned class: tilt <= alpha  -> intervals with a_j <= u_alpha, u_alpha >= tan(alpha/2)
            need(u_alpha_cmp(u_al, cs.get('alpha_deg'), '>=', cs.get('alpha_rad')), 'u_alpha < tan(alpha/2) or undecided')
            small = [r['idx'] for r in rows if r['a'] <= u_al]
        elif mode == 'B':  # conditioned class: tilt > alpha -> intervals with b_j > u_alpha, u_alpha <= tan(alpha/2)
            need(u_alpha_cmp(u_al, cs.get('alpha_deg'), '<=', cs.get('alpha_rad')), 'u_alpha > tan(alpha/2) or undecided')
            small = [r['idx'] for r in rows if r['b'] > u_al]
        else:
            raise CertError('unknown class mode')
        need(len(small) >= 1, 'no conditioned interval')
        eng = Engine(S, images)
        L = S['L']
        sel = range(len(rows)) if a.only is None else [int(v) for v in a.only.split(',')]
        per = {}
        out = open(a.out, 'w') if a.out else None
        for k in sel:
            r = rows[k]
            poly = envelope_poly(r['r'], L)
            need(poly is not None, 'empty envelope')
            m, info = eng.min_over_polys(r['t'], r['B'], [poly])
            per[k] = int(m[0])
            if out:
                out.write(json.dumps(dict(idx=k, min=per[k], cells=info['cells'][0], small=r['a'] <= u_al)) + '\n'); out.flush()
        if a.only is not None:
            print(json.dumps(dict(status='PARTIAL', sha=sha, minima=per)))
            sys.exit(0)
        Gs = min(per[k] for k in small)
        Ga = min(per.values())
        lhs = ns * Gs + na * Ga
        res = dict(sha=sha, mode=mode, n_cond=ns, n_rest=na, M=M, Gamma_small=Gs, Gamma_all=Ga, lhs=lhs, surplus=lhs - M, n_intervals=len(rows),
                   n_small=len(small), alpha_deg=cs.get('alpha_deg'), alpha_rad=cs.get('alpha_rad'), u_alpha=cs['u_alpha'], L=cert['L'],
                   argmin_small=min(small, key=lambda k: per[k]), argmin_all=min(per, key=lambda k: per[k]),
                   sec=round(time.time() - t0, 1))
        decl = cs.get('declared_by_designer', {})
        if decl:
            need(decl.get('Gamma_cond') == Gs and decl.get('Gamma_all') == Ga,
                 'declared minima differ from computed: %s vs (%d, %d)' % (decl, Gs, Ga))
        need(lhs > M, 'no surplus: ns*Gs+na*Ga-M = %d' % (lhs - M))
        res['status'] = 'PASS'
        print(json.dumps(res))
        sys.exit(0)
    except CertError as e:
        print(json.dumps(dict(status='REJECTED', reason=str(e), sha=sha)))
        sys.exit(3)


if __name__ == '__main__':
    main()
