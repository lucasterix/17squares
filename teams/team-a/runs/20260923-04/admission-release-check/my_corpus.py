"""Non-author corpus regression (admission-release-check). Standard library only, no assert.
For each of the 75 admission-audit control files (run 20260923-03) and both modes, run
 - the frozen prototype 00050cf (staged with its frozen reference_U.json; FOR INFORMATION),
 - release v1 (the copy in work/v1, sha256-checked),
 - crosscheck_v1.py (copy in work/v1),
and compare: v1 exit vs EXPECTED 'mine'; v1 vs prototype exit (differences listed);
v1 output must be a superset of the prototype output on every prototype key when both
give a verdict; crosscheck must be AGREE/BOTH_REJECTED with the v1 exit code.
Usage: python3 -B my_corpus.py  (from this directory). Last line: MYCORPUS OK / MYCORPUS PROBLEMS n"""
import json, subprocess, sys, hashlib
from pathlib import Path
HERE = Path(__file__).resolve().parent
CORPUS = HERE.parents[1]/'20260923-03'/'admission-audit'/'controls'
V1 = HERE/'work'/'v1'
PROTO = HERE/'tmp'/'proto_stage'
PY = '/opt/homebrew/bin/python3'
PIN = '122cff2643508dd89d6828127a3cff547d3228ad7dfc003c37735b2eaaa89168'

def run(prog, path, flag):
    cmd = [PY, '-I', '-B', str(prog)] + (['--require-improvement'] if flag else []) + ['--', str(path)]
    r = subprocess.run(cmd, capture_output=True, timeout=1800)
    try:
        out = json.loads(r.stdout)
    except Exception:
        out = None
    return r.returncode, out if isinstance(out, dict) else None

def main():
    if hashlib.sha256((V1/'verify_rational_packing_v1.py').read_bytes()).hexdigest() != PIN:
        print('v1 copy hash mismatch'); return 2
    PROTO.mkdir(parents=True, exist_ok=True)
    (PROTO/'verify_rational_packing.py').write_bytes((HERE/'proto'/'verify_rational_packing.py').read_bytes())
    (PROTO/'reference_U.json').write_bytes((HERE/'proto'/'reference_U.json').read_bytes())
    exp = json.loads((CORPUS/'EXPECTED.json').read_text())
    probs, diffs, rows = [], [], []
    for name in sorted(exp):
        for flag in (False, True):
            want = exp[name]['mine_require_improvement' if flag else 'mine']
            c1, o1 = run(V1/'verify_rational_packing_v1.py', CORPUS/name, flag)
            c0, o0 = run(PROTO/'verify_rational_packing.py', CORPUS/name, flag)
            cx, ox = run(V1/'crosscheck_v1.py', CORPUS/name, flag)
            rows.append((name, flag, c0, c1, cx, (ox or {}).get('crosscheck')))
            if c1 != want:
                probs.append('%s flag=%s v1 %s expected %s' % (name, flag, c1, want))
            if c1 != c0:
                diffs.append('%s flag=%s proto %s -> v1 %s' % (name, flag, c0, c1))
            if c1 in (0, 1) and c0 in (0, 1) and o0 and o1:
                for k, v in o0.items():
                    if o1.get(k) != v:
                        probs.append('%s flag=%s key %s differs proto/v1' % (name, flag, k))
            if c1 not in (0, 1, 2):
                probs.append('%s flag=%s v1 exit %s' % (name, flag, c1))
            st = (ox or {}).get('crosscheck')
            if not ((st == 'AGREE' and cx == c1 and c1 in (0, 1)) or (st == 'BOTH_REJECTED' and cx == 2 and c1 == 2)):
                probs.append('%s flag=%s crosscheck %s %s (v1 %s)' % (name, flag, cx, st, c1))
    (HERE/'logs'/'my_corpus_rows.json').write_text(json.dumps(rows))
    print('runs:', len(rows), '| v1 exit histogram:', {c: sum(r[3] == c for r in rows) for c in (0, 1, 2)})
    print('prototype->v1 exit differences (%d):' % len(diffs)); [print('  ' + d) for d in diffs]
    print('crosscheck statuses:', {s: sum(r[5] == s for r in rows) for s in set(r[5] for r in rows)})
    [print('PROBLEM ' + p) for p in probs]
    print('MYCORPUS OK' if not probs else 'MYCORPUS PROBLEMS %d' % len(probs))
    return 0 if not probs else 1

if __name__ == '__main__':
    sys.exit(main())
