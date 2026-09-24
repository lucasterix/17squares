"""cons-infl: build the pooled reference structures for family identification (floats, discovery only).

Sources (read-only):
  committed at HEAD (bytes via `git show HEAD:<path>`, sha256 of the committed bytes recorded):
    cons-free     teams/team-b/runs/20260923-01/cons-free/pool/pool_all.json          (clusters[*].config)
    cons-assembly teams/team-b/runs/20260923-01/cons-assembly/pool/pool_final.json    (candidates[*].config)
    cons-sym      teams/team-b/runs/20260923-01/cons-sym/pool/pool.json               (entries[*].config)
    E1            teams/team-b/runs/20260923-01/cons-free/pool/E1_reference_for_distance_only.json
  working copy only (NOT committed when this tool ran; sha256 of the working-copy bytes recorded):
    cons-pt       teams/team-b/runs/20260923-02/cons-pt/pool/pool_v1.json             (clusters[*].config)
Usage: python tools/make_refs_v1.py inputs/refs_pooled_v1.json
"""
import hashlib, json, subprocess, sys, os

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..', '..', '..', '..'))
COMMITTED = {
    'cons-free': 'teams/team-b/runs/20260923-01/cons-free/pool/pool_all.json',
    'cons-assembly': 'teams/team-b/runs/20260923-01/cons-assembly/pool/pool_final.json',
    'cons-sym': 'teams/team-b/runs/20260923-01/cons-sym/pool/pool.json',
    'E1': 'teams/team-b/runs/20260923-01/cons-free/pool/E1_reference_for_distance_only.json',
}
WORKING = {'cons-pt': 'teams/team-b/runs/20260923-02/cons-pt/pool/pool_v1.json'}


def git_bytes(path):
    return subprocess.run(['git', 'show', 'HEAD:' + path], cwd=REPO, capture_output=True, check=True).stdout


def main(out):
    head = subprocess.run(['git', 'rev-parse', 'HEAD'], cwd=REPO, capture_output=True, text=True, check=True).stdout.strip()
    sources, refs = {}, []
    for name, p in COMMITTED.items():
        b = git_bytes(p)
        sources[name] = {'path': p, 'commit': head, 'sha256_committed_bytes': hashlib.sha256(b).hexdigest()}
        d = json.loads(b)
        if name == 'cons-free':
            for c in d['clusters']:
                refs.append({'id': 'free-c%02d-%s' % (c['cluster'], c['structure_family']), 'src': name, 'L': float(c['L_repaired_numeric']), 'squares': c['config']['squares']})
        elif name == 'cons-assembly':
            for c in d['candidates']:
                refs.append({'id': 'asm-' + c['id'], 'src': name, 'L': float(c['L']), 'squares': c['config']['squares']})
        elif name == 'cons-sym':
            for c in d['entries']:
                refs.append({'id': 'sym-' + c['id'], 'src': name, 'L': float(c['L']), 'squares': c['config']['squares']})
        elif name == 'E1':
            refs.append({'id': 'E1', 'src': name, 'L': float(d['L']), 'squares': d['squares']})
    for name, p in WORKING.items():
        b = open(os.path.join(REPO, p), 'rb').read()
        sources[name] = {'path': p, 'commit': 'UNCOMMITTED working copy', 'sha256_working_copy_bytes': hashlib.sha256(b).hexdigest()}
        d = json.loads(b)
        for k, c in enumerate(d['clusters']):
            refs.append({'id': 'pt-c%03d' % k, 'src': name, 'L': float(c['L']), 'squares': c['config']['squares']})
    for r in refs:
        r['squares'] = [{'x': float(q['x']), 'y': float(q['y']), 'theta': float(q['theta'])} for q in r['squares']]
        assert len(r['squares']) == 17
    rec = {'tool': 'tools/make_refs_v1.py', 'note': 'float structures for post-hoc family identification only; not certificates', 'sources': sources, 'n_refs': len(refs), 'refs': refs}
    with open(out, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(rec, f)
        f.write('\n')
    print('refs', len(refs), {k: sum(1 for r in refs if r['src'] == k) for k in list(COMMITTED) + list(WORKING)})


if __name__ == '__main__':
    main(sys.argv[1])
