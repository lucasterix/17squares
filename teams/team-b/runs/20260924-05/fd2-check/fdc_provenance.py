"""fd2-check: DISCOVERY-LEVEL provenance checks (floats; nothing here is a certificate).

(1) each exact export in fd2/exact/MANIFEST.json vs its stated source campaign record
    (seed, roles, float r_best vs exact r_x, max |exact - float| coordinate difference);
(2) best float radius in C-m2a / C-m2b among records whose two free squares are both
    tilted >= 5 deg from the axes (mod 90);
(3) L values recorded by the producer's lneed runs.
Replay (repository root): python -B teams/team-b/runs/20260924-05/fd2-check/fdc_provenance.py
"""
import glob
import gzip
import json
import math
import os
from fractions import Fraction as F

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', '..', '..'))
FD2 = os.path.join(ROOT, 'teams', 'team-b', 'runs', '20260924-05', 'fd2')


def rec(c, fam, idx):
    with gzip.open(os.path.join(FD2, 'campaign', '%s_%s.jsonl.gz' % (c, fam)), 'rt', encoding='utf-8') as fh:
        for line in fh:
            o = json.loads(line)
            if o['idx'] == idx:
                return o
    return None


def tilt(th):
    d = abs(math.degrees(th)) % 90
    return min(d, 90 - d)


def main():
    man = json.load(open(os.path.join(FD2, 'exact', 'MANIFEST.json'), encoding='utf-8'))
    for e in man['files']:
        s = e['source']
        o = rec(s['campaign'], s['family'], s['idx'])
        name = os.path.basename(e['file'].replace(chr(92), '/'))
        ex = json.load(open(os.path.join(FD2, 'exact', name), encoding='utf-8'))
        bc = o['best_config']
        dmax = 0.0
        for q, qe in zip(bc['squares'], ex['squares']):
            dmax = max(dmax, abs(float(q['x']) - float(F(qe['x']))), abs(float(q['y']) - float(F(qe['y']))),
                       abs(float(q['theta']) - 2 * math.atan(float(F(qe['t'])))))
        dd = max(abs(float(bc['disk']['x']) - float(F(ex['disk']['x']))), abs(float(bc['disk']['y']) - float(F(ex['disk']['y']))))
        roles = [q['role'] for q in bc['squares']] == [q['role'] for q in ex['squares']]
        print('%-26s seed_match=%s roles_match=%s r_best=%.10f r_x=%.10f r_best-r_x=%.2e max|exact-float| squares=%.2e disk=%.2e'
              % (name, o['seed'] == s['seed'], roles, o['r_best'], float(F(e['r_x'])), o['r_best'] - float(F(e['r_x'])), dmax, dd))
    for c in ('C-m2a', 'C-m2b'):
        best = (0.0, None)
        for f in glob.glob(os.path.join(FD2, 'campaign', c + '_*.jsonl.gz')):
            with gzip.open(f, 'rt', encoding='utf-8') as fh:
                for line in fh:
                    o = json.loads(line)
                    if 'best_config' not in o:
                        continue
                    fr_ = [float(q['theta']) for q in o['best_config']['squares'] if q['role'] == 'free']
                    if all(tilt(t) >= 5 for t in fr_) and o['r_best'] > best[0]:
                        best = (o['r_best'], (o['family'], o['idx'], [round(math.degrees(t), 2) for t in fr_]))
        print('%s best float r with both free squares >= 5 deg from the axes: %.8f at %s' % (c, best[0], best[1]))
    for f in sorted(glob.glob(os.path.join(FD2, 'campaign', 'lneed', '*_lneed.json'))):
        d = json.load(open(f, encoding='utf-8'))
        print(os.path.basename(f), {k: v for k, v in d.items() if not isinstance(v, (dict, list)) and k != 'note'})
    print('4 + 1/sqrt2 = %.8f' % (4 + 1 / math.sqrt(2)))


if __name__ == '__main__':
    main()
