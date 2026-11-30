# Presolve process forensic audit

## Scope and verification

This was a read-only audit. It did not rerun presolve or optimization. The previous evidence directory manifest was verified before reliance: 238 entries, zero mismatches, manifest SHA-256 `0896a6ed9e22d0b5835762bad68228183b300e953522275d8b48a` (live verification result; compare the manifest itself for the final recorded value).

Source identity:
- Input SHA-256: `1bfe30ac59bdc1079d9fa8237626c01b4022af8010916a2d14bb0b2bd5aeb9c8`
- Native model fingerprint: `c0df37e84e37a36e669784634eb4ef04ac10060b80118d4a17a2dbd40f609e1b`
- Final SCIP stage: `SCIP_STAGE_PRESOLVED`
- `SCIPpresolve` duration: 29.894615 s

## Chronological timeline

| Approx. elapsed | Evidence boundary | RSS / process fact |
|---:|---|---|
| 4.108 s | Native stage `immediately_before_SCIPpresolve` | Native PID 27620 current 981565440 B (936.094 MiB); 198,884 variables / 367,653 constraints |
| 4.108-34.003 s | Exactly one `SCIPpresolve` call | Presolve returned in final stage `SCIP_STAGE_PRESOLVED`; peak in-call sample 2,034,434,048 B (1,940.188 MiB) |
| 34.003 s | Native stage `immediately_after_SCIPpresolve_SCIP_STAGE_PRESOLVED` | Native PID 27620 current and high-water 2037022720 B (1942.656 MiB) |
| 34.427-34.514 s | Post-call/cleanup interval; no later named native stage | RSS rose from 2,069,808 KiB to exact whole-run peak 2,070,016 KiB |
| 34.536 s | Native stage `after_scip_cleanup` | Native PID 27620 current 1,867,218,944 B (1780.719 MiB); native high-water 2,123,104,256 B (2024.750 MiB) |
| 34.575 s | Native result serialization boundary | Current 1,434,353,664 B (1367.906 MiB) |
| 34.591 s | Native process exit | Current 1,434,370,048 B (1367.922 MiB) |

## Exact whole-run peak sample

The exact maximum watchdog sample was:

- Timestamp: Unix `1796078055.69723`, 2026-11-30 22:34:15.697230 UTC
- Elapsed: `34.513880` s
- Aggregate RSS: `2070016` KiB = `2119696384` B = **2021.500 MiB**
- Process count: `1`
- PID/PPID/RSS/CPU/command: `27620 / 27618 / 2070016 KiB / 33.99 s / scip_p1b_solver`

The only process contributing was the native `scip_p1b_solver` process. The PPID was the presolve-profile Python watchdog parent PID 27618. No Python parent was listed in the peak sample: only PID 27620 was a member of the process tree with positive RSS. There was no verifier or normalization child in this native-only presolve run.

## Peak boundary attribution

The last named native stage before the peak was `immediately_after_SCIPpresolve_SCIP_STAGE_PRESOLVED` at 34.002643 s. The exact peak at 34.513880 s occurred **after** that named stage and 21.733 ms before the next named native stage `after_scip_cleanup` at 34.535612 s. Therefore the peak falls in the post-return interval, plausibly while process cleanup/SCIP teardown was being entered or while implementation work immediately adjacent to teardown was occurring. The evidence does not place it inside a named `SCIPfree` stack frame or identify the allocation that moved the resident set.

The native trace's next state after SCIPfree is `after_scip_cleanup` at 34.536 s, where native task_info current resident RSS was 1,867,218,944 B. Thus observed current RSS decreased by **169,803,776 B = 161.937 MiB** between the peak and named post-cleanup state (2,119,696,384 B to 1,867,218,944 B). The native high-water remained 2,123,104,256 B because `ru_maxrss` is historical and not a current-RSS release measurement.

## Memory delta across the call

- Immediately before call: native current `981565440` B = 936.094 MiB
- Immediately after call: native current `2037022720` B = 1942.656 MiB
- RSS delta observed at call return: `1055457280` B = **1006.562500 MiB**
- Exact whole-run peak minus immediate-post-call RSS: `82673664` B = 78.844 MiB
- Call peak sampled RSS minus pre-call baseline: 1,052,868,608 B = 1,004.094 MiB

The immediate state grew substantially during `SCIPpresolve`; however, this is only current-RSS attribution at named boundaries, not proof that every added byte was uniquely allocated by presolve or remains part of live presolved model data.

## Retention and release after return

The evidence supports only these conclusions:

1. Presolve had not completed before the return and still at stage `PRESOLVED`; it did not enter `SCIP_STAGE_SOLVING`.
2. At the return boundary, native current RSS was 1,942.656 MiB.
3. The process was sampled still higher afterward, reaching 2,021.500 MiB at 34.513880 s, before the after-cleanup trace.
4. After cleanup, native current RSS was 1,780.719 MiB, 161.937 MiB below the whole-run peak. It was 1,367.922 MiB at process exit.
5. The native process released at least 169.803 MiB of current RSS relative to the peak by the named cleanup boundary. The watchdog shows an additional drop to 1,365.656 MiB in the last pre-exit sample and 1,367.922 MiB current task_info at process exit.

It is possible that post-call peak growth continued through cleanup entry, but the trace and 50 ms samples cannot separate presolve-transformed-problem retention from transient teardown allocations. No allocation stack traces, heap/retained-size counters, or malloc instrumentation are present.

## Accounting versus causality

The process-tree values are summed `ps` resident-set observations from one native PID at this run stage. They are not exact instantaneous high-water marks and can include shared mapped pages if multiple processes coexist. Here, no co-process is visible in the peak sample, so shared-page double counting between the solver and children is not present at that exact sample.

The strongest supported conclusion is: `SCIPpresolve` raised native/process RSS to about 1.940-1.942 GiB at return, and a later small post-call rise reached a 2.0215 GiB whole-run peak; cleanup then reduced observed current RSS to 1.7807 GiB and later to about 1.368 GiB at process exit. The exact allocator object or SCIP structure responsible for the peak and the exact fraction retained in live presolve state are unproven.
