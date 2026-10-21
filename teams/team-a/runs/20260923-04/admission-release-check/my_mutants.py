"""Non-author mutation check of test_verifier_v1.py, run UNDER python -O (and plain for my own
mutants).  Standard library only; no assert.  The 25 author mutants are read as DATA from
work/v1/mutants_v1.py (ast.literal_eval of the MUTANTS list; nothing imported); 15 verifier
mutants and 4 cross-checker mutants are my own.  Each verifier mutant is one exact substitution
(anchor must occur exactly once) in a copy of verify_rational_packing_v1.py, tested with
  python3 -O -B work/v1/test_verifier_v1.py --target MUTANT --tmpdir ... --summary-json ...
Cross-checker mutants need a whole copy of the release dir (the suite imports crosscheck_v1
from its own directory).  A mutant is CAUGHT iff the suite exits 1.
Usage: python3 -B my_mutants.py [--plain-too] [--only-mine] [--jobs N]
Output: logs/my_mutants.json and a table; last line MYMUTANTS caught X/Y (...)."""
import ast, json, shutil, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
HERE = Path(__file__).resolve().parent
V1 = HERE/'work'/'v1'
PY = '/opt/homebrew/bin/python3'
TMP = HERE/'tmp'/'mut'

MINE = [  # (name, old, new, expectation)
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
 ('X-sturm-signed-normalization', 'r = [x/abs(r[-1]) for x in r]', 'r = [x/r[-1] for x in r]', 'catch'),
 ('X-vertex-reflected', '(x+(a*c-b*s)/2, y+(a*s+b*c)/2)', '(x+(a*c+b*s)/2, y+(a*s+b*c)/2)', 'catch'),
 ('X-one-order-gap', 'gap = max(min(b)-max(a), min(a)-max(b))', 'gap = min(b)-max(a)', 'catch'),
 ('X-except-exit-1', '        except Exception:\n            pass\n        return 2',
  '        except Exception:\n            pass\n        return 1', 'catch'),
 ('X-fail-exits-0', "code = 0 if (out['geometry'] == 'PASS' and", 'code = 0 if (True and', 'catch'),
 ('X-overlap-tolerance-1e-40', 'if best[0] < 0:', 'if best[0] < -F(1, 10**40):', 'survive-expected (below test resolution 1e-30)'),
]
XC = [  # cross-checker mutants (applied to a copy of the whole release directory)
 ('XC-disagree-exit-0', "            code = 3", "            code = 0", 'catch'),
 ('XC-no-gap-compare', 'bad = [p for p in sorted(g1) if g1[p] != g2[p] or g1[p] is None or g1[p] < 0]', 'bad = []', 'catch'),
 ('XC-no-L-compare', '    if L1 != L2:', '    if False:', 'catch'),
 ('XC-no-feas-compare', '    if feas1 != feas2:', '    if False:', 'info (redundant checks may still catch)'),
]

def author_mutants():
    tree = ast.parse((V1/'mutants_v1.py').read_text())
    for node in tree.body:
        if isinstance(node, ast.Assign) and getattr(node.targets[0], 'id', '') == 'MUTANTS':
            return [(m[0], m[2], m[3], 'catch (author, sections %s)' % sorted(m[4])) for m in ast.literal_eval(node.value)]
    raise SystemExit('MUTANTS not found')

def suite(testfile, target, work, opt):
    summ = work/'summary.json'
    cmd = [PY] + (['-O'] if opt else []) + ['-B', str(testfile), '--target', str(target),
           '--tmpdir', str(work/'t'), '--summary-json', str(summ)]
    (work/'t').mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    r = subprocess.run(cmd, capture_output=True, timeout=3000)
    try:
        s = json.loads(summ.read_text())
    except Exception:
        s = {}
    failed = sorted({f[0] for f in s.get('failed', [])})
    return {'exit': r.returncode, 'failed_sections': failed, 'n_failed': len(s.get('failed', [])),
            'seconds': round(time.time()-t0, 1), 'last': r.stdout.decode(errors='replace').strip().splitlines()[-1:]}

def job(kind, k, name, old, new, expect, opt):
    work = TMP/('%s%02d_%s' % (kind, k, 'O' if opt else 'P'))
    if work.exists():
        shutil.rmtree(work)
    work.mkdir(parents=True)
    if kind == 'xc':
        rel = work/'rel'
        shutil.copytree(V1, rel)
        src = (rel/'crosscheck_v1.py').read_text()
        if src.count(old) != 1:
            return dict(name=name, error='anchor count %d' % src.count(old))
        (rel/'crosscheck_v1.py').write_text(src.replace(old, new, 1))
        res = suite(rel/'test_verifier_v1.py', rel/'verify_rational_packing_v1.py', work, opt)
    else:
        src = (V1/'verify_rational_packing_v1.py').read_text()
        if src.count(old) != 1:
            return dict(name=name, error='anchor count %d' % src.count(old))
        tgt = work/'verify_rational_packing_v1.py'
        tgt.write_text(src.replace(old, new, 1))
        res = suite(V1/'test_verifier_v1.py', tgt, work, opt)
    res.update(name=name, kind=kind, optimize=opt, expect=expect, caught=(res['exit'] == 1))
    shutil.rmtree(work, ignore_errors=True)
    return res

def main(argv):
    jobs = int(argv[argv.index('--jobs')+1]) if '--jobs' in argv else 1
    only_mine = '--only-mine' in argv
    plain_too = '--plain-too' in argv
    plan = []
    if not only_mine:
        plan += [('au', k, *m, True) for k, m in enumerate(author_mutants())]
    plan += [('my', k, *m, True) for k, m in enumerate(MINE)]
    plan += [('xc', k, *m, True) for k, m in enumerate(XC)]
    if plain_too:
        plan += [('my', k, *m, False) for k, m in enumerate(MINE)]
        plan += [('xc', k, *m, False) for k, m in enumerate(XC)]
    with ThreadPoolExecutor(max_workers=jobs) as ex:
        results = list(ex.map(lambda a: job(*a), plan))
    out = HERE/'logs'/('my_mutants%s.json' % ('_mine' if only_mine else ''))
    out.write_text(json.dumps(results, indent=1))
    for r in results:
        if 'error' in r:
            print('%-30s ERROR %s' % (r['name'], r['error'])); continue
        print('%-30s %-5s exit %s failed %-18s %-8s expect %s (%ss)' % (r['name'], '-O' if r['optimize'] else 'plain',
              r['exit'], ','.join(r['failed_sections']) or '-', 'CAUGHT' if r['caught'] else 'SURVIVED', r['expect'], r['seconds']))
    ok = [r for r in results if 'error' not in r]
    unexpected = [r['name'] + ('/-O' if r['optimize'] else '/plain') for r in ok
                  if (r['expect'].startswith('catch') and not r['caught'])]
    print('MYMUTANTS caught %d/%d (unexpected survivors: %s; errors: %d)' % (
        sum(r['caught'] for r in ok), len(results), unexpected or 'none', len(results)-len(ok)))
    return 0 if not unexpected and len(ok) == len(results) else 1

if __name__ == '__main__':
    sys.exit(main(sys.argv))
