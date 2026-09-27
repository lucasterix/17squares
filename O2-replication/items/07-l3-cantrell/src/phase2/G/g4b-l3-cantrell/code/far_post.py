"""Post-processing of a FAR-FAMILY run (attempt 3): filter the status-ok roots (checker range), run the second checker in
--partial mode, compute the uncovered ('hard') cells with their FLOAT margins, write runs/far_family_<tag>.json.
usage: far_post.py arch|l3   (negative controls: code/nc_far2.py, run separately)"""
import sys, json, hashlib, subprocess, time
sys.path.insert(0, '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g4b-l3-cantrell/code')
import numpy as np
from closed import H_C2, H_L3
DIR = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g4b-l3-cantrell'
U = 4.675530093604551
tag = sys.argv[1]
if tag == 'arch':
    raw, ok, chk, f, tri = DIR + '/cert/arch_far_family.jsonl', DIR + '/cert/arch_far_family_ok.jsonl', DIR + '/checker/check_arch_far', H_C2, True
elif tag == 'l3':
    raw, ok, chk, f, tri = DIR + '/cert/l3_far_family.jsonl', DIR + '/cert/l3_far_family_ok.jsonl', DIR + '/checker/check_l3_far_1080', H_L3, False
elif tag == 'archbf':   # bisector engine, arch valley pairs
    raw, ok, chk, f, tri = DIR + '/cert/archbf_far_family.jsonl', DIR + '/cert/archbf_far_family_ok.jsonl', DIR + '/checker/check_arch_bf_far', H_C2, True
else:   # l3bf: bisector engine far family
    raw, ok, chk, f, tri = DIR + '/cert/l3bf_far_family.jsonl', DIR + '/cert/l3bf_far_family_ok.jsonl', DIR + '/checker/check_l3_bf_far', H_L3, False
keep, cells, stat, nodes, cpu = [], set(), {}, 0, 0.0
for line in open(raw):
    try:
        d = json.loads(line)
    except Exception:
        continue            # a truncated last line (deadline kill) is ignored
    i, j = (d['i'], d['j']) if tag in ('arch', 'archbf') else (d['k'], d['l'])
    stat[d['status']] = stat.get(d['status'], 0) + 1
    nodes += d['stats']['nodes']; cpu += d['stats'].get('cpu_s', 0.0)
    inr = 0 <= i < 70 and 0 <= j < 70 and (j >= i if tri else True)
    if d['status'] == 'ok' and inr and (i, j) not in cells:
        keep.append(json.dumps(d) + '\n'); cells.add((i, j))
open(ok, 'w').writelines(keep)
sha = hashlib.sha256(open(ok, 'rb').read()).hexdigest()
t0 = time.time()
p = subprocess.run(['/usr/bin/time', '-p', chk, '--partial', ok], capture_output=True, text=True)
line = [l for l in p.stdout.splitlines() if 'node-certificates' in l]
ctime = [l for l in p.stderr.splitlines() if l.startswith('user')]
sub = np.linspace(0, 1, 9)
allc = [(i, j) for i in range(70) for j in range(i if tri else 0, 70)]
hard = [c for c in allc if c not in cells]
hm = [(min(f(10 + c[0] + x, 10 + c[1] + y) for x in sub for y in sub) - U, c) for c in hard]
out = dict(tag=tag, roots_in_raw=sum(stat.values()), status_counts=stat, primary_nodes=nodes, primary_cpu_s=round(cpu, 1),
           certified=len(cells), cert_ok_file=ok, cert_ok_sha256=sha, checker=chk, checker_rc=p.returncode,
           checker_line=line[-1] if line else p.stdout[-300:] + p.stderr[-300:], checker_user_s=ctime[-1] if ctime else None,
           cells_total=len(allc), hard_count=len(hard), hard_max_margin=max(m for m, _ in hm) if hm else None,
           hard_bbox=([10 + min(c[0] for c in hard), 11 + max(c[0] for c in hard), 10 + min(c[1] for c in hard), 11 + max(c[1] for c in hard)] if hard else None),
           hard_cells=sorted([[c[0], c[1], round(m, 6)] for m, c in hm]))
json.dump(out, open(DIR + '/runs/far_family_%s.json' % tag, 'w'), indent=1)
print({k: v for k, v in out.items() if k != 'hard_cells'})
