"""Regression of release v1.1 (run 20260924-04; verifier unchanged from v1, R2 repaired) on the 75-file admission-audit corpus (run 20260923-03), read-only.

For every corpus file and both modes (plain, --require-improvement):
  (a) v1's exit code must equal the corpus expectation 'mine' (the independent checker's
      policy, written by the admission-audit author, not derived from v1);
  (b) the frozen prototype (00050cf, run as a staged copy FOR INFORMATION ONLY) and v1 must
      give the same exit code except on the A7/A8 files I30-I35 (and nothing else), and on
      every file where both exit 0 or 1 their JSON outputs must coincide on all prototype keys
      (v1 only ADDS keys);
  (c) crosscheck_v1.py must report AGREE or BOTH_REJECTED with the same exit code.
Standard library only; no assert statements. Usage (from the worktree root):
  /opt/homebrew/bin/python3 -B teams/team-a/runs/20260924-04/admission-release-v11/corpus_check.py
Expected last line: CORPUS OK
"""
import json
from pathlib import Path
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
V1DIR = HERE/'v11'
CORPUS = HERE.parents[1]/'20260923-03'/'admission-audit'/'controls'
INPUTS = HERE.parents[1]/'20260923-04'/'admission-release'/'inputs'   # frozen 00050cf copies (checked by replay.sh)
PROTOTYPE = INPUTS/'verify_rational_packing.py'
CHANGED = {'I30_duplicate_L_key.json', 'I31_duplicate_square_key.json', 'I32_deep_nesting.json',
           'I33_extra_theta_key.json', 'I34_unicode_digit.json', 'I35_leading_zero.json'}
NEW_KEYS = {'undocumented_top_level_members', 'reference_U', 'U_definition_sha256', 'program_sha256',
            'release'}


def run(prog, path, flag):
    cmd = [sys.executable, '-I', '-B', str(prog)] + (['--require-improvement'] if flag else []) + ['--', str(path)]
    r = subprocess.run(cmd, capture_output=True, timeout=3600)
    try:
        out = json.loads(r.stdout)
    except Exception:
        out = None
    return r.returncode, out


def main():
    expected = json.loads((CORPUS/'EXPECTED.json').read_text())
    problems, n, diff_files = [], 0, set()
    counts = {}
    with tempfile.TemporaryDirectory(prefix='corpus-v11-') as tmp:
        stage = Path(tmp)/'prototype'
        stage.mkdir()
        (stage/'verify_rational_packing.py').write_bytes(PROTOTYPE.read_bytes())
        (stage/'reference_U.json').write_bytes((INPUTS/'reference_U.json').read_bytes())
        for name in sorted(expected):
            path = CORPUS/name
            for flag in (False, True):
                n += 1
                want = expected[name]['mine_require_improvement' if flag else 'mine']
                c1, o1 = run(V1DIR/'verify_rational_packing_v1.py', path, flag)
                c0, o0 = run(stage/'verify_rational_packing.py', path, flag)
                cx, ox = run(V1DIR/'crosscheck_v1.py', path, flag)
                counts[c1] = counts.get(c1, 0) + 1
                if c1 != want:
                    problems.append('%s flag=%s: v1 exit %s, expected %s' % (name, flag, c1, want))
                if c0 != c1:
                    diff_files.add(name)
                    if name not in CHANGED:
                        problems.append('%s flag=%s: prototype %s vs v1 %s outside I30-I35' % (name, flag, c0, c1))
                elif c1 in (0, 1):
                    if o0 is None or o1 is None or {k: v for k, v in o1.items() if k not in NEW_KEYS} != o0:
                        problems.append('%s flag=%s: v1 output differs from the prototype on prototype keys' % (name, flag))
                status = (ox or {}).get('crosscheck')
                if cx != c1 or status not in ('AGREE', 'BOTH_REJECTED'):
                    problems.append('%s flag=%s: crosscheck exit %s %s (v1 %s) %s'
                                    % (name, flag, cx, status, c1, (ox or {}).get('disagreements')))
    print('corpus files %d, runs %d, v1 exit histogram %s' % (len(expected), n, dict(sorted(counts.items()))))
    print('files where prototype and v1 exit codes differ: %s' % sorted(diff_files))
    for p in problems[:30]:
        print('  PROBLEM:', p)
    print('CORPUS OK' if not problems else 'CORPUS FAILED (%d problems)' % len(problems))
    return 0 if not problems else 1


if __name__ == '__main__':
    sys.exit(main())
