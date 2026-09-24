"""cons-obst: pre-registered placement job selection (written and run BEFORE any placement).
Rule (target U-1e-4): arm P1 = every set passing the flow screen at b = 64/65; arm P2 = every set passing at
b = 0.923 but not at 64/65; arm P0 (screen-fail control) = every s-th set (id order) failing at b = 0.923,
s = floor(n_fail / 60). No set passes at b = 1 (recorded). usage: python tools/select_jobs_v1.py"""
import json, os, hashlib
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
recs = [json.loads(l) for l in open(os.path.join(B, 'screen', 'screen_v1.jsonl'))]
p1, p2, fail, b1 = [], [], [], 0
for r in sorted(recs, key=lambda r: r['id']):
    t = r['targets']['U-1e-4']
    if t.get('status') != 'screened':
        continue
    b1 += t['b1']['pass']
    if t['b64_65']['pass']:
        p1.append(r['id'])
    elif t['b0923']['pass']:
        p2.append(r['id'])
    else:
        fail.append(r['id'])
s = len(fail) // 60
p0 = fail[::s][:60]
jobs = [{'id': i, 'arm': 'P1'} for i in p1] + [{'id': i, 'arm': 'P2'} for i in p2] + [{'id': i, 'arm': 'P0'} for i in p0]
out = {'tool': 'tools/select_jobs_v1.py', 'screen_file_sha256': hashlib.sha256(open(os.path.join(B, 'screen', 'screen_v1.jsonl'), 'rb').read()).hexdigest(),
       'rule': __doc__.split('\n')[1:5], 'n_pass_b1': b1, 'n_P1': len(p1), 'n_P2': len(p2), 'n_fail_b0923': len(fail), 'P0_step': s, 'n_P0': len(p0), 'jobs': jobs}
json.dump(out, open(os.path.join(B, 'place', 'jobs_v1.json'), 'w', encoding='utf-8', newline='\n'), indent=1)
print({k: v for k, v in out.items() if k != 'jobs'})
