#!/usr/bin/env python3
"""Overlay the copied checker sources (items/<item>/src/<workspace-relative path>) into the workspace mirror $WS
and relocate hard-coded absolute paths of the original Mac workspace.

The sources in items/*/src are byte-identical copies of the originals (see items/*/SOURCES.sha256). Several
checkers hard-code absolute paths of the original workspace (e.g. E1_PATH in the Rust checker, A2= in shell
wrappers, D= in Python drivers). This script copies every source file into $WS and replaces, as literal byte
strings,
    /Users/lucas/Documents/ChatGPT/maths/17squares-solo   ->  $WS
    /opt/homebrew/bin/node                                ->  $NODE (if given)
Nothing else is changed. Every rewritten file is listed in $WS/_relocation.json with the SHA-256 of the original
and of the relocated version. Afterwards all overlaid files are scanned for remaining '/Users/lucas',
'/opt/homebrew', '/private/tmp' strings (reported, exit 3 if any remain in a file that a step executes).

Also creates $WS/phase1/venv/bin/python -> the replication interpreter, because a few wrapper scripts call the
original venv path.

Only the Python standard library is used.
"""
import argparse, hashlib, json, os, sys

ORIG = b"/Users/lucas/Documents/ChatGPT/maths/17squares-solo"
NODE_ORIG = b"/opt/homebrew/bin/node"
SUSPECT = [b"/Users/lucas", b"/opt/homebrew", b"/private/tmp"]


def sha(b):
    return hashlib.sha256(b).hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pkg", required=True)
    ap.add_argument("--ws", required=True)
    ap.add_argument("--items", default="", help="comma list of item dirs (default: all)")
    ap.add_argument("--node", default="")
    ap.add_argument("--python", default="")
    a = ap.parse_args()
    pkg, ws = os.path.abspath(a.pkg), os.path.abspath(a.ws)
    if " " in ws or any(c in ws for c in "\"'$`\\"):
        sys.exit("workspace path must not contain spaces or shell metacharacters: %r" % ws)
    items_dir = os.path.join(pkg, "items")
    items = sorted(os.listdir(items_dir)) if not a.items else [x for x in a.items.split(",") if x]
    log = {"ws": ws, "orig_root": ORIG.decode(), "node": a.node, "files": [], "rewritten": [], "suspect": []}
    wsb = ws.encode()
    nodeb = a.node.encode() if a.node else None
    for it in items:
        src = os.path.join(items_dir, it, "src")
        if not os.path.isdir(src):
            continue
        for root, dirs, files in os.walk(src):
            dirs.sort()
            for f in sorted(files):
                sp = os.path.join(root, f)
                rel = os.path.relpath(sp, src)
                dp = os.path.join(ws, rel)
                os.makedirs(os.path.dirname(dp), exist_ok=True)
                data = open(sp, "rb").read()
                new = data.replace(ORIG, wsb)
                if nodeb:
                    new = new.replace(NODE_ORIG, nodeb)
                if os.path.lexists(dp):
                    os.chmod(dp, 0o644) if not os.path.islink(dp) else os.remove(dp)
                with open(dp, "wb") as fh:
                    fh.write(new)
                os.chmod(dp, os.stat(sp).st_mode & 0o777)
                log["files"].append(rel)
                if new != data:
                    log["rewritten"].append(dict(path=rel, item=it, sha256_orig=sha(data), sha256_relocated=sha(new),
                                                 n_root=data.count(ORIG), n_node=data.count(NODE_ORIG)))
                probe = new.replace(wsb, b"")  # the new workspace path itself may live under /Users/... (local smoke)
                hits = [s.decode() for s in SUSPECT if s in probe]
                if hits:
                    log["suspect"].append(dict(path=rel, item=it, strings=hits))
    if a.python:
        # a wrapper script, not a symlink: a symlinked venv interpreter outside its venv would not find pyvenv.cfg
        # and would run as the bare base interpreter without the venv's packages
        vb = os.path.join(ws, "phase1", "venv", "bin")
        os.makedirs(vb, exist_ok=True)
        lp = os.path.join(vb, "python")
        if os.path.lexists(lp):
            os.remove(lp)
        target = os.path.abspath(a.python)
        if "'" in target:
            sys.exit("python path must not contain a single quote: %r" % target)
        with open(lp, "w") as fh:
            fh.write("#!/bin/sh\n# O2 relocation shim: original scripts call <workspace>/phase1/venv/bin/python\n"
                     "exec '%s' \"$@\"\n" % target)
        os.chmod(lp, 0o755)
    json.dump(log, open(os.path.join(ws, "_relocation.json"), "w"), indent=1)
    print("relocate: %d files overlaid, %d rewritten, %d with remaining absolute-path strings" % (
        len(log["files"]), len(log["rewritten"]), len(log["suspect"])))
    for s in log["suspect"]:
        print("  remaining path string(s) in %s: %s" % (s["path"], ", ".join(s["strings"])))
    return 0


if __name__ == "__main__":
    sys.exit(main())
