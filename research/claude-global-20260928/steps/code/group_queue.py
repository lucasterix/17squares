"""Run group LPs (run_group_cert.py) for a list of (f, corner set) groups, NPAR at a time.

Before a group starts, its pattern list is recomputed: canonical patterns of frame count f with
that corner set that are not covered yet by any exact pool (u*_ucert_pool.json) or tied verify
file (coverage re-checked independently by verify_coverage.py at the end anyway).  Groups whose
patterns are all covered are skipped.  The HARD patterns of every finished group are collected
in group_queue_state.json for single-pattern runs.
Usage: KEEP=... python3 group_queue.py NPAR MAXHEAVY f:corners [f:corners ...]
       (corners: '-' for none, else e.g. BL or BL,BR)"""
import sys, os, json, time, glob, subprocess
from frame_patterns import patterns

NPAR = int(sys.argv[1]); MAXHEAVY = int(sys.argv[2])
jobs = []
for a in sys.argv[3:]:
    f, cs = a.split(':')
    jobs.append((int(f), tuple(sorted(c for c in cs.split(',') if c and c != '-'))))
STATE = 'group_queue_state.json'
st = json.load(open(STATE)) if os.path.exists(STATE) else dict(done={}, hard=[], skipped=[])
E1 = (('BL', 'BR', 'TL', 'TR'), (1, 2, 2, 2))
HEAVY = ('run_untied_cert6', 'exact_pool', 'run_classprofile2', 'bnb2.py', 'probe_classes', 'run_group_cert', 'verify_untied.js')


def covered_set():
    cov = set()
    for fn in glob.glob('u*_ucert_pool.json'):
        try:
            d = json.load(open(fn))
        except Exception:
            continue
        for c in d['coverage']:
            if c['excluded']:
                cov.add((tuple(c['pattern'][0]), tuple(c['pattern'][1])))
    return cov


def tied_covered(p):
    """tied profile certificates of f=5 (corner split) and f<=4 (aggregate)"""
    f = len(p[0]) + sum(p[1])
    if f <= 4:
        return os.path.exists('iv_fa4_verify.json') and json.load(open('iv_fa4_verify.json'))['status'] == 'PASS'
    if f == 5:
        fn = 'iv_f5_c%d_verify.json' % len(p[0])
        return os.path.exists(fn) and json.load(open(fn))['status'] == 'PASS'
    return False


def nheavy():
    out = subprocess.run(['ps', '-eo', 'args'], capture_output=True, text=True).stdout.splitlines()
    return sum(1 for l in out if any(h in l for h in HEAVY) and 'timeout' not in l and 'start_when' not in l
               and 'group_queue' not in l and not l.startswith('/bin/bash') and not l.startswith('bash'))


def save():
    json.dump(st, open(STATE, 'w'), indent=1)


procs = {}
pending = [j for j in jobs if '%d:%s' % (j[0], ','.join(j[1])) not in st['done']]
while pending or procs:
    for tag, (proc, key) in list(procs.items()):
        if proc.poll() is None:
            continue
        del procs[tag]
        try:
            r = json.load(open(tag + '_group_result.json'))
        except Exception as e:
            r = dict(status='error', err=repr(e)[:200])
        st['done'][key] = dict(tag=tag, status=r.get('status'), active=len(r.get('active', [])), hard=r.get('hard', []),
                               exact_active_pass=r.get('exact_active_pass'), exact_total_covered=r.get('exact_total_covered'))
        for h in r.get('hard', []):
            if h not in st['hard']:
                st['hard'].append(h)
        save()
        print(time.strftime('%H:%M'), 'DONE', tag, st['done'][key], flush=True)
    while pending and len(procs) < NPAR and nheavy() < MAXHEAVY:
        f, cs = pending.pop(0)
        key = '%d:%s' % (f, ','.join(cs))
        cov = covered_set()
        pats = [p for p in patterns(f) if p[0] == cs and p not in cov and p != E1 and not tied_covered(p)]
        if not pats:
            st['done'][key] = dict(tag=None, status='all covered before start'); save()
            print(time.strftime('%H:%M'), 'SKIP', key, 'all covered', flush=True)
            continue
        tag = 'ug%d_%s' % (f, ''.join(cs) or 'none')
        json.dump(dict(patterns=[[list(p[0]), list(p[1])] for p in pats]), open('grp_%s.json' % tag, 'w'))
        env = dict(os.environ)
        libs = sorted(glob.glob('u*_rows.pkl'), key=os.path.getmtime, reverse=True)[:12]
        env['ROWLIB'] = ','.join(libs + ['probe_e1pattern_fine.pkl'])
        proc = subprocess.Popen([sys.executable, '-u', 'run_group_cert.py', tag, 'grp_%s.json' % tag],
                                stdout=open('log_%s.txt' % tag, 'w'), stderr=subprocess.STDOUT, env=env)
        procs[tag] = (proc, key)
        print(time.strftime('%H:%M'), 'START', tag, len(pats), 'patterns', flush=True)
    time.sleep(30)
print('QUEUE DONE', flush=True)
