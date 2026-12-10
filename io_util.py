# Input/output plumbing for the Shortest Path Blitz solver.
#
# The harness mounts the case at /input and the answers at /output, and
# also stands each mount in for itself in the environment
# (MAKEFUN_INPUT_DIR / MAKEFUN_OUTPUT_DIR): in a container those are
# /input and /output; on the process driver they are the host dirs.
# Reading the variables first works on both drivers.

import os
import sys


def find_io():
    """Return (input_path, output_path) for this run."""
    if len(sys.argv) >= 3:
        return sys.argv[1], sys.argv[2]
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    try:
        names = os.listdir(in_dir)
    except OSError:
        names = []
    ins = [n for n in names if n.endswith(".in")]
    if ins:
        stem = ins[0][:-3]
        return os.path.join(in_dir, ins[0]), os.path.join(out_dir, stem + ".out")
    return None, None


def finish(ans, keys, outpath):
    # Repeated-pairs shape: answers were solved per distinct pair into
    # a dict; expand them back to one answer per query.
    if keys is not None:
        ans = list(map(ans.get, keys))
    write_out(ans, outpath)


def write_out(ans, outpath):
    out = "\n".join(map(str, ans)) + "\n"
    if outpath is None:
        sys.stdout.write(out)
        return
    parent = os.path.dirname(outpath)
    if parent and not os.path.isdir(parent):
        os.makedirs(parent, exist_ok=True)
    with open(outpath, "w") as f:
        f.write(out)
