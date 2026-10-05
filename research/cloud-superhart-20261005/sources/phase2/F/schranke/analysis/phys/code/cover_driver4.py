"""Greedy exact set cover of frame patterns by warm-started untied certificates.

For each uncovered pattern (in the given order) start run_untied_cert6.py (<= NPAR parallel);
warm-start rows: E1 fine probe + the rows of the most recently converged runs.  After an EXACT
PASS every pattern whose some D4 image has positive exact surplus in any *_ucert_pool.json is
marked covered.  Patterns whose LP does not exclude are recorded as 'failed'.
Usage: python3 cover_driver2.py NPAR f1,f2,... [max_corners] [min_corners]"""
import sys, os, json, time, subprocess, glob
from frame_patterns import patterns

NPAR = int(sys.argv[1]); FS = [int(v) for v in sys.argv[2].split(',')]
MAXC = int(sys.argv[3]) if len(sys.argv) > 3 else 4
MINC = int(sys.argv[4]) if len(sys.argv) > 4 else 0
STATE = 'cover4_state_%s.json' % '_'.join(map(str, FS))
env = dict(os.environ)
def key(p): return json.dumps([list(p[0]), list(p[1])])
EXCL = set(json.dumps(x) for x in json.loads(os.environ.get('EXCLUDE_PATTERNS', '[]')))
todo = [p for f in FS for p in patterns(f) if MINC <= len(p[0]) <= MAXC and key(p) not in EXCL]
st = json.load(open(STATE)) if os.path.exists(STATE) else dict(covered={}, failed={}, running={})
st['running'] = {}
def tagof(p):
    f = len(p[0]) + sum(p[1])
    return 'u%d_%s_%s' % (f, ''.join(p[0]) or 'none', ''.join(map(str, p[1])))
def save(): json.dump(st, open(STATE, 'w'), indent=1)
def apply_pool(poolfile):
    try:
        d = json.load(open(poolfile))
    except Exception:
        return
    for r in d['coverage']:
        p = (tuple(r['pattern'][0]), tuple(r['pattern'][1]))
        if r['excluded'] and key(p) not in st['covered']:
            st['covered'][key(p)] = dict(by=d['certificate'], surplus=r['surplus'], image=r['best_image'])
procs = {}
SKIP = set(os.environ.get('SKIP_TAGS', '').split(',')) - {''}
def rowlib():
    good = []
    for fn in sorted(glob.glob('u*_rows.pkl'), key=os.path.getmtime, reverse=True):
        log = 'log_cd4_%s.txt' % fn[:-9]
        if os.path.exists(log) and ' PASS ' in open(log).read():
            good.append(fn)
        if len(good) >= 2:
            break
    return ','.join(['probe_e1pattern_fine.pkl'] + good)
while True:
    for pf in glob.glob('u*_ucert_pool.json'):
        apply_pool(pf)
    for k, (proc, p, tag) in list(procs.items()):
        if proc.poll() is None:
            continue
        del procs[k]; st['running'].pop(key(p), None)
        log = open('log_cd4_%s.txt' % tag).read()
        if 'EXACT' in log and ' PASS ' in log:
            apply_pool(tag + '_ucert_pool.json')
            if key(p) not in st['covered']:
                st['covered'][key(p)] = dict(by=tag + '_ucert.json', surplus=None, image=None, note='own certificate')
        elif key(p) not in st['covered']:
            st['failed'][key(p)] = log.strip().splitlines()[-1][:200] if log.strip() else 'no output'
        save()
    try:
        SKIP2 = set(x.strip() for x in open('skip_tags.txt').read().split()) | SKIP
    except Exception:
        SKIP2 = SKIP
    pending = [p for p in todo if key(p) not in st['covered'] and key(p) not in st['failed'] and key(p) not in st['running'] and tagof(p) not in SKIP2]
    if not pending and not procs:
        break
    while pending and len(procs) < NPAR:
        p = pending.pop(0)
        f = len(p[0]) + sum(p[1]); tag = tagof(p)
        cs = ','.join(p[0]) if p[0] else '-'
        e2 = dict(env)
        libs = sorted(glob.glob('u*_rows.pkl') + glob.glob('t*/u*_rows.pkl'), key=os.path.getmtime, reverse=True)[:24]
        e2['ROWLIB'] = ','.join(libs + ['probe_e1pattern_fine.pkl']); e2['ROWACTIVE'] = '1'; e2['ROWD4'] = '1'
        cmd = [sys.executable, '-u', 'run_untied_cert6.py', str(f), cs, ','.join(map(str, p[1]))]
        proc = subprocess.Popen(cmd, stdout=open('log_cd4_%s.txt' % tag, 'w'), stderr=subprocess.STDOUT, env=e2)
        procs[tag] = (proc, p, tag); st['running'][key(p)] = tag; save()
    time.sleep(20)
save()
print('DONE covered', len([p for p in todo if key(p) in st['covered']]), 'of', len(todo), 'failed', len(st['failed']))
