"""q4-sw-audit-check: dynamic check of the audit's finding R1 (controls.py cap handling).

For the master's controls.py (byte copy from origin/main, sha256 a6d46e1e...) and for the
variant with the audit's exact repair inserted, simulate a 60 s cap at EACH of the seven
controls (plus a no-cap baseline) with a stub subprocess.run (r1_driver.py).  The master
solver is never executed.  Records which cases would still be launched after the cap.

GATE.md: "Do not increase obstacle count or budget after a cap."
Replay: python r1_check.py   (writes R1_CHECK.json and r1_logs/, prints R1 CHECK DONE)
"""
import hashlib, json, pathlib, shutil, subprocess, sys

HERE = pathlib.Path(__file__).resolve().parent
INP = HERE / 'inputs'
CASES = ['empty_container', 'too_small_container', 'four_square_block', 'rotated_only',
         'isolated_quadratic', 'orientation_lens', 'E1V_missing15']
CAP_LINE = ("  result={'status':'inconclusive','complete':False,'reason':'predeclared 60 second wall-time cap'};"
            "out.write_text(json.dumps(result,indent=2)+'\\n')\n")
REPAIR = "  summary['controls'][name]={'status':'inconclusive','complete':False};break\n"


def sha(b):
    return hashlib.sha256(b).hexdigest()


def fail(msg):
    raise RuntimeError(msg)


def make_sandbox(variant):
    sb = HERE / 'r1_sandbox' / variant
    if sb.exists():
        shutil.rmtree(sb)
    code = sb / 'research' / 'master' / 'free-square-q4-20260924'
    code.mkdir(parents=True)
    (sb / 'research' / 'master' / 'spatial-structure-20260924' / 'inputs').mkdir(parents=True)
    shutil.copyfile(INP / 'aux_e1v' / 'e1v.json', sb / 'research/master/spatial-structure-20260924/inputs/e1v.json')
    shutil.copyfile(INP / 'rational_poly.py', code / 'rational_poly.py')
    src = (INP / 'controls.py').read_bytes()
    if sha(src) != 'a6d46e1eef756076f27033cae9456a720a3c3bd186e5038f4300c34193d385cb':
        fail('controls.py copy is not the committed byte string')
    text = src.decode('utf-8')
    if text.count(CAP_LINE) != 1:
        fail('cap line not found exactly once')
    if variant == 'repaired':
        text = text.replace(CAP_LINE, CAP_LINE + REPAIR)
    with open(code / 'controls.py', 'w', encoding='utf-8', newline='\n') as fh:
        fh.write(text)
    return code


def main():
    report = {'controls_py_sha256': sha((INP / 'controls.py').read_bytes()), 'repair_line': REPAIR.strip(),
              'runs': {}}
    logs = HERE / 'r1_logs'
    logs.mkdir(exist_ok=True)
    for variant in ('original', 'repaired'):
        for cap in ['none'] + CASES:
            code = make_sandbox(variant)
            log = logs / ('%s_cap_%s.json' % (variant, cap))
            p = subprocess.run([sys.executable, '-B', str(HERE / 'r1_driver.py'), str(code), cap, str(log)],
                               capture_output=True, text=True, timeout=60)
            if p.returncode:
                fail('driver failed %s %s: %s' % (variant, cap, p.stderr[-800:]))
            rec = json.loads(log.read_text(encoding='utf-8'))
            names = [c['case'] for c in rec['calls']]
            if any(c['timeout'] != 60 for c in rec['calls']):
                fail('timeout argument is not 60')
            if cap == 'none':
                if names != CASES:
                    fail('baseline call order differs')
                after, violations = [], []
            else:
                i = names.index(cap)
                m_cap = rec['calls'][i]['obstacles']
                after = rec['calls'][i + 1:]
                violations = [c['case'] for c in after if c['obstacles'] > m_cap]
            summ = rec['summary_controls'] or {}
            report['runs']['%s/%s' % (variant, cap)] = {
                'launched': names, 'launched_after_cap': [c['case'] for c in after],
                'obstacle_increase_after_cap': violations,
                'summary_status_of_capped': summ.get(cap, {}).get('status') if cap != 'none' else None,
                'summary_written': rec['summary_controls'] is not None}
            print(variant, 'cap@' + cap, 'after:', [c['case'] for c in after], 'increase:', violations, flush=True)
    orig_viol = {k: v['obstacle_increase_after_cap'] for k, v in report['runs'].items()
                 if k.startswith('original/') and v['obstacle_increase_after_cap']}
    rep_after = {k: v['launched_after_cap'] for k, v in report['runs'].items()
                 if k.startswith('repaired/') and v['launched_after_cap']}
    rep_summ = all(v['summary_written'] and (k.endswith('/none') or v['summary_status_of_capped'] == 'inconclusive')
                   for k, v in report['runs'].items() if k.startswith('repaired/'))
    report['verdict'] = {'original_violates_gate_for_caps_at': sorted(orig_viol),
                         'repaired_launches_after_cap': rep_after,
                         'repaired_records_inconclusive_and_writes_summary': rep_summ}
    with open(HERE / 'R1_CHECK.json', 'w', encoding='utf-8', newline='\n') as fh:
        fh.write(json.dumps(report, indent=1) + '\n')
    if rep_after or not rep_summ:
        fail('repair insufficient')
    print('R1 CHECK DONE')


if __name__ == '__main__':
    main()
