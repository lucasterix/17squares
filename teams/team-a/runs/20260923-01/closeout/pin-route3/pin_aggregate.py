"""Aggregate the sharded replays of closeout/pin-route3 and perform the GLOBAL checks of the adversary's
xverify.main (re-implemented here in the same form, disclosed): domain.json, task 0 = root pair, every task's r/jb
equal to the domain, unique child ids, {child ids} = {task ids} - {0}, every task replayed exactly once with no
failure / repair / incompleteness, and per-task leaf counts equal to the producer's stored counts.
Also compares totals with the adversary's own earlier summaries (xaudit-core-plus-x/out/xreplay_r{0,1}_summary.json)
and the per-task leaf counts in the producer's verify_progress.jsonl (information only).

Usage (from this directory):  /opt/homebrew/bin/python3 pin_aggregate.py
Writes out/pinned_replay.json (the JSON table).  Exit 0 iff both certificates r0_jb and r1_jb are VALID, every one
of the 41 files is pinned and unchanged since hashing, and the control behaves as a control.
"""
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
CERT = os.path.normpath(os.path.join(HERE, "../../core-plus-x/cert2"))
ADV = os.path.normpath(os.path.join(HERE, "../../xaudit-core-plus-x/out"))
ROOTS = ([1, 0, 0, 0, 0, 0, 0], [2, 0, 0, 0, 0, 0, 0])


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def load_runlog():
    rl = {}
    p = os.path.join(HERE, "out/runlog.jsonl")
    if os.path.exists(p):
        for line in open(p):
            if line.startswith("{"):
                o = json.loads(line)
                rl.setdefault((o["dir"], o["file"]), []).append(o)
    return rl


def main():
    hashes = json.load(open(os.path.join(HERE, "out/hashes.json")))
    pinned = {os.path.basename(os.path.dirname(r["path"])) + "/" + os.path.basename(r["path"]): r
              for r in hashes["files"] if r["kind"] == "certificate"}
    runlog = load_runlog()
    table, dirs = [], {}
    allok = True
    for d in ("r1_jb", "r0_jb", "ctl_r0_nojb"):
        cd = os.path.join(CERT, d)
        dom = json.load(open(os.path.join(cd, "domain.json")))
        tasks, owner = {}, {}
        for fn in sorted(os.listdir(cd)):
            if fn.startswith("tasks_"):
                for line in open(os.path.join(cd, fn)):
                    if line.strip():
                        t = json.loads(line)
                        assert t["id"] not in tasks
                        tasks[t["id"]] = t
                        owner[t["id"]] = fn
        child_ids = [c for t in tasks.values() for c in t["child_ids"]]
        g = {"domain": dom, "tasks": len(tasks),
             "root_ok": 0 in tasks and (tasks[0]["box1"], tasks[0]["box2"]) == ROOTS,
             "r_jb_consistent": all(t["r"] == dom["r"] and t["jb"] == dom["jb"] for t in tasks.values()),
             "child_ids_unique": len(child_ids) == len(set(child_ids)),
             "children_equal_tasks_minus_root": set(child_ids) == set(tasks) - {0},
             "children_not_stored": len(set(child_ids) - set(tasks))}
        recs = {}
        for fn in sorted(set(owner.values())):
            ck = os.path.join(HERE, "out/ckpt", d + "__" + fn)
            if os.path.exists(ck):
                for line in open(ck):
                    try:
                        o = json.loads(line)
                    except ValueError:
                        continue
                    recs[o["id"]] = o
        g["replayed"] = sum(1 for i in tasks if i in recs)
        rs = [recs[i] for i in tasks if i in recs]
        reasons = {}
        for o in rs:
            for k, v in o["reasons"].items():
                reasons[k] = reasons.get(k, 0) + v
        g.update({"leaves": sum(o["kills"] for o in rs), "producer_leaves": sum(sum(t["stats"].values())
                  for t in tasks.values()), "repairs": sum(o["repairs"] for o in rs),
                  "failures": sum(o["nfails"] for o in rs),
                  "incomplete": sum(1 for o in rs if not o["complete"]),
                  "per_task_kill_mismatches": sum(1 for o in rs if o["kills"] != sum(tasks[o["id"]]["stats"].values())),
                  "reasons": dict(sorted(reasons.items()))})
        vp = os.path.join(cd, "verify_progress.jsonl")
        if os.path.exists(vp):
            pk = {}
            for line in open(vp):
                o = json.loads(line)
                pk[o["id"]] = o["kills"]
            g["producer_verify_progress_mismatches"] = sum(1 for i in tasks if i in recs and pk.get(i) != recs[i]["kills"])
        adv = os.path.join(ADV, "xreplay_%s_summary.json" % d.split("_")[0]) if dom["jb"] else None
        if adv and os.path.exists(adv):
            a = json.load(open(adv))
            g["adversary_earlier_summary_agrees"] = (a["leaves"] == g["leaves"] and a["tasks"] == g["tasks"]
                                                  and a["reasons"] == g["reasons"])
        if dom["jb"]:
            g["VALID"] = (dom == {"r": dom["r"], "jb": True} and g["root_ok"] and g["r_jb_consistent"]
                          and g["child_ids_unique"] and g["children_equal_tasks_minus_root"]
                          and g["replayed"] == g["tasks"] and g["failures"] == 0 and g["repairs"] == 0
                          and g["incomplete"] == 0 and g["per_task_kill_mismatches"] == 0)
            allok &= g["VALID"]
        else:
            fails_ok = all(set(o["fails"]) <= {"U mismatch with child task record"} for o in rs)
            g["CONTROL_AS_EXPECTED"] = (g["replayed"] == g["tasks"] and g["repairs"] == 0 and fails_ok
                                        and g["failures"] == g["children_not_stored"] > 0
                                        and g["per_task_kill_mismatches"] == 0)
            allok &= g["CONTROL_AS_EXPECTED"]
        dirs[d] = g
        # per-file rows
        files = ["domain.json"] + sorted(set(owner.values())) + (["verify_progress.jsonl"] if os.path.exists(vp) else [])
        for fn in files:
            key = d + "/" + fn
            now = sha(os.path.join(cd, fn))
            row = {"file": "core-plus-x/cert2/" + key, "sha256": now, "pinned_sha256": pinned[key]["sha256"],
                   "unchanged_since_pin": now == pinned[key]["sha256"],
                   "matches_git_7bac6d4": pinned[key]["matches_7bac6d4"]}
            allok &= row["unchanged_since_pin"] and row["matches_git_7bac6d4"]
            if fn.startswith("tasks_"):
                mine = [i for i in tasks if owner[i] == fn]
                rr = [recs[i] for i in mine if i in recs]
                inv = runlog.get((d, fn), [])
                row.update({"role": "task shard", "tasks": len(mine), "replayed": len(rr),
                            "leaves_adversary_kernel": sum(o["kills"] for o in rr),
                            "leaves_producer_stats": sum(sum(tasks[i]["stats"].values()) for i in mine),
                            "per_task_kill_mismatches": sum(1 for o in rr if not o["kills_match"]),
                            "failures": sum(o["nfails"] for o in rr), "repairs": sum(o["repairs"] for o in rr),
                            "open_leaves_no_child_task": sum(o["missing_child_tasks"] for o in rr),
                            "invocations": [{"command": z["command"], "exit": z["exit"], "wall_s": z["wall_s"]}
                                            for z in inv],
                            "wall_s_total": sum(z["wall_s"] for z in inv),
                            "kernel_cpu_s": round(sum(o["sec"] for o in rr), 1)})
            elif fn == "domain.json":
                row.update({"role": "domain (checked: %s)" % json.dumps(dom)})
            else:
                row.update({"role": "producer verifier progress (information only; compared per task)"})
            table.append(row)
    out = {"input_commit": "7bac6d4", "kernel": hashes["kernel"], "n_certificate_files": len(table),
           "directories": dirs, "files": table, "ALL_OK": bool(allok and len(table) == 41)}
    json.dump(out, open(os.path.join(HERE, "out/pinned_replay.json"), "w"), indent=1)
    for d, g in dirs.items():
        print(d, {k: v for k, v in g.items() if k not in ("reasons", "domain")})
    print("files pinned: %d" % len(table))
    print("PINNED REPLAY ALL OK" if out["ALL_OK"] else "PINNED REPLAY NOT (YET) OK")
    sys.exit(0 if out["ALL_OK"] else 1)


if __name__ == "__main__":
    main()
