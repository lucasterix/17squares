"""ap3.py -- rti-adv: independent exact re-certification of the producer's Theorem B2 (P3).

For each family C(tau) = BASE + tau*v (translations of the seven tilted squares), L = U - tau:
  (a) admissibility of the seven squares on the CLOSED interval [0, TAU0]: for every pair a
      separating edge line with all four vertex margins >= 0 at tau = 0 AND at tau = TAU0
      (margins are affine in tau), every vertex coordinate in [0, L] at both ends, unit
      orientation exact (a different argument from the producer's 0+ / TAU0 jet signs);
  (b)/(c) every capacity of fo_hier.caps as an exact jet p + q*tau with the rti-adv kernel (ak.J
      sign/floor checks at 0+ and TAU0); requirement check sign(cap - req) >= 0 on (0, TAU0];
  (x) cross-check by DIRECT exact evaluation (no jets) at tau = TAU0 and tau = TAU0/3: the kernel
      value in K must equal p + q*tau exactly.
Family A is rebuilt from its verbal definition in RTI.tex (not from b2_family.py); the rays are
read as DATA from the producer's logs/fo_rays.json (entries: ascending coefficient lists over K).

Replay: python teams/team-b/runs/20260923-01/rti-adv/ap3.py     (last line AP3: DONE)
"""
import json
import os
import sys
import time
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from ak import KE, J, need, sign, iszero, bsign, StructBreak, CertFail  # noqa: E402
from ae1 import e1, flexes, verts  # noqa: E402
from ap2 import level_caps, T  # noqa: E402

PROD = os.path.join(HERE, '..', 'rti', 'logs')

LEVELS = {
    'H1': ['band1', 'above1'],
    'H2': ['band1', 'RL_v', 'RR_v'],
    'H3': ['band1', 'RL_v', 'RR_v', 'RT_v'],
    'H4': ['band1', 'above1', 'RL_v', 'RR_v', 'RT_v', 'above_y15b', 'aboveL1', 'x1_left',
           'xL1_right', 'RL_h'],
}


def family_A():
    E = e1()
    c, s = E['c'], E['s']
    v = {}
    v[13] = (-s * s, s * c)
    v[3] = (-s * s, s * c)
    v[7] = (KE.c(0), KE.c(-10))
    v[8] = (10 * c * s, -10 * c * c)
    v[4] = (10 * c * s, -10 * c * c)
    v[0] = (-s * s, s * c)
    v[5] = (KE.c(-1), KE.c(0))
    return v, Fr(-1)


def load_rays():
    raw = json.load(open(os.path.join(PROD, 'fo_rays.json'), encoding='utf-8'))
    out = {}
    for key, lst in raw.items():
        need(len(lst) == 22, 'ray length')
        vals = []
        for x in lst:
            if 'q' in x:
                vals.append(Fr(x['q']))
            else:
                vals.append(KE([int(a) for a in x['n']], int(x['d'])))
        v = {}
        for k, i in enumerate(T):
            dx, dy, dth = vals[3 * k], vals[3 * k + 1], vals[3 * k + 2]
            need(iszero(dth), f'ray {key}: rotation of square {i} is not zero')
            v[i] = (dx, dy)
        out[key] = (v, vals[21])
    return out


def configure(base_sq, U, v, dL, tau, T0=None):
    """tau = 'jet' -> jets with TAU0 = T0; else a rational tau -> exact K values."""
    sq = list(base_sq)
    for i in T:
        cx, cy, c, s = base_sq[i]
        dx, dy = v[i]
        if tau == 'jet':
            sq[i] = (J(cx, dx, T0), J(cy, dy, T0), c, s)
        else:
            sq[i] = (cx + dx * tau, cy + dy * tau, c, s)
    L = J(U, dL, T0) if tau == 'jet' else U + dL * tau
    return L, sq


def at_ends(x, T0):
    """values at tau = 0 and tau = T0 of a jet (or a constant)."""
    if isinstance(x, J):
        return x.p, x.p + x.q * T0
    return x, x


def cluster_closed(base_sq, U, v, dL, T0):
    Ljet, sq = configure(base_sq, U, v, dL, 'jet', T0)
    for i in T:
        c, s = sq[i][2], sq[i][3]
        need(iszero(c * c + s * s - 1), f'square {i} orientation not unit')
        for (x, y) in verts(sq[i]):
            for g in (x, y, Ljet - x, Ljet - y):
                g0, g1 = at_ends(g, T0)
                need(bsign(g0) >= 0 and bsign(g1) >= 0, f'square {i} not in container on [0,TAU0]')
    npairs = 0
    for a in range(len(T)):
        for b in range(a + 1, len(T)):
            i, j = T[a], T[b]
            found = False
            for (o, p) in ((i, j), (j, i)):
                cx, cy, c, s = sq[o]
                for nx, ny in ((c, s), (-s, c), (-c, -s), (s, -c)):
                    good = True
                    for (px, py) in verts(sq[p]):
                        mg = nx * (px - cx) + ny * (py - cy) - Fr(1, 2)
                        g0, g1 = at_ends(mg, T0)
                        if bsign(g0) < 0 or bsign(g1) < 0:
                            good = False
                            break
                    if good:
                        found = True
                        break
                if found:
                    break
            need(found, f'pair {i}-{j} not separated on [0,TAU0]')
            npairs += 1
    return npairs


def run_family(label, base, v, dL, T0, required, extra_above_hi=None, prod=None):
    F = flexes()
    Lb, base_sq = F[base]
    Y15B = e1()['sq'][15][1] - Fr(1, 2)
    t0 = time.time()
    need(bsign(dL) < 0, 'L decreases')
    np_ = cluster_closed(base_sq, Lb, v, dL, T0)
    L, sq = configure(base_sq, Lb, v, dL, 'jet', T0)
    res = {}
    ok_all = True
    try:
        caps = level_caps(L, sq, Y15B)
    except StructBreak as e:
        print(f'  {label}: STRUCTURE BREAK in rti-adv kernel: {e}')
        return {'structure_break': str(e)}, False
    if extra_above_hi is not None:
        from acap import cap_axis
        obs = [verts(sq[i]) for i in T]
        hj = J(Fr(1), extra_above_hi, T0)
        caps['above_hi'] = (cap_axis('V', L, obs, None, hj), 6)
    caps = {k: ((x if isinstance(x, J) else J(x, 0, T0)), req) for k, (x, req) in caps.items()}
    # direct evaluation cross-check
    direct = {}
    for tau in (T0, T0 / 3):
        Lt, sqt = configure(base_sq, Lb, v, dL, tau)
        dc = level_caps(Lt, sqt, Y15B)
        if extra_above_hi is not None:
            from acap import cap_axis
            obs = [verts(sqt[i]) for i in T]
            dc['above_hi'] = (cap_axis('V', Lt, obs, None, 1 + extra_above_hi * tau), 6)
        direct[tau] = dc
    print(f'== {label}: base {base}, TAU0 = {T0}; 7-cluster admissible on [0,TAU0] ({np_} pairs); '
          f'L = U {float(dL):+g} tau')
    for k, (x, req) in caps.items():
        s = sign(x - req)
        need_it = k in required
        ex_p = iszero(x.p - req) if isinstance(x, J) else iszero(x - req)
        agree = all(iszero(direct[tau][k][0] - x.at(tau)) for tau in direct)
        if not agree:
            ok_all = False
            print(f'  !! direct evaluation disagrees with the jet for {k}')
        if need_it and s < 0:
            ok_all = False
        pv = prod.get(k) if prod else None
        cmp = ''
        if pv is not None:
            dp = abs(pv['p'] - float(x.p))
            dq = abs(pv['q'] - float(x.q))
            cmp = f'  [producer p {pv["p"]:.9f} q {pv["q"]:+.4f}; diff {dp:.1e}/{dq:.1e}]'
        res[k] = {'p': float(x.p), 'q': float(x.q), 'p_eq_req_exact': ex_p, 'holds': s >= 0,
                  'required': need_it, 'direct_eval_agrees': agree}
        print(f'   {"*" if need_it else " "} {k:11s} {float(x.p):.9f} {float(x.q):+10.4f}*tau '
              f'{"holds" if s >= 0 else "FAILS"}{cmp}')
    print(f'   time {time.time() - t0:.1f} s; required all hold and jets = direct: {ok_all}')
    return res, ok_all


def main():
    t0 = time.time()
    prodj = json.load(open(os.path.join(PROD, 'b2_family.json'), encoding='utf-8'))
    out = {}
    allok = True
    vA, dLA = family_A()
    for base in ('E1', 'E1p'):
        pr = prodj.get(base, {}).get('caps', {})
        prmap = {'band1': pr.get('band'), 'above1': pr.get('above'), 'vert': pr.get('vert'),
                 'horiz': pr.get('horiz'), 'above_hi': pr.get('above_hi')}
        prmap = {k: v for k, v in prmap.items() if v}
        r, ok = run_family(f'family A (m=10) at {base}', base, vA, dLA, Fr(1, 2 ** 10),
                           ['band1', 'above1', 'vert', 'horiz', 'above_hi'], Fr(1, 4), prmap)
        out['A ' + base] = r
        allok &= ok
    rays = load_rays()
    for key, (v, dL) in sorted(rays.items()):
        lvl = key.split(' ')[0]
        if lvl not in LEVELS:
            print(f'(skipping ray {key}: level {lvl} not certified by the producer)')
            continue
        T0 = Fr(1, 2 ** 12) if lvl in ('H1', 'H2') else Fr(1, 2 ** 13)
        pr = prodj.get('ray: ' + key, {}).get('caps', {})
        r, ok = run_family(f'ray {key}', 'E1', v, dL, T0, LEVELS[lvl] + ['vert', 'horiz'], None, pr)
        out['ray ' + key] = r
        allok &= ok
    with open(os.path.join(HERE, 'logs', 'ap3.json'), 'w', encoding='utf-8', newline='\n') as f:
        json.dump(out, f, indent=1)
    print(f'total time {time.time() - t0:.1f} s')
    print('AP3: ALL REQUIRED HOLD' if allok else 'AP3: SOME REQUIRED FAIL')
    print('AP3: DONE')


if __name__ == '__main__':
    main()
