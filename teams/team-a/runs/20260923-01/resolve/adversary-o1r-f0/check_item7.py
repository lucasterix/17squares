#!/usr/bin/env python3
"""Resolver adversary-o1r-f0: exact checks for item 7 of the adversary-o1r audit of
TEAM-A-R02-O1R (Lemma R) -- dependencies and the E1 negative control.

Run from the worktree root:
    PYTHONDONTWRITEBYTECODE=1 /opt/homebrew/bin/python3 \
        teams/team-a/runs/20260923-01/resolve/adversary-o1r-f0/check_item7.py
Expected last line: ITEM 7 RESOLUTION CHECKS: ALL PASS

Standard library only.  Every decision is an exact Fraction comparison.  Trigonometric
values enter only through rigorous Taylor enclosures with the Lagrange remainder
bound |x|^(n+1)/(n+1)!, and pi only through Machin's formula with alternating-series
brackets.  Git is used read-only (git show / git log).  No producer or auditor code is
imported or run; the auditor's checker was read only to locate the witness data files.
The only float in the output is the informational field 'max |c^2+s^2-1|' (not evidence).
"""
import hashlib
import json
import os
import re
import subprocess
import sys
from fractions import Fraction as Fr

GIT = '/Library/Developer/CommandLineTools/usr/bin/git'
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', '..', '..', '..'))
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'check_item7.json')

FAIL = []
NCHK = [0]


def need(name, ok):
    NCHK[0] += 1
    if not ok:
        FAIL.append(name)


def git(*args):
    return subprocess.run([GIT, '-C', ROOT] + list(args), check=True, capture_output=True).stdout


# ------------------------------------------------------------------ exact enclosures
def fact(n):
    r = 1
    for k in range(2, n + 1):
        r *= k
    return r


def sin_encl(x, tol=Fr(1, 10 ** 45)):
    """Return (lo, hi) with lo <= sin(x) <= hi for rational x (Taylor + Lagrange)."""
    s = Fr(0)
    term = x
    k = 0
    while True:
        s += term
        k += 1
        # next odd power 2k+1; remainder after the degree-(2k) polynomial
        rem = abs(x) ** (2 * k + 1) / fact(2 * k + 1)
        if rem < tol:
            return s - rem, s + rem
        term = -term * x * x / ((2 * k) * (2 * k + 1))


def atan_inv_encl(m, n=40):
    """Bracket arctan(1/m), m >= 2, by consecutive alternating partial sums."""
    x = Fr(1, m)
    s = Fr(0)
    sums = []
    for k in range(n + 1):
        s += (-1) ** k * x ** (2 * k + 1) / (2 * k + 1)
        sums.append(s)
    return min(sums[-1], sums[-2]), max(sums[-1], sums[-2])


a5 = atan_inv_encl(5)
a239 = atan_inv_encl(239)
PI_LO = 16 * a5[0] - 4 * a239[1]
PI_HI = 16 * a5[1] - 4 * a239[0]


def sin_deg_encl(d):
    """Enclosure of sin(d degrees) for rational d with 0 <= d*pi/180 <= pi/2 (sin increasing)."""
    xlo, xhi = Fr(d) * PI_LO / 180, Fr(d) * PI_HI / 180
    need(f'sin_deg_encl domain {d}', xhi < PI_LO / 2)
    return sin_encl(xlo)[0], sin_encl(xhi)[1]


# ------------------------------------------------------------------ constants of item 7
V = Fr(11689, 2500)
B_LOW = (V - 3) / 2                     # b > (V-3)/2 for every thm:main tuple
W0 = 1 / B_LOW                          # hence w(beta) <= 1/b < W0
T0 = W0 * W0 - 1                        # w(t)^2 = 1 + sin(2t); w(t) >= W0 iff sin(2t) >= T0
res = {'V': str(V), '(V-3)/2': str(B_LOW), 'W0=2/(V-3)': str(W0), 'W0^2-1': str(T0)}
need('(V-3)/2 = 4189/5000', B_LOW == Fr(4189, 5000))
need('W0 = 5000/4189', W0 == Fr(5000, 4189))
need('W0^2-1 = 7452279/17547721', T0 == Fr(7452279, 17547721))
need('1 < W0 < sqrt2 (threshold lies inside the tilt range)', 1 < W0 and W0 * W0 < 2)
need('pi enclosure sane', Fr(314159, 100000) < PI_LO < PI_HI < Fr(314160, 100000))
# By-product routing statement: beta < 12.6 deg, i.e. sin(25.2 deg) > T0; and w(12.5 deg) < W0.
s252 = sin_deg_encl(Fr(252, 10))
s250 = sin_deg_encl(Fr(250, 10))
need('sin(25.2 deg) > W0^2-1  (so w(12.6 deg) > W0, beta < 12.6 deg)', s252[0] > T0)
need('sin(25.0 deg) < W0^2-1  (threshold angle lies in (12.5, 12.6) deg)', s250[1] < T0)
res['threshold_angle'] = 'the unique t0 in [0,pi/4] with w(t0)=5000/4189 lies in (12.5, 12.6) deg (exact)'


# ------------------------------------------------------------------ E1 negative controls
def classify_sin2(lo, hi):
    """'out' if certainly w >= W0 (tilt > every admissible beta), 'in' if certainly w < W0."""
    if lo >= T0:
        return 'out'
    if hi < T0:
        return 'in'
    return 'ambiguous'


e1 = {}
# (a) archive E1 at L = U: 60-digit decimals read as exact rationals.
p = os.path.join(ROOT, 'archive/legacy_workspace/candidate_data.json')
raw = open(p, 'rb').read()
d = json.loads(raw)
L_U = Fr(d['L'])
need('archive: 17 squares', len(d['squares']) == 17)
need('archive: L (60-digit U) < V', L_U < V)
# exact tilt bands (discovery suggested six tilts ~39.805 deg and one ~36.624 deg, NOT seven ~39.8)
BANDS = {'39.7-39.9': (sin_deg_encl(Fr(2 * 397, 10)), sin_deg_encl(Fr(2 * 399, 10))),
         '36.5-36.7': (sin_deg_encl(Fr(2 * 365, 10)), sin_deg_encl(Fr(2 * 367, 10)))}


def band_of(lo, hi):
    for name, (bl, bh) in BANDS.items():
        if lo > bl[1] and hi < bh[0]:
            return name
    return None


catA, catB, tilt_band = [], [], []
max_defect = Fr(0)
for q in d['squares']:
    th = Fr(q['theta'])
    # route A: square a_i + R_theta Q with theta exact; |sin 2 theta| = sin(2 t), t unsigned tilt
    slo, shi = sin_encl(2 * th)
    alo, ahi = (slo, shi) if slo >= 0 else ((-shi, -slo) if shi <= 0 else (Fr(0), max(-slo, shi)))
    catA.append(classify_sin2(alo, ahi))
    # route B: the listed (cos, sin) decimals, normalised direction; w^2 = (|c|+|s|)^2/(c^2+s^2)
    c, s = Fr(q['cos']), Fr(q['sin'])
    w2 = (abs(c) + abs(s)) ** 2 / (c * c + s * s)
    catB.append('out' if w2 >= W0 * W0 else 'in')
    # informational: how far the listed decimals are from an exact unit direction
    max_defect = max(max_defect, abs(c * c + s * s - 1))
    # exact band check for the tilted squares (sin 2t increasing in t on [0, pi/4])
    if catA[-1] == 'out':
        tilt_band.append(band_of(alo, ahi))
nA = catA.count('out')
e1['archive candidate_data.json (L=U)'] = {
    'sha256': hashlib.sha256(raw).hexdigest(),
    'route A (theta exact, Taylor): squares with w(tilt) >= 5000/4189': nA,
    'route A ambiguous': catA.count('ambiguous'),
    'route B (listed cos/sin, normalised): squares with w >= 5000/4189': catB.count('out'),
    'max |c^2+s^2-1| of listed decimals': float(max_defect),
    'tilt bands of the squares with w >= W0 (exact)': {b: tilt_band.count(b) for b in set(tilt_band)},
}
need('archive route A: no ambiguous classification', catA.count('ambiguous') == 0)
need('archive route A: at least one square outside every Lemma R domain', nA >= 1)
need('archive routes A and B agree square by square', catA == catB)
need('archive: exactly seven squares with w >= W0', nA == 7)
need('archive: six tilts in (39.7,39.9) deg and one in (36.5,36.7) deg',
     tilt_band.count('39.7-39.9') == 6 and tilt_band.count('36.5-36.7') == 1)
# the ten remaining squares: informational upper bound on their tilt (w < W0 means tilt < 12.6 deg)
e1['archive candidate_data.json (L=U)']['remaining squares with w < 5000/4189'] = catA.count('in')

# (b) Team B exact rational packing at L = V @ 49d4f23.
raw2 = git('show', '49d4f23:teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json')
d2 = json.loads(raw2)
need('Team B: L = V exactly', Fr(d2['L']) == V)
need('Team B: 17 squares', len(d2['squares']) == 17)
catC, bandC = [], []
for q in d2['squares']:
    c, s = Fr(q['cos']), Fr(q['sin'])
    need('Team B: c^2+s^2 = 1 exactly', c * c + s * s == 1)
    sin2t = abs(2 * c * s)                 # = sin(2t) for the unsigned tilt t
    catC.append('out' if sin2t >= T0 else 'in')
    if sin2t >= T0:
        bandC.append(band_of(sin2t, sin2t))
e1['Team B e1_rational_at_V.json @49d4f23 (L=V)'] = {
    'sha256': hashlib.sha256(raw2).hexdigest(),
    'squares with w(tilt) >= 5000/4189 (exact)': catC.count('out'),
    'tilt bands of the squares with w >= W0 (exact)': {b: bandC.count(b) for b in set(bandC)},
}
need('Team B: exactly seven squares with w >= W0', catC.count('out') == 7)
need('Team B: six tilts in (39.7,39.9) deg and one in (36.5,36.7) deg',
     bandC.count('39.7-39.9') == 6 and bandC.count('36.5-36.7') == 1)
need('Team B classification matches archive classification', catC == catA)
res['E1_controls'] = e1

# ------------------------------------------------------------------ relaxation witnesses (informational)
wit = {}
pw = json.load(open(os.path.join(ROOT, 'archive/packing17_proof_7pc6f5x7/reviews/master_parallel_audit_r2_20260922/phase_witness_certificate.json')))
wit['PAIR-WITNESS single'] = [tuple(Fr(x) for x in pw['single']['u'])]
wit['PAIR-WITNESS reflected'] = [tuple(Fr(x) for x in pw['reflected']['u'])]
nc = json.load(open(os.path.join(ROOT, 'teams/team-a/runs/20260922-01/core-row-geometry/cands/NCORE_r1.json')))
wit['NCORE_r1'] = [tuple(Fr(x) for x in nc['Q1']['u']), tuple(Fr(x) for x in nc['Q2']['u'])]
src = open(os.path.join(ROOT, 'teams/team-a/runs/20260922-01/joint-budget-relaxation/regressions.py')).read()
for name, var in (("s' witness", 'q'), ('N1', 'n')):
    dirs = []
    for idx in ('1', '2'):
        m = re.search(r'^' + var + idx + r' = \(\(Fr\(\d+, \d+\), Fr\(\d+, \d+\)\), \(Fr\((\d+), (\d+)\), Fr\((-?\d+), (\d+)\)\)\)',
                      src, re.M)
        if m:
            a, b, c_, d_ = (int(g) for g in m.groups())
            dirs.append((Fr(a, b), Fr(c_, d_)))
    wit[name] = dirs
for k, sq in wit.items():
    n_out = sum(1 for c, s in sq if (abs(c) + abs(s)) ** 2 / (c * c + s * s) >= W0 * W0)
    wit[k] = {'directions': [[str(c), str(s)] for c, s in sq], 'n_with_w>=5000/4189': n_out}
    need(f'witness {k}: parsed and some exceptional tilt with w >= W0', len(sq) >= 1 and n_out >= 1)
res['relaxation_witnesses_informational'] = wit

# ------------------------------------------------------------------ claim text and provenance
CP = 'teams/team-a/runs/20260923-01/adversary-rp4o1/claim.json'
rawc = git('show', '8a8f82d:' + CP)
cl = json.loads(rawc)
deps = ' '.join(cl['dependencies'])
hist = git('log', '--format=%h', '--', CP).decode().split()
ct = {
    'sha256': hashlib.sha256(rawc).hexdigest(),
    'status': cl['status'],
    'producer_commit': cl['producer_commit'],
    'commits touching claim.json': hist,
    'statement contains ALONE': 'ALONE' in cl['statement'],
    'deps name TEAM-A-R01-RP4O1': 'TEAM-A-R01-RP4O1' in deps,
    'deps name lem:chain and lem:chord': 'lem:chain' in deps and 'lem:chord' in deps,
    'deps say NOT master-accepted': 'NOT master-accepted' in deps,
    'deps name thm:main proof steps (eq:pins / eq:pinnear3 / covering)': any(
        t in deps for t in ('eq:pins', 'eq:pinnear3', 'eq:phase3', 'covering')),
    'remaining_gap says E1 outside every domain': 'E1' in cl['remaining_gap'] and 'outside every domain' in cl['remaining_gap'],
}
need('claim sha256 as audited', ct['sha256'].startswith('b420c405'))
need('claim status candidate', cl['status'] == 'candidate')
need('R1 premise: producer_commit is null', cl['producer_commit'] is None)
need('R1 premise: claim.json first committed at 8a8f82d', hist and hist[-1] == '8a8f82d')
need('R2 premise: statement says ALONE', ct['statement contains ALONE'])
need('conditional deps named (O1, lem:chain, lem:chord, NOT master-accepted)',
     ct['deps name TEAM-A-R01-RP4O1'] and ct['deps name lem:chain and lem:chord'] and ct['deps say NOT master-accepted'])
res['claim_text'] = ct

# O1's proof reuses thm:main proof steps (premise of repair R3), and those steps use no external lemma.
o1 = git('show', 'dc6dba0:teams/team-a/runs/20260922-01/rp4-audit-adversary/O1_reflected_wall_count.md').decode()
o1_same = git('show', '8a8f82d:teams/team-a/runs/20260922-01/rp4-audit-adversary/O1_reflected_wall_count.md').decode()
need('O1 text identical at dc6dba0 and 8a8f82d', o1 == o1_same)
reuse = {
    'Step 1 cites thm:four proof for pins': "As in thm:four's proof" in o1,
    'Step 2 cites thm:main for (eq:phase3) => (eq:pinnear3)': 'As in thm:main, (eq:phase3) holds' in o1,
    "Step 3 cites thm:main's covering argument": "thm:main's covering argument" in o1,
}
need('R3 premise: O1 reuses thm:main/thm:four proof steps', all(reuse.values()))
tex = git('show', 'c91f22d4:research/master/reflected-probes-20260922/CHORD_CORE_THEOREM.tex').decode()
tex8 = git('show', '8a8f82d:research/master/reflected-probes-20260922/CHORD_CORE_THEOREM.tex').decode()
need('tex identical at c91f22d4 and 8a8f82d', tex == tex8)
lines = tex.split('\n')
i0 = next(i for i, l in enumerate(lines) if r'\label{lem:chain}' in l)
i1 = next(i for i, l in enumerate(lines) if r'\section{Certified new domains}' in l)
block = '\n'.join(lines[i0:i1])          # lem:chain, lem:chord, thm:main and its proof
refs = sorted(set(re.findall(r'\\(?:eq)?ref\{([^}]*)\}', block)))
labels = set(re.findall(r'\\label\{([^}]*)\}', block))
reuse['refs inside lem:chain..thm:main proof'] = refs
reuse['all refs resolve inside that block (no FC1 or external lemma)'] = set(refs) <= labels
need('thm:main proof block references only its own labels', set(refs) <= labels)
need('no FC1 / five-chain theorem citation inside the block', 'FC1' not in block)
res['dependency_closure'] = reuse
res['tex_sha256_c91f22d4'] = hashlib.sha256(tex.encode()).hexdigest()
res['O1_sha256_dc6dba0'] = hashlib.sha256(o1.encode()).hexdigest()

res['checks'] = NCHK[0]
res['failures'] = FAIL
with open(OUT, 'w') as f:
    json.dump(res, f, indent=1, sort_keys=True)
print('E1 archive (L=U): tilted squares w>=5000/4189:', nA, '| Team B (L=V):', catC.count('out'))
print('claim: producer_commit =', cl['producer_commit'], '| first commit =', hist[-1] if hist else None,
      '| ALONE in statement =', ct['statement contains ALONE'])
print('refs in lem:chain..thm:main block:', ', '.join(refs))
print('checks:', NCHK[0], 'failures:', FAIL)
print('ITEM 7 RESOLUTION CHECKS: ALL PASS' if not FAIL else 'ITEM 7 RESOLUTION CHECKS: FAILURES')
sys.exit(0 if not FAIL else 1)
