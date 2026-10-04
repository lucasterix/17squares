"""Non-author rigid-expansion and energy check (snredock-codecheck), own code.

Replay: python own_rigid_v1.py   (from this directory; runs node twice, < 1 CPU-s)
1. Own groups: short-neighbour components of the pinned exact E1V (|c_i - c_j|^2 < 5/4), own centroids and offsets;
   compared exactly with pieces_E1V_v1.json (exact fields) and its doubles (nearest binary64).
2. Case 0 = identity placement; cases 1..5 = random rigid poses (random.Random(20260925)): per group a rational
   rotation (c, s) = ((1-t^2)/(1+t^2), 2t/(1+t^2)), a D4 element (reflections forced in cases 1, 3, 5 for the
   7-square and 4-square groups), dyadic translation.  Engine input phi = atan2(s, c) in doubles.
3. Engine 'expand' mode (../snredock/sn_redock_v1.js) gives the float expanded poses and energies.
4. Own EXACT image of every original square: A(v) = (X, Y) + R(c, s) M(d) (v - g) on all 4 exact vertices.
   Compared with the engine's float square (centre, theta') as a vertex SET: max deviation must be <= 1e-12.
   Internal geometry: exact SAT gaps / centre distances of the image equal the original exactly; the gaps of
   the engine's float squares agree within 1e-12.
5. Energy: own node probe (fresh core_v1 kernel, with and without gradient) on the engine's exported poses;
   the IEEE-754 bits must equal the engine's E_engine_grad_hex and E_engine_nograd_hex.
Writes own_rigid_v1.json (and scratch files under work/).
"""
import hashlib
import json
import math
import os
import random
import subprocess
import sys
from fractions import Fraction as F

HERE = os.path.dirname(os.path.abspath(__file__))
SN = os.path.join(os.path.dirname(HERE), 'snredock')
E1V_SHA = '80517f416215e07ae4202a28d53c9fdbb0f3e6d27ebf00de9d059d82ddbddc70'
PIECES_SHA = '5680533e18131de46699247736d1cd36b7b7a621f41bb2c288f4756ac7bec212'
SEARCH_L = '4.675599'
TOL = 1e-12


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def verts(x, y, c, s):
    return [(x + (a * c - b * s) / 2, y + (a * s + b * c) / 2) for a in (-1, 1) for b in (-1, 1)]


def sat_gap(P, Q):
    """max over the edge normals of both polygons (from vertex lists in (a,b) order) of the separating gap."""
    best = None
    for poly in (P, Q):
        # vertex order (-,-), (-,+), (+,-), (+,+): edges (0->2) and (0->1)
        for (i0, i1) in ((0, 2), (0, 1)):
            ex, ey = poly[i1][0] - poly[i0][0], poly[i1][1] - poly[i0][1]
            a = [ex * x + ey * y for x, y in P]
            b = [ex * x + ey * y for x, y in Q]
            g = max(min(b) - max(a), min(a) - max(b))
            best = g if best is None or g > best else best
    return best


def d4(u, v, d):
    if (d >> 2) & 1:
        v = -v
    for _ in range(d & 3):
        u, v = -v, u
    return u, v


def main():
    os.makedirs(os.path.join(HERE, 'work'), exist_ok=True)
    if sha(os.path.join(SN, 'inputs', 'e1_rational_at_V.json')) != E1V_SHA or sha(os.path.join(SN, 'pieces_E1V_v1.json')) != PIECES_SHA:
        raise ValueError('input changed')
    e1v = json.load(open(os.path.join(SN, 'inputs', 'e1_rational_at_V.json')))
    R = [(F(r['x']), F(r['y']), F(r['cos']), F(r['sin'])) for r in e1v['squares']]
    n = len(R)
    # own components
    par = list(range(n))

    def root(a):
        while par[a] != a:
            a = par[a]
        return a
    for i in range(n):
        for j in range(i + 1, n):
            if (R[i][0] - R[j][0]) ** 2 + (R[i][1] - R[j][1]) ** 2 < F(5, 4):
                par[root(i)] = root(j)
    comps = {}
    for i in range(n):
        comps.setdefault(root(i), []).append(i)
    comps = sorted(sorted(c) for c in comps.values())
    pieces = json.load(open(os.path.join(SN, 'pieces_E1V_v1.json')))
    pg = [g['members'] for g in pieces['groups']]
    groups_ok = sorted(pg) == comps
    cent = {}
    exact_ok, double_ok = True, True
    for g in pieces['groups']:
        mem = g['members']
        gx = sum(R[i][0] for i in mem) / len(mem)
        gy = sum(R[i][1] for i in mem) / len(mem)
        cent[tuple(mem)] = (gx, gy)
        exact_ok &= F(g['gx']) == gx and F(g['gy']) == gy
        double_ok &= float(g['gx_f']) == float(gx) and float(g['gy_f']) == float(gy)
        for s in g['squares']:
            i = s['label']
            exact_ok &= F(s['ox']) == R[i][0] - gx and F(s['oy']) == R[i][1] - gy and F(s['cos']) == R[i][2] and F(s['sin']) == R[i][3]
            double_ok &= float(s['ox_f']) == float(R[i][0] - gx) and float(s['oy_f']) == float(R[i][1] - gy)
            double_ok &= float(s['theta_f']) == math.atan2(float(R[i][3]), float(R[i][2]))
    Lf = float(SEARCH_L)
    rng = random.Random(20260925)
    cases = []
    for k in range(6):
        par_g = []
        for q, g in enumerate(pieces['groups']):
            if k == 0:
                c, s, d = F(1), F(0), 0
                X, Y = F(float(g['gx_f'])), F(float(g['gy_f']))
            else:
                t = F(rng.randint(-999, 999), 1000)
                c, s = (1 - t * t) / (1 + t * t), 2 * t / (1 + t * t)
                d = rng.randrange(8)
                if k % 2 == 1 and len(g['members']) >= 4:
                    d = 4 + rng.randrange(4)
                X = F(rng.randint(int(0.5 * 2 ** 20), int((Lf - 0.5) * 2 ** 20)), 2 ** 20)
                Y = F(rng.randint(int(0.5 * 2 ** 20), int((Lf - 0.5) * 2 ** 20)), 2 ** 20)
            par_g.append((X, Y, c, s, d))
        cases.append(par_g)
    spec = {'pieces': 'pieces_E1V_v1.json', 'pieces_sha256': PIECES_SHA, 'L': SEARCH_L,
            'cases': [{'p': [repr(v) for (X, Y, c, s, d) in pc for v in (float(X), float(Y), math.atan2(float(s), float(c)))],
                       'd': [d for (X, Y, c, s, d) in pc]} for pc in cases]}
    sp = os.path.join(HERE, 'work', 'expand_spec.json')
    op = os.path.join(HERE, 'work', 'expand_out.json')
    with open(sp, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(spec, f)
    subprocess.run(['node', os.path.join(SN, 'sn_redock_v1.js'), 'expand', sp, op], check=True)
    eng = json.load(open(op))
    # own energy probe on the engine's exported poses
    ep_in = os.path.join(HERE, 'work', 'energy_in.json')
    ep_out = os.path.join(HERE, 'work', 'energy_out.json')
    with open(ep_in, 'w', encoding='utf-8', newline='\n') as f:
        json.dump({'L': SEARCH_L, 'cases': [r['expanded'] for r in eng['results']]}, f)
    subprocess.run(['node', os.path.join(HERE, 'own_core_energy_v1.js'), ep_in, ep_out], check=True)
    own_e = json.load(open(ep_out))['results']
    report = []
    all_ok = groups_ok and exact_ok and double_ok
    for k, pc in enumerate(cases):
        res = eng['results'][k]
        maxdev, maxcdev, maxgapdev, maxangdev = 0.0, 0.0, 0.0, 0.0
        internal_exact = True
        img = {}
        for q, g in enumerate(pieces['groups']):
            X, Y, c, s, d = pc[q]
            gx, gy = cent[tuple(g['members'])]
            for i in g['members']:
                V0 = verts(*R[i])
                Vi = []
                for (vx, vy) in V0:
                    u, v = d4(vx - gx, vy - gy, d)
                    Vi.append((X + c * u - s * v, Y + s * u + c * v))
                u, v = d4(R[i][0] - gx, R[i][1] - gy, d)
                img[i] = (Vi, (X + c * u - s * v, Y + s * u + c * v))
                ex, ey, et = (float(z) for z in res['expanded'][i])
                Ve = verts(ex, ey, math.cos(et), math.sin(et))
                dev = max(min(max(abs(float(a[0]) - b[0]), abs(float(a[1]) - b[1])) for b in Ve) for a in Vi)
                maxdev = max(maxdev, dev)
                maxcdev = max(maxcdev, abs(float(img[i][1][0]) - ex), abs(float(img[i][1][1]) - ey))
                # frame angle of the exact image (edge 0 -> 2 direction) modulo pi/2
                ang = math.atan2(float(Vi[2][1] - Vi[0][1]), float(Vi[2][0] - Vi[0][0]))
                dd = abs(ang - et) % (math.pi / 2)
                maxangdev = max(maxangdev, min(dd, math.pi / 2 - dd))
            mem = g['members']
            for a in mem:
                for b in mem:
                    if a < b:
                        g0 = sat_gap(verts(*R[a]), verts(*R[b]))
                        g1 = sat_gap(img[a][0], img[b][0])
                        d0 = (R[a][0] - R[b][0]) ** 2 + (R[a][1] - R[b][1]) ** 2
                        d1 = (img[a][1][0] - img[b][1][0]) ** 2 + (img[a][1][1] - img[b][1][1]) ** 2
                        internal_exact &= (g0 == g1) and (d0 == d1)
                        ea = [float(z) for z in res['expanded'][a]]
                        eb = [float(z) for z in res['expanded'][b]]
                        ge = sat_gap(verts(ea[0], ea[1], math.cos(ea[2]), math.sin(ea[2])), verts(eb[0], eb[1], math.cos(eb[2]), math.sin(eb[2])))
                        maxgapdev = max(maxgapdev, abs(ge - float(g0)))
        bits_ok = own_e[k]['E_hex'] == res['E_engine_nograd_hex'] == res['E_engine_grad_hex'] == own_e[k]['E_grad_hex']
        ok = maxdev <= TOL and maxcdev <= TOL and maxangdev <= TOL and maxgapdev <= TOL and internal_exact and bits_ok
        all_ok &= ok
        report.append({'case': k, 'd': [p[4] for p in pc], 'reflected_groups': [q for q, p in enumerate(pc) if p[4] >= 4],
                       'max_vertex_dev': maxdev, 'max_centre_dev': maxcdev, 'max_frame_angle_dev_mod_pi2': maxangdev,
                       'max_intra_group_gap_dev_float': maxgapdev, 'internal_geometry_exact': internal_exact,
                       'E_engine': res['E_engine'], 'E_engine_grad_hex': res['E_engine_grad_hex'],
                       'E_engine_nograd_hex': res['E_engine_nograd_hex'], 'E_own_core_hex': own_e[k]['E_hex'],
                       'E_own_core_grad_hex': own_e[k]['E_grad_hex'], 'energy_bits_equal': bits_ok, 'ok': ok})
    out = {'tool': 'own_rigid_v1.py (snredock-codecheck, non-author)', 'engine_sha256': eng['engine_sha256'], 'core_sha256': eng['core_sha256'],
           'own_components': comps, 'groups_equal_own_components': groups_ok, 'pieces_exact_fields_ok': exact_ok,
           'pieces_doubles_nearest': double_ok, 'tolerance': TOL, 'cases': report, 'PASS': all_ok}
    with open(os.path.join(HERE, 'own_rigid_v1.json'), 'w', encoding='utf-8', newline='\n') as f:
        json.dump(out, f, indent=1)
        f.write('\n')
    print(json.dumps({'PASS': all_ok, 'groups': groups_ok, 'exact': exact_ok, 'doubles': double_ok,
                      'cases': [(r['case'], r['reflected_groups'], '%.2e' % r['max_vertex_dev'], '%.2e' % r['max_frame_angle_dev_mod_pi2'],
                                 '%.2e' % r['max_intra_group_gap_dev_float'], r['internal_geometry_exact'], r['E_engine'], r['energy_bits_equal'])
                                for r in report]}, indent=0))
    return 0 if all_ok else 1


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('never run with -O')
    sys.exit(main())
