"""INFORMATIONAL runs (not evidence): the verbatim producer program and the proposed repaired
copy, executed on copies inside this directory, to replay finding A9 and exercise the repair.

Disclosure: this script EXECUTES copies of the master prototype (bytes from git show 00050cf)
and of the patched copy built by make_repaired.py, as subprocesses.  The mathematical
resolution rests on check_a9.py and the written derivation, not on these runs.

Replay (from the worktree root, after make_repaired.py):
    /opt/homebrew/bin/python3 teams/team-a/runs/20260923-03/resolve/admission-audit-f2/info_runs.py
Expected last line: "INFO RUNS: 18 as expected, 0 unexpected".
"""
import json
import os
import shutil
import subprocess
import sys
from fractions import Fraction as F
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[5]
GIT = '/Library/Developer/CommandLineTools/usr/bin/git'
PY = '/opt/homebrew/bin/python3'
PKG = '00050cf:research/master/open-search-20260923/'
DEMO_REF = ROOT/'teams/team-a/runs/20260923-03/admission-audit/demo_unpinned_reference/reference_U.json'


def git_show(p):
    return subprocess.run([GIT, '-C', str(ROOT), 'show', p], check=True, capture_output=True).stdout


def setup():
    info = HERE/'info'
    if info.exists():
        shutil.rmtree(info)
    info.mkdir()
    prog = git_show(PKG + 'verify_rational_packing.py')
    ref = git_show(PKG + 'reference_U.json')
    rep = (HERE/'repaired/verify_rational_packing_repaired.py').read_bytes()
    demo = DEMO_REF.read_bytes()
    # Same polynomial as the pinned reference, wrong isolating interval (5, 6): another real root.
    wrong = json.loads(ref.decode())
    wrong['isolating_interval'] = ['5', '6']
    wrong = json.dumps(wrong, indent=2).encode()
    cfg = {'verbatim_pinned': (prog, ref), 'verbatim_swapped': (prog, demo),
           'verbatim_wrongbracket': (prog, wrong),
           'repaired_alone': (rep, None), 'repaired_pinned': (rep, ref), 'repaired_swapped': (rep, demo),
           'repaired_wrongbracket': (rep, wrong)}
    for name, (p, r) in cfg.items():
        d = info/name
        d.mkdir()
        (d/'verify.py').write_bytes(p)
        if r is not None:
            (d/'reference_U.json').write_bytes(r)
    grid = {'L': '5', 'squares': [{'x': str(F(2*i+1, 2)), 'y': str(F(2*j+1, 2)), 'cos': '1', 'sin': '0'}
                                  for j in range(5) for i in range(5)][:17]}
    (info/'grid5_L5.json').write_text(json.dumps(grid))
    (info/'control_V.json').write_bytes(git_show(PKG + 'control_packing_at_V.json'))
    return info, list(cfg)


def run(prog, cand, flag):
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE='1')
    args = [PY, str(prog), str(cand)] + (['--require-improvement'] if flag else [])
    r = subprocess.run(args, capture_output=True, text=True, env=env)
    try:
        out = json.loads(r.stdout)
    except ValueError:
        out = {'unparsed_stdout': r.stdout[:200], 'stderr': r.stderr[-300:]}
    return r.returncode, out


def main():
    info, names = setup()
    # (config, candidate, flag) -> expected exit code
    expect = {
        ('verbatim_pinned', 'grid5_L5.json', True): 1,     # 'greater', not an improvement
        ('verbatim_swapped', 'grid5_L5.json', True): 0,    # THE A9 COUNTEREXAMPLE: L=5 > U "improves"
        ('verbatim_pinned', 'control_V.json', True): 1,
        ('verbatim_swapped', 'control_V.json', True): 0,   # E1 at V also "improves" on the swapped reference
        ('repaired_alone', 'grid5_L5.json', True): 1,
        ('repaired_alone', 'grid5_L5.json', False): 0,
        ('repaired_alone', 'control_V.json', True): 1,
        ('repaired_alone', 'control_V.json', False): 0,    # negative control: E1 at V still feasible
        ('repaired_pinned', 'grid5_L5.json', True): 1,
        ('repaired_pinned', 'control_V.json', False): 0,
        ('repaired_swapped', 'grid5_L5.json', True): 2,    # wrong reference configuration: exit 2
        ('repaired_swapped', 'grid5_L5.json', False): 2,
        ('repaired_swapped', 'control_V.json', True): 2,
        ('verbatim_wrongbracket', 'grid5_L5.json', True): 0,   # same PL, bracket (5,6): false improvement
        ('repaired_wrongbracket', 'grid5_L5.json', True): 2,
    }
    rows, good, bad = [], 0, 0
    outs = {}
    for (cfg, cand, flag), want in expect.items():
        code, out = run(info/cfg/'verify.py', info/cand, flag)
        outs[(cfg, cand, flag)] = out
        ok = code == want
        good += ok
        bad += not ok
        rows.append({'config': cfg, 'candidate': cand, 'require_improvement': flag, 'exit': code,
                     'expected': want, 'comparison': out.get('comparison_to_reference_U'),
                     'strict_improvement': out.get('strict_improvement_over_reference'),
                     'error': out.get('error'), 'reference_U_named': 'reference_U' in out})
        print('%-17s %-15s flag=%-5s exit=%d (want %d) cmp=%s %s' % (
            cfg, cand, flag, code, want, out.get('comparison_to_reference_U'),
            out.get('error', '') or ''))
    # Output identification: verbatim outputs on the same candidate differ only in comparison fields.
    a = outs[('verbatim_pinned', 'grid5_L5.json', True)]
    b = outs[('verbatim_swapped', 'grid5_L5.json', True)]
    diff = sorted(k for k in set(a) | set(b) if a.get(k) != b.get(k))
    ok = diff == ['comparison_to_reference_U', 'strict_improvement_over_reference']
    good += ok
    bad += not ok
    print('verbatim pinned vs swapped outputs differ only in', diff, '->', 'as expected' if ok else 'UNEXPECTED')
    # Repaired outputs name the reference exactly.
    c = outs[('repaired_alone', 'grid5_L5.json', True)]
    rid = c.get('reference_U', {})
    ok = (rid.get('isolating_interval') == ['9351/2000', '11689/2500']
          and len(rid.get('coefficients_descending', [])) == 19
          and rid.get('pinned_reference_file_sha256', '').startswith('5442c892')
          and c.get('comparison_to_reference_U') == 'greater')
    good += ok
    bad += not ok
    print('repaired output names the reference (interval, 19 coefficients, file sha):', ok)
    # Repaired comparator inside the bracket (import of the repaired copy; informational).
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE='1')
    code = ("import sys; sys.path.insert(0, %r); import verify as m; from fractions import Fraction as F; "
            "print(m.compare_reference(F('4.67553009360455')), m.compare_reference(F('4.67553009360456')), "
            "m.compare_reference(F(9351,2000)), m.compare_reference(F(11689,2500)))" % str(info/'repaired_alone'))
    r = subprocess.run([PY, '-c', code], capture_output=True, text=True, env=env)
    ok = r.stdout.split() == ['less', 'greater', 'less', 'greater']
    good += ok
    bad += not ok
    print('repaired comparator on 4.67553009360455, ...456, lo, hi:', r.stdout.strip(), ok)
    (HERE/'info_results.json').write_text(json.dumps({'rows': rows, 'verbatim_output_diff_keys': diff},
                                                     indent=1))
    print('INFO RUNS: %d as expected, %d unexpected' % (good, bad))
    return 0 if bad == 0 else 1


if __name__ == '__main__':
    sys.exit(main())
