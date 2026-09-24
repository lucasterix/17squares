"""pf_run_ck.py -- shard driver for p3fold_ck.py (bookkeeping only).  A shard (box, root, path) runs with
time budget PF_BUDGET (default 1100 s; perl alarm 1300 s as a safety net).  If the budget is exhausted,
p3fold_ck.py writes status CHECKPOINT and the paths of the unexplored subtrees left on its stack; each is
then run as its own shard (recursively).  Files: <SHARDS>/<tag>[__p<path>].json.  Existing PASS or
CHECKPOINT files are reused.
usage: python3 pf_run_ck.py MANIFEST.json [BUDGET]
MANIFEST: {"minexp": 9, "tmin": "1/16000", "adaptive": true, "boxes": [...], "roots": {box: [..]}}"""
import json, sys, os, subprocess
HERE = os.path.dirname(os.path.abspath(__file__))
SH = os.path.join(HERE, os.environ.get('PF_SHARDS', os.path.join('pf', 'shards_ck')))
def nroots(box):
    return 8 if len(set(box.split(','))) == 1 else 48
def tag(box, r):
    return box.replace('/', 'o').replace(':', '-').replace(',', '_') + '__r%02d' % r
def pstr(p):
    return '.'.join(str(x) for x in p)
def shard_file(box, r, p):
    return os.path.join(SH, tag(box, r) + ('__p' + pstr(p) if p else '') + '.json')
def load(f):
    try:
        return json.load(open(f))
    except Exception:
        return None
def close(man, env, budget, box, r, p, log, depth=0):
    f = shard_file(box, r, p)
    J = load(f)
    if J is None:
        cmd = ['perl', '-e', 'alarm shift; exec @ARGV', str(int(budget) + 200), '/opt/homebrew/bin/python3',
               'p3fold_ck.py', box, str(man['minexp']), f, str(man.get('maxnodes', 10 ** 9)), man['tmin'], 'v',
               str(r), pstr(p) if p else '-']
        e2 = dict(env); e2['PF_BUDGET'] = str(budget)
        pr = subprocess.run(cmd, cwd=HERE, env=e2, capture_output=True, text=True)
        line = [l for l in pr.stdout.splitlines() if l.startswith('P3FOLD')]
        log('%s r%d p%s %s' % (box, r, pstr(p), line[-1][:160] if line else 'NO RESULT rc=%d' % pr.returncode))
        J = load(f)
        if J is None:
            return False
    st = str(J.get('status', ''))
    if st.startswith('PASS') and J.get('n_leaves') == 0:
        return True
    if st.startswith('CHECKPOINT') and J.get('n_leaves') == 0:
        ok = True
        for q in J['checkpoint']:
            ok = close(man, env, budget, box, r, tuple(q), log, depth + 1) and ok
        return ok
    return False
if __name__ == '__main__':
    man = json.load(open(sys.argv[1]))
    budget = float(sys.argv[2]) if len(sys.argv) > 2 else 1100.0
    os.makedirs(SH, exist_ok=True)
    env = dict(os.environ); env['PF_ADAPTIVE'] = '1' if man.get('adaptive') else '0'
    log = lambda m: print(m, flush=True)
    allok = True
    for box in man['boxes']:
        for r in man.get('roots', {}).get(box, range(nroots(box))):
            ok = close(man, env, budget, box, r, (), log)
            log('CLOSED %s r%d %s' % (box, r, ok))
            allok = allok and ok
    print('PF_RUN_CK', 'ALL CLOSED' if allok else 'NOT ALL CLOSED', flush=True)
