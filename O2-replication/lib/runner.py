#!/usr/bin/env python3
"""O2-replication step runner.

Collects the steps of the selected items (each items/<nn>-<name>/run.sh, sourced in LIST mode, appends
STEP/EXPECT records to a step file), executes them with a bounded number of parallel jobs and a memory budget,
measures the CPU time of every step (os.wait4 rusage of the step's process tree), compares exit codes and expected
output lines, and writes a JSON report.

Usage (normally called by verify_all.sh or an item's run.sh):
  runner.py --pkg DIR --ws DIR --out DIR [-j N] [--mem-gb M] [--nice N] [--smoke] [--items 01,02,...]
            [--filter REGEX] [--report FILE] [--dry-run]

Only the Python standard library is used.
"""
import argparse, json, os, re, shlex, subprocess, sys, threading, time, datetime, platform, shutil

HERE = os.path.dirname(os.path.abspath(__file__))


def list_items(pkg):
    d = os.path.join(pkg, "items")
    return sorted(x for x in os.listdir(d) if os.path.isfile(os.path.join(d, x, "run.sh")))


def select_items(pkg, spec):
    allit = list_items(pkg)
    if not spec:
        return allit
    want = [s.strip() for s in spec.split(",") if s.strip()]
    out = []
    for w in want:
        m = [x for x in allit if x == w or x.startswith(w + "-") or x.split("-", 1)[0] == w.zfill(2)]
        if not m:
            sys.exit("unknown item: %s (known: %s)" % (w, ", ".join(allit)))
        out += [x for x in m if x not in out]
    return out


def collect_steps(pkg, ws, out, item, smoke):
    """Source run.sh in LIST mode; returns list of step dicts."""
    stepfile = os.path.join(out, item, "_steps.tsv")
    os.makedirs(os.path.dirname(stepfile), exist_ok=True)
    open(stepfile, "w").close()
    env = dict(os.environ)
    env.update(REPL_MODE="list", REPL_STEPFILE=stepfile, REPL_PKG=pkg, WS=ws, REPL_SMOKE="1" if smoke else "0")
    r = subprocess.run(["bash", os.path.join(pkg, "items", item, "run.sh")], env=env,
                       stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    if r.returncode != 0:
        raise RuntimeError("listing steps of %s failed (exit %d):\n%s" % (item, r.returncode, r.stdout[-2000:]))
    steps, order = {}, []
    for line in open(stepfile):
        f = line.rstrip("\n").split("\t")
        if f[0] == "STEP":
            _, name, exp, mem, flags, cwd, cmd = f
            if name in steps:
                raise RuntimeError("duplicate step name %s in %s" % (name, item))
            steps[name] = dict(item=item, name=name, expected=exp, mem_gb=float(mem), flags=flags.split(",") if flags else [],
                               cwd=cwd, cmd=cmd, expect_lines=[])
            order.append(name)
        elif f[0] == "EXPECT":
            _, name, txt = f
            steps[name]["expect_lines"].append(txt)
    sel = []
    for n in order:
        s = steps[n]
        in_smoke = "smoke" in s["flags"] or "smoke_only" in s["flags"]
        if smoke and in_smoke:
            sel.append(s)
        elif not smoke and "smoke_only" not in s["flags"]:
            sel.append(s)
    return sel


def run_one(s, out, nice, base_env):
    logdir = os.path.join(out, s["item"])
    os.makedirs(logdir, exist_ok=True)
    log = os.path.join(logdir, s["name"] + ".log")
    cmd = s["cmd"]
    if nice:
        cmd = "exec nice -n %d bash -c %s" % (nice, shlex.quote(cmd))
    t0 = time.time()
    with open(log, "w") as fh:
        fh.write("# step %s/%s  cwd=%s\n# cmd: %s\n# started %s\n" % (s["item"], s["name"], s["cwd"], s["cmd"],
                                                                       datetime.datetime.now().isoformat(timespec="seconds")))
        fh.flush()
        try:
            p = subprocess.Popen(["bash", "-c", cmd], cwd=s["cwd"], stdout=fh, stderr=subprocess.STDOUT, env=base_env)
            _, status, ru = os.wait4(p.pid, 0)
            p.returncode = os.waitstatus_to_exitcode(status)
            rc = p.returncode
            cpu = ru.ru_utime + ru.ru_stime
            maxrss = ru.ru_maxrss
        except Exception as e:  # cwd missing etc.
            fh.write("\n# RUNNER ERROR: %r\n" % (e,))
            rc, cpu, maxrss = 127, 0.0, 0
    wall = time.time() - t0
    try:
        text = open(log, errors="replace").read()
    except OSError:
        text = ""
    missing = [x for x in s["expect_lines"] if x not in text]
    exp = s["expected"]
    if exp == "x":
        ok_exit = True
    else:
        ok_exit = (str(rc) == exp)
    info = (exp == "x")
    # maxrss: bytes on macOS, kilobytes on Linux
    rss_mb = maxrss / (1024 * 1024) if sys.platform == "darwin" else maxrss / 1024
    res = dict(item=s["item"], name=s["name"], expected_exit=exp, actual_exit=rc, exit_ok=ok_exit,
               expect_lines=s["expect_lines"], expect_lines_missing=missing,
               ok=(ok_exit and not missing) or info, informational=info,
               cpu_s=round(cpu, 2), wall_s=round(wall, 2), max_rss_mb=round(rss_mb, 1),
               log=os.path.relpath(log, out), cmd=s["cmd"], cwd=s["cwd"])
    with open(log, "a") as fh:
        fh.write("\n# exit %d (expected %s) cpu %.1fs wall %.1fs -> %s%s\n" % (
            rc, exp, cpu, wall, "OK" if res["ok"] else "UNEXPECTED",
            "" if not missing else "  MISSING LINES: %r" % missing))
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pkg", required=True)
    ap.add_argument("--ws", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("-j", type=int, default=1)
    ap.add_argument("--mem-gb", type=float, default=0.0, help="memory budget for concurrently running steps (0 = auto)")
    ap.add_argument("--nice", type=int, default=0)
    ap.add_argument("--smoke", action="store_true")
    ap.add_argument("--items", default="")
    ap.add_argument("--filter", default="", help="regex on item/step name")
    ap.add_argument("--report", default="")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--skip-items", default="", help="comma list of items to mark NOT_RUN (e.g. failed builds)")
    a = ap.parse_args()
    pkg, ws, out = map(os.path.abspath, (a.pkg, a.ws, a.out))
    os.makedirs(out, exist_ok=True)
    items = select_items(pkg, a.items)
    skip = set(x for x in a.skip_items.split(",") if x)
    mem_budget = a.mem_gb
    if mem_budget <= 0:
        mem_budget = max(4.0, 0.75 * phys_mem_gb())
    steps, listing_errors = [], {}
    for it in items:
        if it in skip:
            continue
        try:
            steps += collect_steps(pkg, ws, out, it, a.smoke)
        except Exception as e:
            listing_errors[it] = str(e)
    if a.filter:
        rx = re.compile(a.filter)
        steps = [s for s in steps if rx.search(s["item"] + "/" + s["name"])]
    if a.dry_run:
        for s in steps:
            print("%-18s %-40s exp=%-2s mem=%-4g cwd=%s\n    %s" % (s["item"], s["name"], s["expected"], s["mem_gb"], s["cwd"], s["cmd"]))
        print("%d steps" % len(steps))
        return 0
    base_env = dict(os.environ)
    base_env.update(WS=ws, REPL_PKG=pkg, PYTHONDONTWRITEBYTECODE="1", OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1",
                    MKL_NUM_THREADS="1", NUMBA_NUM_THREADS="1", VECLIB_MAXIMUM_THREADS="1")
    # heaviest first (by recorded CPU hint in flags cpu=<s>), to shorten the tail
    def cpu_hint(s):
        for f in s["flags"]:
            if f.startswith("cpu="):
                return float(f[4:])
        return 0.0
    queue = sorted(steps, key=lambda s: -cpu_hint(s))
    results, lock = [], threading.Lock()
    finished, in_flight = set(), set()
    running = {"n": 0, "mem": 0.0}
    cond = threading.Condition(lock)
    t_start = time.time()
    total = len(queue)

    def worker():
        while True:
            with cond:
                while True:
                    if not queue:
                        return
                    # first step that fits into the memory budget (or anything if nothing runs)
                    pick = None
                    queued = set(q["item"] + "/" + q["name"] for q in queue)
                    for i, s in enumerate(queue):
                        deps = [s["item"] + "/" + f[6:] for f in s["flags"] if f.startswith("after=")]
                        # a dependency blocks only while it is still queued or running (filtered-out ones do not)
                        if any(d not in finished and (d in queued or d in in_flight) for d in deps):
                            continue
                        if running["n"] == 0 or running["mem"] + s["mem_gb"] <= mem_budget:
                            pick = i
                            break
                    if pick is None and running["n"] == 0 and queue:
                        pick = 0  # dependency cycle (should not happen): run in order
                    if pick is not None:
                        s = queue.pop(pick)
                        running["n"] += 1
                        running["mem"] += s["mem_gb"]
                        in_flight.add(s["item"] + "/" + s["name"])
                        break
                    cond.wait()
            r = run_one(s, out, a.nice, base_env)
            with cond:
                running["n"] -= 1
                running["mem"] -= s["mem_gb"]
                results.append(r)
                finished.add(r["item"] + "/" + r["name"])
                in_flight.discard(r["item"] + "/" + r["name"])
                done = len(results)
                print("[%4d/%d %6.0fs] %-16s %-42s exit %-3s exp %-2s cpu %8.1fs %s" % (
                    done, total, time.time() - t_start, r["item"], r["name"], r["actual_exit"], r["expected_exit"],
                    r["cpu_s"], "OK" if r["ok"] else "UNEXPECTED"), flush=True)
                cond.notify_all()

    ths = [threading.Thread(target=worker) for _ in range(max(1, a.j))]
    for t in ths:
        t.start()
    for t in ths:
        t.join()
    # per-item summary
    order = {s["item"] + "/" + s["name"]: i for i, s in enumerate(steps)}
    results.sort(key=lambda r: order[r["item"] + "/" + r["name"]])
    per = {}
    for it in items:
        rs = [r for r in results if r["item"] == it]
        if it in skip:
            st = "NOT_RUN"
        elif it in listing_errors:
            st = "LIST_ERROR"
        elif not rs:
            st = "NO_STEPS"
        elif all(r["ok"] for r in rs):
            st = "PASS"
        else:
            st = "FAIL"
        per[it] = dict(status=st, n_steps=len(rs), n_ok=sum(1 for r in rs if r["ok"]),
                       n_unexpected=sum(1 for r in rs if not r["ok"]),
                       cpu_s_total=round(sum(r["cpu_s"] for r in rs), 1),
                       listing_error=listing_errors.get(it), steps=rs)
    rep = dict(kind="smoke" if a.smoke else "full", finished=datetime.datetime.now().isoformat(timespec="seconds"),
               wall_s=round(time.time() - t_start, 1), parallel_jobs=a.j, mem_budget_gb=mem_budget, nice=a.nice,
               items=per,
               all_as_expected=all(v["status"] == "PASS" for v in per.values()),
               cpu_s_total=round(sum(v["cpu_s_total"] for v in per.values()), 1))
    rp = a.report or os.path.join(out, "runner_report.json")
    json.dump(rep, open(rp, "w"), indent=1)
    print("items: " + ", ".join("%s=%s" % (k, v["status"]) for k, v in per.items()))
    print("ALL_AS_EXPECTED=%s  cpu total %.1f s (%.2f CPU-h)" % ("yes" if rep["all_as_expected"] else "NO",
                                                                  rep["cpu_s_total"], rep["cpu_s_total"] / 3600))
    return 0 if rep["all_as_expected"] else 1


def phys_mem_gb():
    try:
        if sys.platform == "darwin":
            return int(subprocess.run(["sysctl", "-n", "hw.memsize"], capture_output=True, text=True).stdout) / 2**30
        return os.sysconf("SC_PAGE_SIZE") * os.sysconf("SC_PHYS_PAGES") / 2**30
    except Exception:
        return 8.0


if __name__ == "__main__":
    sys.exit(main())
