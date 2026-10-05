"""g10 chain probe on a Burns-centred box for a subset of squares (sub-packing).
usage: g10probe.py SUBSET r_p r_a_deg [target] [rounds] [max_nodes]
SUBSET: 'core8' | 'all17' | comma list of basin indices. target: 'Uhi' or rational string (e.g. U+1e-5)."""
import sys, os, json, math, time, resource
from fractions import Fraction as F
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE + '/../g10src'); sys.path.insert(0, HERE)
import assemble, tighten
import bgeom as g
assemble.Node.PARVER = 2
U_hi = F(6516737830346070288263373431971037812025159, 1393796574908163946345982392040522594123776)
SUBSETS = {'core8': [0, 3, 4, 11, 12, 13, 14, 15], 'all17': list(range(17)), 'pocket': [3, 14, 11, 10, 16, 13, 9, 4], 'word': [3, 14, 1, 4, 6, 8, 11, 10, 9, 13, 16]}

def main():
    sub = sys.argv[1]; rp = F(sys.argv[2]); ra = F(sys.argv[3]) * F(314159265358979, 18000000000000000)
    tgt = sys.argv[4] if len(sys.argv) > 4 else 'Uhi'
    rounds = int(sys.argv[5]) if len(sys.argv) > 5 else 10; mx = int(sys.argv[6]) if len(sys.argv) > 6 else 200
    T = U_hi if tgt == 'Uhi' else F(tgt)
    S = SUBSETS[sub] if sub in SUBSETS else [int(v) for v in sub.split(',')]
    P, L = g.load_f2() if os.environ.get('REF','f2')=='f2' else g.load_basin_burns(0)
    cfg = assemble.Config('burns_' + sub, [P[i] for i in S], L)
    n = cfg.n
    c0 = resource.getrusage(resource.RUSAGE_SELF).ru_utime
    # optional loose-square widths: env LOOSE='rp_l,ra_deg_l' applies to squares not in CORE (basin labels)
    CORE = [0, 3, 4, 11, 12, 13, 14, 15] if os.environ.get('REF','f2')!='f2' else [3, 14, 11, 10, 16, 13, 9, 4]
    rxl = [rp] * n; ral = [ra] * n
    lo = os.environ.get('LOOSE')
    if lo:
        a, b = lo.split(',')
        for t, i in enumerate(S):
            if i not in CORE:
                rxl[t] = F(a); ral[t] = F(b) * F(314159265358979, 18000000000000000)
    res = tighten.chain_certify(cfg, None, None, T, rounds=rounds, max_nodes=mx, elo=[-v for v in ral], ehi=ral,
                                rx=rxl, ry=rxl)
    cpu = resource.getrusage(resource.RUSAGE_SELF).ru_utime - c0
    out = dict(loose=os.environ.get('LOOSE'), sub=sub, rp=str(rp), ra_deg=sys.argv[3], target=tgt, ok=res['ok'], rounds=res['rounds'], cpu=round(cpu, 1),
               bounds=[(h['round'], None if h['bound'] is None else round(h['bound'] - float(T), 6), h['nodes']) for h in res['hist']])
    if res['ok']:
        fn = HERE + '/../certs/probe_%s_%s_%s_%s_%s.json' % (os.environ.get('REF','f2'), sub, sys.argv[2], sys.argv[3], tgt)
        json.dump(res['cert'], open(fn, 'w')); out['cert'] = fn
    print(json.dumps(out), flush=True)

main()
