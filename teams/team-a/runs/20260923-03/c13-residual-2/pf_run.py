"""pf_run.py -- shard driver for p3fold.py (bookkeeping only; the mathematics is in p3fold.py).
A shard is (box, root index, path); path () is the whole root.  Each shard runs as its own process under
a wall-clock alarm (default 1150 s).  A shard that times out is replaced by a FRONTIER file (the
unrefuted nodes FDEPTH levels below it, computed deterministically by p3fold.py) and one shard per
frontier node, recursively.  Files: pf/shards/<tag>[__p<path>].json and <tag>__F[<path>].json.
Existing PASS / FRONTIER-OK files are reused (checkpointing).  A shard with genuine unrefuted leaves
(not a timeout) is reported as OPEN and stops nothing else; the ledger then fails.
usage: python3 pf_run.py MANIFEST.json [ALARM] [FDEPTH]
MANIFEST: {"minexp": 7, "tmin": "1/4000", "adaptive": true, "boxes": ["a:b,c:d,e:f,g:h", ...]}"""
import json, sys, os, subprocess
HERE = os.path.dirname(os.path.abspath(__file__))
SH = os.path.join(HERE, os.environ.get('PF_SHARDS', os.path.join('pf', 'shards')))
def nroots(box):
    return 8 if len(set(box.split(','))) == 1 else 48
def tag(box, r):
    return box.replace('/', 'o').replace(':', '-').replace(',', '_') + '__r%02d' % r
def pstr(p):
    return '.'.join(str(x) for x in p)
def shard_file(box, r, p):
    return os.path.join(SH, tag(box, r) + ('__p' + pstr(p) if p else '') + '.json')
def frontier_file(box, r, p):
    return os.path.join(SH, tag(box, r) + '__F' + pstr(p) + '.json')
def load(f):
    try:
        return json.load(open(f))
    except Exception:
        return None
def call(man, env, alarm, box, r, mode, out):
    cmd = ['perl', '-e', 'alarm shift; exec @ARGV', str(alarm), '/opt/homebrew/bin/python3', 'p3fold.py', box,
           str(man['minexp']), out, str(man.get('maxnodes', 10 ** 8)), man['tmin'], 'v', str(r), mode]
    p = subprocess.run(cmd, cwd=HERE, env=env, capture_output=True, text=True)
    line = [l for l in p.stdout.splitlines() if l.startswith('P3FOLD')]
    return line[-1] if line else None
def close(man, env, alarm, fdepth, box, r, p, log):
    f = shard_file(box, r, p)
    J = load(f)
    if J and J.get('n_leaves') == 0 and str(J.get('status', '')).startswith('PASS'):
        return True
    ff = frontier_file(box, r, p)
    F = load(ff)
    if F is None:
        res = call(man, env, alarm, box, r, pstr(p) if p else '-', f)
        log('%s r%d p%s %s' % (box, r, pstr(p), res if res else 'TIMEOUT'))
        if res is not None:
            J = load(f)
            return bool(J and J.get('n_leaves') == 0)
        res = call(man, env, alarm, box, r, 'F%d' % fdepth + ('@' + pstr(p) if p else ''), ff)
        log('%s r%d p%s frontier %s' % (box, r, pstr(p), res))
        F = load(ff)
        if F is None:
            return False
    if F.get('n_leaves') != 0:
        return False
    ok = True
    for q in F['frontier']:
        ok = close(man, env, alarm, fdepth, box, r, tuple(q), log) and ok
    return ok
if __name__ == '__main__':
    man = json.load(open(sys.argv[1]))
    alarm = int(sys.argv[2]) if len(sys.argv) > 2 else 1150
    fdepth = int(sys.argv[3]) if len(sys.argv) > 3 else 4
    os.makedirs(SH, exist_ok=True)
    env = dict(os.environ); env['PF_ADAPTIVE'] = '1' if man.get('adaptive') else '0'
    log = lambda m: print(m, flush=True)
    allok = True
    for box in man['boxes']:
        for r in man.get('roots', {}).get(box, range(nroots(box))):
            ok = close(man, env, alarm, fdepth, box, r, (), log)
            log('CLOSED %s r%d %s' % (box, r, ok))
            allok = allok and ok
    print('PF_RUN', 'ALL CLOSED' if allok else 'NOT ALL CLOSED', flush=True)
