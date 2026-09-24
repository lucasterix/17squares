"""adv_flow.py -- driver: exact flow values of the six (B2) families (worker rti-flow-adv).

Modes (as stated in the object RTI_FLOW.tex, Theorem main):
  S0: b = 1,          obstacles = the seven actual squares of C(tau) (a = 1);
  S1: b = 1 - 2 tau,  a = 1;
  S2: b = 1 - tau,    a = 1 - 2 tau (inner squares, concentric, same frames).
L = L(tau) = U - tau; phases alpha = beta = 0.

  python adv_flow.py point FAM MODE TAU      exact evaluation at one tau (Fraction text)
  python adv_flow.py cont FAM MODE [LO HI]   continuum certificate on (LO, HI] (default (0, tau0])
Continuum: recursive exact subdivision driven by adv_geo.Split; every piece (open interval or
exact point) is computed; the pieces are checked to partition (LO, HI].
"""
from fractions import Fraction as Fr
import json
import os
import sys
import time

import adv_geo as G
from adv_geo import J, CTX, Split
from adv_k import KE
import adv_fam as F

HERE = os.path.dirname(os.path.abspath(__file__))


def build(fam, mode, tau_a, piece):
    """configuration jets at base tau_a (KE); piece=True -> jets in sigma, else constants."""
    L0, sq0, v, dL, tau0 = F.family(fam)
    tau_a = KE.of(tau_a)

    def jet(p0, q):
        base = p0 + q * tau_a
        return J(base, q if piece else None)

    L = jet(L0, dL)
    obs = []
    for i in F.T:
        cx, cy, c, s = sq0[i]
        dx, dy = v[i]
        obs.append((jet(cx, dx), jet(cy, dy), c, s))
    if mode == 'S0':
        a, b = J(1), J(1)
    elif mode == 'S1':
        a, b = J(1), jet(KE.of(1), KE.of(-2))
    elif mode == 'S2':
        a, b = jet(KE.of(1), KE.of(-2)), jet(KE.of(1), KE.of(-1))
    else:
        raise ValueError(mode)
    return L, obs, a, b


def summary(res):
    return {'flow': res['flow'], 'sumV': res['sumV'], 'sumH': res['sumH'], 'capV': res['capV'],
            'capH': res['capH'], 'edges': res['edges'], 'cut': res['cut']}


def eval_point(fam, mode, tau):
    CTX.delta = None
    L, obs, a, b = build(fam, mode, tau, piece=False)
    res = G.analyse(L, obs, a, b)
    return res


def eval_piece(fam, mode, tau_a, tau_b, closed):
    CTX.delta = KE.of(tau_b) - KE.of(tau_a)
    CTX.closed = closed
    if CTX.delta.sign() <= 0:
        raise RuntimeError('empty piece')
    L, obs, a, b = build(fam, mode, tau_a, piece=True)
    return G.analyse(L, obs, a, b)


def certify(fam, mode, lo, hi, log, depth=0):
    """cover (lo, hi] (closed right end)."""
    out = []
    stack = [(KE.of(lo), KE.of(hi), True)]
    while stack:
        ta, tb, closed = stack.pop()
        try:
            res = eval_piece(fam, mode, ta, tb, closed)
        except Split as e:
            sig = e.sigma
            ts = ta + sig
            delta = tb - ta
            if not (sig.sign() > 0 and (sig - delta).sign() <= 0):
                raise RuntimeError('root outside the piece')
            if (sig - delta).is_zero():
                if not closed:
                    raise RuntimeError('root at an open end')
                stack.append((ta, tb, False))
                out.append(('point', ts, ts, summary(eval_point(fam, mode, ts))))
                log(f'   split at the right end {float(ts):.10g}')
            else:
                stack.append((ts, tb, closed))
                stack.append((ta, ts, False))
                out.append(('point', ts, ts, summary(eval_point(fam, mode, ts))))
                log(f'   split at {float(ts):.10g}')
            continue
        out.append(('open' if not closed else 'openclosed', ta, tb, summary(res)))
        log(f'   piece ({float(ta):.10g}, {float(tb):.10g}{"]" if closed else ")"}: flow {res["flow"]} '
            f'V {res["capV"]} H {res["capH"]}')
    return out


def check_partition(pieces, lo, hi):
    """pieces: ('point', t, t) / ('open', a, b) = (a, b) / ('openclosed', a, b) = (a, b]; must
    partition (lo, hi] exactly."""
    lo, hi = KE.of(lo), KE.of(hi)
    ivs = [p for p in pieces if p[0] != 'point']
    pts = [p[1] for p in pieces if p[0] == 'point']
    ivs.sort(key=lambda p: float(p[1]))
    # chain
    cur = lo
    used_pts = 0
    for k, p in enumerate(ivs):
        if not (p[1] - cur).is_zero():
            raise RuntimeError('gap in the partition')
        if k > 0:
            # the previous interval was open at cur: cur must be one of the points
            n = sum(1 for t in pts if (t - cur).is_zero())
            if n != 1:
                raise RuntimeError('missing or duplicated point at an open end')
            used_pts += 1
        if p[0] == 'openclosed' and k != len(ivs) - 1:
            raise RuntimeError('closed right end inside the chain')
        cur = p[2]
    if not (cur - hi).is_zero():
        raise RuntimeError('chain does not end at hi')
    last = ivs[-1]
    if last[0] == 'open':
        n = sum(1 for t in pts if (t - hi).is_zero())
        if n != 1:
            raise RuntimeError('missing right end point')
        used_pts += 1
    if used_pts != len(pts):
        raise RuntimeError('superfluous points')
    return True


def main():
    mode_ = sys.argv[1]
    fam, mode = sys.argv[2], sys.argv[3]
    t0 = time.time()
    if mode_ == 'point':
        tau = Fr(sys.argv[4])
        res = eval_point(fam, mode, tau)
        print(fam, mode, 'tau =', tau, 'flow', res['flow'], 'V', res['capV'], 'H', res['capH'],
              'edges', len(res['edges']))
        for k, c in enumerate(res['Y']):
            print('  Y', k, G.comps_float(c))
        for k, c in enumerate(res['X']):
            print('  X', k, G.comps_float(c))
        print(f'time {time.time() - t0:.1f}s signs {CTX.nsign}')
        return
    L0, sq0, v, dL, tau0 = F.family(fam)
    lo, hi = (Fr(sys.argv[4]), Fr(sys.argv[5])) if len(sys.argv) > 5 else (Fr(0), tau0)
    os.makedirs(os.path.join(HERE, 'logs'), exist_ok=True)
    tag = f'cont_{fam.replace("@", "")}_{mode}'
    lines = []

    def log(s):
        print(s, flush=True)
        lines.append(s)
    log(f'== {fam} {mode} on ({lo}, {hi}]')
    pieces = certify(fam, mode, lo, hi, log)
    check_partition(pieces, lo, hi)
    vals = sorted({(p[3]['flow'], p[3]['sumV'], p[3]['sumH'], tuple(p[3]['capV']), tuple(p[3]['capH']))
                   for p in pieces})
    nopen = sum(1 for p in pieces if p[0] != 'point')
    log(f'pieces: {nopen} intervals + {len(pieces) - nopen} points; partition of ({lo}, {hi}] checked')
    log(f'distinct (flow, sumV, sumH, capV, capH): {vals}')
    maxflow = max(p[3]['flow'] for p in pieces)
    log(f'max flow over all pieces: {maxflow}')
    log(f'time {time.time() - t0:.1f}s signs {CTX.nsign}')
    rec = {'family': fam, 'mode': mode, 'lo': str(lo), 'hi': str(hi), 'max_flow': maxflow,
           'values': [list(v[:3]) + [list(v[3]), list(v[4])] for v in vals],
           'pieces': [{'kind': p[0], 'a': [str(x) for x in p[1].n] + [str(p[1].d)],
                       'b': [str(x) for x in p[2].n] + [str(p[2].d)], 'a_float': float(p[1]),
                       'b_float': float(p[2]), 'flow': p[3]['flow'], 'capV': p[3]['capV'],
                       'capH': p[3]['capH'], 'nedges': len(p[3]['edges'])} for p in pieces]}
    with open(os.path.join(HERE, 'logs', tag + '.json'), 'w', encoding='utf-8', newline='\n') as f:
        json.dump(rec, f, indent=1)
    with open(os.path.join(HERE, 'logs', tag + '.txt'), 'w', encoding='utf-8', newline='\n') as f:
        f.write('\n'.join(lines) + '\n')
    print(f'ADV CONT: DONE {fam} {mode} max flow {maxflow}')


if __name__ == '__main__':
    main()
