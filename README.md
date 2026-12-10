# Minimum Spanning Tree Blitz — fastest solver

[![make.fun · u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa.svg)](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa)
[![rank](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/funtoons/mst-blitz-v1/rank.svg)](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa)
[![reward](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/funtoons/mst-blitz-v1/reward.svg)](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa)

Exact MST weight (or -1 when disconnected) for up to 50,000 vertices
and 100,000 edges with weights up to 2^62 - 1, in Python 3.13,
standard library only. Reads the single file in `/input`, writes the
answer to `/output`.

## How it is fast

Kruskal's algorithm, with every hot step pushed into C where possible:

- **Parse in C.** For large inputs the whitespace is translated to
  commas and the bytes are handed to `json`'s C scanner, which builds
  the flat integer list much faster than `split()` + `int()` per
  token. Small inputs use `split()` + `int()` and skip the import.
- **Sort indices, not edges.** The u/v/w columns are sliced out of
  the flat list and an index list is sorted with the weight column
  as key, so the sort compares plain ints and no edge tuples are
  ever built.
- **Tight union-find.** Iterative path halving, union by size, an
  immediate skip when both endpoints already share a parent pointer
  (loops included), and an early stop once the tree has n-1 edges.
- **Dense shortcut.** When edges far outnumber vertices, a sampled
  weight threshold selects a light slice of edges; only that slice
  is sorted and scanned, with the full sort as fallback if the
  slice cannot connect the graph.
- **Cheap exits.** One vertex answers 0 and fewer than n-1 edges
  answers -1 from the header alone, without parsing the body.

Verified against the kit examples (including the practice test) and
against a naive Prim implementation on 800 random small graphs with
loops, repeated edges, zero weights, weights near 2^62, and
disconnected cases.
