#!/usr/bin/env python3
"""Exact checks for the resolution of adversary-rp4o1 finding 9 (statement hygiene
of TEAM-A-R01-RP4O1, Theorem O1).

Resolver: resolve/adversary-rp4o1-f0, Team A run 20260923-01.
All decisions use fractions.Fraction or exact integers. No floats decide anything.
No producer code is imported. Git is used read-only (show, ls-tree, diff).

Replay (from the worktree root):
  PYTHONDONTWRITEBYTECODE=1 /opt/homebrew/bin/python3 \
    teams/team-a/runs/20260923-01/resolve/adversary-rp4o1-f0/check_item9.py
Expected last line:  ITEM 9 CHECKS: ALL PASS
Writes check_item9.json next to this file (small).

Sections
  A  constants of V used in Lemma R'
  B  polynomial identity e_H(w) = 1 - (w + ell_H(w))/2 (proved by exact interpolation)
  C  affine identities behind Lemma R' (iii), (iv)
  D  exact inflated-E tuple: all thm:main hypotheses hold exactly, (O1-extra) FAILS with
     the stated E, holds with E' = max(0, e_H(w(delta))) (so the E -> E' step is needed)
  E  twelve C rows parsed from CHORD_CORE_THEOREM.tex @ c91f22d4: rational hypotheses,
     window width equals the printed width, (O1-extra) holds with the printed E, W' = W
  F  exact stress test of Lemma R' on random rational abstract tuples (sanity, labelled)
  G  provenance: evidence paths exist at dc6dba0, not at c91f22d4; unchanged to HEAD
  H  negative control E1: forced w(beta) < 2/(V-3); E1 has tilts with larger width
"""
import json
import os
import random
import subprocess
import sys
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, *(['..'] * 6)))
GIT = '/Library/Developer/CommandLineTools/usr/bin/git'
UPSTREAM = 'c91f22d4ed1227e7af2fe79fa63b3b7825bcfff6'
PRODUCER = 'dc6dba0d6b6c5929398ae0808f5cb23f92909d7e'
TEXPATH = 'research/master/reflected-probes-20260922/CHORD_CORE_THEOREM.tex'
O1DIR = 'teams/team-a/runs/20260922-01/rp4-audit-adversary'

V = Fr(11689, 2500)
FAILS = []
OUT = {}


def need(name, cond):
    if cond is not True:
        FAILS.append(name)
    return cond


def git(*args):
    r = subprocess.run([GIT, '-C', ROOT] + list(args), capture_output=True, text=True)
    return r.returncode, r.stdout


def ell(Hh, w):
    return w - Hh * (w * w - 1)


def e_of(Hh, w):
    return 1 - w + Hh * (w * w - 1) / 2


def windows(H, b, S, Z, E):
    L1 = V - 1 + E - 3 * S
    L2 = V - 1 - Fr(5, 2) * b - Z - S
    U1 = S
    U2 = 1 + Fr(5, 2) * b + Z - 3 * S
    M = (V - 3 * S) / 2
    return L1, L2, U1, U2, M


def thm_main_hyps(wd, wb, H, a, b, S, Z, E):
    """All hypotheses (eq:bounds1)-(eq:zonecond), given EXACT widths wd=w(delta), wb=w(beta)."""
    R = V - 4 * H
    h = {
        'H>0,a>0,b>0,S>0,Z>0,E>=0': H > 0 and a > 0 and b > 0 and S > 0 and Z > 0 and E >= 0,
        'H<=1': H <= 1, '5H>V': 5 * H > V, 'a>=b': a >= b,
        'a<=1/w(delta)': a * wd <= 1, 'b<=1/w(beta)': b * wb <= 1,
        'S<=ell_H(w(delta))': S <= ell(H, wd),
        'E>=max(0,e_H(w(delta)))': E >= max(Fr(0), e_of(H, wd)),
        'Z<=ell_R(w(beta))/2': Z <= ell(R, wb) / 2,
        '2+a+2b>V': 2 + a + 2 * b > V, '1/2<S<=1': Fr(1, 2) < S <= 1, 'S>=b': S >= b,
        '4S>V-1+E': 4 * S > V - 1 + E, '2+5b/2+Z>V+E': 2 + Fr(5, 2) * b + Z > V + E,
    }
    return h


# ---------------------------------------------------------------- A
def sec_A():
    r = {
        'V>4': V > 4,
        '3V>13 (so 5(V-3)/2 > V-1)': 3 * V > 13,
        '(5-V)/5 == 811/12500': (5 - V) / 5 == Fr(811, 12500),
        '(5-V)/8 == 811/20000': (5 - V) / 8 == Fr(811, 20000),
        '5(V-3)/2 - (V-1) == (3V-13)/2 > 0': Fr(5, 2) * (V - 3) - (V - 1) == (3 * V - 13) / 2 and (3 * V - 13) / 2 > 0,
        'V-4 > 1/2 (R>=V-4>1/2 when H<=1)': V - 4 > Fr(1, 2),
        '2/(V-3) == 5000/4189': 2 / (V - 3) == Fr(5000, 4189),
    }
    for k, v in r.items():
        need('A: ' + k, v)
    return r


# ---------------------------------------------------------------- B
def sec_B():
    # D(H,w) = e_H(w) - (1 - (w + ell_H(w))/2) has degree <= 1 in H and <= 2 in w.
    # Vanishing on the 2 x 3 grid H in {0,1}, w in {0,1,2} forces D == 0 identically.
    grid = [(Fr(Hh), Fr(w)) for Hh in (0, 1) for w in (0, 1, 2)]
    ok = all(e_of(Hh, w) - (1 - (w + ell(Hh, w)) / 2) == 0 for Hh, w in grid)
    need('B: e_H(w) == 1-(w+ell_H(w))/2 on interpolation grid', ok)
    return {'identity_on_2x3_grid (degree <=1 in H, <=2 in w)': ok}


# ---------------------------------------------------------------- C
def sec_C():
    # (iii): (V-3S)/2 - (V-1+E'-3S) == (3S - V + 2 - 2E')/2, affine in (S,E'): check 3 affinely independent points.
    pts = [(Fr(0), Fr(0)), (Fr(1), Fr(0)), (Fr(0), Fr(1))]
    iii = all((V - 3 * S) / 2 - (V - 1 + Ep - 3 * S) == (3 * S - V + 2 - 2 * Ep) / 2 for S, Ep in pts)
    # with 2E' <= 1-S : (3S-V+2-2E') >= (3S-V+2-(1-S)) == 4S-V+1 ; affine identity check
    iii2 = all((3 * S - V + 2 - (1 - S)) == 4 * S - V + 1 for S, _ in pts)
    # (iv): (V-3S)/2 - L2 == (2+5b+2Z-V-S)/2, affine in (b,Z,S): 4 affinely independent points
    pts4 = [(Fr(0), Fr(0), Fr(0)), (Fr(1), Fr(0), Fr(0)), (Fr(0), Fr(1), Fr(0)), (Fr(0), Fr(0), Fr(1))]
    iv = all((V - 3 * S) / 2 - (V - 1 - Fr(5, 2) * b - Z - S) == (2 + 5 * b + 2 * Z - V - S) / 2 for b, Z, S in pts4)
    # reflection identities V - P_1^+ = P_3^-, V - P_1^- = P_3^+, V - P_2^+ = P_2^- (affine in b)
    def P(k, b):
        return 1 + Fr(2 * k - 1, 2) * b, V - 1 - Fr(7 - 2 * k, 2) * b
    refl = all(V - P(1, b)[1] == P(3, b)[0] and V - P(1, b)[0] == P(3, b)[1] and V - P(2, b)[1] == P(2, b)[0]
               for b in (Fr(0), Fr(1)))
    # phase3 => pinnear3: P_k^+ - Z - kS == (V-1-7b/2-Z) + k(b-S); P_k^- + Z - kS == (1-b/2+Z) + k(b-S)
    mono = all(P(k, b)[1] - Z - k * S == (V - 1 - Fr(7, 2) * b - Z) + k * (b - S)
               and P(k, b)[0] + Z - k * S == (1 - b / 2 + Z) + k * (b - S)
               for k in (1, 2, 3) for b, Z, S in pts4)
    r = {'(iii) affine identity': iii, '(iii) substitution 2E\'<=1-S': iii2, '(iv) affine identity': iv,
         'reflection identities on P_k^pm': refl, 'P_k^pm -/+ Z - kS affine in k with slope b-S': mono}
    for k, v in r.items():
        need('C: ' + k, v)
    return r


# ---------------------------------------------------------------- D
def sec_D():
    # beta with rational cos/sin (Pythagorean m=100,n=1): cos=9999/10001, sin=200/10001, beta ~ 1.146 deg
    cb, sb = Fr(9999, 10001), Fr(200, 10001)
    assert cb * cb + sb * sb == 1 and 0 < sb < cb  # 0 < beta < pi/4
    wb = cb + sb                      # = 10199/10001 exactly
    wd = Fr(1)                        # delta = 0
    H, a, S, E = Fr(1), Fr(1), Fr(1), Fr(1, 5)
    b = 1 / wb
    R = V - 4 * H
    Z = ell(R, wb) / 2
    hyp = thm_main_hyps(wd, wb, H, a, b, S, Z, E)
    all_h = all(v is True for v in hyp.values())
    L1, L2, U1, U2, M = windows(H, b, S, Z, E)
    W_nonempty = max(L1, L2) < min(U1, U2)
    O1extra_E = max(L1, L2) < M
    Ep = max(Fr(0), e_of(H, wd))
    hypp = thm_main_hyps(wd, wb, H, a, b, S, Z, Ep)
    L1p, _, _, _, _ = windows(H, b, S, Z, Ep)
    O1extra_Ep = max(L1p, L2) < min(U1, U2, M)
    r = {
        'tuple': {'delta': '0', 'cos_beta': str(cb), 'sin_beta': str(sb), 'w_beta': str(wb), 'H': '1', 'a': '1',
                  'b': str(b), 'S': '1', 'E': '1/5', 'Z': str(Z), "E'": str(Ep)},
        'all thm:main hypotheses hold with E=1/5': all_h,
        'thm:main window W nonempty': W_nonempty,
        'L1 (E=1/5)': str(L1), '(V-3S)/2': str(M),
        '(O1-extra) holds with stated E': O1extra_E,
        "all hypotheses hold with E'": all(v is True for v in hypp.values()),
        "(O1-extra) and W' nonempty with E'": O1extra_Ep,
        "W' with E'": [str(max(L1p, L2)), str(min(U1, U2, M))],
    }
    need('D: hypotheses hold', all_h)
    need('D: W nonempty', W_nonempty)
    need('D: O1-extra FAILS with stated E (literal redundancy is false)', O1extra_E is False)
    need("D: hypotheses hold with E'", r["all hypotheses hold with E'"])
    need("D: O1-extra holds with E'", O1extra_Ep)
    return r


# ---------------------------------------------------------------- E
def parse_tables():
    rc, tex = git('show', UPSTREAM + ':' + TEXPATH)
    if rc != 0:
        raise SystemExit('cannot read upstream tex via git show')
    rows1, rows2 = {}, {}
    for line in tex.splitlines():
        s = line.strip()
        if not s.startswith('C') or '&' not in s:
            continue
        parts = [p.strip().rstrip('\\').strip() for p in s.split('&')]
        tag = parts[0]
        if not (tag[1:].isdigit() and 1 <= int(tag[1:]) <= 12):
            continue
        if len(parts) == 5:      # C-row table: tag & delta & beta & H & width
            rows1[tag] = {'delta': parts[1], 'beta': parts[2], 'H': parts[3], 'width': parts[4]}
        elif len(parts) == 6:    # constants table: tag & a & b & S & E & Z
            rows2[tag] = dict(zip(['a', 'b', 'S', 'E', 'Z'], parts[1:]))
    return rows1, rows2


def dec(sx):
    sx = sx.strip()
    return Fr(sx) if not sx.startswith('.') else Fr('0' + sx)


def sec_E():
    rows1, rows2 = parse_tables()
    need('E: parsed 12 + 12 rows', len(rows1) == 12 and len(rows2) == 12 and set(rows1) == set(rows2))
    res = {}
    for tag in sorted(rows1, key=lambda t: int(t[1:])):
        H = dec(rows1[tag]['H'])
        a, b, S, E, Z = (dec(rows2[tag][k]) for k in ('a', 'b', 'S', 'E', 'Z'))
        L1, L2, U1, U2, M = windows(H, b, S, Z, E)
        rat = {
            'H<=1': H <= 1, '5H>V': 5 * H > V, 'a>=b': a >= b, '2+a+2b>V': 2 + a + 2 * b > V,
            '1/2<S<=1': Fr(1, 2) < S <= 1, 'S>=b': S >= b, 'E>=0': E >= 0,
            '4S>V-1+E': 4 * S > V - 1 + E, '2+5b/2+Z>V+E': 2 + Fr(5, 2) * b + Z > V + E,
        }
        width = min(U1, U2) - max(L1, L2)
        row = {
            'rational hypotheses': all(v is True for v in rat.values()),
            'width == printed width': width == dec(rows1[tag]['width']),
            'O1-extra with printed E': max(L1, L2) < M,
            "W' == W (min(U1,U2) <= (V-3S)/2)": min(U1, U2) <= M,
            'E <= 811/12500 (direct sufficiency)': E <= Fr(811, 12500),
            'margin (V-3S)/2 - max(L1,L2)': str(M - max(L1, L2)),
        }
        for k, v in row.items():
            if isinstance(v, bool):
                need('E: %s %s' % (tag, k), v)
        res[tag] = row
    return res


# ---------------------------------------------------------------- F
def sec_F(n=20000, seed=20260923):
    """Sanity only (labelled): random rational abstract tuples (wd, wb) standing for (w(delta), w(beta)),
    1 <= wd <= wb <= 1.2 (the hypotheses force wb < 2/(V-3) < 1.194). Parameters are drawn close to their
    upper/lower limits so that many tuples satisfy every hypothesis; only those are kept.
    Lemma R' is proved analytically; this checks its conclusion and the bound E' <= (1-S)/2 exactly."""
    rng = random.Random(seed)
    kept = fail_R = fail_bound = extra_fail_with_E = 0
    for _ in range(n):
        wd = 1 + Fr(rng.randint(0, 900), 10000)
        wb = wd + Fr(rng.randint(0, 2000 - int((wd - 1) * 10000)), 10000)
        H = Fr(rng.randint(936, 1000), 1000)
        R = V - 4 * H
        a = Fr(rng.randint(990, 1000), 1000) / wd
        b = Fr(rng.randint(960, 1000), 1000) / wb
        S = min(Fr(1), ell(H, wd)) * Fr(rng.randint(980, 1000), 1000)
        Ep_true = max(Fr(0), e_of(H, wd))
        E = Ep_true + Fr(rng.randint(0, 3000), 10000) * rng.randint(0, 1)
        Z = ell(R, wb) / 2 * Fr(rng.randint(900, 1000), 1000)
        hyp = thm_main_hyps(wd, wb, H, a, b, S, Z, E)
        if not all(v is True for v in hyp.values()):
            continue
        kept += 1
        if not Ep_true <= (1 - S) / 2:
            fail_bound += 1
        L1p, L2, U1, U2, M = windows(H, b, S, Z, Ep_true)
        if not max(L1p, L2) < min(U1, U2, M):
            fail_R += 1
        L1, _, _, _, _ = windows(H, b, S, Z, E)
        if not max(L1, L2) < M:
            extra_fail_with_E += 1
    need('F: kept instances > 0', kept > 0)
    need("F: E' <= (1-S)/2 on all kept", fail_bound == 0)
    need("F: Lemma R' conclusion on all kept", fail_R == 0)
    return {'label': 'SANITY (random exact tuples; not a proof)', 'trials': n, 'kept': kept,
            "violations of E'<=(1-S)/2": fail_bound, "violations of W'(E') nonempty": fail_R,
            'kept tuples where O1-extra fails with the stated E': extra_fail_with_E}


# ---------------------------------------------------------------- G
def sec_G():
    rc1, at_up = git('ls-tree', '-r', '--name-only', UPSTREAM, O1DIR + '/')
    rc2, at_pr = git('ls-tree', '-r', '--name-only', PRODUCER, O1DIR + '/')
    rc3, diff = git('diff', '--stat', PRODUCER, 'HEAD', '--', O1DIR + '/')
    rc4, texdiff = git('diff', '--stat', UPSTREAM, 'HEAD', '--', TEXPATH)
    rc5, cj = git('show', PRODUCER + ':' + O1DIR + '/claim.json')
    ev = json.loads(cj)['evidence'] if rc5 == 0 else []
    pr_files = set(at_pr.split())
    r = {
        'O1 evidence files at c91f22d4': len(at_up.split()),
        'O1 evidence files at dc6dba0': len(pr_files),
        'every claim.json evidence path present at dc6dba0': all(p in pr_files for p in ev),
        'O1 dir unchanged dc6dba0..HEAD': diff.strip() == '',
        'CHORD_CORE_THEOREM.tex unchanged c91f22d4..HEAD': texdiff.strip() == '',
        'claim.json producer_commit at dc6dba0': json.loads(cj).get('producer_commit') if rc5 == 0 else None,
    }
    need('G: git reads ok', rc1 == 0 and rc2 == 0 and rc3 == 0 and rc4 == 0 and rc5 == 0)
    need('G: no O1 evidence at upstream commit', r['O1 evidence files at c91f22d4'] == 0)
    need('G: evidence present at producer commit', r['every claim.json evidence path present at dc6dba0'])
    need('G: O1 dir unchanged', r['O1 dir unchanged dc6dba0..HEAD'])
    need('G: upstream tex unchanged', r['CHORD_CORE_THEOREM.tex unchanged c91f22d4..HEAD'])
    need('G: recorded producer_commit is the upstream hash (the defect)', r['claim.json producer_commit at dc6dba0'] == UPSTREAM)
    return r


# ---------------------------------------------------------------- H
def sec_H():
    bound = 2 / (V - 3)   # thm:main forces b > (V-3)/2 and w(beta) <= 1/b < 2/(V-3)
    out = {'forced: w(beta) < 2/(V-3)': str(bound)}
    # (1) legacy E1: 60-digit decimals read as exact rationals
    with open(os.path.join(ROOT, 'archive/legacy_workspace/candidate_data.json')) as f:
        d = json.load(f)
    ws, devs = [], []
    for sq in d['squares']:
        c, s = Fr(sq['cos']), Fr(sq['sin'])
        ws.append(abs(c) + abs(s))
        devs.append(abs(c * c + s * s - 1))
    big = [w for w in ws if w >= bound + Fr(1, 10)]
    out['legacy E1: squares'] = len(ws)
    out['legacy E1: squares with w >= 2/(V-3)+1/10'] = len(big)
    out['legacy E1: max |c^2+s^2-1| < 1e-50'] = max(devs) < Fr(1, 10 ** 50)
    need('H: legacy E1 has >=1 square with width margin 1/10 above forced bound', len(big) >= 1)
    need('H: legacy E1 unit-vector deviation tiny', out['legacy E1: max |c^2+s^2-1| < 1e-50'])
    # (2) Team B exact rational packing at L=V (git show, immutable commit 49d4f23)
    rc, txt = git('show', '49d4f23:teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json')
    need('H: read Team B rational E1', rc == 0)
    e = json.loads(txt)
    ws2, unit = [], True
    for sq in e['squares']:
        c, s = Fr(sq['cos']), Fr(sq['sin'])
        unit = unit and (c * c + s * s == 1)
        ws2.append(abs(c) + abs(s))
    out['TeamB rational E1: L'] = e['L']
    out['TeamB rational E1: all (cos,sin) exact unit vectors'] = unit
    out['TeamB rational E1: squares with w > 2/(V-3)'] = sum(1 for w in ws2 if w > bound)
    need('H: rational E1 exact unit vectors', unit)
    need('H: rational E1 outside every O1-prime domain', out['TeamB rational E1: squares with w > 2/(V-3)'] >= 1)
    return out


def main():
    OUT['A_constants'] = sec_A()
    OUT['B_identity'] = sec_B()
    OUT['C_affine'] = sec_C()
    OUT['D_inflated_E'] = sec_D()
    OUT['E_rows'] = sec_E()
    OUT['F_stress'] = sec_F()
    OUT['G_provenance'] = sec_G()
    OUT['H_negative_control'] = sec_H()
    OUT['failures'] = FAILS
    with open(os.path.join(HERE, 'check_item9.json'), 'w') as f:
        json.dump(OUT, f, indent=1, sort_keys=True, default=str)
    for k in ('A_constants', 'B_identity', 'C_affine'):
        print(k, 'ok' if all(v is True for v in OUT[k].values() if isinstance(v, bool)) else 'FAIL')
    D = OUT['D_inflated_E']
    print('D: hyps(E=1/5)=%s  W nonempty=%s  O1-extra(E)=%s  O1-extra(E\')=%s  L1=%s  (V-3S)/2=%s' % (
        D['all thm:main hypotheses hold with E=1/5'], D['thm:main window W nonempty'],
        D['(O1-extra) holds with stated E'], D["(O1-extra) and W' nonempty with E'"], D['L1 (E=1/5)'], D['(V-3S)/2']))
    for tag, row in OUT['E_rows'].items():
        print('E:', tag, ' '.join('%s' % (v if not isinstance(v, bool) else ('T' if v else 'F')) for v in row.values()))
    print('F:', OUT['F_stress'])
    print('G:', OUT['G_provenance'])
    print('H:', OUT['H_negative_control'])
    if FAILS:
        print('FAILURES:', FAILS)
        print('ITEM 9 CHECKS: FAIL')
        sys.exit(1)
    print('ITEM 9 CHECKS: ALL PASS')


if __name__ == '__main__':
    main()
