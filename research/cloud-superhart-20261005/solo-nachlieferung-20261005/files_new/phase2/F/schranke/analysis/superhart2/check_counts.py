"""Zahl der gescheiterten Prüfungen (check it ... surplus < Schwelle) je Runde bis zum Ende, nach Endstatus.  Nur lesend."""
import sys, os, glob, json, re, time
from collections import defaultdict
res = defaultdict(list)
for d in sys.argv[1:]:
    for f in glob.glob(os.path.join(d, 'logs', 'round_*.log')):
        if time.time() - os.path.getmtime(f) > 72 * 3600:
            continue
        n = 0; status = 'laufend'
        for l in open(f, errors='replace'):
            if 'check it' in l and 'surplus' in l:
                n += 1
            elif l.startswith('RESULT '):
                try:
                    status = json.loads(l[7:]).get('status')
                except Exception:
                    pass
        res[status].append(n)
for s, v in res.items():
    v = sorted(v)
    q = lambda p: v[min(len(v) - 1, int(p * len(v)))] if v else None
    print('%-13s Runden %4d  Prüfungen: Median %s, 90 %% %s, 95 %% %s, max %s, >20: %d, >30: %d' % (s, len(v), q(0.5), q(0.9), q(0.95), v[-1] if v else None,
          sum(1 for x in v if x > 20), sum(1 for x in v if x > 30)))
