"""determinism_check.py -- spot re-run of committed/own PASS shards (NOT a full re-verification).
Re-runs selected PASS shard files with the hash-pinned cert/p3fold_ck.py (same box, root, path, parameters, no
time budget) into a scratch directory and compares status, nodes, stat and n_leaves with the recorded file.
PASS shards are deterministic (no budget stop), so any mismatch would indicate a corrupted or foreign file.
usage: python3 determinism_check.py OUTDIR SHARDFILE...   (prints DETERMINISM PASS if all match)"""
import json, os, sys, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); CERT = os.path.join(HERE, 'cert')
out = sys.argv[1]; os.makedirs(out, exist_ok=True); bad = 0
for f in sys.argv[2:]:
    J = json.load(open(f))
    assert J['status'].startswith('PASS') and len(J['roots']) == 1
    path = '.'.join(map(str, J.get('path', []))) or '-'
    o = os.path.join(out, os.path.basename(f))
    env = dict(os.environ); env['PF_ADAPTIVE'] = '1' if J['adaptive'] else '0'; env.pop('PF_BUDGET', None)
    subprocess.run(['/opt/homebrew/bin/python3', 'p3fold_ck.py', J['box'], str(J['minexp']), o, str(10 ** 9),
                    J['tmin'], 'v', str(J['roots'][0]), path], cwd=CERT, env=env, capture_output=True, check=True)
    K = json.load(open(o))
    same = all(J.get(k) == K.get(k) for k in ('status', 'nodes', 'stat', 'n_leaves', 'sha256', 'path'))
    bad += not same
    print('SAME' if same else 'DIFF', J['nodes'], os.path.basename(f)[:60], '...', path[-20:])
print('DETERMINISM PASS' if bad == 0 else 'DETERMINISM FAIL %d' % bad)
