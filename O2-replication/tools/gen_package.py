#!/usr/bin/env python3
"""Generate the O2 replication package from the original workspace (run on the original Mac only; read-only there).

  python3 tools/gen_package.py items            copy checker sources, write run.sh/build.sh/expected.txt/RUNTIME.md
  python3 tools/gen_package.py data             write data/DATA_FILES.sha256 (list of all data files + SHA-256)
  python3 tools/gen_package.py tarball          build data/replication_data.tar.gz (+ .sha256) from that list
  python3 tools/gen_package.py manifest         write MANIFEST.sha256 over the package files (not the tarball)

Nothing is ever written outside the package directory.
"""
import fnmatch, hashlib, io, json, os, shutil, stat, sys, tarfile, gzip, time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from genlib import WSO, sha256_file, resolve_expect, step_cpu, gen_run_sh  # noqa: E402
import items_a, items_b, items_c  # noqa: E402

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXCL = ["__pycache__", "*.pyc", ".DS_Store", ".numba_cache"]
FORBIDDEN_PREFIX = ["phase2/external/", "phase2/checkpoints/", "phase1/checkpoints/", "phase2/progress/",
                    "phase1/progress/", "checkpoints/", "design/", "assess/", "work/", "provenance/"]
FORBIDDEN_NAME = ["jlevy", "exp-231", "exp_231", "exp231"]


def all_items():
    return [items_a.item01(), items_a.item02(), items_a.item03(), items_a.item04(), items_a.item05(),
            items_b.item06(), items_b.item07(), items_b.item08(),
            items_c.item09(), items_c.item10()]


def excluded(rel):
    parts = rel.split("/")
    return any(fnmatch.fnmatch(p, pat) for p in parts for pat in EXCL)


def expand(entries):
    """workspace-relative file list from entries ('path', 'DIR:path', 'GLOB:pattern')"""
    out = []
    for e in entries:
        if e.startswith("DIR:"):
            base = e[4:]
            for root, dirs, files in os.walk(os.path.join(WSO, base)):
                dirs.sort()
                for f in sorted(files):
                    rel = os.path.relpath(os.path.join(root, f), WSO)
                    if not excluded(rel):
                        out.append(rel)
        elif e.startswith("GLOB:"):
            import glob
            for p in sorted(glob.glob(os.path.join(WSO, e[5:]))):
                if os.path.isfile(p):
                    rel = os.path.relpath(p, WSO)
                    if not excluded(rel):
                        out.append(rel)
        else:
            if not os.path.isfile(os.path.join(WSO, e)):
                raise SystemExit("missing file: " + e)
            out.append(e)
    for rel in out:
        low = rel.lower()
        if any(low.startswith(f) for f in FORBIDDEN_PREFIX) or any(f in low for f in FORBIDDEN_NAME):
            raise SystemExit("forbidden path in package: " + rel)
    return out


def write(path, text, mode=0o644):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        f.write(text)
    os.chmod(path, mode)


def fmt_h(s):
    return "%.2f CPU-h" % (s / 3600.0)


def do_items(only=None):
    summary = []
    for it in all_items():
        if only and it["id"] not in only:
            continue
        idir = os.path.join(PKG, "items", it["id"])
        # --- sources (verbatim copies)
        srcdir = os.path.join(idir, "src")
        if os.path.isdir(srcdir):
            shutil.rmtree(srcdir)
        src = expand(it["src"])
        lines = []
        for rel in src:
            sp = os.path.join(WSO, rel)
            dp = os.path.join(srcdir, rel)
            os.makedirs(os.path.dirname(dp), exist_ok=True)
            shutil.copyfile(sp, dp)
            os.chmod(dp, 0o755 if os.stat(sp).st_mode & stat.S_IXUSR else 0o644)
            h1, h2 = sha256_file(sp), sha256_file(dp)
            assert h1 == h2, rel
            lines.append("%s  %s" % (h1, rel))
        write(os.path.join(idir, "SOURCES.sha256"),
              "# SHA-256 of the checker sources copied verbatim from the original workspace (path relative to its root)\n"
              + "\n".join(lines) + "\n")
        # --- data list
        data = expand(it["data"])
        dl = []
        tot = 0
        for rel in data:
            sz = os.path.getsize(os.path.join(WSO, rel))
            tot += sz
            dl.append("%12d  %s" % (sz, rel))
        write(os.path.join(idir, "DATA.txt"), "# data files of this item inside data/replication_data.tar.gz "
              "(bytes, workspace-relative path); %d files, %.1f MB\n" % (len(dl), tot / 1e6) + "\n".join(dl) + "\n")
        it["_data"] = data
        it["_data_bytes"] = tot
        # --- steps: expected lines + cpu
        steps = it["steps"]
        tot_cpu, n_steps, unknown = 0.0, 0, []
        for st in steps:
            if st.get("name") is None:
                continue
            n_steps += 1
            st["_expect"] = resolve_expect(st, it["id"])
            c, note = step_cpu(st)
            st["_cpu"] = c
            st["_cpu_note"] = note
            if st.get("smoke") != "only":
                if c is None:
                    unknown.append(st["name"])
                else:
                    tot_cpu += c
        write(os.path.join(idir, "run.sh"), gen_run_sh(it, steps, it.get("run_header", [])), 0o755)
        # --- build.sh
        write(os.path.join(idir, "build.sh"),
              "#!/usr/bin/env bash\n# %s: build/preparation of the checkers (exact compiler flags of the original runs)\n"
              "# GENERATED by tools/gen_package.py. Called by ../../verify_all.sh after data unpacking and relocation.\n"
              "set -euo pipefail\nsource \"$(dirname \"${BASH_SOURCE[0]}\")/../../lib/common.sh\"\n" % it["id"]
              + it["build"].lstrip("\n"), 0o755)
        # --- expected.txt
        ex = ["# %s: %s" % (it["id"], it["title"]),
              "# Expected exit code and expected output lines of every checker invocation (from the original logs).",
              "# Columns: step | expected exit | smoke | CPU s on the original Mac (source) | original log",
              "# EXPECT lines must appear verbatim in the step's output (results/<item>/<step>.log).", ""]
        for st in steps:
            if st.get("comment"):
                ex.append("")
                ex.append("## " + st["comment"])
            if st.get("name") is None:
                continue
            sm = {"only": "smoke-only", True: "smoke"}.get(st.get("smoke"), "-")
            cpu = "?" if st["_cpu"] is None else "%.0f" % st["_cpu"]
            ex.append("%s | exit %s | %s | cpu %s (%s) | %s" % (st["name"], st["exp"], sm, cpu, st["_cpu_note"],
                                                                st.get("log") or "-"))
            if st.get("note"):
                ex.append("    note: " + st["note"])
            for e in st["_expect"]:
                ex.append("    EXPECT: " + e.replace(WSO, "$WS"))
        write(os.path.join(idir, "expected.txt"), "\n".join(ex) + "\n")
        # --- RUNTIME.md
        rt = ["# %s: runtime" % it["id"], "",
              "Sum of the CPU times of the full-run steps as recorded on the original Mac (Apple M-series, 10 cores, "
              "heavily loaded; Python 3.14.6, Node v26, Apple clang 21, rustc 1.98.1):", "",
              "- steps in the full run: %d" % sum(1 for s in steps if s.get("name") and s.get("smoke") != "only"),
              "- recorded CPU: %.0f s = %s" % (tot_cpu, fmt_h(tot_cpu)),
              "- steps without a recorded time: %d%s" % (len(unknown), (" (" + ", ".join(unknown[:12]) +
                                                                          (" ..." if len(unknown) > 12 else "") + ")") if unknown else ""),
              "- estimate for the full item incl. unrecorded steps: %s" % it.get("cpu_estimate", fmt_h(tot_cpu)),
              "- data: %d files, %.1f MB uncompressed" % (len(data), it["_data_bytes"] / 1e6), ""]
        if it.get("cpu_extra_note"):
            rt += ["Notes: " + it["cpu_extra_note"], ""]
        rt += ["Per-step values: expected.txt (column cpu). Sources of the original numbers: " + it.get("readme", ""), ""]
        write(os.path.join(idir, "RUNTIME.md"), "\n".join(rt))
        n_full = sum(1 for s in steps if s.get("name") and s.get("smoke") != "only")
        n_smoke = sum(1 for s in steps if s.get("name") and s.get("smoke"))
        summary.append(dict(id=it["id"], title=it["title"], n_steps=n_steps, n_full=n_full, n_smoke=n_smoke, cpu_s=round(tot_cpu),
                            unknown=len(unknown), data_files=len(data), data_mb=round(it["_data_bytes"] / 1e6, 1),
                            cpu_estimate=it.get("cpu_estimate", fmt_h(tot_cpu))))
        print("%-26s steps %4d  cpu %8.0f s (%s)  unknown %3d  data %5d files %8.1f MB" % (
            it["id"], n_steps, tot_cpu, fmt_h(tot_cpu), len(unknown), len(data), it["_data_bytes"] / 1e6))
    if not only:
        json.dump(summary, open(os.path.join(PKG, "tools", "items_summary.json"), "w"), indent=1)
    return summary


def do_data():
    files = []
    for it in all_items():
        files += expand(it["data"])
    files = sorted(set(files))
    lines = ["# SHA-256 of every file in data/replication_data.tar.gz (paths relative to the workspace root = $WS)"]
    tot = 0
    for rel in files:
        lines.append("%s  %s" % (sha256_file(os.path.join(WSO, rel)), rel))
        tot += os.path.getsize(os.path.join(WSO, rel))
    write(os.path.join(PKG, "data", "DATA_FILES.sha256"), "\n".join(lines) + "\n")
    print("data files %d, %.1f MB uncompressed" % (len(files), tot / 1e6))


def do_tarball(level=6):
    lst = [l.split("  ", 1)[1].rstrip("\n") for l in open(os.path.join(PKG, "data", "DATA_FILES.sha256"))
           if l.strip() and not l.startswith("#")]
    out = os.path.join(PKG, "data", "replication_data.tar.gz")
    tmp = out + ".part"
    t0 = time.time()
    with open(tmp, "wb") as raw:
        with gzip.GzipFile(filename="", mode="wb", compresslevel=level, fileobj=raw, mtime=0) as gz:
            with tarfile.open(fileobj=gz, mode="w", format=tarfile.PAX_FORMAT) as tar:
                for rel in lst:
                    sp = os.path.join(WSO, rel)
                    ti = tar.gettarinfo(sp, arcname=rel)
                    ti.uid = ti.gid = 0
                    ti.uname = ti.gname = ""
                    ti.mtime = int(os.path.getmtime(sp))
                    ti.mode = 0o644
                    with open(sp, "rb") as fh:
                        tar.addfile(ti, fh)
    os.replace(tmp, out)
    h = sha256_file(out)
    write(out + ".sha256", "%s  replication_data.tar.gz\n" % h)
    print("tarball %s: %.1f MB, sha256 %s, %.0f s" % (out, os.path.getsize(out) / 1e6, h, time.time() - t0))


def do_manifest():
    skip_top = {"work", "results", "venv", "_scratch", "smoke_work"}
    lines = []
    for root, dirs, files in os.walk(PKG):
        rel_root = os.path.relpath(root, PKG)
        if rel_root == ".":
            dirs[:] = sorted(d for d in dirs if d not in skip_top)
        else:
            dirs.sort()
        for f in sorted(files):
            rel = os.path.normpath(os.path.join(rel_root, f))
            if rel in ("MANIFEST.sha256", "data/replication_data.tar.gz", "data/replication_data.tar.gz.part") or excluded(rel):
                continue
            lines.append("%s  %s" % (sha256_file(os.path.join(root, f)), rel))
    write(os.path.join(PKG, "MANIFEST.sha256"), "\n".join(lines) + "\n")
    print("MANIFEST.sha256: %d files" % len(lines))


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "items"
    if cmd == "items":
        do_items(set(sys.argv[2:]) or None)
    elif cmd == "data":
        do_data()
    elif cmd == "tarball":
        do_tarball()
    elif cmd == "manifest":
        do_manifest()
    else:
        sys.exit(__doc__)
