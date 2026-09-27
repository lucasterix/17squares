#!/usr/bin/env python3
"""Assemble REPLICATION_RESULT.json (or SMOKE_RESULT.json) from the runner report, the build statuses and the
platform / toolchain information. Run with the venv python so that the package versions are those used."""
import argparse, datetime, json, os, platform, subprocess, sys


def sh(cmd):
    try:
        r = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=60)
        return (r.stdout.strip() or r.stderr.strip()).splitlines()[0] if (r.stdout.strip() or r.stderr.strip()) else ""
    except Exception as e:  # noqa: BLE001
        return "ERROR %r" % (e,)


def sh_all(cmd):
    try:
        r = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=60)
        return (r.stdout + r.stderr).strip()
    except Exception as e:  # noqa: BLE001
        return "ERROR %r" % (e,)


def cpu_model():
    if sys.platform == "darwin":
        return sh("sysctl -n machdep.cpu.brand_string")
    try:
        for line in open("/proc/cpuinfo"):
            if line.lower().startswith("model name"):
                return line.split(":", 1)[1].strip()
    except OSError:
        pass
    return platform.processor()


def mem_gb():
    try:
        if sys.platform == "darwin":
            return round(int(sh("sysctl -n hw.memsize")) / 2**30, 1)
        return round(os.sysconf("SC_PAGE_SIZE") * os.sysconf("SC_PHYS_PAGES") / 2**30, 1)
    except Exception:  # noqa: BLE001
        return None


def pkg_versions():
    import importlib.metadata as md
    out = {}
    for p in ["python-flint", "mpmath", "numpy", "sympy", "gmpy2", "scipy", "numba", "llvmlite", "highspy"]:
        try:
            out[p] = md.version(p)
        except md.PackageNotFoundError:
            out[p] = None
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pkg", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--runner-report", required=True)
    ap.add_argument("--builds", required=True, help="json file {item: {exit:..., log:...}}")
    ap.add_argument("--result", required=True)
    ap.add_argument("--data-sha256", default="")
    ap.add_argument("--jobs", type=int, default=1)
    ap.add_argument("--smoke", action="store_true")
    a = ap.parse_args()
    rep = json.load(open(a.runner_report)) if os.path.exists(a.runner_report) else {"items": {}}
    builds = json.load(open(a.builds)) if os.path.exists(a.builds) else {}
    cxx = os.environ.get("CXX", "c++")
    tool = dict(
        python=sys.version.split()[0], python_executable=sys.executable, packages=pkg_versions(),
        node=sh("${NODE:-node} --version"), rustc=sh("rustc --version"), cargo=sh("${CARGO:-cargo} --version"),
        cxx=cxx, cxx_version=sh_all(cxx + " --version").splitlines()[:2],
        cc_default=sh("cc --version"), tar=sh("tar --version"), gzip=sh("gzip --version"))
    plat = dict(system=platform.system(), release=platform.release(), version=platform.version(),
                machine=platform.machine(), cpu_model=cpu_model(), cpu_count=os.cpu_count(), mem_gb=mem_gb(),
                hostname_hash=None, libc=" ".join(platform.libc_ver()) if sys.platform.startswith("linux") else None,
                uname=sh("uname -a"))
    items = {}
    manifest_items = sorted(set(list(rep.get("items", {}).keys()) + list(builds.keys())))
    for it in manifest_items:
        r = rep.get("items", {}).get(it, {"status": "NOT_RUN", "steps": [], "cpu_s_total": 0})
        b = builds.get(it, {})
        st = r["status"]
        if b and b.get("exit") not in (0, None):
            st = "BUILD_FAILED"
        steps = [dict(name=s["name"], expected_exit=s["expected_exit"], actual_exit=s["actual_exit"], ok=s["ok"],
                      informational=s["informational"], expect_lines_missing=s["expect_lines_missing"],
                      cpu_s=s["cpu_s"], wall_s=s["wall_s"], max_rss_mb=s["max_rss_mb"], log=s["log"])
                 for s in r.get("steps", [])]
        items[it] = dict(status=st, build_exit=b.get("exit"), build_cpu_s=b.get("cpu_s"), build_log=b.get("log"),
                         n_steps=len(steps), n_ok=sum(1 for s in steps if s["ok"]),
                         n_unexpected=sum(1 for s in steps if not s["ok"]),
                         cpu_s_total=r.get("cpu_s_total", 0), steps=steps)
    res = dict(
        package="O2-replication", kind="smoke" if a.smoke else "full",
        created=datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
        data_tarball_sha256=a.data_sha256 or None, parallel_jobs=a.jobs,
        platform=plat, toolchain=tool,
        summary=dict(all_as_expected=bool(items) and all(v["status"] == "PASS" for v in items.values()),
                     items={k: v["status"] for k, v in items.items()},
                     n_steps=sum(v["n_steps"] for v in items.values()),
                     n_unexpected=sum(v["n_unexpected"] for v in items.values()),
                     cpu_s_total=round(sum(v["cpu_s_total"] or 0 for v in items.values()), 1),
                     cpu_h_total=round(sum(v["cpu_s_total"] or 0 for v in items.values()) / 3600, 3),
                     wall_s_runner=rep.get("wall_s")),
        items=items)
    json.dump(res, open(a.result, "w"), indent=1)
    print("wrote %s: all_as_expected=%s, %d steps, %d unexpected, %.2f CPU-h" % (
        a.result, res["summary"]["all_as_expected"], res["summary"]["n_steps"], res["summary"]["n_unexpected"],
        res["summary"]["cpu_h_total"]))
    for k, v in items.items():
        print("  %-22s %-12s %4d/%-4d ok  cpu %8.1f s" % (k, v["status"], v["n_ok"], v["n_steps"], v["cpu_s_total"] or 0))
    return 0 if res["summary"]["all_as_expected"] else 1


if __name__ == "__main__":
    sys.exit(main())
