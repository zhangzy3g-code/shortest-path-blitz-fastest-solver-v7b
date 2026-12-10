# Shortest Path Blitz: single-source shortest paths, fastest wins.
#
# Reads one case from /input/<id>.in, writes answers to
# /output/<id>.out.  Python 3.13, standard library only.
#
# Queries are grouped by source in one pass and duplicate (s, t)
# pairs answered once; very many queries over few pairs key each
# query once, solve distinct pairs into a dict, and expand with
# map.  If distinct targets are far fewer than distinct sources,
# the search runs on the reversed graph from each target instead.
# The engine is then chosen by shape (see the engine modules):
# bidirectional Dijkstra for few pairs on a large graph, a hub
# label-correcting queue or delta-stepping for few sources,
# circular-bucket Dial for tiny weights, delta-stepping for
# bounded weights with many-target sources, and packed-heap
# Dijkstra otherwise.  Exact Python ints everywhere (answers
# pass 2**53).

import gc
import sys

from bidir import solve_bidir
from dial import solve_delta_dense, solve_dial
from engines import solve_delta, solve_hub
from heap_dij import solve_heap
from io_util import find_io, finish


def main():
    gc.disable()
    inpath, outpath = find_io()
    if inpath is None:
        data = sys.stdin.buffer.read()
    else:
        with open(inpath, "rb") as f:
            data = f.read()
    nums = list(map(int, data.split()))
    if not nums:
        if outpath is not None:
            open(outpath, "w").close()
        return
    n, m, q = nums[0], nums[1], nums[2]
    end = 3 + 3 * m
    us = nums[3:end:3]
    vs = nums[4:end:3]
    ws = nums[5:end:3]
    max_w = max(ws) if ws else 0
    ss = nums[end:end + 2 * q:2]
    ts = nums[end + 1:end + 2 * q:2]
    del nums, data

    # ---- group queries by source, deduplicate (s, t) pairs ----
    keys = None
    if q >= 30000:
        keys = [(s << 15) | t for s, t in zip(ss, ts)]
        uniq = list(dict.fromkeys(keys))
        by_src = {}
        for k in uniq:
            s = k >> 15
            d = by_src.get(s)
            if d is None:
                by_src[s] = {k & 32767: [k]}
            else:
                d[k & 32767] = [k]
        ans = {k: -1 for k in uniq}
    else:
        by_src = {}
        for qi, (s, t) in enumerate(zip(ss, ts)):
            d = by_src.get(s)
            if d is None:
                by_src[s] = {t: [qi]}
            else:
                lst = d.get(t)
                if lst is None:
                    d[t] = [qi]
                else:
                    lst.append(qi)
        ans = [-1] * q
    pairs = sum(len(d) for d in by_src.values())
    if m == 0:
        for s, targets in by_src.items():
            lst = targets.get(s)
            if lst is not None:
                for qi in lst:
                    ans[qi] = 0
        finish(ans, keys, outpath)
        return

    # ---- few pairs on a large graph: bidirectional per pair ----
    if pairs <= 64 and n >= 3000:
        solve_bidir(n, us, vs, ws, by_src, ans)
        finish(ans, keys, outpath)
        return

    # ---- direction: search from the rarer endpoint kind ----
    if len(by_src) > 64:
        distinct_t = set()
        for d in by_src.values():
            distinct_t.update(d)
        if len(distinct_t) * 2 < len(by_src):
            by_tgt = {}
            for s, targets in by_src.items():
                for t, lst in targets.items():
                    d = by_tgt.get(t)
                    if d is None:
                        by_tgt[t] = {s: lst}
                    else:
                        d[s] = lst
            by_src = by_tgt
            us, vs = vs, us

    # ---- packed adjacency ----
    mean_w = sum(ws) // m if len(by_src) <= 8 and max_w > 1024 else 0
    adj = [[] for _ in range(n)]
    for u, v, w in zip(us, vs, ws):
        adj[u].append((w << 15) | v)  # packed: weight high, node low
    del us, vs, ws, ss, ts

    # ---- few sources: hub queue / delta-stepping ----
    if len(by_src) <= 8 and max_w > 1024:
        max_deg = max(map(len, adj))
        if max_deg * 2 > n:
            solve_hub(adj, n, by_src, ans)
            finish(ans, keys, outpath)
            return
        if max_deg <= 64 and (max_w <= 1 << 31 or m * 2 <= n * 3):
            solve_delta(adj, n, m, max_w, mean_w, by_src, ans)
            finish(ans, keys, outpath)
            return

    # ---- tiny weights: circular-bucket Dial ----
    if max_w <= 1024:
        solve_dial(adj, n, max_w, by_src, ans)
        finish(ans, keys, outpath)
        return

    # ---- bounded weights: delta-stepping, many-target sources ----
    if max_w <= 4_000_000:
        by_src = solve_delta_dense(adj, n, max_w, by_src, ans)
        if not by_src:
            finish(ans, keys, outpath)
            return

    # ---- packed-heap Dijkstra for everything left ----
    solve_heap(adj, n, by_src, ans)
    finish(ans, keys, outpath)


if __name__ == "__main__":
    main()
