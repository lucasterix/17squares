"""sc1-audit: exact aggregation of the per-cell replay summaries (no log scraping).
Usage: /opt/homebrew/bin/python3 aggregate.py MODE     (MODE in own, prod); writes out/aggregate_<MODE>.json
PASS iff all 16 cells are finished with done == total == leaf count of the certificate file, zero failures, and the
F<=D / OK counts equal the certificate's status counts."""
import json, os, sys
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, '..', '..', '..', '..', '..', 'archive/packing17_proof_7pc6f5x7/responses/r3_20260922/family-B')
mode = sys.argv[1]
agg = {'mode': mode, 'cells': 0, 'leaves': 0, 'fd_confirmed': 0, 'ok_certified': 0, 'ok_refined': 0, 'failures': 0,
       'min_margin': None, 'min_margin_float': None, 'min_margin_cell': None, 'per_cell_min_float': {}, 'pass': True}
for k in range(4):
    for r in range(4):
        L = [json.loads(l) for l in open(os.path.join(SRC, 'cert_k%dr%d.jsonl' % (k, r)))]
        nfd = sum(1 for x in L if x['status'] == 'F<=D'); nok = sum(1 for x in L if x['status'] == 'OK')
        p = os.path.join(HERE, 'out', 'replay_%s_k%dr%d.json' % (mode, k, r))
        if not os.path.exists(p):
            agg['pass'] = False; print('missing', p); continue
        st = json.load(open(p))
        good = (st['finished'] and st['done'] == st['total'] == len(L) and st['fd_confirmed'] == nfd
                and st['ok_certified'] == nok and st['fd_failed'] == 0 and st['ok_failed'] == 0)
        agg['pass'] = agg['pass'] and good
        agg['cells'] += 1 if good else 0
        agg['leaves'] += st['done']; agg['fd_confirmed'] += st['fd_confirmed']; agg['ok_certified'] += st['ok_certified']
        agg['ok_refined'] += st['ok_refined']; agg['failures'] += st['fd_failed'] + st['ok_failed']
        agg['per_cell_min_float']['%d%d' % (k, r)] = st['min_margin_float']
        if st['min_margin'] is not None and (agg['min_margin'] is None or Fr(st['min_margin']) < Fr(agg['min_margin'])):
            agg['min_margin'] = st['min_margin']; agg['min_margin_float'] = st['min_margin_float']
            agg['min_margin_cell'] = [k, r, st['min_margin_leaf']]
json.dump(agg, open(os.path.join(HERE, 'out', 'aggregate_%s.json' % mode), 'w'), indent=1)
print('%s: cells passed %d/16; leaves %d; F<=D confirmed %d; OK certified %d (refined %d); failures %d; min margin %s'
      % (mode, agg['cells'], agg['leaves'], agg['fd_confirmed'], agg['ok_certified'], agg['ok_refined'], agg['failures'],
         agg['min_margin_float']))
if agg['min_margin'] is not None:
    print('exact min margin >= 47/10000:', Fr(agg['min_margin']) >= Fr(47, 10000))
print('REPLAY AGGREGATE (%s):' % mode, 'PASS' if agg['pass'] else 'FAIL')
sys.exit(0 if agg['pass'] else 1)
