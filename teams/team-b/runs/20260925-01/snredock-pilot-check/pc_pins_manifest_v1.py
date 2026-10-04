"""snredock-pilot-check: pins, governing documents and the pilot manifest after the run (read-only; stdlib; never -O).

(1) every prereg.json pin (path, sha256) matches the current bytes; (2) every governing document matches
`git show <commit>:<path>` (read-only Git); (3) every MANIFEST_pilot_v1.json entry matches the current bytes, and every
file under ../snredock/ except the manifest itself, checkpoint.json and PILOT_REPORT.md is listed; (4) record files on
disk = start_end events; no stage directory other than smoke and stageP.  Writes pc_pins_manifest_v1.json.
"""
import hashlib, json, os, subprocess, sys
if not __debug__:
    raise SystemExit('never run with -O')
HERE = os.path.dirname(os.path.abspath(__file__))
SN = os.path.normpath(os.path.join(HERE, '..', 'snredock'))
REPO = os.path.normpath(os.path.join(HERE, '..', '..', '..', '..', '..'))
sha = lambda b: hashlib.sha256(b).hexdigest()
rd = lambda rel: open(os.path.join(SN, *rel.split('/')), 'rb').read()
pr = json.loads(rd('prereg.json'))
problems = []
pins_bad = [p['path'] for p in pr['pins'] if sha(rd(p['path'])) != p['sha256']]
docs_bad = []
for d in pr['documents']:
    b = subprocess.run(['git', '-C', REPO, 'show', f"{d['commit']}:{d['path']}"], capture_output=True, check=True).stdout
    if sha(b) != d['sha256']:
        docs_bad.append(d['path'])
man = json.loads(rd('MANIFEST_pilot_v1.json'))
entries = man['files'] if isinstance(man, dict) and 'files' in man else man
if isinstance(entries, dict):
    entries = [{'path': k, 'sha256': v if isinstance(v, str) else v.get('sha256')} for k, v in entries.items()]
listed = {e['path']: e['sha256'] for e in entries}
man_bad = [p for p, h in listed.items() if not os.path.exists(os.path.join(SN, *p.split('/'))) or sha(rd(p)) != h]
on_disk = set()
for dp, dn, fn in os.walk(SN):
    for f in fn:
        on_disk.add(os.path.relpath(os.path.join(dp, f), SN).replace(os.sep, '/'))
unlisted = sorted(on_disk - set(listed) - {'MANIFEST_pilot_v1.json', 'checkpoint.json', 'PILOT_REPORT.md'})
ev = [json.loads(l) for l in open(os.path.join(SN, 'ledger', 'pilot_ledger.jsonl'), encoding='utf-8')]
n_end = {s: sum(1 for e in ev if e['event'] == 'start_end' and e['stage'] == s) for s in ('smoke', 'stageP')}
n_rec = {s: len(os.listdir(os.path.join(SN, 'stages', s, 'records'))) for s in ('smoke', 'stageP')}
stage_dirs = sorted(os.listdir(os.path.join(SN, 'stages')))
for cond, msg in ((not pins_bad, f'pins changed: {pins_bad}'), (not docs_bad, f'documents differ: {docs_bad}'),
                  (not man_bad, f'manifest mismatches: {man_bad[:10]}'), (not unlisted, f'unlisted files: {unlisted[:10]}'),
                  (n_end == n_rec, f'records {n_rec} != start_end {n_end}'), (stage_dirs == ['smoke', 'stageP'], f'stage dirs {stage_dirs}')):
    if not cond:
        problems.append(msg)
out = {'tool': 'pc_pins_manifest_v1.py', 'n_pins': len(pr['pins']), 'pins_changed': pins_bad, 'n_documents': len(pr['documents']),
       'documents_differ': docs_bad, 'manifest_entries': len(listed), 'manifest_mismatches': man_bad, 'files_on_disk': len(on_disk),
       'unlisted_files': unlisted, 'records_vs_start_end': [n_rec, n_end], 'stage_dirs': stage_dirs, 'problems': problems, 'PASS': not problems}
with open(os.path.join(HERE, 'pc_pins_manifest_v1.json'), 'w', encoding='utf-8', newline='\n') as f:
    json.dump(out, f, indent=1)
    f.write('\n')
print(json.dumps(out, indent=1))
sys.exit(0 if not problems else 1)
