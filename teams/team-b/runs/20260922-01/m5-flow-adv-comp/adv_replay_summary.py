"""Merge the replay records (replay_small.json, replay_dense2m12.json, replay_rest.json,
replay_short.json) and list, for every committed certificate JSON of the producer at cca7218,
whether it was replayed (exit 0 and identical after CRLF normalisation), with the raw-identity
flag.  Prints the exact list of certificate files NOT replayed.
Usage: python adv_replay_summary.py      -> replay_summary.json (LF)
"""
import json, subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[4]
PROD_REL = 'teams/team-b/runs/20260922-01/m5-flow/'
out = subprocess.run(['git', 'ls-tree', '--name-only', 'cca7218', PROD_REL], cwd=REPO,
                     capture_output=True, text=True).stdout.split()
certs = sorted(Path(p).name for p in out if p.endswith('.json') and Path(p).name not in ('claim.json', 'checkpoint.json'))
recs = {}
for f in ('replay_small.json', 'replay_dense2m12.json', 'replay_rest.json', 'replay_short.json'):
    p = HERE / f
    if not p.exists():
        continue
    for r in json.loads(p.read_text(encoding='utf-8')):
        if r.get('json') and 'skipped' not in r:
            ok = r['exit'] == 0 and r['identical_after_crlf_normalisation']
            prev = recs.get(r['json'])
            if prev is None or (ok and not prev['ok']):
                recs[r['json']] = {'ok': ok, 'raw': r['identical_raw'], 'src': f, 'wall_secs': r['wall_secs'],
                                   'cmd': r['cmd']}
done = [c for c in certs if c in recs and recs[c]['ok']]
failed = [c for c in certs if c in recs and not recs[c]['ok']]
missing = [c for c in certs if c not in recs]
res = {'commit': 'cca7218', 'certificates': len(certs), 'replayed_identical': len(done),
       'raw_identical': sum(1 for c in done if recs[c]['raw']),
       'crlf_only': sorted(c for c in done if not recs[c]['raw']),
       'failed_or_mismatch': failed, 'not_replayed': missing, 'records': {c: recs[c] for c in sorted(recs)}}
with open(HERE / 'replay_summary.json', 'w', encoding='utf-8', newline='\n') as fh:
    json.dump(res, fh, indent=1)
    fh.write('\n')
print('certificates at cca7218: %d ; replayed, exit 0 and identical: %d (raw-identical %d, identical after CRLF->LF only %d)'
      % (len(certs), len(done), res['raw_identical'], len(res['crlf_only'])))
print('CRLF-only:', res['crlf_only'])
print('FAILED/MISMATCH:', failed)
print('NOT REPLAYED:', missing)
