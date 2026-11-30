# Tier-0 General-Integer SCIP Experiment

**Final classification: `MEMORY_LIMIT`.** The clean native build, SCIP linkage, input/parser preflight, and complete regression suite passed. The one bounded pipeline attempt was killed by the aggregate process-tree RSS watchdog after 9.980 seconds at a sampled 2,465,923,072 bytes, exceeding its 2,218 MiB cap. No repeat was made.

## Repository and build

- Repository: `https://github.com/AmirHPartovi/cgshop2027.git`; live `origin/main` SHA at execution: `f28167a673f33a9b168ed24a37a8d4680bec709b`.
- The prior local checkout was on `main` at that same SHA but contained pre-existing untracked blocked-preflight evidence. It was left untouched. A new independent clone was used; branch `main`, same HEAD as the live remote, clean worktree after the run.
- Build outputs, Python 3.13 virtual environment, logs, and experiment artifacts are under this evidence directory, outside the source checkout. No source modifications were made.
- macOS 27.2.1 / build 26B131, arm64; Apple clang 17.0.0; CMake 4.5.1; Python 3.13.0; `cgshop2027-pyutils` 0.2.0.
- SCIP SDK: `/Users/amirpartovi/opt/scip-10.1.0/scipoptsuite-10.1.0-macos13-arm64`. Required headers and SCIP/GMP/GMPXX/MPFR/TBB libraries were present and arm64. Fresh Release configure and build succeeded. `scip_p1b_solver` is arm64, loads successfully, and runtime loader output resolves SCIP 10.1.0 and every dependency from that SDK. See `binary-dependencies.log`, `resolved-dynamic-libraries.txt`, and `cmake-*.log`.
- Regression: CTest **29 passed, 0 failed, 0 not run**. All requested direct Python suites are represented in this CTest run: rooted flow, official verifier, native decode, native P4.4 pipeline, and P4.5 differential.

## Input and independently checked geometry

- Selected input: `ics39603_9468_1l5`; SHA-256 `1bfe30ac59bdc1079d9fa8237626c01b4022af8010916a2d14bb0b2bd5aeb9c8` (3,004 bytes). Hash matched before and after the attempt.
- Official Python parsing and native `--official-input ... --export-instance-only` canonicalization both passed. UID, robot count, target cells, and cutter offsets agreed: 1 robot, M=9,468, P=13.
- Recomputed native graph domain: Nx=84, Ny=159, 13,356 useful-center vertices, 52,938 directed movement arcs, D=241, U=2,281,788; coverage incidences=123,084. The official and native canonical target/offset sets matched. Polygon outer-boundary inclusive coordinate extents are 81 by 156; the 84 by 159 dimensions are the graph's candidate-center domain.
- Formulation requested: General-Integer P1B, `A5-03-P1B-v1`; solver SCIP 10.1.0; one thread. Reference dimensions supplied by the frozen portfolio are 198,884 variables, 367,653 constraints, 1,223,372 nonzeros. **Observed solver model dimensions and fingerprint are unavailable** because no native result was materialized before the RSS stop; the reference counts are not presented as measured values.

## Single bounded run and outcome

- Configured limits: SCIP 240 s; native subprocess 270 s; official verifier subprocess 60 s; outer pipeline 420 s; one thread; no node limit; `--verify` enabled.
- Resource sample immediately before launch: physical RAM 17,179,869,184 bytes; available memory 8,542,601,216 bytes from `vm_stat` free+inactive+speculative+purgeable pages; memory pressure reported 79% free. The policy cap was `min(50% physical, 75% available, 2,326,450,176)` = 2,326,450,176 bytes, rounded down to 2,218 MiB. Prelaunch RSS monitoring succeeded (6 samples, nonzero peak).
- Outer result: process-tree RSS limit; supervisor terminated the complete process group. Wall time to termination 9.980104 s; 140 RSS samples at the supervisor's 50 ms polling interval; peak sampled process-tree RSS 2,465,923,072 bytes (about 2,351.69 MiB); sampled cumulative process-tree CPU 9.95 s. RSS is sampled observation, not an instantaneous high-water guarantee.
- The pipeline copied the original input into `run-work/.../original-official-input.json`. The process tree was killed before the pipeline persisted stage results or raw solver output. The available artifacts do not establish whether SCIP optimization had begun; termination status, incumbent, dual bound, gaps, nodes, solver time, model-construction times, and numerical diagnostics are therefore unavailable, not zero.
- Python normalization, accepted handoff, native decoding/serialization, staged verification, final publication, and final verification did not complete. No staged or final solution exists; no solution digest or independently computed closed-tour length is available. The final official verifier did not run.

## Verdict

This experiment did **not** prove optimality of the frozen P1B model and produced no candidate that can be called feasible or exact. The result is `MEMORY_LIMIT`, not `OPTIMAL_EXACT_P1B`, `FEASIBLE_NOT_PROVEN`, or `NO_INCUMBENT` (SCIP's incumbent state was never reported). No official-feasibility claim is made.

The run itself cannot establish or challenge mathematical equivalence between P1B and the original competition objective. Existing tests, including the native P1B parity and P4.5 differential tests, passed; any equivalence claim remains the scope of the existing verified A5-03 specification and is not an optimality result from this experiment.

No failed regression or build stage occurred. The only failed execution stage was the one pipeline attempt terminated for aggregate process-tree memory. Its available partial artifacts and all logs are retained. The SHA-256 manifest covers the evidence tree, including the source snapshot, build/environment artifacts, logs, and partial run data (excluding the manifest itself).
