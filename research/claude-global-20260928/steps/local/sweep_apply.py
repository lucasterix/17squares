"""sweep_apply.py SWEEPDIR [--dry]: read head_eval results of sweep_heads.sh; a head whose evaluation (after a possible
quadrant reduction) ends in a leaf status closes with the current code -> prune it (topmost only) so the run re-evaluates
it.  The caller must stop the run before and restart it afterwards.  Appends a line per head to sweep_log.jsonl."""
import sys, os, json, glob, subprocess, time
LEAF = {'excluded_lp', 'excluded_lib', 'empty', 'thm_MT23', 'thm_TT14', 'thm_FT4'}
here = os.path.dirname(os.path.abspath(__file__))
sd, dry = sys.argv[1], '--dry' in sys.argv
close, info = [], []
for f in sorted(glob.glob(os.path.join(sd, 'tbnb_f*_c*_r*.log'))):
    b = os.path.basename(f)[:-4]; fam = '_'.join(b.split('_')[:3]); head = b[len(fam) + 1:]
    rs = [json.loads(l.split(' ', 1)[1]) for l in open(f) if l.startswith('HEAD_RESULT ')]
    last = rs[-1] if rs else None
    ok = bool(last) and last['status'] in LEAF
    info.append(dict(t=time.time(), fam=fam, head=head, closes=ok, status=last and last['status'],
                     M=last and last.get('M'), need=last and last.get('need'), secs=sum(r.get('secs', 0) for r in rs)))
    print('%-11s %-40s %s' % (fam, head, 'CLOSES' if ok else ('open: %s' % (last and last['status']) if last else 'no result')))
    if ok:
        close.append((fam, head))
top = [(f, h) for f, h in close if not any(f == f2 and h.startswith(h2 + '.') for f2, h2 in close)]
with open(os.path.join(here, "sweep_log.jsonl") if not dry else os.devnull, "a") as lg:
    for i in info:
        lg.write(json.dumps(i) + '\n')
for fam, h in top:
    evs = os.path.join(here, fam, 'events.jsonl')
    if not any(('"id": "%s"' % h) in l for l in open(evs)):
        print('skip (gone)', fam, h); continue
    print(('would prune' if dry else 'prune'), fam, h)
    if not dry:
        subprocess.run([sys.executable, os.path.join(here, 'prune_subtree.py'), os.path.join(here, fam), h], check=True)
        time.sleep(1)
