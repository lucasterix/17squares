"""Greedy exact set cover of frame patterns by untied certificates.

For each uncovered pattern (in the given order) start run_untied_cert3.py (<= NPAR parallel);
after an EXACT PASS run exact_pool.py on the new certificate and mark every pattern whose
some D4 image has positive exact surplus as covered.  Patterns whose LP does not exclude are
recorded as 'failed' (need refinement).  State in cover_state.json (resumable).
Usage: python3 cover_driver.py NPAR f1,f2,... [max_corners]"""
import sys, os, json, time, subprocess, glob
from frame_patterns import patterns, d4_images, WALLS

NPAR = int(sys.argv[1]); FS = [int(v) for v in sys.argv[2].split(',')]
MAXC = int(sys.argv[3]) if len(sys.argv) > 3 else 4
STATE = 'cover_state_%s.json' % '_'.join(map(str, FS))
env = dict(os.environ)
def key(p): return json.dumps([list(p[0]), list(p[1])])
EXCL = set(json.dumps(x) for x in json.loads(os.environ.get('EXCLUDE_PATTERNS', '[]')))
todo = [p for f in FS for p in patterns(f) if len(p[0]) <= MAXC and key(p) not in EXCL]
st = json.load(open(STATE)) if os.path.exists(STATE) else dict(covered={}, failed={}, running={})
def tagof(p):
    f = len(p[0]) + sum(p[1])
    return 'u%d_%s_%s' % (f, ''.join(p[0]) or 'none', ''.join(map(str, p[1])))
def save(): json.dump(st, open(STATE, 'w'), indent=1)
def apply_pool(poolfile):
    d = json.load(open(poolfile))
    for r in d['coverage']:
        p = (tuple(r['pattern'][0]), tuple(r['pattern'][1]))
        if r['excluded'] and key(p) not in st['covered']:
            st['covered'][key(p)] = dict(by=d['certificate'], surplus=r['surplus'], image=r['best_image'])
# absorb existing pools
for pf in glob.glob('u*_ucert_pool.json'):
    apply_pool(pf)
procs = {}
SKIP = set(os.environ.get('SKIP_TAGS', '').split(',')) - {''}
while True:
    for pf in glob.glob('u*_ucert_pool.json'):
        apply_pool(pf)
    # collect finished
    for k, (proc, p, tag) in list(procs.items()):
        if proc.poll() is None:
            continue
        del procs[k]; st['running'].pop(key(p), None)
        log = open('log_cd_%s.txt' % tag).read()
        if 'EXACT' in log and ' PASS ' in log:
            cert = tag + '_ucert.json'
            if not os.path.exists(tag + '_ucert_pool.json'):
                r = subprocess.run([sys.executable, 'exact_pool.py', cert], env=env, capture_output=True, text=True)
                open('log_cdpool_%s.txt' % tag, 'w').write(r.stdout + r.stderr[-3000:])
            apply_pool(tag + '_ucert_pool.json')
            if key(p) not in st['covered']:
                st['covered'][key(p)] = dict(by=cert, surplus=None, image=None, note='own certificate')
        else:
            st['failed'][key(p)] = log.strip().splitlines()[-1][:200] if log.strip() else 'no output'
        save()
    # start new
    pending = [p for p in todo if key(p) not in st['covered'] and key(p) not in st['failed'] and key(p) not in st['running'] and tagof(p) not in SKIP]
    if not pending and not procs:
        if SKIP and any(key(p) not in st['covered'] for p in todo if tagof(p) in SKIP):
            time.sleep(30); continue
        break
    while pending and len(procs) < NPAR:
        p = pending.pop(0)
        f = len(p[0]) + sum(p[1]); tag = tagof(p)
        cs = ','.join(p[0]) if p[0] else '-'
        cmd = [sys.executable, '-u', 'run_untied_cert4.py', str(f), cs, ','.join(map(str, p[1]))]
        proc = subprocess.Popen(cmd, stdout=open('log_cd_%s.txt' % tag, 'w'), stderr=subprocess.STDOUT, env=env)
        procs[tag] = (proc, p, tag); st['running'][key(p)] = tag; save()
    time.sleep(20)
print('DONE covered', len(st['covered']), 'failed', len(st['failed']))
