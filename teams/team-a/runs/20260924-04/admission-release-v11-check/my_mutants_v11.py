"""Non-author mutation check of release v1.1's test_verifier_v1.py (run 20260924-04, admission-release-v11-check).

Standard library only; no assert statements.  Everything runs on copies in work/ (work/v11 = release
v1.1, work/v1 = release v1; both verified against their SHA256SUMS by replay.sh).

Mutant families (a mutant is CAUGHT iff the suite exits 1):
  AU  the author's 26 mutants of mutants_v1.py, read as DATA (ast.literal_eval of MUTANTS; nothing
      imported), run against the v1.1 suite under -O (as the prior check did) -- -O is used ONLY as the
      invariance test, never for a verdict.
  PC  the prior non-author check's 20 verifier mutants (restated here as data), v1.1 suite, plain.
  NG  MY numerator/denominator-length-guard mutants (off by one in each direction, dropped, swapped),
      run against BOTH the v1 suite and the v1.1 suite, plain and -O.
  R2  MY parser mutants of admit_indep_R2.py, applied to a copy of the whole v1.1 directory; run twice:
      'pinned' (the suite's sha256 pins untouched: any byte change must be caught) and 'repinned'
      (INPUT_SHA256 and crosscheck PINNED_SHA256 rewritten to the mutant's hash in the copy, so ONLY the
      behavioural S7 argv checks can catch it).
Usage: /opt/homebrew/bin/python3 -B my_mutants_v11.py [--jobs 2] [--only-r2]
Pinned R2 mutants count as CAUGHT when the suite refuses to run (exit 2, 'HARNESS ERROR: release input
admit_indep_R2.py ...'): the suite's documented pin precondition.  (First run of this driver used
exit == 1 for pinned mutants too; that was my criterion error, corrected here.)
Output: logs/my_mutants_v11.json and a table; last line MYMUTANTS11 ... OK|FAIL.
"""
import ast
import hashlib
import json
import shutil
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
V11 = HERE/'work'/'v11'
V1 = HERE/'work'/'v1'
PY = '/opt/homebrew/bin/python3'
TMP = HERE/'tmp'/'mut11'

GUARD = 'if len(num) > MAX_DIGITS or (den is not None and len(den) > MAX_DIGITS):'
NG = [  # (name, new guard line, expectation for v1 suite, expectation for v1.1 suite)
    ('NG-num-plus1', 'if len(num) > MAX_DIGITS + 1 or (den is not None and len(den) > MAX_DIGITS):', 'survive', 'catch'),
    ('NG-num-plus2', 'if len(num) > MAX_DIGITS + 2 or (den is not None and len(den) > MAX_DIGITS):', 'survive', 'catch'),
    ('NG-num-minus1', 'if len(num) >= MAX_DIGITS or (den is not None and len(den) > MAX_DIGITS):', 'catch', 'catch'),
    ('NG-num-dropped', 'if (den is not None and len(den) > MAX_DIGITS):', 'survive', 'catch'),
    ('NG-num-only-with-den', 'if (den is not None and len(num) > MAX_DIGITS) or (den is not None and len(den) > MAX_DIGITS):',
     'survive', 'catch'),
    ('NG-num-only-without-den', 'if (den is None and len(num) > MAX_DIGITS) or (den is not None and len(den) > MAX_DIGITS):',
     'survive', 'catch'),
    ('NG-den-plus1', 'if len(num) > MAX_DIGITS or (den is not None and len(den) > MAX_DIGITS + 1):', 'catch', 'catch'),
    ('NG-den-minus1', 'if len(num) > MAX_DIGITS or (den is not None and len(den) >= MAX_DIGITS):', 'catch', 'catch'),
]

PC = [  # the prior non-author check's own verifier mutants (teams/team-a/runs/20260923-04/admission-release-check/my_mutants.py)
    ('X-bom-accepted', "text = raw.decode('utf-8')", "text = raw.decode('utf-8-sig')", 'catch'),
    ('X-utf8-replace', "text = raw.decode('utf-8')", "text = raw.decode('utf-8', 'replace')", 'catch'),
    ('X-plus-sign', "NUMERAL = re.compile(r'(-?)", "NUMERAL = re.compile(r'([-+]?)", 'catch'),
    ('X-match-not-fullmatch', 'm = NUMERAL.fullmatch(value)', 'm = NUMERAL.match(value)', 'catch'),
    ('X-bool-accepted', 'if type(value) is int:', 'if isinstance(value, int):', 'catch'),
    ('X-sign-dropped', 'return F(-n if sign else n, d)', 'return F(n, d)', 'catch'),
    ('X-leading-zero-den', "(?:/([1-9][0-9]*))?', re.ASCII)", "(?:/([0-9]+))?', re.ASCII)", 'catch'),
    ('X-int-bound-off-by-one', 'if abs(value) >= INT_BOUND:', 'if abs(value) > INT_BOUND:', 'catch'),
    ('X-num-len-off-by-one', 'if len(num) > MAX_DIGITS or', 'if len(num) > MAX_DIGITS + 1 or', 'catch'),
    ('X-max-digits-3999', 'MAX_DIGITS = 4000', 'MAX_DIGITS = 3999', 'catch'),
    ('X-dup-only-L', 'if len(set(names)) != len(names):', "if names.count('L') > 1:", 'catch'),
    ('X-norm-weakened', 'if q[2]*q[2] + q[3]*q[3] != 1:', 'if q[2]*q[2] + q[3]*q[3] > 1:', 'catch'),
    ('X-drop-top-wall', 'margins = (x, y, L-x, L-y)', 'margins = (x, y, L-x, L)', 'catch'),
    ('X-skip-adjacent-pairs', 'for j in range(i+1, 17):', 'for j in range(i+2, 17):', 'catch'),
    ('X-sturm-signed-normalization', 'r = [x/abs(r[-1]) for x in r]', 'r = [x/r[-1] for x in r]',
     'survive (PROVED equivalent on the pinned U by the prior check; out of v1.1 scope)'),
    ('X-vertex-reflected', '(x+(a*c-b*s)/2, y+(a*s+b*c)/2)', '(x+(a*c+b*s)/2, y+(a*s+b*c)/2)', 'catch'),
    ('X-one-order-gap', 'gap = max(min(b)-max(a), min(a)-max(b))', 'gap = min(b)-max(a)', 'catch'),
    ('X-except-exit-1', '        except Exception:\n            pass\n        return 2',
     '        except Exception:\n            pass\n        return 1', 'catch'),
    ('X-fail-exits-0', "code = 0 if (out['geometry'] == 'PASS' and", 'code = 0 if (True and', 'catch'),
    ('X-overlap-tolerance-1e-40', 'if best[0] < 0:', 'if best[0] < -F(1, 10**40):', 'catch (S2 overlap ~1e-1241)'),
]

R2LINE = ('ap = argparse.ArgumentParser(description="Independent exact admission checker (17 unit squares).", '
          'add_help=False, allow_abbrev=False)')
R2P = 'ap = argparse.ArgumentParser(description="Independent exact admission checker (17 unit squares).", '
R2M = [  # (name, replacement line, expectation when re-pinned; every pinned run must be caught)
    ('R2-revert-to-v1', 'ap = argparse.ArgumentParser(description="Independent exact admission checker (17 unit squares).")', True),
    ('R2-help-back', R2P + 'add_help=True, allow_abbrev=False)', True),
    ('R2-abbrev-back', R2P + 'add_help=False, allow_abbrev=True)', True),
    ('R2-no-exit-on-error', R2P + 'add_help=False, allow_abbrev=False, exit_on_error=False)', True),
    ('R2-fromfile-dash', R2P + "add_help=False, allow_abbrev=False, fromfile_prefix_chars='-')", True),
    ('R2-prefix-plus', R2P + "add_help=False, allow_abbrev=False, prefix_chars='-+')", False),
]


def author_mutants():
    tree = ast.parse((V11/'mutants_v1.py').read_text())
    for node in tree.body:
        if isinstance(node, ast.Assign) and getattr(node.targets[0], 'id', '') == 'MUTANTS':
            return [(m[0], m[2], m[3], 'catch (author, designated %s)' % sorted(m[4]), sorted(m[4]))
                    for m in ast.literal_eval(node.value)]
    raise SystemExit('MUTANTS not found')


def sha(b):
    return hashlib.sha256(b).hexdigest()


def suite(testfile, target, work, opt):
    summ = work/'summary.json'
    (work/'t').mkdir(parents=True, exist_ok=True)
    cmd = [PY] + (['-O'] if opt else []) + ['-B', str(testfile), '--tmpdir', str(work/'t'), '--summary-json', str(summ)]
    if target is not None:
        cmd += ['--target', str(target)]
    t0 = time.time()
    r = subprocess.run(cmd, capture_output=True, timeout=3000)
    try:
        s = json.loads(summ.read_text())
    except Exception:
        s = {}
    failed = s.get('failed', [])
    return {'exit': r.returncode, 'failed_sections': sorted({f[0] for f in failed}),
            'failed_labels': [f[0] + ': ' + str(f[1])[:110] for f in failed][:40], 'n_failed': len(failed),
            'seconds': round(time.time()-t0, 1),
            'last': (r.stdout.decode(errors='replace').strip().splitlines() or [''])[-1][:160]}


def verifier_job(tag, name, old, new, expect, suite_dir, opt, designated=None):
    work = TMP/tag
    shutil.rmtree(work, ignore_errors=True)
    work.mkdir(parents=True)
    src = (suite_dir/'verify_rational_packing_v1.py').read_text()
    if src.count(old) != 1:
        return dict(name=name, tag=tag, error='anchor count %d' % src.count(old))
    tgt = work/'verify_rational_packing_v1.py'
    tgt.write_text(src.replace(old, new, 1))
    res = suite(suite_dir/'test_verifier_v1.py', tgt, work, opt)
    res.update(name=name, tag=tag, suite='v1' if suite_dir == V1 else 'v1.1', optimize=opt, expect=expect,
               caught=(res['exit'] == 1))
    if designated is not None:
        res['in_designated'] = bool(set(designated) & set(res['failed_sections']))
    shutil.rmtree(work, ignore_errors=True)
    return res


def r2_job(tag, name, newline, expect_repinned, repin):
    work = TMP/tag
    shutil.rmtree(work, ignore_errors=True)
    work.mkdir(parents=True)
    rel = work/'rel'
    shutil.copytree(V11, rel)
    r2 = rel/'admit_indep_R2.py'
    src = r2.read_text()
    if src.count(R2LINE) != 1:
        return dict(name=name, tag=tag, error='R2 anchor count %d' % src.count(R2LINE))
    r2.write_text(src.replace(R2LINE, newline, 1))
    new_sha = sha(r2.read_bytes())
    old_sha = '43f9fa9c1c2654c016c9674c3224a3c41efa28296f3488d731f5446b8ebd589e'
    if repin:
        for f in ('test_verifier_v1.py', 'crosscheck_v1.py'):
            t = (rel/f).read_text()
            # the live pin appears once as a quoted value; the old v1 hash in comments differs
            if t.count("'%s'" % old_sha) != 1:
                return dict(name=name, tag=tag, error='pin anchor count in %s' % f)
            (rel/f).write_text(t.replace("'%s'" % old_sha, "'%s'" % new_sha, 1))
    res = suite(rel/'test_verifier_v1.py', None, work, False)
    argv_failed = [x for x in res['failed_labels'] if 'admit_indep_R2' in x]
    res.update(name=name, tag=tag, mode='repinned' if repin else 'pinned', mutant_sha256=new_sha,
               # pinned: the suite must REFUSE to run (exit 2, HARNESS ERROR naming the R2 pin), never pass;
               # re-pinned: a behavioural check must fail (exit 1)
               caught=((res['exit'] == 2 and 'release input admit_indep_R2.py' in res['last']) if not repin
                       else res['exit'] == 1),
               argv_failed=argv_failed,
               expect_caught=(expect_repinned if repin else True))
    shutil.rmtree(work, ignore_errors=True)
    return res


def main(argv):
    jobs = int(argv[argv.index('--jobs')+1]) if '--jobs' in argv else 2
    plan = []
    only_r2 = '--only-r2' in argv
    for k, (name, old, new, expect, des) in ([] if only_r2 else enumerate(author_mutants())):
        plan.append((verifier_job, ('au%02dO' % k, name, old, new, expect, V11, True, des)))
    for k, (name, old, new, expect) in ([] if only_r2 else enumerate(PC)):
        plan.append((verifier_job, ('pc%02dP' % k, name, old, new, expect, V11, False)))
    for k, (name, new, e1, e11) in ([] if only_r2 else enumerate(NG)):
        for opt in (False, True):
            o = 'O' if opt else 'P'
            plan.append((verifier_job, ('ng%02d_v1_%s' % (k, o), name, GUARD, new, e1, V1, opt)))
            plan.append((verifier_job, ('ng%02d_v11_%s' % (k, o), name, GUARD, new, e11, V11, opt)))
    for k, (name, line, exp) in enumerate(R2M):
        for repin in (False, True):
            plan.append((r2_job, ('r2%02d_%s' % (k, 'R' if repin else 'P'), name, line, exp, repin)))
    with ThreadPoolExecutor(max_workers=jobs) as ex:
        results = list(ex.map(lambda a: a[0](*a[1]), plan))
    (HERE/'logs'/('my_mutants_v11%s.json' % ('_r2' if only_r2 else ''))).write_text(json.dumps(results, indent=1))
    bad = []
    for r in results:
        if 'error' in r:
            print('%-28s %-10s ERROR %s' % (r['name'], r['tag'], r['error']))
            bad.append(r['tag'])
            continue
        if r['tag'].startswith('r2'):
            ok = r['caught'] == r['expect_caught']
            print('%-24s %-9s exit %s R2 checks failed %d, sections %s%s -> %s (expected %s)%s' % (
                r['name'], r['mode'], r['exit'], len(r['argv_failed']), ','.join(r['failed_sections']) or '-',
                (' [' + r['last'][:60] + ']') if r['mode'] == 'pinned' else '',
                'CAUGHT' if r['caught'] else 'SURVIVED', 'catch' if r['expect_caught'] else 'survive (info)',
                '' if ok else '  <-- UNEXPECTED'))
            if not ok:
                bad.append(r['tag'])
            continue
        exp_catch = r['expect'].startswith('catch')
        ok = (r['caught'] == exp_catch) and r.get('in_designated', True) is not False
        print('%-30s %-5s %-3s exit %s failed %-14s %-8s expect %s%s' % (
            r['name'], r['suite'], '-O' if r['optimize'] else 'pl', r['exit'], ','.join(r['failed_sections']) or '-',
            'CAUGHT' if r['caught'] else 'SURVIVED', r['expect'][:40], '' if ok else '  <-- UNEXPECTED'))
        if not ok:
            bad.append(r['tag'])
    print('MYMUTANTS11 runs %d, unexpected %s -> %s' % (len(results), bad or 'none', 'OK' if not bad else 'FAIL'))
    return 0 if not bad else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv))
