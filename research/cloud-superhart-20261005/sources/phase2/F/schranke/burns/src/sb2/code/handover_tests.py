"""Tests + negative controls for sb_handover.py (exact handover into the certified pocket chart).
Nodes are built from FLOAT configurations: every square boxed by +-hp (position) and +-ha (angle, rad), side L exact-ish.
Expected: Burns F2 PASS; f10c4 shadow (mirror frame) PASS; f11c3 shadow ?; M2 PASS (if inside); E1 FAIL; L3 FAIL;
F2 with pocket square 14 displaced by 0.2 FAIL; F2 with block rotated +3 deg FAIL."""
import sys, os, json, math, subprocess
from fractions import Fraction as Q
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo'
PY = sys.executable
sys.path.insert(0, HERE)
import bgeom as g


def node_from(P, L, hp=0.02, ha=math.radians(0.3), tag='n'):
    den = 10 ** 9
    r = lambda v, up: str(Q(math.ceil(v * den) if up else math.floor(v * den), den))
    sq = [dict(x=[r(x - hp, 0), r(x + hp, 1)], y=[r(y - hp, 0), r(y + hp, 1)], th=[r(t - ha, 0), r(t + ha, 1)]) for x, y, t in P]
    nd = dict(L=[r(L, 0), r(L, 1)], sq=sq)
    fn = os.path.join(HERE, '..', 'runs', 'handover', tag + '.json'); os.makedirs(os.path.dirname(fn), exist_ok=True)
    json.dump(nd, open(fn, 'w')); return fn


def load_json_conf(path):
    d = json.load(open(path))
    P = [(s['x_float'], s['y_float'], math.radians(s['theta_deg'])) for s in d['squares']]
    return P, d['L_float']


def basin(Lt, k=0):
    B = json.load(open(ROOT + '/work/probe-structure/basins_all.json'))
    h = [b for b in B if abs(b['L'] - Lt) < 5e-7][k]
    return [tuple(v) for v in h['sq']], h['L']


def e1():
    d = json.load(open(ROOT + '/phase1/shared/e1_exact.json'))
    P = []
    for s in d['squares']:
        x, y, c, si = s['float']; P.append((x, y, math.atan2(si, c)))
    return P, 4.675530093604551


cases = []
P, L = g.load_f2(); cases.append(('F2_burns', P, L, 0))
P, L = load_json_conf(ROOT + '/phase2/F/fa-nearpack/burns_f10c4_exact.json'); cases.append(('f10c4_shadow', P, L, 0))
P, L = load_json_conf(ROOT + '/phase2/F/fa-nearpack/burns_f11c3_exact.json'); cases.append(('f11c3_shadow', P, L, None))
P, L = basin(4.678926432077857); cases.append(('M2', P, L, None))
P, L = basin(4.67857482711989); cases.append(('L3', P, L, 1))
P, L = e1(); cases.append(('E1', P, L, 1))
P, L = g.load_f2(); P = list(P); x, y, t = P[14]; P[14] = (x + 0.2, y, t); cases.append(('F2_sq14_moved_0.2', P, L, 1))
P, L = g.load_f2(); P = [(x, y, t + (math.radians(3) if i in (14, 11, 10, 4) else 0)) for i, (x, y, t) in enumerate(P)]
cases.append(('F2_block_rot_+3deg', P, L, 1))
P, L = g.load_f2(); P = [(L - x, y, -t) for (x, y, t) in P]; P = P[5:] + P[:5]; cases.append(('F2_mirror_relabelled', P, L, 0))
P, L = g.load_f2(); P = [(L - y, x, t) for (x, y, t) in P]; cases.append(('F2_rot90', P, L, 0))
P, L = g.load_f2(); P = [(x, y, (t + math.radians(0.4) if i == 3 else t)) for i, (x, y, t) in enumerate(P)]; cases.append(('F2_twin_sq3_plus', P, L, 0))
P, L = g.load_f2(); P = [(x, y, (t - math.radians(0.4) if i == 3 else t)) for i, (x, y, t) in enumerate(P)]; cases.append(('F2_twin_sq3_minus', P, L, 0))
P, L = g.load_f2(); P = [(x, y, t) if i in (3, 14, 11, 10, 16, 13, 9, 4) else (2.0 + 0.01 * i, 2.0, 0.3 * i) for i, (x, y, t) in enumerate(P)]
cases.append(('F2_free_squares_scrambled', P, L, 0))
specs = sys.argv[1:]
res = []
for name, P, L, expect in cases:
    fn = node_from(P, L, tag=name)
    rc = 1; out = ''; err = ''
    for spec in specs:
        r = subprocess.run([PY, os.path.join(HERE, 'sb_handover.py'), spec, fn], capture_output=True, text=True)
        out = (r.stdout.strip().splitlines() or [''])[-1]; err = r.stderr[-200:]
        if r.returncode == 0:
            rc = 0; out = spec.split('/')[-1] + ' ' + out; break
    ok = None if expect is None else (rc == expect)
    res.append(dict(case=name, expect=expect, exit=rc, ok=ok, out=out[:200], err=err))
    print(json.dumps(res[-1]), flush=True)
# EXACT membership of the exact shadows (point nodes: exact rational centres; angle = atan2(sin,cos) enclosed by arb,
# outward-rounded to 1e-15): expected PASS (they are family members with L = T+0.0021 / T+0.0023 > L*, consistent)
import flint
flint.ctx.prec = 200
for nm in ('burns_f10c4_exact', 'burns_f11c3_exact'):
    d = json.load(open(ROOT + '/phase2/F/fa-nearpack/%s.json' % nm))
    sq = []
    for s_ in d['squares']:
        th = flint.arb.atan2(flint.arb(Q(s_['sin']).numerator) / flint.arb(Q(s_['sin']).denominator),
                             flint.arb(Q(s_['cos']).numerator) / flint.arb(Q(s_['cos']).denominator))
        lo = Q(math.floor(float(th.lower()) * 10**15) - 1, 10**15); hi = Q(math.ceil(float(th.upper()) * 10**15) + 1, 10**15)
        sq.append(dict(x=[s_['x'], s_['x']], y=[s_['y'], s_['y']], th=[str(lo), str(hi)]))
    fn = os.path.join(HERE, '..', 'runs', 'handover', 'exact_' + nm + '.json')
    json.dump(dict(L=[d['L'], d['L']], sq=sq), open(fn, 'w'))
    rc = 1; out = ''
    for spec in specs:
        r = subprocess.run([PY, os.path.join(HERE, 'sb_handover.py'), spec, fn], capture_output=True, text=True)
        if r.returncode == 0:
            rc = 0; out = spec.split('/')[-1] + ' ' + r.stdout.strip()[:150]; break
    res.append(dict(case='EXACT_' + nm, expect=0, exit=rc, ok=(rc == 0), out=out, err=''))
    print(json.dumps(res[-1]), flush=True)
# INFO: real B2 bnb2 nodes (stretched, side T) converted with Kleddamag L_min (EXTERN) by bnb2_to_node.py
B2N = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/B/b2-crossover/runs/g10nodes/'
for nm in ('dyn_burns_root', 'rat_Burns_R0.15_A45'):
    src = B2N + nm + '.json'
    if not os.path.exists(src):
        continue
    pre = os.path.join(HERE, '..', 'runs', 'handover', 'b2_' + nm)
    r0 = subprocess.run([PY, os.path.join(HERE, 'bnb2_to_node.py'), src, pre], capture_output=True, text=True)
    try:
        pieces = json.loads(r0.stdout.strip().splitlines()[-1])
    except Exception:
        res.append(dict(case='B2_' + nm, expect=None, exit=-1, ok=None, out='convert failed', err=r0.stderr[-200:])); continue
    allpass = True; outs = []
    for fn in pieces:
        rc = 1
        for spec in specs:
            r = subprocess.run([PY, os.path.join(HERE, 'sb_handover.py'), spec, fn], capture_output=True, text=True)
            if r.returncode == 0:
                rc = 0; outs.append(spec.split('/')[-1]); break
        allpass = allpass and rc == 0
    res.append(dict(case='B2_' + nm + '(%d pieces)' % len(pieces), expect=None, exit=0 if allpass else 1, ok=None, out=' '.join(outs)[:200], err=''))
    print(json.dumps(res[-1]), flush=True)
print(json.dumps(dict(n=len(res), checked=sum(1 for x in res if x['ok'] is not None), as_expected=sum(1 for x in res if x['ok']))))
