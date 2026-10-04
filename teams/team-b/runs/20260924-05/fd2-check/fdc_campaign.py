"""fd2-check: DISCOVERY-LEVEL (floats) re-reading of the fd2 campaign records.

Own reader, no producer code.  For every record in fd2/campaign/*.jsonl.gz it checks
start indices against the pre-registered start counts (gate.json), the counted
iteration budget, the reported hit flag, and re-evaluates each exported best_config
in floats: containment, pairwise separating-axis overlap, designated-narrow widths,
and the free clearance at the exported disk centre (min of wall distances and
distances to all 16 squares).  Floats only => nothing here is a certificate.

Replay (repository root): python -B teams/team-b/runs/20260924-05/fd2-check/fdc_campaign.py
"""
import glob
import gzip
import json
import math
import os
from fractions import Fraction as F

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', '..', '..'))
FD2 = os.path.join(ROOT, 'teams', 'team-b', 'runs', '20260924-05', 'fd2')
V = 11689 / 2500
CROSS = (V - 4) / math.sqrt(2)
CAMP = {'C-m0': (0, '5479/5000'), 'C-m1': (1, '21/20'), 'C-m2a': (2, '21/20'), 'C-m2b': (2, '127/125'), 'C-m6': (6, '21/20')}


def geom(cfg):
    L = float(cfg['L'])
    sq = []
    for q in cfg['squares']:
        th = float(q['theta'])
        sq.append((float(q['x']), float(q['y']), math.cos(th), math.sin(th), q.get('role'), th))
    return L, sq


def verts(q):
    x, y, c, s = q[:4]
    return [(x + a * c - b * s, y + a * s + b * c) for a in (0.5, -0.5) for b in (0.5, -0.5)]


def sat(p, q):
    vp, vq = verts(p), verts(q)
    best = -1e300
    for (ax, ay) in ((p[2], p[3]), (-p[3], p[2]), (q[2], q[3]), (-q[3], q[2])):
        a = [ax * u + ay * v for u, v in vp]
        b = [ax * u + ay * v for u, v in vq]
        best = max(best, min(b) - max(a), min(a) - max(b))
    return best


def dist_pt_sq(px, py, q):
    dx, dy = px - q[0], py - q[1]
    a = dx * q[2] + dy * q[3]
    b = -dx * q[3] + dy * q[2]
    ea, eb = max(abs(a) - 0.5, 0.0), max(abs(b) - 0.5, 0.0)
    return math.hypot(ea, eb)


def evaluate(cfg, w):
    L, sq = geom(cfg)
    cont = max(max(-u, u - L, -v, v - L) for q in sq for (u, v) in verts(q))
    ov = max(-min(sat(sq[i], sq[j]) for i in range(len(sq)) for j in range(i + 1, len(sq))), 0.0)
    px, py = float(cfg['disk']['x']), float(cfg['disk']['y'])
    clear = min(px, py, L - px, L - py, min(dist_pt_sq(px, py, q) for q in sq))
    wid = [abs(q[2]) + abs(q[3]) for q in sq]
    nar_bad = max([wid[i] - w for i, q in enumerate(sq) if q[4] == 'narrow'] + [-1.0])
    ncount = sum(1 for x in wid if x <= w + 1e-12)
    return L, cont, ov, clear, nar_bad, ncount, len(sq)


def main():
    gate = json.load(open(os.path.join(FD2, 'gate.json'), encoding='utf-8'))
    nstart = {k: v for k, v in gate['pilot_limit']['starts_per_campaign'].items() if k != 'total'}
    grand_it = 0
    grand_n = 0
    for cid, (m, ws) in CAMP.items():
        w = float(F(ws))
        files = sorted(glob.glob(os.path.join(FD2, 'campaign', cid + '_*.jsonl.gz')))
        fams = {}
        recs = []
        for f in files:
            fam = os.path.basename(f)[len(cid) + 1:-len('.jsonl.gz')]
            with gzip.open(f, 'rt', encoding='utf-8') as fh:
                rr = [json.loads(l) for l in fh if l.strip()]
            for r in rr:
                if r['campaign'] != cid or r['m'] != m or r['w'] != ws or r['family'] != fam:
                    raise SystemExit('record header mismatch in %s' % f)
            idx = sorted(r['idx'] for r in rr)
            fams[fam] = idx
            recs += rr
        idx_ok = all(fams.get(k) == list(range(n)) for k, n in nstart.items()) and set(fams) == set(nstart)
        its = [r['iters'] for r in recs]
        feas = [r for r in recs if 'best_config' in r]
        hits = [r for r in feas if r['r_best'] >= 0.5]
        flag_mismatch = [r['idx'] for r in feas if bool(r['hit']) != (r['r_best'] >= 0.5)]
        blind = [r for r in feas if r['family'] != 'e1v'] if cid == 'C-m6' else feas
        worst = {'cont': 0.0, 'ov': 0.0, 'nar': -1.0}
        max_clear = (-1.0, None)
        max_rb = (-1.0, None)
        badL = 0
        lowcount = 0
        for r in feas:
            cfg = r['best_config']
            L, cont, ov, clear, nar_bad, ncount, nsq = evaluate(cfg, w)
            if abs(L - V) > 1e-12 or nsq != 16:
                badL += 1
            if ncount < 16 - m:
                lowcount += 1
            worst['cont'] = max(worst['cont'], cont)
            worst['ov'] = max(worst['ov'], ov)
            worst['nar'] = max(worst['nar'], nar_bad)
            if r in blind:
                if clear > max_clear[0]:
                    max_clear = (clear, (r['family'], r['idx']))
                if r['r_best'] > max_rb[0]:
                    max_rb = (r['r_best'], (r['family'], r['idx']))
        print('%s m=%d w=%s: records=%d idx_sets_match_gate=%s feasible=%d hits(r_best>=1/2)=%d hit_flag_mismatch=%s'
              % (cid, m, ws, len(recs), idx_ok, len(feas), len(hits), flag_mismatch))
        print('   iters: total=%d max=%d over_250000=%d; best_config at L=V/16 squares: %d bad; narrow-count < %d: %d'
              % (sum(its), max(its), sum(1 for x in its if x > 250000), badL, 16 - m, lowcount))
        print('   float residuals over best_configs: max containment viol=%.2e max pair overlap=%.2e max(designated narrow width - w)=%.2e'
              % (worst['cont'], worst['ov'], worst['nar']))
        lab = 'non-e1v families' if cid == 'C-m6' else 'all families'
        print('   %s: max r_best=%.10f at %s; max float clearance at exported disk centre=%.10f at %s; cross=(V-4)/sqrt2=%.10f; r_best-cross=%.2e'
              % (lab, max_rb[0], max_rb[1], max_clear[0], max_clear[1], CROSS, max_rb[0] - CROSS))
        if cid == 'C-m6':
            e = [r for r in feas if r['family'] == 'e1v']
            print('   e1v family: %d records, %d hits, r_best range [%.4f, %.4f], L_min_at_r_half range [%.5f, %.5f]'
                  % (len(e), sum(1 for r in e if r['r_best'] >= 0.5), min(r['r_best'] for r in e), max(r['r_best'] for r in e),
                     min(r.get('L_min_at_r_half', 9) for r in e), max(r.get('L_min_at_r_half', 0) for r in e)))
        grand_it += sum(its)
        grand_n += len(recs)
    print('ALL: %d records, %d iterations (gate cap 4.1e8)' % (grand_n, grand_it))


if __name__ == '__main__':
    main()
