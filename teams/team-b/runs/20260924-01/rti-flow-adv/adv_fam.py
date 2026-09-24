"""adv_fam.py -- independent reconstruction of E1 in K and of the six (B2) families (rti-flow-adv).

E1: parsed from the formula TEXT of archive/legacy_workspace/root_exact2.py (the defining archive
file; its square list SQ is parsed too), evaluated with adv_k.KE, cross-checked against
archive/legacy_workspace/candidate_data.json (60 digits).
Families (TEAM-B-R02-RTI at commit 2781838, re-implemented from the RTI.tex text and the committed
b2_family.direction / e1_local.bases formulas; nothing imported):
  rays H1..H4: logs/fo_rays.json at 2781838 (read with git show; sha256 checked), index
      3*T.index(i)+(0,1,2) = (dx_i, dy_i, dtheta_i) for T = (0,3,4,5,7,8,13), index 21 = dL;
  family A (m = 10) at E1 and E1p: 13, 3, 0 move by s*(-s, c); 7 by (0, -m); 8, 4 by m*c*(s, -c);
      5 by (-1, 0); L by -1 (per unit tau);
  E1p: square 13 moved by -sig*(c, s), sig = c*x13 + s*y13 - 1/2 - 2c - s.
tau0 from logs/b2_family.json at 2781838.
"""
from fractions import Fraction as Fr
import hashlib
import json
import os
import re
import subprocess

from adv_k import KE, ROOT, ARCH_FILE

T = (0, 3, 4, 5, 7, 8, 13)
AX = (1, 2, 6, 9, 10, 11, 12, 14, 15, 16)
RTI_COMMIT = '2781838'
RAYS_PATH = 'teams/team-b/runs/20260923-01/rti/logs/fo_rays.json'
B2_PATH = 'teams/team-b/runs/20260923-01/rti/logs/b2_family.json'
RAYS_SHA = 'f8f997d6e47564ed4013e565d789be99336cb59f9ea441c3966326302cf115f5'


def _git_show(path):
    out = subprocess.run(['git', '-C', ROOT, 'show', f'{RTI_COMMIT}:{path}'], capture_output=True,
                         check=True)
    return out.stdout


def _extract_call(src, name):
    """text of the argument of `name = K(...)` (balanced parentheses) in the archive source."""
    m = re.search(r'^' + re.escape(name) + r' = K\(', src, re.M)
    if not m:
        raise RuntimeError(f'{name} not found')
    i = m.end()
    depth = 1
    j = i
    while depth:
        ch = src[j]
        if ch == '(':
            depth += 1
        elif ch == ')':
            depth -= 1
        j += 1
    return src[i:j - 1]


class _SP:
    @staticmethod
    def Rational(a, b):
        return Fr(a, b)


def _ev(expr, env):
    return eval('(' + expr + ')', {'__builtins__': {}}, dict(env, sp=_SP))


_E1 = None


def e1():
    global _E1
    if _E1 is not None:
        return _E1
    src = open(ARCH_FILE, encoding='utf-8').read()
    t = KE.gen()
    m = re.search(r'^W = (sp\.Rational\(1, 4958176\) \* \(.*?\n\s*- 8098075\*t\*\*2 \+ 14926500\*t \+ 3689786\))',
                  src, re.M | re.S)
    if not m:
        raise RuntimeError('W not found')
    W = _ev(m.group(1), {'t': t})
    T2 = 1 + t ** 2
    D = t ** 2 - 2 * t - 1
    env = {'t': t, 'W': W, 'T2': T2, 'D': D}
    names = ['L', 'c', 's', 'c7', 's7', 'x3', 'y3', 'x8', 'y8', 'x0', 'y0', 'x5', 'y5', 'x13', 'y13',
             'x4', 'y4', 'x7', 'y7', 'y15', 'x10']
    val = {}
    for nm in names:
        val[nm] = _ev(_extract_call(src, nm), env)
    # the square list SQ of the archive, parsed
    ms = re.search(r'^SQ = \[\n(.*?)\n\]', src, re.M | re.S)
    if not ms:
        raise RuntimeError('SQ not found')
    H = KE.of(Fr(1, 2))
    one, zero = KE.of(1), KE.of(0)
    env2 = dict(val, H=H, ONE=one, ZERO=zero)
    sq = []
    for line in ms.group(1).strip().split('\n'):
        line = line.strip().rstrip(',')
        tup = _ev(line, env2)
        sq.append(tuple(KE.of(x) for x in tup))
    if len(sq) != 17:
        raise RuntimeError('SQ length')
    for q in sq:
        if not (q[2] * q[2] + q[3] * q[3] - 1).is_zero():
            raise RuntimeError('frame not unit')
    _E1 = {'L': val['L'], 'sq': sq, 'c': val['c'], 's': val['s'], 'c7': val['c7'], 's7': val['s7']}
    return _E1


def check_e1_against_data():
    E = e1()
    d = json.load(open(os.path.join(ROOT, 'archive', 'legacy_workspace', 'candidate_data.json'),
                       encoding='utf-8'))
    worst = Fr(0)
    worst = max(worst, abs(E['L'].approx() - Fr(str(d['L']))))
    for rec in d['squares']:
        i = rec['i']
        cx, cy, c, s = E['sq'][i]
        cand = (Fr(rec['x']), Fr(rec['y']))
        worst = max(worst, abs(cx.approx() - cand[0]), abs(cy.approx() - cand[1]))
        # frame up to quarter turns: compare the unordered set of normals
        cc, ss = Fr(rec['cos']), Fr(rec['sin'])
        best = min(abs(c.approx() - a) + abs(s.approx() - b)
                   for a, b in ((cc, ss), (-ss, cc), (-cc, -ss), (ss, -cc)))
        worst = max(worst, best)
    return worst


def bases():
    E = e1()
    L, sq = E['L'], list(E['sq'])
    c, s = E['c'], E['s']
    x13, y13 = sq[13][0], sq[13][1]
    sig = c * x13 + s * y13 - Fr(1, 2) - 2 * c - s
    sqp = list(sq)
    sqp[13] = (x13 - sig * c, y13 - sig * s, c, s)
    return {'E1': (L, sq), 'E1p': (L, sqp), 'sig': sig}


def _kelem(x):
    if 'q' in x:
        return KE.of(Fr(x['q']))
    return KE([int(a) for a in x['n']], int(x['d']))


def load_rays():
    raw = _git_show(RAYS_PATH)
    if hashlib.sha256(raw).hexdigest() != RAYS_SHA:
        raise RuntimeError('fo_rays.json hash mismatch')
    d = json.loads(raw.decode('utf-8'))
    out = {}
    for key, lst in d.items():
        name = key.split(' ')[0]
        if len(lst) != 22:
            raise RuntimeError('ray length')
        out[name] = [_kelem(x) for x in lst]
    return out


def load_tau0():
    d = json.loads(_git_show(B2_PATH).decode('utf-8'))
    out = {'A@E1': Fr(d['E1']['tau0']), 'A@E1p': Fr(d['E1p']['tau0'])}
    for k, v in d.items():
        if k.startswith('ray: '):
            out[k[5:].split(' ')[0]] = Fr(v['tau0'])
    return out


def direction_A(m=Fr(10)):
    E = e1()
    c, s = E['c'], E['s']
    v = {}
    v[13] = (-s * s, s * c)
    v[3] = (-s * s, s * c)
    v[7] = (KE.of(0), KE.of(-m))
    v[8] = (m * c * s, -m * c * c)
    v[4] = (m * c * s, -m * c * c)
    v[0] = (-s * s, s * c)
    v[5] = (KE.of(-1), KE.of(0))
    return v, KE.of(-1)


FAMILIES = ('H1', 'H2', 'H3', 'H4', 'A@E1', 'A@E1p')


def family(name):
    """(base L, base squares (17), velocity dict i -> (dx, dy) for the seven tilted squares, dL, tau0)."""
    B = bases()
    tau0 = load_tau0()[name]
    if name.startswith('A@'):
        L0, sq0 = B[name[2:]]
        v, dL = direction_A()
    else:
        L0, sq0 = B['E1']
        ray = load_rays()[name]
        v = {}
        for j, i in enumerate(T):
            dx, dy, dth = ray[3 * j], ray[3 * j + 1], ray[3 * j + 2]
            if not dth.is_zero():
                raise RuntimeError('ray has a rotation component')
            v[i] = (dx, dy)
        dL = ray[21]
    if not (dL + 1).is_zero():
        raise RuntimeError('dL != -1')
    return L0, sq0, v, dL, tau0


def config_at(name, tau):
    """exact configuration at tau (K or Fraction): L, the seven tilted squares {i: (cx, cy, c, s)}."""
    L0, sq0, v, dL, tau0 = family(name)
    tau = KE.of(tau)
    L = L0 + dL * tau
    out = {}
    for i in T:
        cx, cy, c, s = sq0[i]
        dx, dy = v[i]
        out[i] = (cx + dx * tau, cy + dy * tau, c, s)
    return L, out


if __name__ == '__main__':
    import time
    t0 = time.time()
    print('E1 vs 60-digit data: max deviation', float(check_e1_against_data()))
    B = bases()
    print('E1p sigma =', float(B['sig']))
    print('tau0:', {k: str(v) for k, v in load_tau0().items()})
    for f in FAMILIES:
        L0, sq0, v, dL, tau0 = family(f)
        mx = max(max(abs(float(a)), abs(float(b))) for a, b in v.values())
        print(f, 'tau0', tau0, 'max |velocity component|', round(mx, 4))
    print(f'time {time.time() - t0:.1f}s')
