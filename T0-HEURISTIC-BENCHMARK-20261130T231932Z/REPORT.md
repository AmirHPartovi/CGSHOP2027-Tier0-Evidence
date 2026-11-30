# T0-HEURISTIC-BENCHMARK-01 Report

## Execution Outcome

- All 15 requested heuristic runs completed.
- All 15 produced candidates that passed the pinned official pyutils verifier.
- No exact solver, IP-KONT, KONT, Gurobi, or P1B exact-model code was invoked.
- Proven optimum: `false`; no proof-grade lower bound or certified optimum is available.

## Selected Instance and Quality

- UID: `ics39603_9468_1l5`
- SHA-256: `1bfe30ac59bdc1079d9fa8237626c01b4022af8010916a2d14bb0b2bd5aeb9c8`
- Coverage anchors: 9,468; cutter count: 1; TSP max anchors: 20,000.
- Best heuristic makespan: **9770**, tied by: `tsp-cov`, `frederickson`, `lns`, `hybrid`.

## Rankings

### Quality (officially valid, makespan ascending)

1. `tsp-cov` — 9770 (0.000000% relative excess)
2. `frederickson` — 9770 (0.000000% relative excess)
3. `lns` — 9770 (0.000000% relative excess)
4. `hybrid` — 9770 (0.000000% relative excess)
5. `balanced-greedy` — 9942 (1.760491% relative excess)
6. `partition` — 10368 (6.120778% relative excess)
7. `local` — 10368 (6.120778% relative excess)
8. `decompose` — 10368 (6.120778% relative excess)
9. `boustrophedon` — 10574 (8.229273% relative excess)
10. `region-partition` — 10574 (8.229273% relative excess)
11. `connected-growth` — 10574 (8.229273% relative excess)
12. `stc` — 18934 (93.797339% relative excess)
13. `mstc` — 18934 (93.797339% relative excess)
14. `strip` — 19998 (104.687820% relative excess)
15. `anchor-cover` — 67314 (588.986694% relative excess)

### Runtime

1. `partition` — 0.087344 s
2. `strip` — 0.088835 s
3. `region-partition` — 0.089384 s
4. `local` — 0.089396 s
5. `boustrophedon` — 0.089485 s
6. `stc` — 0.090453 s
7. `decompose` — 0.090859 s
8. `mstc` — 0.093827 s
9. `balanced-greedy` — 0.178791 s
10. `anchor-cover` — 6.268332 s
11. `lns` — 7.592921 s
12. `tsp-cov` — 7.595483 s
13. `frederickson` — 7.660517 s
14. `hybrid` — 7.671206 s
15. `connected-growth` — 13.899976 s

### Sampled Solver Peak RSS

1. `region-partition` — 2.609375 MiB (1 RSS samples)
2. `local` — 2.609375 MiB (1 RSS samples)
3. `partition` — 2.640625 MiB (1 RSS samples)
4. `boustrophedon` — 2.656250 MiB (1 RSS samples)
5. `strip` — 2.687500 MiB (1 RSS samples)
6. `stc` — 2.687500 MiB (1 RSS samples)
7. `decompose` — 2.687500 MiB (1 RSS samples)
8. `mstc` — 2.750000 MiB (1 RSS samples)
9. `balanced-greedy` — 3.531250 MiB (2 RSS samples)
10. `tsp-cov` — 3.593750 MiB (85 RSS samples)
11. `anchor-cover` — 4.140625 MiB (70 RSS samples)
12. `frederickson` — 4.687500 MiB (85 RSS samples)
13. `lns` — 4.765625 MiB (85 RSS samples)
14. `hybrid` — 5.390625 MiB (85 RSS samples)
15. `connected-growth` — 5.859375 MiB (156 RSS samples)

## Fallback and Single-Cutter Behavior

- `decompose` fell back to partition and is not a successful independent decompose result.
- `lns`, `local`, and `hybrid` recorded `lns_termination_reason=single_cutter`; no multi-cutter relocation improvement was applicable.
- `stc`/`mstc` had identical routes and makespans.
- `boustrophedon`/`region-partition`/`connected-growth` had identical routes.
- `partition`/`local`/`decompose` had identical routes.
- `tsp-cov`/`frederickson`/`lns`/`hybrid` had identical routes.
- `ilp` and `ip-kont` were excluded. `ilp` is a vertical-column surrogate; `ip-kont` is not available as an original-objective exact implementation.

## Evidence

- Evidence directory: `/Users/amirpartovi/Desktop/CGSHOP2027-Tier0-Evidence/T0-HEURISTIC-BENCHMARK-20261130T231932Z`
- Main tables: `results.csv`, `quality-ranking.csv`, `runtime-ranking.csv`, `memory-ranking.csv`
- Official validation reports are in `results/official-validation/`.
- Per-process RSS and CPU samples are in `results/logs/*.rss.jsonl`.
- The original solution objective is not globally certified; `optimality_proved=false`.
