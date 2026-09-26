#!/usr/bin/env python3
"""Emit one stdout line per phase-2 event: agent finished (with milestone flags), agent restarted,
candidate-below-U alert. Designed as a Monitor event source; state persists across re-arms so
nothing is reported twice."""
import glob
import json
import os
import sys
import time

PH = "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2"
BASE_GLOB = "/Users/lucas/.claude/projects/-Users-lucas-Documents-famora-QPR/*/subagents/workflows"
STATE = os.path.join(PH, "checkpoints", "milestone_watch_state.json")
ALERT = os.path.join(PH, "ALERT_CANDIDATE_BELOW_U.md")
ALERT_C = "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/ALERT_CANDIDATE_BELOW_U.md"


def load_state():
    try:
        return json.load(open(STATE))
    except Exception:
        return {"results": [], "started": {}, "alert": False}


def save_state(st):
    tmp = STATE + ".tmp"
    json.dump(st, open(tmp, "w"))
    os.replace(tmp, STATE)


def runs():
    try:
        return [l.strip() for l in open(os.path.join(PH, "RUNS.txt")) if l.strip() and not l.startswith("#")]
    except Exception:
        return []


def journal(run):
    for base in glob.glob(BASE_GLOB):
        p = os.path.join(base, run, "journal.jsonl")
        if os.path.exists(p):
            return p
    return None


def describe(res):
    if not isinstance(res, dict):
        return "result (non-dict)"
    if "verdict" in res:
        return "verdict=%s; %d issues" % (res.get("verdict"), len(res.get("issues") or []))
    ms = res.get("milestones") or []
    flags = ", ".join("%s:%s" % (m.get("name", "?")[:40], "OK" if m.get("reached") else "no") for m in ms[:4])
    return flags or "done"


def tick(st):
    out = []
    for run in runs():
        jp = journal(run)
        if not jp:
            continue
        labels = {}
        for raw in open(jp):
            try:
                j = json.loads(raw)
            except json.JSONDecodeError:
                continue
            aid = j.get("agentId")
            if j.get("type") == "started":
                labels[aid] = j.get("label")
                key = "%s/%s" % (run, j.get("label"))
                seen = st["started"].setdefault(key, [])
                if aid not in seen:
                    seen.append(aid)
                    if len(seen) > 1:
                        out.append("RESTART %s (attempt %d)" % (j.get("label"), len(seen)))
            elif j.get("type") == "result" and aid not in st["results"]:
                st["results"].append(aid)
                out.append("DONE %s: %s" % (labels.get(aid, aid), describe(j.get("result"))))
    for ap in (ALERT, ALERT_C):
        if os.path.exists(ap) and not st.get("alert_" + ap):
            st["alert_" + ap] = True
            out.append("ALERT candidate below U reported: " + ap)
    return out


def main():
    st = load_state()
    first = True
    while True:
        for line in tick(st):
            if not first or not line.startswith("RESTART"):
                print(line, flush=True)
        save_state(st)
        first = False
        time.sleep(20)


if __name__ == "__main__":
    main()
