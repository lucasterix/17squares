"""Render out/pinned_replay.json as PINNED_REPLAY.txt (one row per certificate file).
Usage (from this directory): /opt/homebrew/bin/python3 make_pinned_txt.py"""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
J = json.load(open(os.path.join(HERE, "out/pinned_replay.json")))
L = ["PINNED REPLAY - Route III certificates core-plus-x/cert2 (input commit %s)" % J["input_commit"], "",
     "Kernel (non-author, xaudit-core-plus-x, byte-identical copies in kernel_copy/):"]
for f, k in J["kernel"].items():
    L.append("  %s sha256 %s (matches adversary pin: %s, matches 7bac6d4: %s)" % (f, k["adv_sha256"], k["matches_adv_pin"], k["adv_matches_7bac6d4"]))
L += ["", "Per-directory global checks:"]
for d, g in J["directories"].items():
    L.append("  %s: %s" % (d, json.dumps({k: v for k, v in g.items() if k != "reasons"})))
    L.append("    kernel kill reasons: %s" % json.dumps(g["reasons"]))
L += ["", "Per file: sha256 | role | tasks | leaves (adversary kernel / producer) | per-task mismatches | failures | repairs | open leaves | wall s | kernel cpu s | commands (exit codes)"]
for r in J["files"]:
    L.append("- %s" % r["file"])
    L.append("    sha256 %s  unchanged since pin: %s  git 7bac6d4 blob match: %s" % (r["sha256"], r["unchanged_since_pin"], r["matches_git_7bac6d4"]))
    if r["role"] == "task shard":
        L.append("    tasks %d replayed %d | leaves %d / %d | mismatches %d | failures %d | repairs %d | open leaves %d | wall %d s | cpu %.1f s"
                 % (r["tasks"], r["replayed"], r["leaves_adversary_kernel"], r["leaves_producer_stats"], r["per_task_kill_mismatches"],
                    r["failures"], r["repairs"], r["open_leaves_no_child_task"], r["wall_s_total"], r["kernel_cpu_s"]))
        for z in r["invocations"]:
            L.append("    exit %d, %d s: %s" % (z["exit"], z["wall_s"], z["command"]))
    else:
        L.append("    role: %s" % r["role"])
L += ["", "ALL_OK: %s" % J["ALL_OK"]]
open(os.path.join(HERE, "PINNED_REPLAY.txt"), "w").write("\n".join(L) + "\n")
print("wrote PINNED_REPLAY.txt (%d files)" % len(J["files"]))
