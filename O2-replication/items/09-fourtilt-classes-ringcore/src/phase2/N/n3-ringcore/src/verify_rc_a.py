# verify_rc_a.py -- PATH A verifier for n3-rc-charge-v1 certificates (position-and-class-conditioned charging).
# Reuses the S8 path-A parser/budget/D4/geometry checks and exact engine (src/s8copy, unmodified) and g2's
# expand_sites_anyL / u_alpha_cmp.  Exit 0 = PASS, 3 = REJECTED.
#   Checks: format, budget = declared M, D4 closure, chain geometry (t midpoint, B formula), class bound
#   u_alpha >= tan(alpha/2) (arb), region polygon contains the closed lower-left quarter of the violation set
#   (exact Fractions), per-interval exact minima (envelope for all, region ∩ envelope for class intervals),
#   surplus ns*Gamma_R + n_all*Gamma_all - M > 0.
import sys, os, json, time, hashlib, argparse
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, 's8copy'))
sys.path.insert(0, HERE)
from fractions import Fraction as Fr
from cert_a import need, CertError, parse_rules, budget_and_d4, interval_rows
from engine_a import Engine, envelope_poly
from verify_class_a import expand_sites_anyL, u_alpha_cmp


def convex_ccw(pts):
    P = sorted(set(pts))
    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, up = [], []
    for p in P:
        while len(lo) >= 2 and cross(lo[-2], lo[-1], p) <= 0:
            lo.pop()
        lo.append(p)
    for p in reversed(P):
        while len(up) >= 2 and cross(up[-2], up[-1], p) <= 0:
            up.pop()
        up.append(p)
    return lo[:-1] + up[:-1]


def clip(poly, clipper):
    out = list(poly)
    n = len(clipper)
    for k in range(n):
        ax, ay = clipper[k]; bx, by = clipper[(k + 1) % n]
        inp, out = out, []
        if not inp:
            break
        for i in range(len(inp)):
            P, Qp = inp[i], inp[(i + 1) % len(inp)]
            sp = (bx - ax) * (P[1] - ay) - (by - ay) * (P[0] - ax)
            sq = (bx - ax) * (Qp[1] - ay) - (by - ay) * (Qp[0] - ax)
            if sp >= 0:
                out.append(P)
            if (sp > 0 and sq < 0) or (sp < 0 and sq > 0):
                t = Fr(sp) / (sp - sq)
                out.append((P[0] + t * (Qp[0] - P[0]), P[1] + t * (Qp[1] - P[1])))
    return convex_ccw(out) if len(out) >= 3 else None


def contains_quarter_disk(poly, c, rho):
    """poly: convex ccw polygon (exact). True iff it contains {|p-c| <= rho, p_x <= c_x, p_y <= c_y}."""
    n = len(poly)
    for k in range(n):
        ax, ay = poly[k]; bx, by = poly[(k + 1) % n]
        # half-plane: (b-a) x (p-a) >= 0  <=>  n.p >= kk with n = (-(by-ay), bx-ax)
        nx, ny = -(by - ay), (bx - ax)
        kk = nx * ax + ny * ay
        for p in ((c, c), (c - rho, c), (c, c - rho)):
            if nx * p[0] + ny * p[1] < kk:
                return False
        if nx > 0 and ny > 0:
            s = nx * c + ny * c - kk
            if s < 0 or s * s < rho * rho * (nx * nx + ny * ny):
                return False
    return True


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('cert')
    ap.add_argument('--out', default=None)
    ap.add_argument('--only', default=None, help='comma list of intervals: print PARTIAL minima and exit 0')
    a = ap.parse_args()
    raw = open(a.cert, 'rb').read()
    sha = hashlib.sha256(raw).hexdigest()
    t0 = time.time()
    try:
        cert = json.loads(raw)
        need(cert.get('format') == 'n3-rc-charge-v1', 'format')
        need(Fr(cert['A']) == 1, 'unit parents expected')
        S = expand_sites_anyL(cert)
        images = parse_rules(cert, S)
        bud = budget_and_d4(cert, S, images)
        need(bud['M'] == cert['budget_units'], 'budget mismatch: %d vs declared %d' % (bud['M'], cert['budget_units']))
        M = bud['M']
        rows = interval_rows(cert, A=Fr(1))
        need(all(r['t_is_mid'] for r in rows), 't not midpoint')
        need(all(r['B_is_formula'] for r in rows), 'B not (A-eps)/gmax')
        rc = cert['rc']
        ns, na = int(rc['ns']), int(rc['n_all'])
        need(ns + na == 17 and ns >= 1 and na >= 0, 'multiplicities')
        u_al = Fr(rc['u_alpha'])
        need(u_alpha_cmp(u_al, Fr(rc['alpha_deg']), '>='), 'u_alpha < tan(alpha/2) or undecided')
        small = [r['idx'] for r in rows if r['a'] <= u_al]
        need(len(small) >= 1, 'no class interval')
        L = S['L']
        c = L / 2
        reg = rc['region']
        stmt = rc['stmt'].split(':')
        need(stmt[0] == reg['kind'] and Fr(stmt[1]) == Fr(rc['alpha_deg']), 'statement/region mismatch')
        if reg['kind'] == 'cf':
            rho = Fr(reg['rho'])
            need(Fr(stmt[2]) == rho and rho > 0, 'rho')
            Qp = convex_ccw([(Fr(x), Fr(y)) for (x, y) in reg['poly']])
            need(len(Qp) == len(reg['poly']), 'region polygon not strictly convex')
            need(all(0 <= x <= c and 0 <= y <= c for (x, y) in Qp), 'region polygon outside the quarter')
            need(contains_quarter_disk(Qp, c, rho), 'region polygon does not contain the quarter disk')
            def region(r):
                env = [(r['r'], r['r']), (L - r['r'], r['r']), (L - r['r'], L - r['r']), (r['r'], L - r['r'])]
                return clip(Qp, env)
        elif reg['kind'] == 'aof':
            gap = Fr(reg['gap'])
            need(Fr(stmt[2]) == gap and gap >= 0, 'gap')
            def region(r):
                lo = gap + r['r']
                if lo >= c:
                    return None
                return [(lo, lo), (c, lo), (c, c), (lo, c)]
        else:
            raise CertError('unknown region kind')
        eng = Engine(S, images)
        per, perR = {}, {}
        out = open(a.out, 'w') if a.out else None
        sel = None if a.only is None else set(int(v) for v in a.only.split(','))
        for r in rows:
            k = r['idx']
            if sel is not None and k not in sel:
                continue
            poly = envelope_poly(r['r'], L)
            need(poly is not None, 'empty envelope')
            m, info = eng.min_over_polys(r['t'], r['B'], [poly])
            per[k] = int(m[0])
            rec = dict(idx=k, min=per[k])
            if k in small:
                P = region(r)
                if P is not None:
                    prel = [(x - c, y - c) for (x, y) in P]
                    mR, _ = eng.min_over_polys(r['t'], r['B'], [prel])
                    perR[k] = int(mR[0])
                    rec['minR'] = perR[k]
            if out:
                out.write(json.dumps(rec) + '\n'); out.flush()
        if sel is not None:
            print(json.dumps(dict(status='PARTIAL', sha=sha, M=M, minima=per, minimaR=perR)))
            sys.exit(0)
        need(len(perR) >= 1, 'empty violation region for every class interval')
        GR = min(perR.values())
        GA = min(per.values())
        lhs = ns * GR + na * GA
        res = dict(sha=sha, stmt=rc['stmt'], ns=ns, n_all=na, M=M, Gamma_R=GR, Gamma_all=GA, lhs=lhs, surplus=lhs - M,
                   surplus_rel=(lhs - M) / M, n_intervals=len(rows), n_class=len(small), n_region=len(perR),
                   argmin_R=min(perR, key=perR.get), argmin_all=min(per, key=per.get), L=cert['L'],
                   sec=round(time.time() - t0, 1))
        need(lhs > M, 'no surplus: %d' % (lhs - M))
        res['status'] = 'PASS'
        print(json.dumps(res))
        sys.exit(0)
    except CertError as e:
        print(json.dumps(dict(status='REJECTED', reason=str(e), sha=sha)))
        sys.exit(3)


if __name__ == '__main__':
    main()
