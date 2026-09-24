"""Mutation check of the release test suite: every mutant must be caught in a designated section.

Team A admission release v1.1 (26 mutants; v1 had 25, v1.1 adds A7c-num-len-off-by-one).
Each mutant is verify_rational_packing_v1.py with ONE exact text
substitution (the anchor must occur exactly once), undoing one A7-A9 repair or breaking the
geometry or the comparator. test_verifier_v1.py is run on each mutant (--target, a copy; the
release files are never modified). Standard library only; no assert statements.

Usage: python3 mutants_v1.py [--jobs N] [--only NAME,NAME] [--tmpdir DIR]
Exit 0: the unmodified v1 passes the suite, and every mutant fails it (exit 1) with at least
        one failed check in one of its designated sections.
Exit 1: some mutant survived, or was caught only outside its designated sections, or v1 failed.
Exit 2: an anchor was not found exactly once, or the harness failed.
"""
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
PROGRAM = HERE/'verify_rational_packing_v1.py'
TEST = HERE/'test_verifier_v1.py'

# (name, finding, old text, new text, designated sections)
MUTANTS = [
    ('A7a-duplicate-names', 'A7', 'object_pairs_hook=unique_members,', 'object_pairs_hook=None,', {'S1'}),
    ('A7a-json-floats', 'A7', 'parse_float=reject_token, parse_constant', 'parse_constant', {'S1'}),
    ('A7a-json-constants', 'A7', ', parse_constant=reject_token)', ')', {'S1'}),
    ('A7b-square-members', 'A7', 'if not isinstance(row, dict) or set(row) != set(SQUARE_KEYS):',
     'if not isinstance(row, dict):', {'S0', 'S1'}),
    ('A7c-unicode-digits', 'A7', "(0|[1-9][0-9]*)(?:/([1-9][0-9]*))?', re.ASCII)",
     "(0|[1-9]\\d*)(?:/([1-9]\\d*))?')", {'S1'}),
    ('A7c-leading-zeros', 'A7', "(0|[1-9][0-9]*)(?:/", "([0-9]+)(?:/", {'S1'}),
    ('A7c-part-digit-limit', 'A7', 'if len(num) > MAX_DIGITS or (den is not None and len(den) > MAX_DIGITS):',
     'if False:', {'S1'}),
    ('A7c-int-digit-limit', 'A7', 'if abs(value) >= INT_BOUND:', 'if False:', {'S1'}),
    ('A8-narrow-except', 'A8', '    except Exception as exc:\n        kind',
     '    except (ValueError, KeyError, TypeError, OSError, ZeroDivisionError) as exc:\n        kind', {'S2'}),
    ('A8-help-action', 'A8', 'argparse.ArgumentParser(description=__doc__, add_help=False, allow_abbrev=False)',
     'argparse.ArgumentParser(description=__doc__)', {'S2'}),
    ('A8-O2-no-lift', 'A8', '        digit_limit(0)\n        out = verify(data)', '        out = verify(data)', {'S2'}),
    ('A8-O2-env-limit', 'A8', "digit_limit(getattr(sys.int_info, 'default_max_str_digits', 0))",
     'digit_limit(saved_limit)', {'S2'}),
    ('A9-no-sibling-hash', 'A9', 'if hashlib.sha256(raw).hexdigest() != PINNED_REFERENCE_FILE_SHA256:',
     'if False:', {'S3'}),
    ('A9-no-digest-selfcheck', 'A9', 'if u_definition_sha256() != PINNED_U_DEFINITION_SHA256:',
     'if False:', {'S3'}),
    ('A9-digest-not-printed', 'A9', "        out['U_definition_sha256'] = identity['U_definition_sha256']\n", '', {'S3'}),
    ('A9-trust-sibling', 'A9',
     '    sibling_reference_status()\n    p = list(reversed([F(c) for c in PINNED_COEFFICIENTS_DESC]))\n'
     '    lo, hi = map(rational, PINNED_INTERVAL)',
     "    data = json.loads((HERE/'reference_U.json').read_text())\n"
     "    p = list(reversed([rational(x) for x in data['coefficients_descending']]))\n"
     "    lo, hi = map(rational, data['isolating_interval'])", {'S3'}),
    ('G-owner-i-axes-only', 'geometry', 'for owner in (i, j):', 'for owner in (i,):', {'S0', 'S4'}),
    ('G-owner-j-axes-only', 'geometry', 'for owner in (i, j):', 'for owner in (j,):', {'S0', 'S4'}),
    ('G-wrong-second-axis', 'geometry', 'enumerate(((c, s), (-s, c)))', 'enumerate(((c, s), (s, c)))', {'S0', 'S4'}),
    ('G-float-axes', 'geometry', 'c, s = qs[owner][2:]', 'c, s = map(float, qs[owner][2:])', {'S4'}),
    ('G-limit-denominator', 'geometry', '        qs.append(q)',
     '        qs.append(tuple(t.limit_denominator(10**12) for t in q))', {'S0', 'S4'}),
    ('G-wall-tolerance', 'geometry', 'if min(margins) < 0:', 'if min(margins) < -F(1, 10**20):', {'S0', 'S4'}),
    ('G-contact-rejected', 'geometry', 'if best[0] < 0:', 'if best[0] <= 0:', {'S0', 'S4'}),
    ('C-comparator-flipped', 'comparator', "return 'greater' if roots_to_L else 'less'",
     "return 'less' if roots_to_L else 'greater'", {'S0', 'S8'}),
    ('C-flag-ignored', 'exit', "(not args.require_improvement or out['strict_improvement_over_reference'])) else 1",
     'True) else 1', {'S0', 'S8'}),
    # v1.1 (non-author check item 6): the numerator-length guard off by one; caught only by a
    # 4001-digit numerator over a SHORT denominator (S1 cases added in v1.1).
    ('A7c-num-len-off-by-one', 'A7', 'if len(num) > MAX_DIGITS or', 'if len(num) > MAX_DIGITS + 1 or', {'S1'}),
]


def run_suite(target, tmp, tag):
    summary = tmp/('summary_%s.json' % tag)
    cmd = [sys.executable, '-B', str(TEST), '--target', str(target), '--summary-json', str(summary),
           '--tmpdir', str(tmp/('work_%s' % tag))]
    r = subprocess.run(cmd, capture_output=True, timeout=3600)
    try:
        data = json.loads(summary.read_text())
    except Exception:
        data = {'exit': None, 'sections': {}, 'failed': []}
    data['returncode'] = r.returncode
    return data


def main(argv):
    args = list(argv[1:])
    jobs, only, tmproot = 2, None, None
    if '--jobs' in args:
        k = args.index('--jobs'); jobs = int(args[k+1]); del args[k:k+2]
    if '--only' in args:
        k = args.index('--only'); only = set(args[k+1].split(',')); del args[k:k+2]
    if '--tmpdir' in args:
        k = args.index('--tmpdir'); tmproot = Path(args[k+1]).resolve(); del args[k:k+2]
        tmproot.mkdir(parents=True, exist_ok=True)
    if args:
        print('HARNESS ERROR: unexpected arguments', args)
        return 2
    source = PROGRAM.read_text()
    chosen = [m for m in MUTANTS if only is None or m[0] in only]
    for name, _, old, new, _ in chosen:
        if source.count(old) != 1:
            print('HARNESS ERROR: anchor of %s occurs %d times' % (name, source.count(old)))
            return 2
    with tempfile.TemporaryDirectory(prefix='mutants-v1-', dir=str(tmproot) if tmproot else None) as t:
        tmp = Path(t)
        paths = []
        for k, (name, _, old, new, _) in enumerate(chosen):
            p = tmp/('m%02d' % k)
            p.mkdir()
            (p/'verify_rational_packing_v1.py').write_text(source.replace(old, new, 1))
            paths.append(p/'verify_rational_packing_v1.py')
        with ThreadPoolExecutor(max_workers=max(1, jobs)) as ex:
            base = ex.submit(run_suite, PROGRAM, tmp, 'v1')
            futures = [ex.submit(run_suite, p, tmp, 'm%02d' % k) for k, p in enumerate(paths)]
            base = base.result()
            results = [f.result() for f in futures]
    ok_all = base.get('returncode') == 0
    print('unmodified v1: exit %s, sections %s' % (base.get('returncode'),
          ' '.join('%s %d/%d' % (s, a, b) for s, (a, b) in sorted(base.get('sections', {}).items()))))
    caught = 0
    for (name, finding, _, _, sections), res in zip(chosen, results):
        failed_secs = sorted({s for s, _ in res.get('failed', [])})
        hit = res.get('returncode') == 1 and bool(set(failed_secs) & sections)
        caught += hit
        ok_all = ok_all and hit
        print('%-24s %-10s exit %s  failed in %-24s designated %-10s %s'
              % (name, finding, res.get('returncode'), ','.join(failed_secs) or '-',
                 ','.join(sorted(sections)), 'CAUGHT' if hit else 'NOT CAUGHT'))
    print('MUTANTS: %d/%d caught in a designated section; unmodified v1 %s'
          % (caught, len(chosen), 'PASS' if base.get('returncode') == 0 else 'FAIL'))
    return 0 if ok_all else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv))
