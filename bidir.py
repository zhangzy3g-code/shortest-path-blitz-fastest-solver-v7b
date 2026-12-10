# Bidirectional Dijkstra, used when few pairs are asked on a big graph.
#
# Each edge is packed into one int (weight << 15 | neighbour, valid
# because N < 2**15) and heap entries likewise (distance << 15 |
# node), so neither the adjacency lists nor the heaps ever allocate
# tuples.  Meeting in the middle explores only a fraction of the
# one-way search, and the classic stopping rule (the two heap tops
# summing to at least mu) keeps the answer exact.  The distance
# arrays are shared across pairs and reset through the touched-node
# lists, avoiding an O(N) clear per pair.

from heapq import heappop, heappush

INF = 1 << 62


def solve_bidir(n, us, vs, ws, by_src, ans):
    """Fill ans for every (s, t) group in by_src, in place."""
    push = heappush
    pop = heappop
    adj = [[] for _ in range(n)]
    radj = [[] for _ in range(n)]
    for u, v, w in zip(us, vs, ws):
        packed = w << 15
        adj[u].append(packed | v)
        radj[v].append(packed | u)
    df = [INF] * n
    db = [INF] * n
    for s, targets in by_src.items():
        for t, lst in targets.items():
            if s == t:
                d = 0
            else:
                d = search_pair(adj, radj, df, db, s, t, push, pop)
            for qi in lst:
                ans[qi] = d


def search_pair(adj, radj, df, db, s, t, push, pop):
    # tf/tb remember every node whose distance was set, for reset.
    tf = [s]
    tb = [t]
    df[s] = 0
    db[t] = 0
    hf = [s]
    hb = [t]
    mu = INF  # best complete s-t walk seen so far; INF = none yet
    while hf and hb:
        # Always expand the side whose frontier is currently cheaper.
        if (hf[0] >> 15) <= (hb[0] >> 15):
            x = pop(hf)
            du = x >> 15
            u = x & 32767
            if du != df[u]:
                continue
            if du + (hb[0] >> 15) >= mu:
                break
            other = db[u]
            if other != INF and du + other < mu:
                mu = du + other
            for e in adj[u]:
                nd = du + (e >> 15)
                v = e & 32767
                old = df[v]
                if nd < old:
                    df[v] = nd
                    push(hf, (nd << 15) | v)
                    if old == INF:
                        tf.append(v)
                    other = db[v]
                    if other != INF and nd + other < mu:
                        mu = nd + other
        else:
            x = pop(hb)
            du = x >> 15
            u = x & 32767
            if du != db[u]:
                continue
            if du + (hf[0] >> 15) >= mu:
                break
            other = df[u]
            if other != INF and du + other < mu:
                mu = du + other
            for e in radj[u]:
                nd = du + (e >> 15)
                v = e & 32767
                old = db[v]
                if nd < old:
                    db[v] = nd
                    push(hb, (nd << 15) | v)
                    if old == INF:
                        tb.append(v)
                    other = df[v]
                    if other != INF and nd + other < mu:
                        mu = nd + other
    for v in tf:
        df[v] = INF
    for v in tb:
        db[v] = INF
    return -1 if mu == INF else mu
