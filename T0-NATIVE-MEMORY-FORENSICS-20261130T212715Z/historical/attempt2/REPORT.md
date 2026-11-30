# Tier-0 memory lifecycle diagnosis and single retry

**Outcome: `MEMORY_LIMIT`.** The Python lifecycle correction passed the full regression suite and the one permitted memory-optimized retry was executed under the existing watchdog. Its sampled peak was lower than the first attempt but still exceeded the unchanged cap. No third attempt was made; no solver result, candidate, or verifier outcome was produced.

## Identity and preserved evidence

- Repository: `AmirHPartovi/cgshop2027`; branch `main`; HEAD `f28167a673f33a9b168ed24a37a8d4680bec709b`.
- The current official input remains byte-identical: 3,004 bytes, SHA-256 `1bfe30ac59bdc1079d9fa8237626c01b4022af8010916a2d14bb0b2bd5aeb9c8`. Pre- and post-retry hashes match.
- Official and native geometry preflight agreed on UID and target/offset sets. Structure: robots `1`, target cells M `9,468`, useful-center vertices N `13,356`, movement arcs A `52,938`, cutter offsets P `13`; grid `Nx=84`, `Ny=159`, diameter D `241`, upper bound U `2,281,788`. The 13 cutter offsets (relative to cutter center) are `(-2,0), (-1,-1), (-1,0), (-1,1), (0,-2), (0,-1), (0,0), (0,1), (0,2), (1,-1), (1,0), (1,1), (2,0)`. This current-checkout Python parse is recorded in `geometry-recheck.json`; native graph geometry and set-equality evidence are in the first attempt's manifest-verified preflight artifacts.
- The first attempt directory (`T0-ICS39603-GI-SCIP-20261130T205028Z`) was treated as immutable. Its `SHA256SUMS.txt` was fully checked successfully before this report; the verification output is `first-attempt-manifest-check.log`.
- Current source changes are limited to `scripts/native_rooted_flow_pipeline.py` and `tests/test_native_pipeline.py`. No native C++ source, formulation, solver settings, global configuration, or official input changed. Existing unrelated untracked blocked-audit evidence under `build/maintenance-audit/` was left untouched. No commit or push was made.

## First-attempt evidence and source audit

The first run's recorded result was `MEMORY_LIMIT`: 9.980104 s, 140 RSS samples, peak 2,465,923,072 bytes = 2,351.6875 MiB, against a 2,218 MiB floor-rounded cap. The exact integer arithmetic is `2,465,923,072 / 1,048,576 = 2,351.6875 MiB`. The metric is sampled aggregate process-tree RSS accumulated from `ps`; it is not unique physical memory or an instantaneous high-water mark.

The partial work directory contains only `original-official-input.json` (3,004 bytes); pipeline stdout/stderr are empty. No stage table, raw solver result/logs, normalization, handoff, decoder output, staged solution, verifier result, publication, or final run document was persisted. The evidence therefore proves only that the input copy occurred. It does **not** prove that Python reference-model construction completed, that the native child or SCIP optimization started, or that an incumbent existed.

The audit confirmed the redundant lifetime: `build_python_instance_context` used to construct and return a `UnitGraph`, but the coordinator did not use it; `build_general_integer` independently constructs its own graph (`tools/rooted_flow/builder.py`). The native solver independently constructs its native graph and P1B model before handing that model to `ScipBackend`. The coordinator also built the complete Python reference `LinearModel` before starting native SCIP, so that graph/model memory overlapped native model loading/solve. See `source-audit.md` and the preserved `source.patch`.

## Changes and behavior retained

1. Removed only the unused Python graph construction/return from `build_python_instance_context`; official parsing, source-byte hashing, rooted-instance construction, and geometry semantics are unchanged.
2. The coordinator now runs native SCIP first, writes raw stdout/stderr and the parsed raw result to the existing artifacts, checks successful exit and complete raw assignments, and only then constructs the unchanged Python General-Integer reference model for the mandatory `normalize_assignment` call.
3. The accepted handoff is persisted and hashed before releasing the reference model, normalized result, raw assignment, and handoff dictionary ahead of native decoding. Captured solve/decode/publication buffers and derived error strings are also released on successful stages. No forced garbage collection was added.
4. Tests enforce solve-before-reference-model order and one graph construction; the tiny end-to-end fixture checks accepted normalization, unchanged handoff contents/provenance, decode, staged/final digest identity, both official-verifier results, no-overwrite publication, and failure/timeout artifact behavior.

The source changes do not alter any mathematical variable, domain, coefficient, bound, constraint, objective, normalization tolerance, solver setting, or official input/output contract.

## Regression and isolated profile

- Final full CTest: **29/29 passed** after the final lifecycle edits. This includes rooted-flow, official verification, native decode, native P4.4 pipeline, and P4.5 differential cases (CTest cases 6, 7, and 27–29).
- The existing fresh Release executable was reused; C++ sources were unchanged. It is Mach-O arm64 and links `@rpath/libscip.10.1.0.dylib` (compatibility/current version 10.1.0), with existing evidence for resolved SDK dependencies.
- The isolated exact-input profile built only the Python General-Integer reference model; no native SCIP process was run. It completed in 6.086 s under the RSS supervisor (83 samples, 0.05 s cadence), whose peak sampled process-tree RSS was 901,349,376 bytes = 859.59375 MiB. Model build took 2.31085 s; `process_peak_rss_bytes` at model-built was 482,639,872 bytes = 460.28125 MiB. The optional profile fingerprint took 3.26088 s and reported 903,626,752 bytes = 861.765625 MiB process high-water; this includes fingerprint work and is not the production normalization-stage footprint.
- Profile identity/fingerprint: UID `ics39603_9468_1l5`, SHA as above, `A5-03-P1B-v1`, `general_integer`, fingerprint `8fa286113c7e1e0e8e838d16053d19a1a761bb02f88d185c6ca79f3343fbc9fa`. Dimensions: 198,884 variables (79,650 binary, 66,296 continuous, 52,938 general-integer), 367,653 constraints, 1,223,372 nonzeros. This diagnostic is not a solve or an optimality result.

## Guard and retry result

Immediately before the retry: macOS 27.2.1, arm64, physical memory 17,179,869,184 bytes, available memory 6,852,935,680 bytes (6,535.46875 MiB by the recorded `vm_stat` free + inactive + speculative + purgeable page calculation), memory pressure reported 79% free. The unchanged cap calculation was:

```text
min(8,589,934,592; 5,139,701,760; 2,326,450,176) bytes
= 2,326,450,176 bytes
= 2,218.67578125 MiB; floor for supervisor = 2,218 MiB
```

A successful monitored process-tree RSS probe preceded launch (4 samples, nonzero peak). The existing supervisor samples at 0.05 s and terminates the complete process group on a breached limit. The only retry used the exact requested instance, General-Integer P1B, SCIP 10.1.0, one thread, time limit 240 s, native timeout 270 s, verifier timeout 60 s, outer timeout 420 s, and `--verify`.

| Metric | First attempt | Memory-optimized attempt |
|---|---:|---:|
| Peak sampled process-tree RSS | 2,465,923,072 bytes (2,351.6875 MiB) | 2,356,264,960 bytes (2,247.109375 MiB) |
| Memory cap | 2,218 MiB | 2,218 MiB |
| Time to termination/completion | 9.980 s | 33.343 s |
| RSS samples (0.05 s cadence) | 140 | 453 |
| Last proven pipeline artifact/stage | Original-input copy only | Original-input copy only |
| SCIP status | No result materialized | No result materialized |
| Official verification | Not reached | Not reached |
| Classification | `MEMORY_LIMIT` | `MEMORY_LIMIT` |

The retry exceeded the supervisor’s effective 2,218 MiB threshold (2,325,741,568 bytes) by 30,523,392 bytes = 29.109375 MiB. The exact formula cap before the required MiB floor was 2,326,450,176 bytes (2,218.67578125 MiB). The observed sampled peak was lower by 109,658,112 bytes = 104.578125 MiB (4.45%) than the first attempt. This is a measured cross-run difference, not an isolated causal estimate; the retry still failed the unchanged guard. Its work directory again contains only the copied original input; captured outer stdout/stderr are empty, and there is no stage table or native result. Do not infer native model loading or SCIP optimization from elapsed time alone.

**Final assessment:** the lifecycle defect is corrected and regression-tested, and the isolated profile confirms the Python model is a substantial object that is now absent during the native solve stage. The single allowed retry nevertheless hit the memory watchdog. Stop here as required: no further Tier-0 run, no exactness/feasibility claim, and no solver or verifier status beyond `MEMORY_LIMIT`.
