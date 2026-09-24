"""sk_verify.py -- per-record verification of the SI20 collection with my kernel (sk_strong.py on the copied
coupled kernel).  Sharded (records i with i % NSHARD == SHARD of every job), checkpointed, resumable.

Usage (from this directory, /opt/homebrew/bin/python3, never -O):
  python3 sk_verify.py SHARD NSHARD OUT.jsonl [JOBBASE ...]
JOBBASE = path without .header.json / .jsonl.gz; default: the 34 jobs pinned in INPUTS_SHA256.txt.
Every input file's sha256 is checked against INPUTS_SHA256.txt before use (pinned bytes = commit 431e83c).
One JSON line per record: job, i, sha (sha256 of the record line, 16 hex), v (PASS / FAIL / UNSUPPORTED),
n (exact leaves), e (empty-box leaves), mm (min normalised Farkas margin, float, information only),
ru (row-family use counts), why/path (failures: message and branch path to the failing leaf).
"""
import gzip
import hashlib
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import sk_strong as SK      # noqa: E402

KC, X = SK.KC, SK.X
PROD = os.path.normpath(os.path.join(HERE, "..", "..", "20260923-04", "c14-orbit20-2"))
HEADER_KEYS_OK = {"job", "si", "holes", "cells", "signs", "init", "depth", "sym01", "strong", "aa_pairs",
                  "ta_cores", "half", "seeds", "derived_from"}


def pinned():
    out = {}
    for line in open(os.path.join(HERE, "INPUTS_SHA256.txt")):
        h, rel = line.split()
        out[rel] = h
    return out


def sha_file(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def default_jobs(pins):
    return sorted(os.path.join(PROD, rel[: -len(".header.json")]) for rel in pins if rel.endswith(".header.json"))


def check_header(hdr):
    """returns (holes, cells, signs, strong, N) or raises (AssertionError -> FAIL, Unsupported)."""
    for k in hdr:
        if k in ("rank_cut", "s1_reduced"):
            raise KC.Unsupported("header device " + k)
        SK.need(k in HEADER_KEYS_OK, "unknown header key " + k)
    holes = SK.check_holes(hdr["holes"])
    SK.need(hdr.get("si") == 20, "not si 20")
    rep = sorted(X.hole_orbits()[20][0])
    SK.need(sorted(holes) == rep, "holes differ from the si-20 representative")
    cells, signs, strong = hdr["cells"], hdr["signs"], hdr["strong"]
    N = len(cells)
    SK.need(N in (1, 2) and len(signs) == N, "dimensions")
    uni, _ = SK.cell_universe([list(h) for h in holes])
    for c in cells:
        SK.need(c in uni, "cell not in the typed universe " + str(c))
    for g in signs:
        SK.need(g in (1, -1), "sign")
    SK.need(isinstance(hdr.get("sym01", False), bool), "sym01 flag")
    if hdr.get("sym01"):
        SK.need(N == 2 and cells[0] == cells[1] and signs[0] == signs[1], "sym01 needs equal cells and signs")
    return [list(h) for h in holes], cells, signs, strong, N


def main():
    shard, nshard, outp = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
    pins = pinned()
    jobs = sys.argv[4:] or default_jobs(pins)
    done = set()
    if os.path.exists(outp):
        for line in open(outp):
            try:
                r = json.loads(line)
            except ValueError:
                continue          # a torn last line of an interrupted run is ignored (re-done)
            done.add((r["job"], r["i"], r["sha"]))
    cnt = {}
    t_start = time.time()
    with open(outp, "a") as fh:
        for base in jobs:
            job = os.path.basename(base)
            hp, dp = base + ".header.json", base + ".jsonl.gz"
            relh, reld = os.path.relpath(hp, PROD), os.path.relpath(dp, PROD)
            if pins.get(relh) != sha_file(hp) or pins.get(reld) != sha_file(dp):
                raise SystemExit("input bytes differ from INPUTS_SHA256.txt: " + job)
            hdr = json.load(open(hp))
            hdr_err = None
            try:
                holes, cells, signs, strong, N = check_header(hdr)
            except (AssertionError, KC.Unsupported, KeyError) as e:
                hdr_err = e
            with gzip.open(dp, "rb") as g:
                lines = g.read().split(b"\n")
            if lines and lines[-1] == b"":
                lines.pop()
            for i, raw in enumerate(lines):
                if i % nshard != shard:
                    continue
                h = hashlib.sha256(raw).hexdigest()[:16]
                if (job, i, h) in done:
                    continue
                t0 = time.time()
                rec = {"job": job, "i": i, "sha": h}
                try:
                    if hdr_err is not None:
                        raise hdr_err
                    r = json.loads(raw)
                    if "rk" in r or "rkclip" in r:
                        raise KC.Unsupported("rank-cut record (rk / rkclip)")
                    SK.need(set(r.keys()) == {"box", "tree"}, "record keys " + str(sorted(r.keys())))
                    stt = SK.check_record(holes, cells, signs, r["box"], strong, r["tree"])
                    rec.update({"v": "PASS", "box": r["box"], "n": stt["leaves"], "e": stt["empty"],
                                "sp": stt["splits"], "csp": stt["core_splits"],
                                "mm": None if stt["minmarg"] is None else "%.6e" % float(stt["minmarg"]),
                                "ru": stt["rowuse"]})
                except KC.Unsupported as e:
                    rec.update({"v": "UNSUPPORTED", "why": str(e)[:300]})
                except KC.LeafFail as e:
                    rec.update({"v": "FAIL", "why": str(e.args[0])[:300],
                                "path": (e.args[1] if len(e.args) > 1 else [])[:60]})
                except (AssertionError, KeyError, ValueError, TypeError, ZeroDivisionError) as e:
                    rec.update({"v": "FAIL", "why": (type(e).__name__ + ": " + str(e))[:300]})
                rec["secs"] = round(time.time() - t0, 2)
                fh.write(json.dumps(rec, separators=(",", ":")) + "\n")
                fh.flush()
                cnt[rec["v"]] = cnt.get(rec["v"], 0) + 1
                if rec["v"] != "PASS":
                    print(job, i, rec["v"], rec.get("why", "")[:160], flush=True)
            print("job", job, "shard", shard, "done", dict(cnt), "elapsed %.0fs" % (time.time() - t_start), flush=True)
    print("SK_VERIFY shard", shard, "finished:", dict(cnt), flush=True)


if __name__ == "__main__":
    main()
