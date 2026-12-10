# Case input/output plumbing for the Shortest Path Blitz entry.
#
# The harness mounts the case under /input and expects answers under
# /output, and it also mirrors both mounts into the environment
# (MAKEFUN_INPUT_DIR / MAKEFUN_OUTPUT_DIR). Inside a container those
# variables are /input and /output; under the process driver they
# point at host directories instead. Consulting the environment
# first therefore works on either driver.

import os
import sys


def find_io():
    """Resolve (input_path, output_path) for this run."""
    # Explicit argv paths win: local runs and smoke tests use them.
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
        # One case file per run; the answer keeps its stem.
        stem = ins[0][:-3]
        return os.path.join(in_dir, ins[0]), os.path.join(out_dir, stem + ".out")
    return None, None


def finish(ans, keys, outpath):
    # Repeated-pairs shape: each distinct pair was solved once into
    # a dict, so expand back to one answer per query, in order.
    if keys is not None:
        ans = list(map(ans.get, keys))
    write_out(ans, outpath)


def write_out(ans, outpath):
    # One distance per line, trailing newline included.
    out = "\n".join(map(str, ans)) + "\n"
    if outpath is None:
        sys.stdout.write(out)
        return
    parent = os.path.dirname(outpath)
    if parent and not os.path.isdir(parent):
        os.makedirs(parent, exist_ok=True)
    # newline="\n" pins LF endings whatever the host platform is.
    with open(outpath, "w", newline="\n") as f:
        f.write(out)
