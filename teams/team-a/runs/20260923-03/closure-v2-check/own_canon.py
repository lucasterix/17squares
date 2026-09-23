#!/usr/bin/env python3
"""closure-v2-check: own re-implementation (imports nothing from closure-v2, Team A producers or Team B) of
the provenance check behind PROV-I. COMPUTED, information on provenance, not a proof.
(1) calibration: canonical digest (records in file order, key 'secs' dropped, json.dumps(sort_keys=True),
    concatenated, sha256) of the 36 committed X-mode files equals verify_X.json's sha256_canonical;
(2) the 38 local certs_R files equal LARGE_CERT_MANIFEST.json (sha256 of bytes);
(3) the canonical digest of each of the 36 certs_R certificate streams equals Team B's
    regen_R_hashes.json at ac19a81.
Run from the worktree root. Writes only out/own_canon.json next to this file."""
import gzip, hashlib, json, os, subprocess
HERE = os.path.dirname(os.path.abspath(__file__))
G = '/Library/Developer/CommandLineTools/usr/bin/git'
JX = 'teams/team-a/runs/20260923-01/joint-x-decide/'
def canon(p):
    h = hashlib.sha256()
    with gzip.open(p, 'rb') as f:
        for raw in f:
            if raw.strip():
                r = json.loads(raw); r.pop('secs', None); h.update(json.dumps(r, sort_keys=True).encode())
    return h.hexdigest()
def filesha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()
res = {}
vx = json.load(open(JX + 'certs/verify_X.json'))
cal = {}
for key, e in vx.items():
    c, r = key.split(':'); fn = f'{c}_r{r}.jsonl.gz'
    cal[fn] = canon(JX + 'certs/' + fn) == e['sha256_canonical']
res['calibration'] = [sum(cal.values()), len(cal)]
man = json.load(open('teams/team-a/runs/20260923-01/LARGE_CERT_MANIFEST.json'))['files']
mk = {k: v for k, v in man.items() if k.startswith('joint-x-decide/certs_R/')}
res['manifest'] = [sum(filesha('teams/team-a/runs/20260923-01/' + k) == v['sha256'] for k, v in mk.items()), len(mk)]
tb = json.loads(subprocess.run([G, 'show', 'ac19a81:teams/team-b/runs/20260923-01/xaudit-a-fifteen/regen_R_hashes.json'],
                               capture_output=True, text=True, check=True).stdout)['files']
eq = {fn: canon(JX + 'certs_R/' + fn) == e['sha256_canonical'] for fn, e in tb.items()}
res['teamB_equal'] = [sum(eq.values()), len(eq)]
res['gz_bytes_equal'] = sum(filesha(JX + 'certs_R/' + fn) == e['sha256_gz'] for fn, e in tb.items())
os.makedirs(os.path.join(HERE, 'out'), exist_ok=True)
json.dump(res, open(os.path.join(HERE, 'out', 'own_canon.json'), 'w'), indent=1)
print(res)
ok = res['calibration'] == [36, 36] and res['manifest'] == [38, 38] and res['teamB_equal'] == [36, 36]
print('OWN CANON PASS' if ok else 'OWN CANON FAIL')
