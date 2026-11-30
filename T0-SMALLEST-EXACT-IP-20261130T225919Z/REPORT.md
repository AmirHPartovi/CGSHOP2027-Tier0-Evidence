# T0 smallest exact IP: forensic audit and pre-solve census

**Final classification: `PROFILE_BLOCKED`.** The mandatory macOS memory preflight did not establish at least 8 GiB safely available/reclaimable, so no fresh build, SCIP solve, or pipeline attempt was launched. This is not a solver result and no exact solution was produced.

## 1. Repository state

At both the start and end of this task:

- Repository root: `/Users/amirpartovi/Desktop/Codes/cgshop2027`
- Branch: `main`
- HEAD: `f28167a673f33a9b168ed24a37a8d4680bec709b`
- `git status --short --branch`: unchanged from the recorded pre-task state.
- No staged changes.
- Existing tracked modifications in `CMakeLists.txt`, `scripts/benchmark.py`, `scripts/native_rooted_flow_pipeline.py`, native SCIP sources/tests, and the two pre-existing lifecycle test/source files were preserved.
- Existing untracked maintenance evidence and `src/solvers/scip/NativeMemoryTrace.{cpp,h}` were preserved.
- No commit, push, branch switch, reset, clean, restore, stash, rebase, recloning, or destructive action occurred.

Before/after Git state, patches and source fingerprints are included in `source-state/`.

## 2. Presolve forensic audit

A read-only audit of `/Users/amirpartovi/Desktop/CGSHOP2027-Tier0-Evidence/T0-PRESOLVE-MEMORY-PROFILE-20261130T222843Z/` found the previous evidence manifest valid: 238 files, zero mismatches. The complete cross-correlation is in `PRESOLVE-FORENSIC-AUDIT.md`.

Key reconciliation:

- The sole contributing process at the exact whole-run peak was native PID `27620`, `scip_p1b_solver`; the watchdog Python parent PID `27618` was not an RSS member at that sample. No Python verifier or normalization child existed in that native-only diagnostic.
- Whole-run peak watchdog sample: 2,119,696,384 B = 2,021.500 MiB at elapsed 34.513880 s / Unix 1796078055.69723 / UTC 2026-11-30 22:34:15.697230.
- Immediately before `SCIPpresolve`: native current RSS 981,565,440 B = 936.094 MiB.
- Immediately after `SCIPpresolve`: native current RSS 2,037,022,720 B = 1,942.656 MiB.
- In-call peak sampled RSS: 2,034,434,048 B = 1,940.188 MiB.
- Additional post-call rise over the immediate return state: 82,673,664 B = 78.844 MiB, reaching the whole-run peak before cleanup.
- The last named native stage before the peak was `immediately_after_SCIPpresolve_SCIP_STAGE_PRESOLVED` at 34.002643 s. The peak occurred 511 ms later and 21.733 ms before `after_scip_cleanup`.
- At `after_scip_cleanup` native current RSS was 1,867,218,944 B = 1,780.719 MiB. Current RSS had fallen 169,803,776 B = 161.937 MiB relative to the peak sample.
- Native current RSS was 1,434,370,048 B = 1,367.922 MiB at process exit.

This timing places the whole-run peak after `SCIPpresolve` returned and in or adjacent to SCIP teardown/cleanup. It does not prove a specific allocation or cause. No allocator stack traces or heap allocation instrumentation survive, so RSS causality remains unproven beyond named boundary attribution.

## 3. Official 250-instance P1B census

The pinned `cgshop2027_pyutils` parser/rasterizer was used for all 250 official `*.instance.json` files. The lightweight census rasterized targets and cutter offsets and used the native builder's grid/bounding-box formulas; it did not construct full P1B models or graphs for every file.

No P1B formula reconciliation failure occurred across all 250 rows. The counts reconciled with:

- `V=3*k*(N+A)+k+1`
- `C=M+k*(7*N+5*A+3)`
- `NZ=k*(M*P+15*N+17*A+2)`

For `ics39603_9468_1l5`:

- Robots `k`: 1
- Target cells `M`: 9,468
- Cutter offsets `P`: 13
- Target bounds: 80 × 155
- Cutter bounds: 5 × 5 relative offsets
- Useful grid: `Nx=84`, `Ny=159`
- Vertices `N`: 13,356
- Directed arcs `A`: 52,938
- Diameter `D`: 241
- Upper bound `U`: 2,281,788
- Coverage incidences: 123,084
- Variables `V`: 198,884
- Constraints `C`: 367,653
- Nonzeros `NZ`: 1,223,372

The local inventory ranking has no Pareto ambiguity: `ics39603_9468_1l5` is strictly smallest on all three P1B metrics, with `(V,C,NZ)=(198884,367653,1223372)`.

Top candidates by each metric:

| Rank | UID | V | C | NZ |
|---:|---|---:|---:|---:|
| 1 | `ics39603_9468_1l5` | 198884 | 367653 | 1223372 |
| 2 | `fry33203_11k_1p4` | 280418 | 516446 | 1688962 |
| 3 | `xia16928_10k_1p4` | 291386 | 535137 | 1736598 |
| 4 | `dcc1911_10k_1l4` | 305276 | 559732 | 1808988 |
| 5 | `srpg110103_7405_1x3` | 316634 | 577588 | 1818435 |

`iso4763_6282_1x3` has only 6,282 targets but a graph with 37,014 vertices and 147,286 arcs, yielding 552,902 variables, 1,001,813 constraints and 3,115,612 nonzeros. It is therefore much larger by actual P1B size and was not selected.

Complete CSV/Markdown rankings are in `census/`. The original selected input is byte-preserved in `selected-input.json`.

## 4. Memory preflight and exact-solve stop

Preflight measurements:

- macOS: 27.2.1
- CPU: arm64
- Physical memory: 17,179,869,184 B = 16 GiB
- Memory-pressure report free percentage: 75%
- `vm_stat` page size: 16,384 B
- Free: 123,670 pages
- Inactive: 328,409 pages
- Speculative: 1,182 pages
- Purgeable: 56,596 pages
- Safely available/reclaimable estimate: 8,353,497,088 B = 7.7798 GiB
- Required: at least 8 GiB

The 8 GiB requirement was not met. Therefore this task stopped before any exact-solve build or launch. The fixed 4,096 MiB cap and 7,200-second SCIP limit / 7,300-second native timeout / outer watchdog deadline were not activated or consumed.

No native executable was freshly built for Task B, no pipeline was run, no SCIP solve API was called, no incumbent or solution was obtained, and no official verification/publishing operation occurred.

## 5. Input identity and selected model

- Selected UID: `ics39603_9468_1l5`
- Selection reason: strict actual P1B minimum for variables, constraints and nonzeros across all 250 local official instances.
- Input SHA-256: `1bfe30ac59bdc1079d9fa8237626c01b4022af8010916a2d14bb0b2bd5aeb9c8`
- Native P1B fingerprint remains only established in prior evidence; no solve-time fingerprint was generated in this task.
- Formulation: `general_integer`
- SCIP thread count: intended 1
- No exact solve outcome or objective can be reported.

## 6. Integrity and remaining work

The evidence manifest is generated and verified after this report is finalized. Prior evidence was not modified. The final exact-solve status is blocked, not feasible-not-proven, optimal, or verified.
