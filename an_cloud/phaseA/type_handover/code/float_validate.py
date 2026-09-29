"""float_validate.py -- FLOAT sanity check of the exact box test on the window-gap boxes (runs/window_gap_cases.json):
(i) soundness: random poses inside every ACCEPTED box satisfy the type conditions (T2/T3 windows, cells) in floats;
(ii) tightness: for the rejected NC boxes (1.5x radius + 0.001), how often a random pose actually violates a condition.
Also samples the scale s = L/T in [L_min/T, 1] (convexity lemma: must never create a violation)."""
import sys, os, json, math, random
from fractions import Fraction as F
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from types_def import make_types

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TY = make_types(load_cells=False)
cases = json.load(open(HERE + '/runs/window_gap_cases.json'))
random.seed(20260929)
S_LO = 466001 / 100000 / (4675530093604551 / 10 ** 15)


def sample(lab):
    Z = {}; P = {}
    for q, d in lab.items():
        (x0, x1), (y0, y1) = [[float(F(v)) for v in iv] for iv in d['box']]
        a, b = [float(F(v)) for v in d['pieces'][0]]
        Z[int(q)] = (random.uniform(x0, x1), random.uniform(y0, y1))
        P[int(q)] = math.degrees(2 * math.atan(random.uniform(a, b)))
    return Z, P


def violations(typ, dom, Z, P, s):
    w = float(dom['window'][1]) if dom['window'][0] == 'const' else None
    v = []
    if w is not None:
        for (A, B) in typ['edges']:
            if abs(P[B] - P[A]) > w:
                v.append('T2')
        for q in typ['frame']:
            if abs(P[q]) > w:
                v.append('T3')
    for nm, (A, B, N, TT) in typ['links'].items():
        D = (s * (Z[B][0] - Z[A][0]), s * (Z[B][1] - Z[A][1]))
        d = math.radians(P[A] - P[B])
        rho = (1 + abs(math.cos(d)) + abs(math.sin(d))) / 2
        def ax(q, k, sg=1):
            a = math.radians(P[q] + 90 * k)
            return sg * math.cos(a), sg * math.sin(a)
        for (q, k) in TT:
            m = ax(q, k)
            if abs(m[0] * D[0] + m[1] * D[1]) >= rho:
                v.append(nm)
        for (q, k, sg) in N:
            n = ax(q, k, sg)
            if n[0] * D[0] + n[1] * D[1] <= -rho:
                v.append(nm)
    return v


acc_boxes = acc_samples = acc_viol = 0
nc_boxes = nc_found = 0
NS = int(sys.argv[1]) if len(sys.argv) > 1 else 200
for c in cases:
    typ = TY[c['type']]
    if c['domain'] not in typ['domains'] or typ['domains'][c['domain']]['window'][0] != 'const':
        dom = dict(window=('s16',))
    else:
        dom = typ['domains'][c['domain']]
    if c.get('nc'):
        nc_boxes += 1
        hit = False
        for _ in range(NS):
            Z, P = sample(c['lab'])
            if violations(typ, dom, Z, P, 1.0):
                hit = True; break
        nc_found += hit
    elif c['expect']:
        acc_boxes += 1
        for _ in range(NS):
            Z, P = sample(c['lab'])
            s = random.uniform(S_LO, 1.0)
            acc_samples += 1
            if violations(typ, dom, Z, P, s):
                acc_viol += 1
out = dict(accepted_boxes=acc_boxes, samples=acc_samples, violations=acc_viol, nc_boxes=nc_boxes, nc_with_float_violation_found=nc_found,
           samples_per_box=NS, note='S1.6 boxes: windows W* not re-evaluated in floats (cells only)')
json.dump(out, open(HERE + '/runs/float_validate.json', 'w'), indent=1)
print(out)
sys.exit(0 if acc_viol == 0 else 1)
