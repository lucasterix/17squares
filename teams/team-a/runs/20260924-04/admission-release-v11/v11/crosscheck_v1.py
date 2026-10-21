"""Cross-check one candidate with two exact checkers; fail on ANY disagreement.

Team A admission release v1. Runs
  verify_rational_packing_v1.py  (master prototype 00050cf + repairs A7-A10), and
  admit_indep_R2.py              (independent Team A checker TEAM-A-R02-ADMIT, repair R2),
both from this directory, each pinned by sha256, in fresh isolated interpreters
(python -I -B) on a private copy of the candidate bytes. Standard library only; no
assert statements; decisions use exact Fractions parsed from the checkers' outputs.

Usage: python3 crosscheck_v1.py CANDIDATE.json [--require-improvement]

Two separate verdicts are printed: exact feasibility, and exact L versus U.
Exit 0  both checkers agree and the candidate is feasible; with --require-improvement
        also L < U exactly, by both.
Exit 1  both agree on a geometric violation (the same first violation), or, with
        --require-improvement, on a feasible packing with L >= U.
Exit 2  both checkers reject the input, a checker file differs from its pinned sha256,
        or the harness failed. Never a verdict.
Exit 3  DISAGREEMENT: exit codes (plain or flagged), feasibility, L, the comparison with
        U, the reference digests, the minimum wall margin, any of the 136 pair gaps, the
        first violation, or the input hash differ. Treat as a blocker and report it.
"""
import argparse
from fractions import Fraction
import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
V1 = 'verify_rational_packing_v1.py'
INDEP = 'admit_indep_R2.py'
PINNED_SHA256 = {
    V1: '122cff2643508dd89d6828127a3cff547d3228ad7dfc003c37735b2eaaa89168',
    # Release v1.1: admit_indep_R2.py re-pinned after the O-R2-help repair (add_help=False,
    # allow_abbrev=False; one line). v1 pin: 6549fc62fe51cdc2ac2f1db82a45b90248b61260867ac4032f398611796687ae.
    INDEP: '43f9fa9c1c2654c016c9674c3224a3c41efa28296f3488d731f5446b8ebd589e',
}
# sha256 of each checker's own printed description of the same U (different canonical texts).
V1_U_DIGEST = 'f719157810f2b09aaa462dc6b5cebe623538eaaa27a96e00d59f95dc2c7a5eae'
INDEP_U_DIGEST = 'b33faa18ab3f6d3986869da1fa351c6c37f1d550b5aa1473628286f735ee7a5b'
TIMEOUT_SECONDS = 3600


def sha256_file(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def run_checker(prog, flags, candidate):
    cmd = [sys.executable, '-I', '-B', str(HERE/prog)] + list(flags) + ['--', str(candidate)]
    r = subprocess.run(cmd, capture_output=True, timeout=TIMEOUT_SECONDS)
    try:
        out = json.loads(r.stdout)
    except Exception:
        out = None
    return r.returncode, (out if isinstance(out, dict) else None)


def v1_side_and_comparison(raw):
    """v1's own parse of L and its comparison with U (in-process, pinned file)."""
    spec = importlib.util.spec_from_file_location('verify_rational_packing_v1_pinned', str(HERE/V1))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    saved = mod.digit_limit()
    try:
        mod.digit_limit(getattr(sys.int_info, 'default_max_str_digits', 0))
        L = mod.rational(mod.load_candidate(raw)['L'])
        mod.digit_limit(0)
        return L, mod.compare_reference(L)
    finally:
        mod.digit_limit(saved)


def frac(text):
    return Fraction(text) if isinstance(text, str) else None


def compare(res, input_sha, v1_parse):
    """res: {'v1','v1_flag','indep','indep_flag'} -> (code, out). Returns (summary, disagreements)."""
    D = []
    (c1, o1), (f1, _), (c2, o2), (f2, _) = res['v1'], res['v1_flag'], res['indep'], res['indep_flag']
    if c1 != c2:
        D.append('exit codes differ without flag: v1 %s, indep %s' % (c1, c2))
    if f1 != f2:
        D.append('exit codes differ with --require-improvement: v1 %s, indep %s' % (f1, f2))
    summary = {'feasibility': None, 'L': None, 'L_vs_U': None, 'improvement': False,
               'first_violation': None}
    codes = {c1, c2, f1, f2}
    if codes == {2}:
        return summary, D                        # both reject the input: exit 2
    if not codes <= {0, 1} or o1 is None or o2 is None:
        D.append('a checker gave no verdict or unparsable output while the other gave one')
        return summary, D
    for name, out, key in (('v1', o1, 'input_sha256'), ('indep', o2, 'input_sha256')):
        if out.get(key) != input_sha:
            D.append('%s input_sha256 %s differs from the candidate bytes %s' % (name, out.get(key), input_sha))
    if o1.get('program_sha256') != PINNED_SHA256[V1]:
        D.append('v1 reports program_sha256 %s' % o1.get('program_sha256'))
    if o2.get('checker_sha256') != PINNED_SHA256[INDEP]:
        D.append('indep reports checker_sha256 %s' % o2.get('checker_sha256'))
    if o1.get('U_definition_sha256') != V1_U_DIGEST:
        D.append('v1 U digest %s' % o1.get('U_definition_sha256'))
    if o2.get('reference_sha256') != INDEP_U_DIGEST:
        D.append('indep U digest %s' % o2.get('reference_sha256'))
    feas1 = o1.get('geometry') == 'PASS'
    feas2 = o2.get('feasible') is True
    if o1.get('geometry') not in ('PASS', 'FAIL') or o2.get('feasible') not in (True, False):
        D.append('verdict fields missing: v1 geometry %r, indep feasible %r'
                 % (o1.get('geometry'), o2.get('feasible')))
    if feas1 != feas2:
        D.append('feasibility differs: v1 %s, indep %s' % (feas1, feas2))
    if (c1 == 0) != feas1 or (c2 == 0) != feas2:
        D.append('plain exit code inconsistent with the printed feasibility')
    L1, cmp1 = v1_parse
    L2, cmp2 = frac(o2.get('L')), o2.get('L_vs_reference')
    if L1 != L2:
        D.append('L differs: v1 %s, indep %s' % (L1, L2))
    if cmp1 != cmp2 or cmp1 not in ('less', 'equal', 'greater'):
        D.append('comparison with U differs: v1 %s, indep %s' % (cmp1, cmp2))
    if feas1 and feas2:
        if o1.get('comparison_to_reference_U') != cmp1:
            D.append('v1 CLI comparison %s differs from v1 in-process %s'
                     % (o1.get('comparison_to_reference_U'), cmp1))
        if frac(o1.get('minimum_wall_margin')) != frac(o2.get('minimum_wall_margin')):
            D.append('minimum wall margin differs: v1 %s, indep %s'
                     % (o1.get('minimum_wall_margin'), o2.get('minimum_wall_margin')))
        g1 = {tuple(w['pair']): frac(w['gap']) for w in (o1.get('pair_witnesses') or [])}
        g2 = {tuple(w['pair']): frac(w['gap']) for w in (o2.get('pair_witnesses') or [])}
        if len(g1) != 136 or set(g1) != set(g2):
            D.append('pair sets differ: v1 %d pairs, indep %d pairs' % (len(g1), len(g2)))
        else:
            bad = [p for p in sorted(g1) if g1[p] != g2[p] or g1[p] is None or g1[p] < 0]
            if bad:
                D.append('best separating gaps differ or are negative on %d pairs, first %s' % (len(bad), bad[0]))
        if o1.get('strict_improvement_over_reference') != (o2.get('improvement') is True):
            D.append('improvement flags differ')
    if not feas1 and not feas2:
        viol = o2.get('violations') or []
        walls = sorted(v['square'] for v in viol if v.get('type') == 'wall')
        overlaps = [v['pair'] for v in viol if v.get('type') == 'overlap']
        if o1.get('reason') == 'wall violation':
            summary['first_violation'] = {'type': 'wall', 'square': o1.get('square')}
            if not walls or walls[0] != o1.get('square'):
                D.append('first wall violation differs: v1 square %s, indep walls %s' % (o1.get('square'), walls[:5]))
        elif o1.get('reason') == 'interior overlap':
            summary['first_violation'] = {'type': 'overlap', 'pair': o1.get('pair')}
            if walls or not overlaps or overlaps[0] != o1.get('pair'):
                D.append('first overlap differs: v1 pair %s, indep walls %s overlaps %s'
                         % (o1.get('pair'), walls[:5], overlaps[:5]))
        else:
            D.append('v1 FAIL without a known reason: %r' % o1.get('reason'))
    want_flag = 0 if (feas1 and cmp1 == 'less') else 1
    if f1 != want_flag or f2 != want_flag:
        D.append('flagged exit codes %s/%s, expected %s from the plain verdicts' % (f1, f2, want_flag))
    summary.update(feasibility='FEASIBLE' if feas1 else 'INFEASIBLE', L=str(L1), L_vs_U=cmp1,
                   improvement=bool(feas1 and cmp1 == 'less'))
    return summary, D


def main():
    parser = argparse.ArgumentParser(description=__doc__, add_help=False, allow_abbrev=False)
    parser.add_argument('candidate', type=Path)
    parser.add_argument('--require-improvement', action='store_true')
    args = parser.parse_args()
    report = {'crosscheck': 'HARNESS_ERROR', 'release': 'team-a-admission-v1'}
    try:
        if hasattr(sys, 'set_int_max_str_digits'):
            sys.set_int_max_str_digits(0)    # exact gaps printed by the checkers may be long
        shas ={name: sha256_file(HERE/name) for name in (V1, INDEP)}
        report['checker_sha256'] = shas
        if shas != PINNED_SHA256:
            report['crosscheck'] = 'CHECKER_PIN_MISMATCH'
            print(json.dumps(report, indent=1))
            return 2
        raw = args.candidate.read_bytes()
        input_sha = hashlib.sha256(raw).hexdigest()
        report['input_sha256'] = input_sha
        with tempfile.TemporaryDirectory(prefix='crosscheck-v1-') as tmp:
            cand = Path(tmp)/'candidate.json'
            cand.write_bytes(raw)
            res = {'v1': run_checker(V1, [], cand),
                   'v1_flag': run_checker(V1, ['--require-improvement'], cand),
                   'indep': run_checker(INDEP, ['--witnesses'], cand),
                   'indep_flag': run_checker(INDEP, ['--require-improvement'], cand)}
        report['exit_codes'] = {k: v[0] for k, v in res.items()}
        try:
            v1_parse = v1_side_and_comparison(raw)
        except Exception as exc:
            v1_parse = (None, 'rejected: %s' % type(exc).__name__)
        summary, disagreements = compare(res, input_sha, v1_parse)
        report.update(summary)
        report['disagreements'] = disagreements
        if disagreements:
            report['crosscheck'] = 'DISAGREE'
            code = 3
        elif set(report['exit_codes'].values()) == {2}:
            report['crosscheck'] = 'BOTH_REJECTED'
            report['errors'] = {'v1': (res['v1'][1] or {}).get('error'),
                                'indep': (res['indep'][1] or {}).get('error')}
            code = 2
        else:
            report['crosscheck'] = 'AGREE'
            ok = summary['feasibility'] == 'FEASIBLE' and (
                not args.require_improvement or summary['improvement'])
            code = 0 if ok else 1
        report['U_definition_sha256'] = V1_U_DIGEST
        print(json.dumps(report, indent=1))
        return code
    except Exception as exc:
        report['error'] = '%s: %s' % (type(exc).__name__, str(exc)[:300])
        try:
            print(json.dumps(report, indent=1))
        except Exception:
            pass
        return 2


if __name__ == '__main__':
    sys.exit(main())
