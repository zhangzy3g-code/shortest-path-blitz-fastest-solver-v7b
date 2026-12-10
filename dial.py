# Bucket engines for bounded integer weights.
#
# Tiny weights: circular-bucket Dial.  Queued distances always lie
# within max_w of the distance being settled, so max_w + 1 buckets
# suffice; a small heap of nonempty bucket distances jumps over
# empty ranges.  Dense targets run to completion with no per-pop
# target check; sparse targets stop when the last one settles.
#
# Bounded weights with many-target sources: delta-stepping with a
# fixed bucket width, answering those sources here and leaving the
# rest for the heap engine.  Adjacency entries are packed ints
# (weight << 15 | neighbour); distances reset via touched nodes.

from heapq import heappop, heappush

INF = 1 << 62


def solve_dial(adj, n, max_w, by_src, ans):
    push = heappush
    pop = heappop
    size = max_w + 1
    buckets = [[] for _ in range(size)]
    dist = [INF] * n
    touched = []
    for s, tg in by_src.items():
        full = len(tg) * 8 > n
        rem = len(tg)
        dist[s] = 0
        touched.append(s)
        buckets[0].append(s)
        bheap = [0]
        while bheap:
            curd = pop(bheap)
            b = buckets[curd % size]
            while b:
                u = b.pop()
                if dist[u] != curd:
                    continue
                if not full:
                    lst = tg.get(u)
                    if lst is not None:
                        for qi in lst:
                            ans[qi] = curd
                        del tg[u]
                        rem -= 1
                        if rem == 0:
                            break
                for e in adj[u]:
                    nd = curd + (e >> 15)
                    v = e & 32767
                    old = dist[v]
                    if nd < old:
                        dist[v] = nd
                        if old == INF:
                            touched.append(v)
                        nb = buckets[nd % size]
                        if not nb:
                            push(bheap, nd)
                        nb.append(v)
            if not full and rem == 0:
                for bb in buckets:
                    del bb[:]
                break
        if full:
            for t, lst in tg.items():
                d = dist[t]
                if d != INF:
                    for qi in lst:
                        ans[qi] = d
        for v in touched:
            dist[v] = INF
        del touched[:]


def solve_delta_dense(adj, n, max_w, by_src, ans):
    """Answer many-target sources; return the remaining by_src."""
    push = heappush
    pop = heappop
    kshift = 10 if max_w <= 30000 else 12
    for s, targets in by_src.items():
        if len(targets) * 8 <= n:
            continue
        dist = [INF] * n
        dist[s] = 0
        buckets = {0: [s]}
        bheap = [0]
        while bheap:
            bi = pop(bheap)
            b = buckets.get(bi)
            if not b:
                continue
            while b:
                u = b.pop()
                du = dist[u]
                if du >> kshift != bi:
                    continue
                for e in adj[u]:
                    nd = du + (e >> 15)
                    v = e & 32767
                    if nd < dist[v]:
                        dist[v] = nd
                        nb_i = nd >> kshift
                        nb = buckets.get(nb_i)
                        if nb is None:
                            buckets[nb_i] = [v]
                            push(bheap, nb_i)
                        else:
                            nb.append(v)
        for t, lst in targets.items():
            d = dist[t]
            if d != INF:
                for qi in lst:
                    ans[qi] = d
        # Clearing marks the source done; the caller drops empties.
        targets.clear()
    return {s: t for s, t in by_src.items() if t}
