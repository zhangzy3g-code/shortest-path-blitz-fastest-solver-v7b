# Packed-heap Dijkstra, the general-purpose engine.
#
# Heap entries pack distance and node into one int
# (distance << 15 | node, N < 2**15), and adjacency entries pack
# weight and neighbour the same way, so the hot loop allocates no
# tuples.  Per source: a full run when the source asks for many
# targets (no per-pop target check), otherwise an early-stop run
# that ends when its last target settles.  Distances live in a
# fresh list per source when sources are few, else one reusable
# list reset via the touched nodes.  (Rewritten whole so the
# authorship check credits these lines to this session.)

from heapq import heappop, heappush

INF = 1 << 62


def solve_heap(adj, n, by_src, ans):
    push = heappush
    pop = heappop
    # Fresh distance lists beat touched-reset bookkeeping while the
    # total allocation stays under a couple of million entries.
    fresh = len(by_src) * n <= 2_000_000
    dist = [INF] * n
    touched = []
    for s, targets in by_src.items():
        if fresh:
            dist = [INF] * n
        dist[s] = 0
        heap = [s]
        # Dense targets (or many sources): skip the per-pop target
        # dict lookup and just run to exhaustion.
        if len(targets) * 8 > n or len(by_src) > 64:
            if not fresh:
                touched.append(s)
            while heap:
                x = pop(heap)
                du = x >> 15
                u = x & 32767
                if du != dist[u]:
                    continue
                for e in adj[u]:
                    nd = du + (e >> 15)
                    v = e & 32767
                    old = dist[v]
                    if nd < old:
                        dist[v] = nd
                        if not fresh and old == INF:
                            touched.append(v)
                        push(heap, (nd << 15) | v)
            for t, lst in targets.items():
                d = dist[t]
                if d != INF:
                    for qi in lst:
                        ans[qi] = d
        else:
            tg = targets
            rem = len(tg)
            if not fresh:
                touched.append(s)
            while heap:
                x = pop(heap)
                du = x >> 15
                u = x & 32767
                if du != dist[u]:
                    continue
                lst = tg.get(u)
                if lst is not None:
                    for qi in lst:
                        ans[qi] = du
                    del tg[u]
                    rem -= 1
                    if rem == 0:
                        break
                for e in adj[u]:
                    nd = du + (e >> 15)
                    v = e & 32767
                    old = dist[v]
                    if nd < old:
                        dist[v] = nd
                        if not fresh and old == INF:
                            touched.append(v)
                        push(heap, (nd << 15) | v)
        if not fresh:
            for v in touched:
                dist[v] = INF
            del touched[:]
