"""SEMI-Burns COVER CHECKER (independent of the producer code tile.py / g10src).
Usage: check_cover.py MANIFEST.json [--no-chain]
Verifies, with exact rational arithmetic (positions) and two interval libraries (angles: mpmath.iv, python-flint arb):
 (1) the parameter tiling: beta slabs tile [beta_lo, beta_hi]; slide pieces tile the slide ranges; every cell of the
     full product is present (integer count);
 (2) for every cell, the chart piece  P(cell) = prod_q Pos_q(cell) x Ang_q(cell)  is contained in the certificate's B0:
     Pos_14 = z14 + {s u + t v : s in [a14-rp, b14+rp], |t|<=rp}, Pos_4 = z4 + {s v + t u : s in [a4-rp, b4+rp], |t|<=rp},
     Pos_16 = z16 + [a16-rp, b16+rp] x [-rp, rp], others z_q + [-rp, rp]^2  (convex: corners suffice);
     Ang_q = theta_q^ref + [b0-ra, b1+ra] (block q in {14,11,10,4}) or theta_q^ref + [-ra, ra] (frame q in {3,16,13,9}),
     must lie in phi0_q + [elo_q, ehi_q] + m pi/2 for one integer m, phi0_q = 2 atan(t_q);
     theta_q^ref = atan2(sin_q, cos_q) from the exact F2 reference file (SHA-256 bound);
 (3) certificate target >= claimed target; n == 8; square order == pocket order;
 (4) (unless --no-chain) check_chain.py (g10 second checker) exits 0 on every certificate file (SHA-256 bound).
Exit 0 iff all pass."""
import sys, os, json, hashlib, subprocess, math
from fractions import Fraction as Q
from mpmath import iv, mp
import flint
HERE = os.path.dirname(os.path.abspath(__file__))
CHECK_CHAIN = os.path.join(HERE, '..', 'check2', 'check_chain.py')
POCKET = [3, 14, 11, 10, 16, 13, 9, 4]
BLOCK = {14, 11, 10, 4}
iv.prec = 200
flint.ctx.prec = 200


def sha(path):
    return hashlib.sha256(open(path, 'rb').read()).hexdigest()


def tiles(pieces, lo, hi):
    ps = sorted((Q(a), Q(b)) for a, b in pieces)
    if not ps or ps[0][0] > Q(lo) or ps[-1][1] < Q(hi):
        return False
    for (a, b), (c, d) in zip(ps, ps[1:]):
        if c > b:
            return False
    return all(a <= b for a, b in ps)


def ang_ok_iv(th_lo_rel, th_hi_rel, c, s, t, elo, ehi):
    """[theta_ref + th_lo_rel, theta_ref + th_hi_rel] inside phi0 + [elo, ehi] + m pi/2 (mpmath.iv)"""
    th = iv.atan2(iv.mpf(s.numerator) / s.denominator, iv.mpf(c.numerator) / c.denominator)
    tt = iv.mpf(t.numerator) / t.denominator
    phi0 = 2 * iv.atan2(tt, iv.mpf(1))
    lo = th + iv.mpf(th_lo_rel.numerator) / th_lo_rel.denominator
    hi = th + iv.mpf(th_hi_rel.numerator) / th_hi_rel.denominator
    wlo = phi0 + iv.mpf(elo.numerator) / elo.denominator
    whi = phi0 + iv.mpf(ehi.numerator) / ehi.denominator
    hp = iv.pi / 2
    for m in range(-4, 5):
        if (wlo - lo + m * hp).b <= 0 and (hi - m * hp - whi).b <= 0:
            return True
    return False


def ang_ok_arb(th_lo_rel, th_hi_rel, c, s, t, elo, ehi):
    A = lambda q: flint.arb(q.numerator) / flint.arb(q.denominator)
    th = flint.arb.atan2(A(s), A(c))
    phi0 = 2 * A(t).atan()
    lo = th + A(th_lo_rel); hi = th + A(th_hi_rel)
    wlo = phi0 + A(elo); whi = phi0 + A(ehi)
    hp = flint.arb.pi() / 2
    for m in range(-4, 5):
        if (lo - m * hp - wlo) >= 0 and (whi - (hi - m * hp)) >= 0:
            return True
    return False


def main():
    man = json.load(open(sys.argv[1]))
    MDIR = os.path.dirname(os.path.abspath(sys.argv[1]))     # M1 (rv-semiburns): Pfade relativ zum Manifest auflösen
    rel = lambda q: q if os.path.isabs(q) else os.path.join(MDIR, q)
    nochain = '--no-chain' in sys.argv
    fails = []
    ref_path = rel(man['ref'])
    if sha(ref_path) != man['ref_sha256']:
        fails.append('reference file SHA mismatch')
    R = json.load(open(ref_path))
    REF = [dict(x=Q(v['x']), y=Q(v['y']), c=Q(v['cos']), s=Q(v['sin'])) for v in R['squares']]
    u = (REF[14]['c'], REF[14]['s']); v = (-REF[14]['s'], REF[14]['c'])
    sp = man['spec']
    rp, ra = Q(sp['rp']), Q(sp['ra']); target = Q(sp['target'])
    if man.get('pocket', POCKET) != POCKET:
        fails.append('pocket order differs')
    # (1) tiling
    for key, (lo, hi) in (('beta', sp['beta_range']), ('s14', sp['s14_range']), ('s4', sp['s4_range']), ('s16', sp['s16_range'])):
        if not tiles(sp[key + '_pieces'], lo, hi):
            fails.append('pieces of %s do not tile [%s, %s]' % (key, lo, hi))
    KEYS = ('beta', 's14', 's4', 's16')
    need = set()
    for combo in __import__('itertools').product(*[sp[k + '_pieces'] for k in KEYS]):
        need.add(tuple(str(Q(x)) for pr in combo for x in pr))
    have = {}
    for rec in man['roots']:
        key = tuple(str(Q(x)) for pr in rec['root'] for x in pr)
        have[key] = rec['tree']
    missing = need - set(have)
    if missing:
        fails.append('%d root cells of the product missing' % len(missing))
    leaves = []

    def walk(node, params, path):
        if 'cert' in node:
            leaves.append((params, node)); return
        if 'split' in node:
            k = KEYS.index(node['split']); at = Q(node['at']); a, b = params[k]
            if not (a < at < b) or len(node['kids']) != 2:
                fails.append('bad split at %s' % path); return
            for j, (lo, hi) in enumerate(((a, at), (at, b))):
                p2 = list(params); p2[k] = (lo, hi)
                walk(node['kids'][j], tuple(p2), path + '/%s%d' % (node['split'], j))
            return
        fails.append('open or malformed leaf at %s' % path)

    for key in sorted(need & set(have)):
        qs = [Q(x) for x in key]
        walk(have[key], ((qs[0], qs[1]), (qs[2], qs[3]), (qs[4], qs[5]), (qs[6], qs[7])), str(key))
    ncell = 0; certs = {}
    for params, node in leaves:
        ncell += 1
        cp = rel(node['cert'])
        if not os.path.exists(cp):
            fails.append('cert missing %s' % cp); continue
        if sha(cp) != node['sha256']:
            fails.append('cert SHA mismatch %s' % cp); continue
        C = json.load(open(cp))
        certs[cp] = C
        # M2 (rv-semiburns): nur Kettenzertifikate, keine 'localised'-Endstücke (anderer Satz, nur für 17-Quadrat-E1)
        if C.get('kind', 'chain') != 'chain':
            fails.append('%s: kind != chain' % cp); continue
        if 'localised' in json.dumps(C.get('final', C.get('tree', '')))[:10**7] or C.get('localised'):
            fails.append('%s: localised final' % cp); continue
        if C.get('n') != 8:
            fails.append('%s: n != 8' % cp); continue
        if Q(C['target']) < target:
            fails.append('%s: target below claim' % cp)
        B = C['B0']
        X = [Q(w) for w in B['X']]; Y = [Q(w) for w in B['Y']]; rx = [Q(w) for w in B['rx']]; ry = [Q(w) for w in B['ry']]
        t = [Q(w) for w in B['t']]
        elo = [Q(w) for w in B.get('elo', [-Q(z) for z in B['w']])]; ehi = [Q(w) for w in B.get('ehi', B['w'])]
        (b0, b1), (a14, c14), (a4, c4), (a16, c16) = params
        for k, q in enumerate(POCKET):
            z = REF[q]
            if q == 14:
                cs = [(s_ * u[0] + t_ * v[0], s_ * u[1] + t_ * v[1]) for s_ in (a14 - rp, c14 + rp) for t_ in (-rp, rp)]
            elif q == 4:
                cs = [(s_ * v[0] + t_ * u[0], s_ * v[1] + t_ * u[1]) for s_ in (a4 - rp, c4 + rp) for t_ in (-rp, rp)]
            elif q == 16:
                cs = [(s_, t_) for s_ in (a16 - rp, c16 + rp) for t_ in (-rp, rp)]
            else:
                cs = [(s_, t_) for s_ in (-rp, rp) for t_ in (-rp, rp)]
            for dx, dy in cs:
                px, py = z['x'] + dx, z['y'] + dy
                if not (X[k] - rx[k] <= px <= X[k] + rx[k] and Y[k] - ry[k] <= py <= Y[k] + ry[k]):
                    fails.append('%s: square %d position corner outside B0' % (cp, q)); break
            lo_rel, hi_rel = ((b0 - ra, b1 + ra) if q in BLOCK else (-ra, ra))
            okA = ang_ok_iv(lo_rel, hi_rel, z['c'], z['s'], t[k], elo[k], ehi[k])
            okB = ang_ok_arb(lo_rel, hi_rel, z['c'], z['s'], t[k], elo[k], ehi[k])
            if not (okA and okB):
                fails.append('%s: square %d angle window not inside B0 (iv %s arb %s)' % (cp, q, okA, okB))
    nchain_ok = 0
    if not nochain:
        for cp in sorted(certs):
            r = subprocess.run([sys.executable, CHECK_CHAIN, cp, str(target)], capture_output=True, text=True)
            if r.returncode == 0:
                nchain_ok += 1
            else:
                fails.append('check_chain exit %d on %s' % (r.returncode, cp))
    out = dict(manifest=sys.argv[1], roots_needed=len(need), leaves_checked=ncell, certs=len(certs),
               chain_checked=(None if nochain else nchain_ok), nfail=len(fails), fails=fails[:20])
    print(json.dumps(out))
    sys.exit(0 if not fails else 1)


if __name__ == '__main__':
    main()
