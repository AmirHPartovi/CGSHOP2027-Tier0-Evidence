# Native SCIP memory forensics — Tier 0 General-Integer P1B

**Outcome: `PROFILE_COMPLETE`.** The build-only native profile completed below both the 1,900 MiB headroom target and the unchanged 2,218 MiB hard ceiling. No profile called `SCIPsolve`; no candidate or official solution was produced. Two bounded, semantics-preserving reductions were retained after exact native fingerprints and model dimensions remained unchanged.

## Scope and input identity

- Repository: `/Users/amirpartovi/Desktop/Codes/cgshop2027`, remote `https://github.com/AmirHPartovi/cgshop2027.git`, branch `main`, HEAD `f28167a673f33a9b168ed24a37a8d4680bec709b`.
- The two intentional pre-existing lifecycle edits to `scripts/native_rooted_flow_pipeline.py` and `tests/test_native_pipeline.py` were preserved. The pre-existing untracked `build/maintenance-audit/T0-GI-ICS39603-BLOCKED-20261201T000221Z/` was also preserved. No branch switch, commit, push, reset, stash, or cleanup occurred.
- The exact input `data/instances/ics39603_9468_1l5.instance.json` was hashed before the profiles and again afterward: `1bfe30ac59bdc1079d9fa8237626c01b4022af8010916a2d14bb0b2bd5aeb9c8` both times. Official UID: `ics39603_9468_1l5`.
- All native profiles used only the original input, native `general_integer` P1B (`A5-03-P1B-v1`), SCIP 10.1.0, one thread, and the unchanged 2,218 MiB/120-second watchdog. A/B/C profiles used separate processes and output directories. No optimization attempt or non-fixture Tier 0/1/2 instance was run in this phase.

### Recomputed geometry and model

The native parser produced 9,468 target cells and 13 offsets. Target-cell bounds alone are 80 by 155; the current graph builder expands each axis by the cutter-offset span (4), yielding `Nx=84`, `Ny=159`. From those dimensions, the builder gives `N=84*159=13,356`, `A=2*((84-1)*159+(159-1)*84)=52,938`, `D=(84-1)+(159-1)=241`, and `U=M*D=9,468*241=2,281,788`. This recomputes, rather than copies, the grid dimensions, diameter, and upper bound. Model dimensions were independently emitted by the native P1B builder: 198,884 variables (79,650 binary, 52,938 general-integer, 66,296 continuous), 367,653 constraints, and 1,223,372 constraint nonzeros. Full coordinate offsets and derivation are in `profiles/geometry-recomputed.json`.

## Historical attempts and exact failure boundary

The first and second prior reports, manifests, watchdog/resource records, and partial run artifacts are preserved under `historical/attempt1/` and `historical/attempt2/`. Their 14,222-entry and 212-entry SHA-256 manifests were verified; verification logs are included. Neither original evidence directory was modified.

| Measurement | Attempt 1 | Attempt 2 | Native build-only, final C2 |
|---|---:|---:|---:|
| Classification | `MEMORY_LIMIT` | `MEMORY_LIMIT` | `PROFILE_COMPLETE` |
| Sampled process-tree peak | 2,465,923,072 B (2,351.6875 MiB) | 2,356,264,960 B (2,247.109375 MiB) | 983,416,832 B (937.859375 MiB) |
| RSS ceiling | 2,218 MiB | 2,218 MiB | 2,218 MiB |
| Python reference model resident during native solve | Yes, per attempt design | Deferred until after native result | N/A; native-only process |
| Native graph/model build | Not isolated | Not isolated | Graph 0.337 s; model 0.619 s (final trace stage deltas) |
| SCIP loading/original-problem audit | Not isolated | Not isolated | 1.204 s total SCIP load; audit passed |
| SCIP optimization | Not proven to have started | Not proven to have started | **Not run** |

For both historical attempts, the surviving work directories contain the copied original input but no persisted stage table or native solver result. Attempt 1's stage record says the Python reference-model stage was incomplete or unrecorded; attempt 2 likewise has no native output or stage progression. The evidence does **not** establish completion of Python input parsing, native child launch, graph/model construction, SCIP variable/constraint creation, structural audit, or `SCIPsolve`. The supervisor killed the process group, but the historical evidence cannot identify which member first drove RSS over the limit. The 33.343-second second-attempt duration is not evidence that SCIP optimization ran. No status, incumbent, proof, or verifier result exists for either attempt.

The old Python profile fingerprint `8fa286...` is not directly comparable to the native fingerprint below: `tools.rooted_flow.ir.LinearModel.sha256()` hashes Python's sorted-key canonical JSON, including Python metadata, whereas the native code hashes its own canonical model JSON. The native fingerprint was stable across every before/after profile in this phase. The existing native/Python parity regression also passed for all five tiny fixtures.

## Host, SDK, and resource guard

- macOS 27.2.1, arm64, 17,179,869,184 physical bytes (16 GiB); `memory_pressure` reported 73% free.
- At profile preflight, `vm_stat` reported 434,174 free+inactive+speculative+purgeable pages at 16,384 bytes/page: 7,113,506,816 available bytes. The policy calculation was `min(8,589,934,592; 5,335,130,112; 2,326,450,176) = 2,326,450,176 bytes`; floor to MiB gives 2,218 MiB, enforced as 2,325,741,568 bytes by the supervisor.
- The fresh external Release binary is Mach-O arm64 and links `libscip.10.1.0.dylib` (compatibility/current 10.1.0) plus the SDK's GMP, MPFR, and TBB libraries. Runtime loading succeeded. The SDK was `/Users/amirpartovi/opt/scip-10.1.0/scipoptsuite-10.1.0-macos13-arm64`.
- Before each monitored profile, `process_tree_snapshot` successfully sampled the runner's nonzero RSS. The existing `run_bounded_process_with_metrics` enforced the unchanged 2,218 MiB cap, 120 s limit, 50 ms cadence, and process-group termination. Its optional JSONL sampler now records each member's timestamp, PID/PPID, RSS KiB, cumulative CPU seconds, and command, alongside aggregate RSS/CPU. All profile logs were flushed incrementally. Every profile preflight and sample trace is retained.
- RSS is sampled `ps` RSS in KiB; the native trace reports current `task_info(MACH_TASK_BASIC_INFO).resident_size` and `getrusage(RUSAGE_SELF).ru_maxrss` in bytes on macOS. These are not exact instantaneous high-water measurements. Aggregate RSS sums member RSS and can count shared mapped pages in more than one process; it is not unique physical memory. The native profiles had only the solver process in their tree, so no Python coordinator or verifier overlapped them.

## Native profiles and attribution

| Profile | Classification | Wall | Peak process-tree RSS | Samples | Result |
|---|---|---:|---:|---:|---|
| A — official input and canonical snapshot | `PROFILE_COMPLETE` | 0.094 s | 655,360 B (0.625 MiB) | 1 | Native high-water 9,994,240 B (9.531 MiB); input read/parse 0.00986 s; canonical snapshot 0.00152 s |
| B — native graph + GI P1B model + audit, before hash reduction | `PROFILE_COMPLETE` | 2.609 s | 603,242,496 B (575.297 MiB) | 29 | 198,884 / 367,653 / 1,223,372; fingerprint `c0df37e84e37a36e669784634eb4ef04ac10060b80118d4a17a2dbd40f609e1b` |
| C — SCIP loading + original-problem audit, initial baseline | `PROFILE_COMPLETE` | 7.226 s | 1,077,526,528 B (1,027.609 MiB) | 76 | `optimization_started=false`; no solve |
| C2 — final build-only profile after reductions | `PROFILE_COMPLETE` | 4.414 s | 983,416,832 B (937.859 MiB) | 43 | Same dimensions/fingerprint; original-problem audit passed; no `SCIPsolve` trace stage |

Profile A's aggregate sampler caught only one early startup sample; its 0.625 MiB sampled RSS is not representative. Native current/high-water tracing measured 9.531 MiB and recorded the completed parser and canonical-snapshot stages. The exact input identity and canonical geometry were verified from its output.

The native model profile measured graph construction at 0.326 s and model construction at 0.598 s. At model completion, current resident memory was 215.6 MiB in Profile B (the final build measured 214.2 MiB). A layout estimate from the actual C++ object sizes and model contents was 183,382,518 bytes (174.89 MiB): approximately 96.33 MiB inline entry payload, 54.62 MiB estimated tree links, and 23.93 MiB dynamic long-string payload. The graph's vector-capacity estimate was 8,615,584 bytes (8.22 MiB). This is an estimate, not allocator accounting; it excludes allocator metadata, fragmentation, and some container overhead. The measured model-stage resident footprint is consistent with the map-heavy representation being material but not the dominant peak.

The pre-reduction canonical model JSON was 87,811,530 bytes. In Profile B, resident RSS rose from 215.6 MiB after model construction to 491.5 MiB after JSON construction and to 575.3 MiB after the original SHA byte-vector/padding buffer. In final C2, RSS grew from 214.2 MiB after model build to 490.7 MiB during canonical JSON construction. After SCIP loading: environment/plugins 0.0028 s, variables 0.1322 s, constraints 0.4444 s, original-problem audit 0.6236 s; total SCIP loading was 1.2041 s. Final current RSS was 699.6 MiB after variables, 889.1 MiB after constraints, and peaked at **937.9 MiB after original-problem audit**. The audit added about 48.8 MiB after constraints; the name maps and per-constraint coefficient maps remain visible contributors. They were not rewritten because preserving every one-to-one, missing/extra name, coefficient, bound, domain, objective, and sense check was more important than an unvalidated container redesign.

## Evidence-backed reductions

1. **Stream SHA-256 over the canonical JSON instead of copying it into a padded whole-input byte vector.** The canonical JSON bytes and SHA-256 algorithm/output are unchanged; only the internal processing uses 64-byte blocks and a fixed final block. Focused vectors cover empty, short, padding-boundary, and multi-block inputs. The Tier-0 native fingerprint stayed exactly `c0df37e84e37a36e669784634eb4ef04ac10060b80118d4a17a2dbd40f609e1b`, and all model dimensions stayed identical. In the isolated model profile, peak RSS fell from 575.297 to 491.484 MiB (83.813 MiB measured reduction). The full SCIP build-only comparison with only this change fell from 1,027.609 to 944.000 MiB (83.609 MiB). This matches removal of the 87.8 MB serialized-input copy; canonical JSON construction itself remains.
2. **Reuse the fingerprint returned by the required `ScipBackend::audit(model)` in `solve`.** This removes the separate pre-audit fingerprint creation while retaining the mandatory internal audit. For the official path this reduced full fingerprint computations from three to two before the next change. In controlled build-only profiles, wall time fell from 6.883 to 5.647 s; peak RSS did not measurably improve (944.000 vs 944.953 MiB), because later SCIP audit allocations dominate. The exact fingerprint and counts remained identical.
3. **Remove only the duplicate CLI pre-audit for normal official solve/profile invocations.** `ScipBackend::solve` still performs its initial structural audit; `--export-only` retains its CLI audit, and the standalone model-profile mode performs its audit. The full build-only path now performs one canonical fingerprint/audit rather than three. From the two-fingerprint C1 path to final C2, wall time fell 1.232 s and peak RSS fell 7.094 MiB. The complete baseline-to-final build-only comparison fell 2.812 s and 89.750 MiB. The native fingerprint, variables, constraints, nonzeros, and audit result were unchanged. No P1B builder/domain/bound/coefficient/objective, SCIP default, tolerance, or official schema changed.

No duplicate SCIP audit maps or `LinearModel` containers were replaced. The original SCIP structural audit still validates counts, duplicate/missing/extra names, domains, bounds, objective coefficients/sense/offset, constraint senses/RHS, and all sparse coefficients.

## Tests, build, and integrity

- Fresh external Release builds were configured against the installed SCIP 10.1.0 ARM64 SDK. The final build was `build/scip-release-no-cli-audit/`; complete configure/build logs and the initial corrected compile attempt are under `build/`. `-Wall -Wextra -Wpedantic -Werror` builds completed without compiler warnings.
- Final full CTest: **29/29 passed**. Explicit required tests also passed: rooted-flow (33), official verifier (9), native decode (5), native pipeline (11), P4.5 differential (3), native P1B parity (5 fixtures), and SCIP backend smoke. Native official input/serializer and tiny end-to-end verification are covered by CTest. Logs are in `regressions/`.
- Trace format, opt-in/disabled-by-default behavior, environment forwarding, incremental process-member sampling, and no-optimization build-only behavior have focused regression coverage. The profile test verifies no solution JSON is created and no `immediately_before_SCIPsolve` trace stage appears.
- `git diff --check` passed. Final source state, remotes, complete tracked/untracked source diff, trace implementation copies, profile traces, resource preflights, regression logs, and geometry recomputation are included in this evidence directory. No source was changed after the final CTest/profile runs.
- Historical source-state and manifest verification artifacts are preserved. The official input remained byte-identical after all runs.

## Assessment

The measured peak is **SCIP original-problem structural audit**, not graph construction or P1B model construction. Final build-only RSS is 937.859 MiB, 962.141 MiB below the 1,900 MiB target and 1,280.141 MiB below the 2,218 MiB guard. This establishes a useful margin for native model loading/audit only. It does **not** predict memory consumed by SCIP presolve or search. Since neither prior attempt proves whether optimization started and no optimization memory was measured here, this evidence does not justify claiming a full Tier-0 solve is safe or solved. Any future full solve needs separate explicit authorization and a distinct memory-risk decision.

No solver status, optimality result, candidate, or official verification result is claimed.
