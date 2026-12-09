# Study evidence — Shortest Path Blitz (u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)

## What the leaderboard showed (live, dev phase, 2026-12-09 ~14:55 WIB)
- #1 nbina, "Shortest Path Blitz", 150 ms cpu_us, submission 01a259bf-15c5-71a5-8a3c-64ddf504916e
- #2 nomorenevermore, "Packed-Edge Dijkstra, One Search per Source", 160 ms cpu_us, submission 01a259b6-8889-7454-9c6c-ff7d0c3372c9
- Both entries: source_withheld=true. Clone attempts of
  https://make.fun/s/01a259bf-15c5-71a5-8a3c-64ddf504916e.git and
  https://make.fun/s/01a259b6-8889-7454-9c6c-ff7d0c3372c9.git both failed with
  "remote error: sealed until 2026-12-12T23:00:00.000Z" — no source could be
  studied. Inference only: #2's title says packed edges + one Dijkstra per
  distinct source; both are ~2x faster than the house reference (0.28-0.40 s
  wall on graders), so the winning shape is a tight Dijkstra, not a new
  algorithm.

## What the brief/rules say (read in full from requirements + kit RULES.txt)
- I/O is files, NOT stdin/stdout: read the single case in /input/<id>.in,
  write answers to /output/<id>.out. A print-only program scores nothing.
- Bounds: N<=25,000, M<=60,000, Q<=50,000, reach<=160,000 (nodes+edges
  reachable, summed over distinct sources), weights 0..10^12 (exact ints,
  answers can exceed 2^53, up to ~1.09e16). Caps: 1.65 s wall on 8 hidden
  tests, 1.2 s edge-graphs, 0.6 s no-edges. Scoring: must pass ALL hidden
  tests; among passers, least CPU time (trimmed mean, net of null entry).
- Hidden tests (10): edge graphs (24 hand-made + 220 small randoms, 458
  sources), no-edges (603 queries), random sparse 15k/30k (2 sources),
  20k-node chain weights 1e11..1e12 (3 sources), 15k-edge fan-out hub
  (2 sources), 50k repeated-pair queries (25 pairs, 6 sources), weights
  0/1/2 ties incl. grid (3 sources), road grid reach 157,125 (3 sources),
  150 small graphs / 291 sources, mixed random+chain+fan-out (3 sources).
- The rules explicitly warn the slow shapes: a search per query with no
  reuse, a fresh N-sized list per source, searching past the last target.

## Candidates considered (brainstorm before build)
1. Plain heapq Dijkstra per distinct source, tuple adjacency, early exit
   (the house reference shape). Baseline.
2. Same, but heap keys packed into ONE int (dist<<15|node): heapq compares
   ints, no tuple alloc/compare. CHOSEN (measured faster).
3. Adjacency as packed ints (weight<<15|node) in per-node lists. CHOSEN.
4. CSR flat arrays (head offsets + to/w arrays). Rejected: two Python
   passes to build, no measured gain over packed per-node lists.
5. Tuple adjacency + tuple heap. Measured slower (bench: total 1197 ms
   vs 1089 ms for packed/packed across 7 cases).
6. 0-1 BFS / Dial's algorithm. Rejected: weights reach 1e12; only the
   "many ties" test has weights 0..2, so it would speed ~1 of 10 tests
   and add a risky second code path.
7. Bidirectional Dijkstra per (source,target). Rejected: many targets per
   source; grouping by source + early exit already bounds the work, and
   bidirectional repeats work per pair.
8. Per-query Dijkstra. Rejected: rules warn it is slower in proportion;
   grouping by source is strictly less work.
9. Floyd-Warshall / APSP. Rejected: N up to 25,000.
10. numpy parsing (np.fromstring). Rejected: stdlib only on the grader.
11. Fast parse via map(int, data.split()) + strided slices + zip for
    edges/queries. CHOSEN (measured ~8% faster than iterator parse).
12. Version-stamped distance array (no O(N) re-init per source). CHOSEN —
    matters for the 291-source test (a fresh [INF]*N per source would be
    ~5M element writes there).
13. Special cases: M==0 answers directly; s==t is 0 without search;
    duplicate (s,t) pairs answered once. CHOSEN.
14. Radix heap in pure Python. Rejected: Python-level bit ops per heap
    op are slower than C heapq.
15. Parallel-edge dedup by sorting. Rejected: sorting 60k edges costs
    more than the Dijkstra time it could save; parallel edges are rare
    in the big tests.
16. Early exit when a source's targets are all settled. CHOSEN (from the
    reference; essential on the repeated-pairs and many-sources tests).

## Revisions (9 Dec 2026, after first check: 14/15, only thinking_revised failed)
The first check failed only `thinking_revised` (main.py was written in a
single message). Two real revisions followed, each verified byte-exact on
4/4 public examples + 8/8 synthetic hidden-scale tests vs the naive solver:
1. **Version-stamped targets:** the hot loop tested `u in tgts` (a dict
   lookup per pop). Targets are now marked in a version-stamped int array
   (`tmark[t] = stamp` per source); the loop tests `tmark[u] == stamp`
   and clears the mark on settle, so a target can never be answered twice.
2. **M==0 fast path:** with no edges, a query is 0 iff s == t, else -1.
   The program now answers that directly and skips the adjacency build
   and every search (the no-edges hidden test is startup-bound).
The score is CPU time over tests whose total reachable work is capped
(reach<=160,000), so the winner is the entry with the lowest constant
factor on: parse (~100k-280k ints) + adjacency build (<=60k edges) +
Dijkstra heap ops (<=reach pops/pushes) + output (<=50k lines). The
chosen design minimises Python-level work at every step: C-level
strided slicing + zip for parse/build, single-int heap keys and packed
edge ints (no tuples anywhere in the hot loop), version-stamped dist
(no per-source O(N) cost), one Dijkstra per distinct source with
early exit, and duplicate-pair dedup. Nothing in the hot loop allocates
a tuple.

## Local measurements (this VM, Python 3.12; CPU time, median of 5)
- Dev examples, net of null entry: ~113 ms total (leaders show 150/160 ms
  cpu_us on the board; different machine, not directly comparable, but
  the same shape and faster than the house reference's profile).
- Practice test (13,003 nodes / 27,207 edges / 10,000 queries, 3 sources):
  ~127 ms CPU.
- Synthetic hidden-scale tests, all verified byte-equal against an
  independent naive Dijkstra: max-random 25k/60k/50k ~253 ms; 20k chain
  ~144 ms; fan-out hub ~174 ms; 291 sources ~86 ms; weights 0/1/2 ties
  ~116 ms; 50k repeated pairs ~199 ms; no-edges ~30 ms (startup-bound).
- All 4 public examples pass byte-exact; determinism: same input gives
  byte-identical output (no dict-order or time dependence in output).
