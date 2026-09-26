#!/usr/bin/env python3
"""Checkpoint workflow-agent progress into the persistent 17squares-solo workspace.

For every agent in the given workflow journals:
  - finished agents: result -> design/results/<label>.json and .md
  - running/interrupted agents: readable progress digest -> work/<label>/PROGRESS.md
  - raw transcripts -> checkpoints/<label>/<agentId>.jsonl (copied only when changed)
Safe to run repeatedly; reads the journals only, never writes into them.
"""
import argparse
import glob
import json
import os
import shutil
import sys
import time

WORKSPACE = "/Users/lucas/Documents/ChatGPT/maths/17squares-solo"
# workflow journals of every session of this project; a run id is unique across sessions
BASE_GLOB = "/Users/lucas/.claude/projects/-Users-lucas-Documents-famora-QPR/*/subagents/workflows"
DEFAULT_RUNS = ["wf_4144cd60-5c6", "wf_af3edcc5-3d9", "wf_318f6104-bc6"]

ap = argparse.ArgumentParser()
ap.add_argument("runs", nargs="*", help="workflow run ids (default: the three 25-Sep runs)")
ap.add_argument("--out", default=WORKSPACE,
                help="output root: results -> <out>/results (or design/results for the workspace root), "
                     "digests -> <out>/progress/<label> (or work/<label>), transcripts -> <out>/checkpoints")
ARGS = ap.parse_args()
RUNS = ARGS.runs or DEFAULT_RUNS
ROOT = ARGS.out
LEGACY = os.path.abspath(ROOT) == WORKSPACE
RESULTS_DIR = os.path.join(ROOT, "design", "results") if LEGACY else os.path.join(ROOT, "results")
DIGEST_DIR = os.path.join(ROOT, "work") if LEGACY else os.path.join(ROOT, "progress")


def run_dir(run):
    for base in glob.glob(BASE_GLOB):
        d = os.path.join(base, run)
        if os.path.isdir(d):
            return d
    return None

MAX_TEXT = 1500
MAX_RESULT = 600


def slug(label):
    return (label or "unknown").replace(":", "-").replace("/", "-")


def blocks(entry):
    msg = entry.get("message") or {}
    content = msg.get("content")
    if isinstance(content, str):
        return [{"type": "text", "text": content}]
    return content if isinstance(content, list) else []


def digest(transcript_path, label, agent_id, status):
    lines = open(transcript_path).read().splitlines()
    out = [f"# Progress digest: {label}", "",
           f"- agentId: {agent_id}", f"- status: {status}",
           f"- transcript entries: {len(lines)}",
           f"- digest written: {time.strftime('%Y-%m-%d %H:%M:%S')}", ""]
    first_ts = last_ts = None
    notes, tools = [], []
    for raw in lines:
        try:
            e = json.loads(raw)
        except json.JSONDecodeError:
            continue
        ts = e.get("timestamp")
        if ts:
            first_ts = first_ts or ts
            last_ts = ts
        role = (e.get("message") or {}).get("role")
        for b in blocks(e):
            t = b.get("type")
            if t == "text" and role == "assistant" and b.get("text", "").strip():
                notes.append((ts, b["text"].strip()[:MAX_TEXT]))
            elif t == "tool_use":
                inp = b.get("input") or {}
                desc = inp.get("description") or inp.get("file_path") or ""
                cmd = (inp.get("command") or inp.get("content") or "")[:300]
                tools.append((ts, b.get("name"), desc, cmd))
            elif t == "tool_result":
                c = b.get("content")
                if isinstance(c, list):
                    c = " ".join(x.get("text", "") for x in c if isinstance(x, dict))
                if tools:
                    ts0, name, desc, cmd = tools[-1]
                    tools[-1] = (ts0, name, desc, cmd + "\n    -> " + str(c)[:MAX_RESULT].replace("\n", "\n       "))
    out.append(f"- active from {first_ts} to {last_ts} (UTC)")
    out.append("")
    out.append("## Agent notes (assistant text, chronological)")
    for ts, text in notes:
        out.append(f"\n### {ts}\n{text}")
    out.append("\n## Tool calls (last 80 of %d)" % len(tools))
    for ts, name, desc, cmd in tools[-80:]:
        out.append(f"\n- {ts} **{name}** {desc}\n    {cmd}")
    wdir = os.path.join(DIGEST_DIR, slug(label))
    if os.path.isdir(wdir):
        files = sorted((os.path.getmtime(os.path.join(wdir, n)), n) for n in os.listdir(wdir))
        out.append("\n## Work-dir files (newest last)")
        for mt, n in files[-60:]:
            out.append(f"- {time.strftime('%H:%M:%S', time.localtime(mt))} {n}")
    return "\n".join(out) + "\n"


def result_md(label, res):
    lines = [f"# Result: {label}", ""]
    if not isinstance(res, dict):
        return "\n".join(lines + ["```", json.dumps(res, indent=1, ensure_ascii=False), "```"])
    for k, v in res.items():
        lines.append(f"## {k}")
        if isinstance(v, str):
            lines.append(v)
        elif isinstance(v, list):
            for item in v:
                lines.append("- " + (json.dumps(item, ensure_ascii=False) if isinstance(item, (dict, list)) else str(item)))
        else:
            lines.append("```\n" + json.dumps(v, indent=1, ensure_ascii=False) + "\n```")
        lines.append("")
    return "\n".join(lines)


def main():
    summary = []
    for run in RUNS:
        rdir = run_dir(run)
        if rdir is None:
            continue
        jpath = os.path.join(rdir, "journal.jsonl")
        if not os.path.exists(jpath):
            continue
        labels, results = {}, {}
        for raw in open(jpath):
            j = json.loads(raw)
            if j.get("type") == "started":
                labels[j["agentId"]] = j.get("label")
            elif j.get("type") == "result":
                results[j["agentId"]] = j.get("result")
        done_labels = {labels.get(a) for a in results}
        for agent_id, label in labels.items():
            s = slug(label)
            tpath = os.path.join(rdir, f"agent-{agent_id}.jsonl")
            if agent_id in results:
                res = results[agent_id]
                if isinstance(res, dict) and "kind" in res and "r" in res:
                    res = res["r"]
                os.makedirs(RESULTS_DIR, exist_ok=True)
                with open(os.path.join(RESULTS_DIR, f"{s}.json"), "w") as f:
                    json.dump(res, f, indent=1, ensure_ascii=False)
                with open(os.path.join(RESULTS_DIR, f"{s}.md"), "w") as f:
                    f.write(result_md(label, res))
                status = "DONE"
            elif label in done_labels:
                status = "superseded-attempt"
            else:
                status = "running-or-interrupted"
            if os.path.exists(tpath):
                cdir = os.path.join(ROOT, "checkpoints", s)
                os.makedirs(cdir, exist_ok=True)
                dst = os.path.join(cdir, f"{agent_id}.jsonl")
                if not os.path.exists(dst) or os.path.getsize(dst) != os.path.getsize(tpath):
                    shutil.copy2(tpath, dst)
                if status != "DONE":
                    # one digest per attempt; PROGRESS.md always holds the latest attempt
                    # (journal order is chronological, so later attempts overwrite it)
                    wdir = os.path.join(DIGEST_DIR, s)
                    os.makedirs(wdir, exist_ok=True)
                    text = digest(tpath, label, agent_id, status)
                    with open(os.path.join(wdir, f"PROGRESS-{agent_id}.md"), "w") as f:
                        f.write(text)
                    if status == "running-or-interrupted":
                        with open(os.path.join(wdir, "PROGRESS.md"), "w") as f:
                            f.write(text)
            summary.append(f"{run}\t{label}\t{agent_id}\t{status}")
    os.makedirs(os.path.join(ROOT, "checkpoints"), exist_ok=True)
    with open(os.path.join(ROOT, "checkpoints", "STATUS.tsv"), "w") as f:
        f.write(f"# checkpoint {time.strftime('%Y-%m-%d %H:%M:%S')}\n" + "\n".join(summary) + "\n")
    print("\n".join(summary))


if __name__ == "__main__":
    main()
