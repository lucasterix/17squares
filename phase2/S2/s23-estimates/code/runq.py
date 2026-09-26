"""
Single heavy process for S2.3: runs queued tasks one after another (never two at once).
Queue: ../queue/tasks.jsonl (one JSON task per line; fields: kind ('est' | 'ss' | 'sub' | 'py'), prio (lower first),
name-defining fields).  Done: ../queue/done.jsonl.  Stop between tasks: touch ../queue/STOP.
Idle: polls the queue every 20 s, exits after 40 min without work.
"""
import os, sys, json, time, traceback
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
BASE = os.path.dirname(HERE)
Q = os.path.join(BASE, 'queue')
LOG = os.path.join(BASE, 'logs', 'runq.log')


def log(*a):
    s = time.strftime('%H:%M:%S ') + ' '.join(str(x) for x in a)
    with open(LOG, 'a') as f:
        f.write(s + '\n')


def task_id(t):
    return t.get('id') or json.dumps(t, sort_keys=True)


def pending():
    tasks = []
    if os.path.exists(os.path.join(Q, 'tasks.jsonl')):
        for k, line in enumerate(open(os.path.join(Q, 'tasks.jsonl'))):
            line = line.strip()
            if line:
                t = json.loads(line)
                t['_order'] = k
                tasks.append(t)
    done = set()
    if os.path.exists(os.path.join(Q, 'done.jsonl')):
        for line in open(os.path.join(Q, 'done.jsonl')):
            line = line.strip()
            if line:
                done.add(json.loads(line)['id'])
    todo = [t for t in tasks if task_id({k: v for k, v in t.items() if k != '_order'}) not in done]
    todo.sort(key=lambda t: (t.get('prio', 50), t['_order']))
    return todo


def main():
    import numpy as np
    profs = json.load(open(os.path.join(BASE, 'results', 'profiles23.json')))
    idle0 = time.time()
    log('runq start pid', os.getpid())
    while True:
        if os.path.exists(os.path.join(Q, 'STOP')):
            log('STOP file -> exit')
            break
        todo = pending()
        if not todo:
            if time.time() - idle0 > 2400:
                log('idle 40 min -> exit')
                break
            time.sleep(20)
            continue
        t = todo[0]
        t.pop('_order')
        tid = task_id(t)
        log('START', tid)
        c0 = time.process_time(); w0 = time.time()
        status = 'ok'; info = None
        try:
            kind = t.get('kind', 'est')
            if kind == 'est':
                import est23
                s = est23.run(t, profs, os.path.join(BASE, 'results', 'est'), os.path.join(BASE, 'raw'), log=log)
                info = dict(name=s['name'], est_mean=s['est_mean'], cpu=s['cpu_s'])
            elif kind == 'ss':
                import ss23
                s = ss23.run(t, profs, os.path.join(BASE, 'results', 'ss'), log=log)
                info = dict(name=s['name'], est=s.get('est_mean'), cpu=s['cpu_s'])
            elif kind == 'sub':
                import subtree23
                s = subtree23.run(t, profs, os.path.join(BASE, 'results', 'sub'), log=log)
                info = dict(name=s['name'], cpu=s['cpu_s'])
            elif kind == 'py':
                import importlib
                m = importlib.import_module(t['module'])
                info = m.main_task(t, profs, log)
            else:
                raise ValueError(kind)
        except SystemExit as e:
            status = 'systemexit %s' % e
            log('SYSTEMEXIT', tid, e)
            with open(os.path.join(Q, 'done.jsonl'), 'a') as f:
                f.write(json.dumps(dict(id=tid, status=status, cpu=time.process_time() - c0, wall=time.time() - w0)) + '\n')
            raise
        except Exception as e:
            status = 'error %r' % e
            log('ERROR', tid, traceback.format_exc())
        with open(os.path.join(Q, 'done.jsonl'), 'a') as f:
            f.write(json.dumps(dict(id=tid, status=status, info=info, cpu=time.process_time() - c0,
                                    wall=time.time() - w0, end=time.strftime('%H:%M:%S'))) + '\n')
        log('END', tid, status, 'cpu %.0f wall %.0f' % (time.process_time() - c0, time.time() - w0))
        idle0 = time.time()


if __name__ == '__main__':
    main()
