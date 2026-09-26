"""Run the primary B&B over a list of root boxes; write one JSON line per root (certificate) and a log.
Usage: run_roots.py <domain> <out.jsonl> [--w W] [--maxnodes N] [--from i] [--to j]
Domains (exact rationals, degrees; hard-coded here AND in the second checker):
  far_pocket : th-cells [t, t+1], t = 35..47, p7 in [30.5, min(42.75, t-4)], 1 x 1 deg rectangles ('full')
  far_chain  : th in [52, 80], root slabs 1 deg ('chain' model)
  (near/inner domains are added by later stages)"""
import sys, json, time, argparse
from fractions import Fraction as F
import bb, rig

J7 = (F(61, 2), F(171, 4))          # [30.5, 42.75] deg  (phi7^0 = 36.6237863834...)


def rects(th_lo, th_hi, dth, p_lo, p_hi, dp):
    out = []
    t = th_lo
    while t < th_hi:
        t2 = min(t + dth, th_hi)
        p = p_lo
        while p < p_hi:
            p2 = min(p + dp, p_hi)
            out.append(((t, t2), (p, p2)))
            p = p2
        t = t2
    return out


def domain_roots(name, w):
    if name == 'far_pocket':
        # type condition phi8 - phi7 >= 5 deg: in the th-cell [t, t+1] only phi7 <= t - 4 is needed
        out = []
        for t in range(35, 48):
            top = min(J7[1], F(t - 4))
            if top <= J7[0]:
                continue
            for th, p7 in rects(F(t), F(t + 1), F(1), J7[0], top, F(1)):
                out.append(('full', bb.box('full', th, p7, w)))
        return out
    TA_A, TA_B, TC_B = F(3123, 64), F(1595, 32), F(3235, 64)
    PA_A, PA_B, PB_B, PB_A = F(1121, 32), F(2309, 64), F(2379, 64), F(1223, 32)
    if name == 'near_pocket':
        return [('full', bb.box('full', th, p7, w)) for th, p7 in rects(F(48), TA_A, F(1, 4), J7[0], J7[1], F(1, 4))]
    if name == 'near_lo':
        return [('full', bb.box('full', th, p7, w)) for th, p7 in rects(TA_A, TC_B, F(1, 4), J7[0], PA_A, F(1, 4))]
    if name == 'near_hi':
        return [('full', bb.box('full', th, p7, w)) for th, p7 in rects(TA_A, TC_B, F(1, 4), PB_A, J7[1], F(1, 4))]
    if name == 'near_chain':
        out = []
        t = TC_B
        while t < 52:
            t2 = min(t + F(1, 16), F(52))
            out.append(('chain', bb.box('chain', (t, t2), None, w)))
            t = t2
        return out
    if name == 'inner_left':
        return [('full', bb.box('full', th, p7, w)) for th, p7 in rects(TA_A, TA_B, F(1, 8), PA_A, PB_A, F(1, 8))]
    if name == 'inner_lo':
        return [('full', bb.box('full', th, p7, w)) for th, p7 in rects(TA_B, TC_B, F(1, 16), PA_A, PA_B, F(1, 16))]
    if name == 'inner_hi':
        return [('full', bb.box('full', th, p7, w)) for th, p7 in rects(TA_B, TC_B, F(1, 16), PB_B, PB_A, F(1, 16))]
    if name == 'far_chain':
        return [('chain', bb.box('chain', (F(t), F(t + 1)), None, w)) for t in range(52, 80)]
    raise SystemExit('unknown domain')


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('domain'); ap.add_argument('out')
    ap.add_argument('--w', default='1/10'); ap.add_argument('--maxnodes', type=int, default=20000)
    ap.add_argument('--target', default=None)
    ap.add_argument('--frm', type=int, default=0); ap.add_argument('--to', type=int, default=10**9)
    a = ap.parse_args()
    w = F(a.w)
    T = F(a.target) if a.target else bb.U_HI + F(1, 10**5)
    roots = domain_roots(a.domain, w)
    t0 = time.process_time()
    tot = dict(roots=0, nodes=0, leaves=0, tests=0, lps=0, fail=0)
    with open(a.out, 'a') as fo:
        for i, (model, (lo, hi)) in enumerate(roots):
            if i < a.frm or i >= a.to:
                continue
            t1 = time.process_time()
            status, tree, st = bb.certify_root(model, lo, hi, T, max_nodes=a.maxnodes)
            rec = dict(domain=a.domain, root=i, model=model, w=str(w), target=str(T),
                       lo={k: str(v) for k, v in lo.items()}, hi={k: str(v) for k, v in hi.items()},
                       status=status, tree=tree, stats={k: v for k, v in st.items() if k != 'below'})
            if 'below' in st:
                rec['below'] = st['below']
            fo.write(json.dumps(rec) + '\n'); fo.flush()
            tot['roots'] += 1
            for k in ('nodes', 'leaves', 'tests', 'lps'):
                tot[k] += st[k]
            if status != 'ok':
                tot['fail'] += 1
            print('%s root %d %s %s nodes %d leaves %d min_tot-U %.2e min_lp-U %.2e cpu %.1f' % (
                a.domain, i, model, status, st['nodes'], st['leaves'], st['min_tot'] - 4.675530093604551,
                st['min_lp'] - 4.675530093604551, time.process_time() - t1), flush=True)
    print('TOTAL', a.domain, tot, 'cpu %.1f s' % (time.process_time() - t0), flush=True)
