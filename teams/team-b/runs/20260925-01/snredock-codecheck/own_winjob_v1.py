"""Non-author probe of winjob_v1 (snredock-codecheck): grandchild CPU accounting and the process limit.

Replay: python own_winjob_v1.py   (Windows; about 1 CPU-s)
1. Job(active_limit=2): spawn a python parent that runs a child burning 0.6 CPU-s; the job accounting must show
   >= 0.6 s (the child is a grandchild of this script, not spawned by the controller).
2. Same job type: a python parent that tries to hold TWO live children at once (parent + 2 children = 3 > 2):
   the second creation must fail (ERROR_NOT_ENOUGH_QUOTA 1816).
Writes own_winjob_v1.json.
"""
import json
import os
import subprocess
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
SN = os.path.join(os.path.dirname(HERE), 'snredock')
sys.path.insert(0, SN)
import winjob_v1 as W  # noqa: E402

BURN_PARENT = ("import subprocess,sys\n"
               "c=\"import time\\nt=time.process_time()\\nwhile time.process_time()-t<0.6: pass\\nprint(time.process_time()-t)\"\n"
               "r=subprocess.run([sys.executable,'-c',c],capture_output=True,text=True)\n"
               "print(r.stdout.strip())\n")
TWO_PARENT = ("import subprocess,sys,json\n"
              "out=[]\nps=[]\n"
              "for k in range(2):\n"
              "    try:\n"
              "        ps.append(subprocess.Popen([sys.executable,'-c','import time; time.sleep(1.0)']))\n"
              "        out.append('ok')\n"
              "    except OSError as e:\n"
              "        out.append('OSError %s' % getattr(e,'winerror',None))\n"
              "[p.wait() for p in ps]\n"
              "print(json.dumps(out))\n")


def main():
    res = {}
    j = W.Job(active_limit=2)
    p = j.spawn([sys.executable, '-c', BURN_PARENT], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    o, e = p.communicate(timeout=60)
    acc = j.accounting()
    j.close()
    res['grandchild'] = {'child_reported_cpu_s': o.decode().strip(), 'job_cpu_s': acc['cpu_s'], 'total_processes': acc['total_processes'],
                         'ok': acc['cpu_s'] >= 0.6 and acc['total_processes'] >= 2}
    j2 = W.Job(active_limit=2)
    p2 = j2.spawn([sys.executable, '-c', TWO_PARENT], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    o2, e2 = p2.communicate(timeout=60)
    j2.close()
    att = json.loads(o2.decode().strip()) if o2.strip() else []
    res['process_limit'] = {'attempts': att, 'stderr_tail': e2.decode()[-300:], 'ok': att == ['ok', 'OSError 1816']}
    res['PASS'] = res['grandchild']['ok'] and res['process_limit']['ok']
    with open(os.path.join(HERE, 'own_winjob_v1.json'), 'w', encoding='utf-8', newline='\n') as f:
        json.dump(res, f, indent=1)
        f.write('\n')
    print(json.dumps(res))
    return 0 if res['PASS'] else 1


if __name__ == '__main__':
    sys.exit(main())
