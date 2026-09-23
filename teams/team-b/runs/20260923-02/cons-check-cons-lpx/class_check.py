"""Record/class consistency check for cons-lpx exact candidates (checker-written; imports no producer code).

For every <name>.exact.json that has a sibling <name>.exact_record.json:
  * record integrity: sha256(exact.json bytes) == record.candidate_sha256; record.L == exact.json L;
    record.compare_U / own_check / master_verifier agree with this checker's results
    (own_main.jsonl / own_smoke.jsonl and master_*.jsonl produced by own_check.py / run_master.py);
  * class constraints claimed by the record: each class t gives cos=(1-t^2)/(1+t^2), sin=2t/(1+t^2)
    exactly; each square's exact (cos, sin) equals one class pair; class multiplicities equal the stratum
    label (E1S/FAM (10;6;1), S971 (9;7;1), S881 (8;8;1), SA_m (17-m;m)); narrow class t=0 has cos=1, sin=0
    exactly; stated signs (-t1/+t2/+t) hold; float angle of the exact pair agrees with the recorded degrees;
  * orientation signature mod 90 deg computed from the squares alone (for records without a label).
Usage: python class_check.py OUT.json
"""
import hashlib
import json
import math
import re
import sys
from collections import Counter
from fractions import Fraction as Q
from pathlib import Path

H = Path(__file__).resolve().parent
ROOT = H.parents[3]
P = ROOT / 'teams/team-b/runs/20260923-01/cons-lpx'


def rq(v):
    return Q(v) if isinstance(v, str) else Q(v)


def rep90(c, s):
    """Representative of the square orientation mod 90 deg with c > |s| (rational pairs never have |c|=|s|)."""
    for _ in range(4):
        if c > abs(s):
            return (c, s)
        c, s = -s, c
    raise ValueError('|c| == |s|')


def deg(c, s):
    return math.degrees(math.atan2(float(s), float(c)))


LABEL = re.compile(r'^(E1S|FAM|S971|S881|SA[5-8]|S971P)')
EXPECT = {'E1S': [10, 6, 1], 'FAM': [10, 6, 1], 'S971': [9, 7, 1], 'S881': [8, 8, 1],
          'SA5': [12, 5], 'SA6': [11, 6], 'SA7': [10, 7], 'SA8': [9, 8]}
SIGNS = {'E1S': [0, -1, 1], 'FAM': [0, 1, 1], 'S971': [0, -1, 1], 'S881': [0, -1, 1],
         'SA5': [0, 1], 'SA6': [0, 1], 'SA7': [0, 1], 'SA8': [0, 1]}


def stratum_of(rec):
    for key in ('stratum_name', 'point'):
        v = rec.get(key)
        if isinstance(v, str):
            m = LABEL.match(v)
            if m:
                s = m.group(1)
                return 'S971' if s == 'S971P' else s
            if v.startswith('E1V-multiset'):
                return 'E1V'
    return None


def load_jsonl(p):
    out = {}
    if Path(p).exists():
        for ln in open(p, encoding='utf-8'):
            r = json.loads(ln)
            out[r['path']] = r
    return out


def main(out):
    own = {**load_jsonl(H / 'own_main.jsonl'), **load_jsonl(H / 'own_smoke.jsonl')}
    mas = {**load_jsonl(H / 'master_main.jsonl'), **load_jsonl(H / 'master_smoke.jsonl')}
    ctrl = json.loads((H / 'inputs' / 'control_packing_at_V.json').read_text())
    e1v_pairs = Counter(rep90(Q(r['cos']), Q(r['sin'])) for r in ctrl['squares'])
    results, issues = [], []
    paths = [ln.strip() for f in ('list_main.txt', 'list_smoke.txt') for ln in open(H / f, encoding='utf-8') if ln.strip()]
    for cp in paths:
        cp = cp.replace('\\', '/')
        rp = Path(ROOT / cp.replace('.exact.json', '.exact_record.json'))
        raw = (ROOT / cp).read_bytes()
        d = json.loads(raw)
        r = {'path': cp}
        o = own.get(cp)
        m = mas.get(cp)
        r['own'] = [o['verdict'], o.get('compare_U')] if o else None
        r['master'] = [m['exit'], m['exit_reqimp'], m['geometry'], m['cmp']] if m else None
        if o and m:
            if not (o['verdict'] == 'ADMISSIBLE') == (m['geometry'] == 'PASS'):
                issues.append([cp, 'own/master feasibility disagree'])
            if o.get('L') != m.get('L') or o.get('compare_U') != m.get('cmp'):
                issues.append([cp, 'own/master L or comparison disagree'])
            if o.get('min_wall_margin') != m.get('min_wall'):
                issues.append([cp, 'own/master min wall margin disagree'])
            if o.get('min_pair_gap') != m.get('min_pair_gap'):
                issues.append([cp, 'own/master min pair gap disagree'])
        sqs = [(Q(s['cos']), Q(s['sin'])) for s in d['squares']]
        sig = Counter(rep90(c, s) for c, s in sqs)
        r['orientation_signature'] = sorted(sig.values(), reverse=True)
        r['n_axis_parallel'] = sig.get((Q(1), Q(0)), 0)
        r['tilts_deg_mod90'] = sorted({round(deg(*k), 9) for k in sig})
        if not rp.exists():
            r['record'] = None
            results.append(r)
            continue
        rec = json.loads(rp.read_text(encoding='utf-8'))
        r['record'] = rp.name
        if rec.get('candidate_sha256') != hashlib.sha256(raw).hexdigest():
            issues.append([cp, 'record sha256 != candidate bytes'])
        if rec.get('L') != d['L']:
            issues.append([cp, 'record L != candidate L'])
        if o and rec.get('compare_U') != o.get('compare_U'):
            issues.append([cp, 'record compare_U != own'])
        oc = rec.get('own_check') or {}
        if o and (oc.get('admissible') is not True or oc.get('min_wall_margin') != o.get('min_wall_margin')
                  or oc.get('min_pair_gap') != o.get('min_pair_gap')):
            issues.append([cp, 'record own_check differs from checker: %s vs %s/%s' % (oc, o.get('min_wall_margin'), o.get('min_pair_gap'))])
        mv = rec.get('master_verifier') or {}
        if m and (mv.get('exit') != m['exit'] or mv.get('geometry') != m['geometry'] or mv.get('comparison_to_reference_U') != m['cmp']):
            issues.append([cp, 'record master_verifier differs from rerun'])
        # classes
        cls = None
        if isinstance(rec.get('classes'), list):
            cls = []
            for c in rec['classes']:
                t = Q(c['t'])
                cc, ss = (1 - t * t) / (1 + t * t), 2 * t / (1 + t * t)
                if Q(c['cos']) != cc or Q(c['sin']) != ss:
                    issues.append([cp, 'class cos/sin not derived from t'])
                if abs(deg(cc, ss) - c['deg_exact_float']) > 1e-9:
                    issues.append([cp, 'class deg_exact_float mismatch'])
                cls.append({'t': t, 'pair': (cc, ss), 'deg': deg(cc, ss), 'deg_opt': c.get('deg_float_optimum')})
        elif isinstance(rec.get('class_t'), list) and all(v is not None for v in rec['class_t']):
            cls = []
            for t, dg in zip(rec['class_t'], rec['class_deg']):
                t = Q(t)
                cc, ss = (1 - t * t) / (1 + t * t), 2 * t / (1 + t * t)
                if abs(deg(cc, ss) - dg) > 1e-9:
                    issues.append([cp, 'class_deg mismatch'])
                cls.append({'t': t, 'pair': (cc, ss), 'deg': deg(cc, ss)})
        st = stratum_of(rec)
        r['stratum'] = st
        r['mode'] = rec.get('mode')
        if cls is not None:
            counts = [0] * len(cls)
            unmatched = 0
            for pr in sqs:
                hit = [k for k, c in enumerate(cls) if c['pair'] == pr]
                if len(hit) != 1:
                    unmatched += 1
                else:
                    counts[hit[0]] += 1
            r['class_counts'] = counts
            r['class_deg'] = [c['deg'] for c in cls]
            r['class_deg_mod90'] = [deg(*rep90(*c['pair'])) for c in cls]
            if unmatched:
                issues.append([cp, '%d squares match no stated class' % unmatched])
            if cls[0]['t'] != 0 or cls[0]['pair'] != (1, 0):
                issues.append([cp, 'narrow class is not exactly angle 0'])
            if st in EXPECT:
                if counts != EXPECT[st]:
                    issues.append([cp, 'class counts %s != label %s %s' % (counts, st, EXPECT[st])])
                sg = [0 if c['t'] == 0 else (1 if c['t'] > 0 else -1) for c in cls]
                if sg != SIGNS[st]:
                    issues.append([cp, 'class signs %s != label %s' % (sg, st)])
                r['in_open_quadrant'] = all(abs(c['deg']) < 45 for c in cls)
                if not r['in_open_quadrant']:
                    issues.append([cp, 'NOTE class angle outside (-45,45): %s (mod 90: %s)' % (r['class_deg'], r['class_deg_mod90'])])
            # grid-point offset for record mode
            pt = rec.get('point') or rec.get('stratum_name') or ''
            mm = re.search(r'@([0-9.]+)(?:,([0-9.]+))?$', pt) if rec.get('point') else None
            if mm and rec.get('mode') == 'record':
                nom = [float(x) for x in mm.groups() if x]
                r['grid_offset_deg'] = max(abs(abs(c['deg']) - n) for c, n in zip(cls[1:], nom))
            if rec.get('mode') == 'refined':
                r['refine_offset_deg'] = max((abs(c['deg'] - c['deg_opt']) for c in cls if c.get('deg_opt') is not None), default=0)
        elif st == 'E1V':
            ok = sig == e1v_pairs
            r['e1v_angles_exact'] = ok
            if not ok:
                issues.append([cp, 'E1V-multiset record: orientation multiset differs from control_packing_at_V'])
        results.append(r)
    summ = {'n_candidates': len(results), 'n_with_record': sum(1 for r in results if r['record']),
            'n_issues': len(issues), 'issues': issues,
            'max_grid_offset_deg': max((r.get('grid_offset_deg', 0) for r in results), default=0),
            'max_refine_offset_deg': max((r.get('refine_offset_deg', 0) for r in results), default=0),
            'signature_counts': Counter(str(r['orientation_signature']) for r in results)}
    json.dump({'summary': summ, 'results': results}, open(out, 'w', encoding='utf-8', newline='\n'), indent=0, default=str)
    print(json.dumps(summ, indent=1, default=str)[:6000])


if __name__ == '__main__':
    main(sys.argv[1])
