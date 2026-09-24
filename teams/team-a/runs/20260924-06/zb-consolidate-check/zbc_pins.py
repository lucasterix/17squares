#!/usr/bin/env python3
"""Non-author check (zb-consolidate-check): recompute sha256 of the ZB release files from git blobs.
Own code; imports nothing from the producer, auditor or consolidator. Replay (from worktree root):
  PYTHONDONTWRITEBYTECODE=1 /opt/homebrew/bin/python3 teams/team-a/runs/20260924-06/zb-consolidate-check/zbc_pins.py
"""
import hashlib, json, re, subprocess, sys
GIT = '/Library/Developer/CommandLineTools/usr/bin/git'
REL, HEADS = '1822393e', ['d52f4619', 'de617024']
P = 'teams/team-a/runs/20260923-03/rd-zone-2/'
A = 'teams/team-a/runs/20260923-04/xaudit-rd-zone-2/'
C = 'teams/team-a/runs/20260924-06/zb-consolidate/'
fails = []
def blob(rev, path):
    r = subprocess.run([GIT, 'show', f'{rev}:{path}'], capture_output=True)
    if r.returncode: return None
    return r.stdout
def sha(b): return hashlib.sha256(b).hexdigest()
def check(cond, msg):
    if not cond: fails.append(msg); print('FAIL', msg)
n = 0
# 1. nine audit prefix pins, parsed from the audit's own RESULT.md at the release
res = blob(REL, A + 'RESULT.md').decode()
pinmap = {'RD_ZONE2.md': P+'RD_ZONE2.md', 'claim_zb.json': P+'claim_zb.json', 'spec_ZB.json': P+'r04/spec_ZB.json',
          'spec_curves.json': P+'r04/spec_curves.json', 'WA': P+'r04/weights/WA_9x8_105.json', 'WB': P+'r04/weights/WB_95x8_10.json',
          'rdz_cert.py': P+'rdz_cert.py', 'rdz_kernel.py': P+'rdz_kernel.py', 'rdz4_kernel3.py': P+'r04/rdz4_kernel3.py'}
pins = re.findall(r'([A-Za-z0-9_.]+) `([0-9a-f]{16})`', res)
print('audit prefix pins parsed:', len(pins))
check(len(pins) == 9, 'expected 9 audit pins')
for name, pre in pins:
    h = sha(blob(REL, pinmap[name])); n += 1
    check(h.startswith(pre), f'audit pin {name} {pre} vs {h[:16]}')
    for hd in HEADS:
        b = blob(hd, pinmap[name]); n += 1
        check(b is not None and sha(b) == h, f'{name} differs at {hd}')
# 2. claim_zb_v2.json pins
v2 = json.loads(open(C + 'claim_zb_v2.json').read())
for path, rec in v2['pins'].items():
    b = blob(REL, path); n += 1
    check(b is not None, f'missing {path}');
    if b is None: continue
    h = sha(b)
    vals = [v for v in rec.values() if isinstance(v, str) and re.fullmatch(r'[0-9a-f]{64}', v)]
    check(h in vals, f'v2 pin {path}'); n += 1
    for hd in HEADS:
        b2 = blob(hd, path); n += 1
        check(b2 is not None and sha(b2) == h, f'{path} differs at {hd}')
print('v2 producer pins checked:', len(v2['pins']))
for path, h in v2['audit_file_pins'].items():
    b = blob(REL, path); n += 1
    check(b is not None and sha(b) == h, f'audit file pin {path}')
    for hd in HEADS:
        b2 = blob(hd, path); n += 1
        check(b2 is not None and sha(b2) == h, f'{path} differs at {hd}')
print('v2 audit pins checked:', len(v2['audit_file_pins']))
for k, rec in v2['dependencies']['foundation_pins'].items():
    rev, path = k.split(':', 1); b = blob(rev, path); n += 1
    check(b is not None and sha(b) == rec, f'foundation pin {k}')
print('foundation pins checked:', len(v2['dependencies']['foundation_pins']))
e1 = blob('49d4f23', 'teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json')
for cp in [P + 'inputs/e1_rational_at_V.json', A + 'inputs/e1_rational_at_V.json']:
    n += 1; check(blob(REL, cp) == e1, f'E1 copy {cp} identical to 49d4f23 source')
prov = json.loads(blob('8425ba2', 'research/master/status-review-20260924-r10/PROVENANCE.json'))
def walk(o):
    if isinstance(o, dict):
        if 'sha256' in o and 'source_path' in o: yield o
        for v in o.values(): yield from walk(v)
    elif isinstance(o, list):
        for v in o: yield from walk(v)
zbp = [r for r in walk(prov) if 'zb-' in r.get('path', '')]
check(len(zbp) == 3, 'PROVENANCE has 3 zb entries')
for r in zbp:
    n += 1; check(sha(blob(r['source_commit'], r['source_path'])) == r['sha256'] == sha(blob('8425ba2', r['path'])), f"PROVENANCE {r['path']}")
# 3. SHA256SUMS versus the 41 certificate blobs
sums = blob(REL, A + 'certs/SHA256SUMS').decode().split('\n')
ent = [l.split() for l in sums if l.strip()]
names = subprocess.run([GIT, 'ls-tree', '-r', '--name-only', REL, A + 'certs/'], capture_output=True, text=True).stdout.split()
gz = sorted(x for x in names if x.endswith('.jsonl.gz'))
print('SHA256SUMS entries', len(ent), 'jsonl.gz blobs', len(gz))
check(len(ent) == 41 and len(gz) == 41, 'expected 41 certs')
for h, f in ent:
    f = f.lstrip('*'); f = f[6:] if f.startswith('certs/') else f; b = blob(REL, A + 'certs/' + f); n += 1
    check(b is not None and sha(b) == h, f'SHA256SUMS {f}')
check(sorted(A + 'certs/' + f.lstrip('*').split('certs/')[-1] for _, f in ent) == gz, 'SHA256SUMS names == blobs')
# 4. master inputs at 8425ba2
M = 'research/master/status-review-20260924-r10/'
ml = subprocess.run([GIT, 'ls-tree', '-r', '--name-only', '8425ba2', M], capture_output=True, text=True).stdout.split()
print('master files:', [x[len(M):] for x in ml])
for mf, src in [('zb-claim.json', P+'claim_zb.json'), ('zb-spec.json', P+'r04/spec_ZB.json'), ('zb-audit.md', A+'RESULT.md')]:
    mb = [x for x in ml if x.endswith(mf)]
    check(len(mb) == 1, f'master {mf} present'); n += 1
    if mb: check(sha(blob('8425ba2', mb[0])) == sha(blob(REL, src)), f'master {mf} == {src}')
print('checks', n, 'fails', len(fails))
print('PINS: ALL PASS' if not fails else 'PINS: FAIL')
