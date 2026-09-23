"""Hostile solve functions for v2_decide_fuzz.py (own code; imported by pool workers).
Each wraps the object-under-attack's solve_task via the worker's own module globals."""
import os, time, sys


def _real(task):
    import wp_verify_v2 as m       # the object copy (sys.path is inherited by spawned workers)
    return m.solve_task(task)


def solve_raise(task):
    if task[0] == 3:
        raise RuntimeError('hostile exception')
    return _real(task)


def solve_die(task):
    if task[0] == 3:
        os._exit(1)
    return _real(task)


def solve_wrong_id(task):
    r = _real(task)
    if task[0] == 3:
        r['id'] = 2
    return r


def solve_none(task):
    if task[0] == 3:
        return None
    return _real(task)


def solve_budget(task):
    r = _real(task)
    if task[0] == 3:
        r['status'] = 'budget-exhausted'
    return r


def solve_slow(task):
    time.sleep(0.4)
    return _real(task)
