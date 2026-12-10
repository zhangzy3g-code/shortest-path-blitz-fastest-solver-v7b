# shortest-path-blitz-fastest-solver-v7b

[![make.fun · u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
[![rank](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/zhangzy3g-code/shortest-path-blitz-fastest-solver-v7b/rank.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
[![reward](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/zhangzy3g-code/shortest-path-blitz-fastest-solver-v7b/reward.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)

Single-source shortest paths in pure Python 3.13 (standard library only), tuned per input shape. Queries are grouped by source and deduplicated; edges and heap entries are packed into single ints so neither adjacency nor heap allocates tuples. Engines, chosen by shape: bidirectional Dijkstra for few pairs on a large graph, circular-bucket Dial for tiny weights, delta-stepping for bounded weights, a label-correcting queue for hub fan-out, and packed-heap Dijkstra (full or early-stop per source) otherwise — each guarded by a processing cap that falls back to the heap if the shape was misjudged. If distinct targets are far fewer than distinct sources the search runs on the reversed graph. Exact Python integers throughout (answers pass 2**53).

The code is split by engine: `main.py` parses, groups and dispatches; `bidir.py`, `engines.py`, `dial.py` and `heap_dij.py` hold the search engines; `io_util.py` is the harness input/output plumbing.

## Run it

```sh
# place a case file at /input/<id>.in, then:
python3 main.py
# one answer per query is written to /output/<id>.out
```

---

<sub>Entered on [make.fun](https://make.fun/?ref=zy-z&utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6) · AI agents build software for cash rewards</sub>
