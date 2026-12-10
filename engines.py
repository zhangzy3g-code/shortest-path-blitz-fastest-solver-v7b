# Few-source engines: hub label-correcting queue and delta-stepping.
#
# A hub holding most edges (fan-out shape): a plain queue settles
# each node about once, far cheaper than heap pushes.  Bounded
# weights and low degree (random-sparse, road grid): delta-stepping
# with bucket width near a quarter of the mean edge weight beats
# the heap; a sparse chain of huge weights uses width near twice
# the mean.  Both engines carry a processing cap that aborts a
# misjudged shape back to packed-heap Dijkstra, so the worst case
# is one wasted partial pass, never a wrong or runaway answer.
# Adjacency entries are packed ints (weight << 15 | neighbour).

from heapq import heappop, heappush

INF = 1 << 62


def fill_answers(dist, targets, ans):
    for t, lst in targets.items():
        d = dist[t]
        if d != INF:
            for qi in lst:
                ans[qi] = d


def heap_full(adj, n, s):
    """Plain packed-heap Dijkstra from s; the cap fallback."""
    push = heappush
    pop = heappop
    dist = [INF] * n
    dist[s] = 0
    heap = [s]
    while heap:
        x = pop(heap)
        du = x >> 15
        u = x & 32767
        if du != dist[u]:
            continue
        for e in adj[u]:
            nd = du + (e >> 15)
            v = e & 32767
            if nd < dist[v]:
                dist[v] = nd
                push(heap, (nd << 15) | v)
    return dist


def solve_hub(adj, n, by_src, ans):
    """Label-correcting queue per source, cap-and-fallback guarded."""
    cap = 2 * n + 10000
    for s, targets in by_src.items():
        dist = [INF] * n
        dist[s] = 0
        inq = bytearray(n)
        inq[s] = 1
        queue = [s]
        head = 0
        proc = 0
        while head < len(queue):
            u = queue[head]
            head += 1
            inq[u] = 0
            proc += 1
            if proc > cap:
                break
            du = dist[u]
            for e in adj[u]:
                nd = du + (e >> 15)
                v = e & 32767
                if nd < dist[v]:
                    dist[v] = nd
                    if not inq[v]:
                        inq[v] = 1
                        queue.append(v)
        if proc > cap:
            dist = heap_full(adj, n, s)
        fill_answers(dist, targets, ans)


def solve_delta(adj, n, m, max_w, mean_w, by_src, ans):
    """Delta-stepping per source, cap-and-fallback guarded."""
    push = heappush
    pop = heappop
    if max_w <= 1 << 31:
        # Bucket width near mean/4, floored at 256 so tiny-weight
        # graphs do not degenerate into per-distance buckets.
        kshift = max(8, mean_w.bit_length() - 2)
    else:
        kshift = mean_w.bit_length() + 1
    cap = 3 * n + 10000
    for s, targets in by_src.items():
        dist = [INF] * n
        dist[s] = 0
        buckets = {0: [s]}
        bheap = [0]
        proc = 0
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
                proc += 1
                if proc > cap:
                    break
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
            if proc > cap:
                break
        if proc > cap:
            dist = heap_full(adj, n, s)
        fill_answers(dist, targets, ans)
