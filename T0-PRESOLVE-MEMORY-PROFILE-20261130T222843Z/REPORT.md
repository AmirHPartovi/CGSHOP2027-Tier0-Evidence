# Tier 0 native SCIP presolve-only memory profile

**Classification: `PRESOLVE_PROFILE_COMPLETE`.** Exactly one native `SCIPpresolve(scip)` call returned `SCIP_OKAY` (SCIP return code `1`) with final stage `SCIP_STAGE_PRESOLVED`. No optimization/search API was dispatched. The sampled process-tree peak stayed below the unchanged watchdog cap, but was only 196.5 MiB below it; this result does not establish that Branch-and-Bound or a full solve fits.

## Identity, dimensions, and configuration

The only target instance was `data/instances/ics39603_9468_1l5.instance.json`. SHA-256 immediately before the presolve attempt and after it was `1bfe30ac59bdc1079d9fa8237626c01b4022af8010916a2d14bb0b2bd5aeb9c8`. The final native identity preflight used the current compiled parser and builder and matched the previous forensic fingerprint exactly: `c0df37e84e37a36e669784634eb4ef04ac10060b80118d4a17a2dbd40f609e1b`.

| Dimension | Verified value |
|---|---:|
| Robots / targets / cutter offsets | 1 / 9,468 / 13 |
| Grid `Nx × Ny` | 84 × 159 |
| Useful centers / movement arcs | 13,356 / 52,938 |
| Coverage incidences | 123,084 |
| Diameter `D` / upper bound `U` | 241 / 2,281,788 |
| Variables / constraints / nonzeros | 198,884 / 367,653 / 1,223,372 |

Native model fingerprint and all model dimensions match the previous `T0-NATIVE-MEMORY-FORENSICS-01` evidence. The mandatory LinearModel audit passed, and the SCIP original-problem audit had zero errors before presolve.

The executable was built in a new external Release directory using AppleClang 17.0.0.17000603 and the installed SCIP 10.1.0 ARM64 SDK at `$HOME/opt/scip-10.1.0/scipoptsuite-10.1.0-macos13-arm64`; it is Mach-O arm64 and links the SDK's `libscip.10.1.0.dylib`, GMP, MPFR, and TBB libraries. The build used the repository's C++17 `-Wall -Wextra -Wpedantic -Werror` configuration and built only `scip_p1b_solver`. Compiler-warning scan was clean.

The implementation used the existing default plugins, one thread (`parallel/maxnthreads=1`), `randomization/permutevars=FALSE`, and otherwise unchanged SCIP defaults. No SCIP time, node, or objective limit was set. It did not call `SCIPtransformProb` separately: SCIP 10.1's SDK declaration documents `SCIPpresolve` as callable from the original `SCIP_STAGE_PROBLEM` and lists its post-call stages as `SCIP_STAGE_PRESOLVING`, `SCIP_STAGE_PRESOLVED`, or `SCIP_STAGE_SOLVED`; the relevant installed-header contract is archived in `build/SCIPpresolve-SDK-contract.txt`.

The exact existing `benchmark.run_bounded_process_with_metrics` / `process_tree_snapshot` watchdog was reused. Its cap was 2,218 MiB = **2,325,741,568 bytes**, with the original 50 ms sampling interval, POSIX process-group termination, and 120-second wall limit. It samples aggregate RSS by summing process-member `ps` RSS KiB and writes per-process timestamp, PID/PPID, RSS, CPU time, and command incrementally. The successful prelaunch RSS probe is retained. The host was macOS 27.2.1, arm64, 16 GiB physical memory; the preflight memory-pressure report showed 67% free. Exact settings and build commands are retained in `build/recovered-configuration.json` and the build logs.

## Profile measurements

| Stage | Elapsed from native launch | Current resident RSS |
|---|---:|---:|
| Input parse complete | 0.011 s | 9.062 MiB |
| Native graph complete | 0.362 s | 20.172 MiB |
| General-Integer model complete | 1.013 s | 214.594 MiB |
| SCIP variables complete | 2.901 s | 701.625 MiB |
| SCIP constraints complete | 3.386 s | 888.906 MiB |
| SCIP original-problem audit complete | 4.106 s | 936.094 MiB |
| Immediately before `SCIPpresolve` | 4.108 s | 936.094 MiB |
| Immediately after `SCIPpresolve` | 34.003 s | 1,942.656 MiB |
| After SCIP cleanup | 34.536 s | 1,780.719 MiB |

Graph construction took **0.349 s**, native model construction **0.635 s**, the mandatory LinearModel audit **1.704 s** (including **1.408 s** fingerprinting), SCIP environment/plugin initialization **0.024 s**, SCIP variable creation **0.140 s**, constraint creation **0.484 s**, and original-problem audit **0.719 s**. Total SCIP model construction/loading and original audit was **1.370 s**. `SCIPpresolve` itself took **29.895 s**. The watchdog measured **34.762 s** total process-tree wall time; the final native trace was at 34.591 s.

The pre-presolve native current-RSS baseline (`task_info`, bytes) was **981,565,440 B = 936.094 MiB**. The nearest watchdog sample was 936.094 MiB as well. During the `SCIPpresolve` call, the process-tree sampler recorded a peak of **2,034,434,048 B = 1,940.188 MiB**, or **1,052,868,608 B = 1,004.094 MiB** above the baseline. This in-call peak was at 33.968 s (2026-11-30 22:34:15.151671 UTC); 321 samples covered the call interval.

Across the *entire diagnostic*, the sampled process-tree peak was **2,119,696,384 B = 2,021.500 MiB**, at 34.514 s (2026-11-30 22:34:15.697230 UTC), after `SCIPpresolve` had returned and before the cleanup-complete trace. This is **1,138,130,944 B = 1,085.406 MiB** above the pre-presolve baseline and **206,045,184 B = 196.500 MiB** below the hard limit. The process tree contained only the native solver PID (no Python reference model or verifier). The whole-run sampled peak occurred in the post-call statistics/cleanup interval; the existing sampling does not isolate the exact sub-operation within that interval. Native `getrusage` high-water RSS after cleanup was 2,123,104,256 B (2,024.750 MiB), a separate process-level observation. Sampled RSS is not an instantaneous high-water guarantee; RSS sums can double-count shared pages in multi-process trees, though this run had one member.

After presolve, SCIP reported 198,880 active variables, 235,061 constraints, and 4 fixed variables. The API status accessor returned `unknown` while SCIP was at `SCIP_STAGE_PRESOLVED`; the observed final stage and successful return code establish the completed-presolve classification, not a solve result.

## Execution boundary and validation

The dedicated `--profile-scip-presolve-only` mode uses the same native parser, graph and GI P1B model construction, canonical fingerprint, mandatory model audit, SCIP loading, and original-problem audit as the build-only profile. The tested dispatch branch then releases its retained constraint references, requires `SCIP_STAGE_PROBLEM`, calls `SCIPpresolve(scip)` exactly once, captures the return code/stage/statistics, frees SCIP, emits only a compact profile JSON, and returns without entering the ordinary solve/output path.

Runtime evidence records `presolve_api_call_count=1`, `forbidden_solve_api_call_count=0`, `normal_solve_dispatched=false`, `optimization_started=false`, and `boundary_violation=false`. The before/after stages were `SCIP_STAGE_PROBLEM` and `SCIP_STAGE_PRESOLVED`; no `SCIP_STAGE_SOLVING` stage or solve/extraction trace marker appeared. The focused regression ran this mode on the tiny-square fixture and passed; it also checks the isolated backend branch contains exactly one `SCIPpresolve` call and contains no `SCIPsolve`, `SCIPsolveConcurrent`, `SCIPsolveCIP`, `SCIPgetBestSol`, or `SCIPgetSolVal` call. No candidate/raw assignment, `.sol`, normalization, Python reference model/UnitGraph, official verification, output publication, retry, or fallback solver was used. No full CTest suite was run; its test definitions were inspected and may include normal solve paths.

The first invocation of the focused test had a test-only assertion expecting return code 0. Inspection of the installed SCIP 10.1 header confirmed `SCIP_OKAY == 1`; the assertion was corrected, and the final focused test passed. The initial assertion failure and successful corrected run are both preserved. `git diff --check` passed.

## Repository and evidence

The live checkout remained at repository root `/Users/amirpartovi/Desktop/Codes/cgshop2027`, branch `main`, HEAD `f28167a673f33a9b168ed24a37a8d4680bec709b`. Pre-existing lifecycle changes, the previous forensic modifications, and the untracked maintenance-audit evidence were preserved; the latter's repository-root-relative manifest was verified after correcting the manifest's base directory. Current changes add the isolated presolve mode and focused test. There are no staged changes. No commit, push, branch switch, reset, restore, clean, stash, rebase, or destructive Git operation occurred. Before/after Git state, staged/unstaged diffs, source hashes, and the untracked-file list are included in `source-state/`.

The previous forensic evidence manifest was independently verified: 1,513 entries, zero mismatches, manifest SHA-256 `0b6db6b3e6e52def717eb4e0e4446d3f539585c24a5f473c5389b87eb388a54a`. This attempt's complete records, report, build, runtime profiles, traces, and final manifest are under:

`/Users/amirpartovi/Desktop/CGSHOP2027-Tier0-Evidence/T0-PRESOLVE-MEMORY-PROFILE-20261130T222843Z/`

The new evidence manifest is generated and verified after this report is finalized.

## Limits of this result

This measures the one native SCIP 10.1.0 presolve-only attempt for this exact model. It confirms presolve completed below the unchanged cap, with limited remaining headroom. It does **not** measure Branch-and-Bound, SCIP search, full `SCIPsolve`, candidate extraction, normalization, official verification, or end-to-end publication. It provides no optimality claim and does not establish that a future full Tier-0 solve is memory-safe.
