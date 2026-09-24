"""cf_pilot_admit.py -- own exact admission of near-U states that the producer did NOT retain
(smoke pilots run without --retainBase, and the CMP1 replay record).

usage: python cf_pilot_admit.py > logs/pilot_admit.json
Own reconstruction (differs from the producer's recipe): x, y, L = the exact decimal strings;
t = tan(theta/2) (theta folded to [-pi/4, pi/4) mod pi/2) rounded with limit_denominator(10^12);
cos = (1-t^2)/(1+t^2), sin = 2t/(1+t^2).  If the raw reconstruction is not feasible and the
worst exact residual is -eps with 0 <= eps < 1/4, centres and L are scaled by k = 1/(1 - 2 eps)
(gap' = k g + (k-1) H with H >= 1, margin' = k m + (k-1) h with h >= 1/2); all residuals are then
RECOMPUTED exactly by cf_exact.check_config and the master verifier.
"""
import glob
import json
import math
import os
import subprocess
import sys
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.abspath(__file__))
OBJ = os.path.normpath(os.path.join(HERE, '..', 'cons-frame'))
sys.path.insert(0, HERE)
import cf_exact
import cf_retention

OUTD = os.path.join(HERE, 'pilot_exact')


def recon(cfg):
    L = Fr(cfg['L'])
    sq = []
    for s in cfg['squares']:
        th = float(s['theta'])
        q = math.pi / 2
        th = th - q * math.floor((th + math.pi / 4) / q)
        t = Fr(math.tan(th / 2)).limit_denominator(10 ** 12)
        c = (1 - t * t) / (1 + t * t)
        si = 2 * t / (1 + t * t)
        sq.append([Fr(s['x']), Fr(s['y']), c, si])
    return L, sq


def dump(path, L, sq):
    d = {'note': 'cons-check-cons-frame own reconstruction (cf_pilot_admit.py)', 'L': str(L),
         'squares': [{'x': str(x), 'y': str(y), 'cos': str(c), 'sin': str(s)} for x, y, c, s in sq]}
    with open(path, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(d, f)
    return d


def master(path, req=False):
    a = [sys.executable, os.path.join(HERE, 'inputs', 'verify_rational_packing.py'), path] + (['--require-improvement'] if req else [])
    p = subprocess.run(a, capture_output=True, text=True)
    o = json.loads(p.stdout)
    return {'exit': p.returncode, 'geometry': o.get('geometry'), 'cmp': o.get('comparison_to_reference_U')}


def main():
    os.makedirs(OUTD, exist_ok=True)
    U = cf_retention.U_FLOAT
    out = []
    for sj in sorted(glob.glob(os.path.join(OBJ, 'smoke', '*', 'starts.jsonl')) +
                     glob.glob(os.path.join(OBJ, 'calibration', 'cmp_replay', '*', 'starts.jsonl'))):
        rel = os.path.relpath(sj, OBJ).replace(os.sep, '/')
        tag = rel.split('/')[-2]
        for line in open(sj, encoding='utf-8'):
            if not line.strip():
                continue
            r = json.loads(line)
            if not r.get('ok'):
                continue
            for stage, Lk, rk, ck in (('repaired', 'L_repaired', 'res_repaired', 'config'), ('slp', 'L_slp', 'res_slp', 'config_slp')):
                if r.get(Lk) is None or r.get(ck) is None:
                    continue
                rs = r.get(rk) or {}
                c = cf_retention.cls(r[Lk], rs.get('wall'), rs.get('pair'))
                if c is None:
                    continue
                name = '%s_%s_%s' % (tag, r.get('start'), stage)
                L, sq = recon(r[ck])
                p = os.path.join(OUTD, name + '_raw.json')
                dump(p, L, sq)
                own = cf_exact.check_file(p)
                row = {'batch': rel, 'start': r.get('start'), 'stage': stage, 'class': c, 'float_L': r[Lk],
                       'raw': {'file': os.path.relpath(p, HERE).replace(os.sep, '/'), 'own_feasible': own['feasible'],
                               'own_cmp': own['cmp_U'], 'min_wall': own['min_wall_float'], 'min_pair': own['min_pair_gap_float'],
                               'master': master(p)}}
                if not own['feasible']:
                    eps = -min(Fr(own['min_wall']), Fr(own['min_pair_gap']))
                    k = 1 / (1 - 2 * eps)
                    L2 = L * k
                    sq2 = [[x * k, y * k, cc, ss] for x, y, cc, ss in sq]
                    p2 = os.path.join(OUTD, name + '_dil.json')
                    dump(p2, L2, sq2)
                    own2 = cf_exact.check_file(p2)
                    row['dil'] = {'file': os.path.relpath(p2, HERE).replace(os.sep, '/'), 'k_minus_1': float(k - 1),
                                  'own_feasible': own2['feasible'], 'own_cmp': own2['cmp_U'], 'L_float': own2['L_float'],
                                  'master': master(p2)}
                less = own['cmp_U'] == 'less' or (row.get('dil') and row['dil']['own_cmp'] == 'less')
                if less:
                    row['REQUIRE_IMPROVEMENT'] = master(p, True)
                out.append(row)
    json.dump({'n': len(out), 'rows': out}, sys.stdout, indent=1)
    sys.stdout.write('\n')


if __name__ == '__main__':
    main()
