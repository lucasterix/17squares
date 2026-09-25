"""Stage-0 control (4) verification, version stage0_c4_verify_v1.

Runs after the preregistered Stage-0 tasks c4_cap, c4_kill, c4_grandchild and c4_spawn_two.  Reads their ledgers
and outputs, and the REAL pilot ledger read-only (the outer controller's task_end records for those tasks).
  CAP (injected tiny cap, --inject-cap-seconds 2): the inner ledger is intact; 'cap_reached' on test_cpu; the running
      start is UNRUN_TERMINATED; the 5 remaining starts are listed UNRUN with metadata; the invocation's recorded CPU
      is <= cap + 1.0 s (overshoot bound: 0.1 s polling of one running process plus termination latency).
  KILL (outer controller TerminateProcess on the inner controller after 4 s): the outer task_end says
      'killed_by_design' with no lingering process; the inner ledger's complete lines are intact (hash chain, seq);
      it ends inside a start (start_begin without start_end = interrupted, never counted); every engine pid it
      launched is dead (KILL_ON_JOB_CLOSE of the inner job).
  GRANDCHILD: the outer job accounting for the probe task includes its child's CPU (>= 0.8 x the child's own
      process_time, and not more than child + 2 s).
  PROCESS LIMIT: with the probe plus one child alive, the second child could not be created (ERROR_NOT_ENOUGH_QUOTA
      1816) or never ran (no marker file).
usage: python controls/stage0_c4_verify_v1.py [--out controls/results/c4_bounds.json]
"""
import argparse, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import control_common_v1 as K  # noqa: E402
import pilot_controller_v1 as P  # noqa: E402
import winjob_v1 as W  # noqa: E402

CAP_S = 2.0
OVERSHOOT_S = 1.0


def last_meter(events):
    ms = [e['meter'] for e in events if e.get('meter')]
    return ms[-1] if ms else None


def outer_task(events, task):
    t = [e for e in events if e.get('event') == 'task_end' and e.get('task') == task]
    b = [e for e in events if e.get('event') == 'task_begin' and e.get('task') == task]
    return (t[-1] if t else None), (b[-1] if b else None)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', default=K.p('controls/results/c4_bounds.json'))
    ap.add_argument('--real-ledger', default=K.p('ledger/pilot_ledger.jsonl'))
    a = ap.parse_args()
    t = K.Timer()
    checks, info = {}, {}
    # CAP
    ev, prob, _, torn = P.read_ledger(K.p('controls/c4/ledger_cap.jsonl'))
    capev = [e for e in ev if e.get('event') == 'cap_reached']
    se = [e for e in ev if e.get('event') == 'stage_end']
    ends = {e['id']: e for e in ev if e.get('event') == 'start_end'}
    m = last_meter(ev)
    term = [i for i, e in ends.items() if e['outcome'] == 'UNRUN_TERMINATED']
    unrun = se[0]['unrun'] if se else []
    info['cap'] = {'problems': prob, 'cap_events': [{k: e.get(k) for k in ('cap', 'budgets', 'during')} for e in capev],
                   'terminated': term, 'unrun': [u['id'] for u in unrun], 'final_invocation_cpu_s': m and m['invocation_cpu']}
    checks['cap_ledger_intact'] = not prob and not torn
    checks['cap_reached_on_test_cpu'] = any(e.get('cap') == 'test_cpu' for e in capev)
    checks['cap_running_start_terminated'] = len(term) == 1 and all(e['outcome'] == 'UNRUN_TERMINATED' for e in ends.values())
    checks['cap_remaining_listed_unrun'] = len(unrun) == 6 - len(ends) and all('seed_source' in u for u in unrun) and len(ends) + len(unrun) == 6
    checks['cap_cpu_within_bound'] = m is not None and m['invocation_cpu'] <= CAP_S + OVERSHOOT_S
    # KILL
    rev, rprob, _, _ = P.read_ledger(a.real_ledger)
    kt, kb = outer_task(rev, 'c4_kill')
    ev2, prob2, _, torn2 = P.read_ledger(K.p('controls/c4/ledger_kill.jsonl'))
    begun = [e['id'] for e in ev2 if e.get('event') == 'start_begin']
    ended = {e['id'] for e in ev2 if e.get('event') == 'start_end'}
    pids = [e['pid'] for e in ev2 if e.get('event') == 'task_begin']
    alive = [pid for pid in pids + ([kb['pid']] if kb else []) if W.pid_alive(pid)]
    info['kill'] = {'outer_task_end': kt and {k: kt.get(k) for k in ('status', 'lingering_killed', 'cpu_s', 'wall_s')},
                    'inner_problems': prob2, 'inner_torn_tail': bool(torn2), 'begun': begun, 'ended': sorted(ended),
                    'engine_pids': pids, 'alive_now': alive, 'n_events': len(ev2)}
    checks['kill_outer_killed_by_design_no_lingering'] = kt is not None and kt['status'] == 'killed_by_design' and kt['lingering_killed'] == 0
    checks['kill_inner_ledger_intact'] = not prob2 and len(ev2) >= 3
    checks['kill_inner_interrupted_inside_a_start'] = bool(begun) and begun[-1] not in ended and not any(e.get('event') == 'stage_end' for e in ev2)
    checks['kill_no_process_alive'] = pids != [] and alive == []
    # GRANDCHILD
    gt, _ = outer_task(rev, 'c4_grandchild')
    g = json.load(open(K.p('controls/c4/grandchild.json'))) if os.path.exists(K.p('controls/c4/grandchild.json')) else {}
    child = (g.get('child') or {}).get('child_cpu_s')
    info['grandchild'] = {'outer_cpu_s': gt and gt['cpu_s'], 'child_cpu_s': child}
    checks['grandchild_cpu_counted'] = gt is not None and child is not None and 0.8 * child <= gt['cpu_s'] <= child + 2.0
    # PROCESS LIMIT
    s2 = json.load(open(K.p('controls/c4/spawn_two.json'))) if os.path.exists(K.p('controls/c4/spawn_two.json')) else {}
    att = s2.get('attempts', [])
    info['spawn_two'] = att
    checks['process_limit_enforced'] = (len(att) == 2 and att[0]['spawn'] == 'ok' and att[0]['marker_exists'] and
                                        ((att[1]['spawn'] == 'OSError' and att[1].get('winerror') == 1816) or not att[1]['marker_exists']))
    checks['real_ledger_readable'] = not rprob
    res = {'control': '(4) caps across subprocesses, termination keeps the ledger, grandchild CPU, process limit',
           'tool': 'controls/stage0_c4_verify_v1.py', 'injected_cap_s': CAP_S, 'overshoot_bound_s': OVERSHOOT_S, 'info': info,
           'checks': checks, 'PASS': all(checks.values()), 'cost': t.done()}
    K.write_result(a.out, res)
    print({'PASS': res['PASS'], 'checks': checks})
    return 0 if res['PASS'] else 1


if __name__ == '__main__':
    sys.exit(main())
