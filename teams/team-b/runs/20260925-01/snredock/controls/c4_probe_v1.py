"""Stage-0 control (4) probe, version c4_probe_v1.  Runs as a controller task (inside the stage job).

  grandchild --burn S --out F : spawns ONE child that burns S CPU-seconds (busy loop on time.process_time) and
      reports its own process_time; the parent itself stays idle.  The controller's task_end cpu_s (job accounting)
      must include the child's CPU (checked by stage0_c4_verify_v1.py).
  spawn-two --out F : tries to keep TWO children alive at the same time (each writes a marker file, then sleeps
      1.5 s).  With the controller's ActiveProcessLimit = 2 (this probe + 1 child) the second creation must fail
      (ERROR_NOT_ENOUGH_QUOTA = 1816) and its marker must not exist.
"""
import argparse, json, os, subprocess, sys, time

BURN = "import sys,time,json\nt=time.process_time()\nwhile time.process_time()-t<float(sys.argv[1]): pass\nprint(json.dumps({'child_cpu_s': time.process_time()-t}))\n"
SLEEP = "import sys,time\nopen(sys.argv[1],'w').write('ran')\ntime.sleep(1.5)\n"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('mode', choices=['grandchild', 'spawn-two'])
    ap.add_argument('--burn', type=float, default=1.0)
    ap.add_argument('--out', required=True)
    a = ap.parse_args()
    out = {'mode': a.mode, 'probe_pid': os.getpid()}
    if a.mode == 'grandchild':
        p = subprocess.run([sys.executable, '-c', BURN, str(a.burn)], capture_output=True, text=True)
        out['child_exit'] = p.returncode
        out['child'] = json.loads(p.stdout) if p.returncode == 0 else {'stderr': p.stderr[-500:]}
        out['parent_cpu_s'] = time.process_time()
    else:
        d = os.path.dirname(os.path.abspath(a.out))
        os.makedirs(d, exist_ok=True)
        res, procs = [], []
        for k in range(2):
            marker = os.path.join(d, f'spawn_two_marker_{k}.txt')
            if os.path.exists(marker):
                os.remove(marker)
            try:
                procs.append(subprocess.Popen([sys.executable, '-c', SLEEP, marker]))
                res.append({'k': k, 'spawn': 'ok'})
            except OSError as e:
                res.append({'k': k, 'spawn': 'OSError', 'winerror': getattr(e, 'winerror', None), 'errno': e.errno})
        for q in procs:
            q.wait()
        for r in res:
            r['marker_exists'] = os.path.exists(os.path.join(d, f"spawn_two_marker_{r['k']}.txt"))
        out['attempts'] = res
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    with open(a.out, 'x', encoding='utf-8', newline='\n') as f:
        json.dump(out, f, indent=1)
        f.write('\n')
    print(json.dumps(out))
    return 0


if __name__ == '__main__':
    sys.exit(main())
