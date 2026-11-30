#!/usr/bin/env python3
import csv
import hashlib
import json
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

REPO = Path("/Users/amirpartovi/Desktop/Codes/cgshop2027")
EV = Path("/Users/amirpartovi/Desktop/CGSHOP2027-Tier0-Evidence/T0-HEURISTIC-BENCHMARK-20261130T231932Z")
SOLVER = EV / "build/release/bin/solver"
INSTANCE = REPO / "data/instances/ics39603_9468_1l5.instance.json"
EXPECTED_SHA = "1bfe30ac59bdc1079d9fa8237626c01b4022af8010916a2d14bb0b2bd5aeb9c8"
EXPECTED_UID = "ics39603_9468_1l5"

ALGORITHMS = [
    "strip", "partition", "anchor-cover", "balanced-greedy",
    "boustrophedon", "stc", "tsp-cov", "frederickson", "mstc",
    "region-partition", "connected-growth", "local", "lns",
    "hybrid",
]

sys.path.insert(0, str(REPO / "scripts"))
from benchmark import run_bounded_process_with_metrics
from solution_metrics import makespan, tour_length


def utc_now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


def sha256(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def text_command(command):
    return " ".join(json.dumps(str(x)) if " " in str(x) else str(x) for x in command)


def memory_pressure_snapshot(label):
    result = {
        "timestamp_utc": utc_now(),
        "label": label,
    }
    for name, args in (
        ("memory_pressure", ["memory_pressure"]),
        ("vm_stat", ["vm_stat"]),
        ("sysctl_memsize", ["sysctl", "-n", "hw.memsize"]),
        ("sysctl_cpu", ["sysctl", "-n", "hw.logicalcpu"]),
    ):
        p = subprocess.run(args, text=True, capture_output=True)
        result[name] = p.stdout.strip() if p.returncode == 0 else p.stderr.strip()
        result[name + "_exit_code"] = p.returncode
    return result


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def peak_sample_info(sample_path):
    if not sample_path.exists():
        return None
    rows = []
    with sample_path.open("r", encoding="utf-8") as f:
        for line in f:
            if line.strip():
                rows.append(json.loads(line))
    if not rows:
        return None
    peak = max(rows, key=lambda r: r["aggregate_rss_kib"])
    owners = sorted(
        peak.get("processes", []),
        key=lambda p: p["rss_kib"],
        reverse=True,
    )
    return {
        "timestamp_unix": peak["timestamp_unix"],
        "elapsed_seconds": peak["elapsed_seconds"],
        "aggregate_rss_kib": peak["aggregate_rss_kib"],
        "process_count": peak["process_count"],
        "owner_processes": owners[:10],
    }


if sha256(INSTANCE) != EXPECTED_SHA:
    raise SystemExit("input SHA-256 mismatch")

effective = {
    "random_seed": 2027,
    "threads_per_solver": 1,
    "benchmark_jobs": 1,
    "per_instance_timeout_seconds": 31536000,
    "per_algorithm_timeout_seconds": 31536000,
    "global_run_deadline_seconds": None,
    "memory_limit_mib": 2147483647,
    "lns_iterations": 100000,
    "lns_max_anchors": 20000,
    "lns_max_move_anchors": 16,
    "tsp_max_anchors": 20000,
    "two_opt_passes": 12,
    "heuristic_portfolio": ["frederickson", "mstc"],
    "exact_solving_policy": "disabled",
    "exact_solver_max_candidates": 0,
    "difficulty_tier_filter": ["all"],
}
(EV / "experiment-effective-config.json").write_text(json.dumps(effective, indent=2) + "\n")

memory_events = [memory_pressure_snapshot("baseline")]
rows = []


def run_native_validation():
    logdir = EV / "results/logs"
    command = [str(SOLVER), "--validate-instance", "-i", str(INSTANCE)]
    code, stdout, stderr, limit_error, metrics = run_bounded_process_with_metrics(
        command, 31536000, 2147483647,
        logdir / "native-instance-validation.rss.jsonl",
    )
    (EV / "logs/native-instance-validation.stdout.txt").write_text(stdout)
    (EV / "logs/native-instance-validation.stderr.txt").write_text(stderr)
    report = {
        "command": text_command(command),
        "argv": command,
        "exit_code": code,
        "limit_error": limit_error,
        **metrics,
    }
    (EV / "environment/native-instance-validation.json").write_text(json.dumps(report, indent=2) + "\n")
    if code != 0 or limit_error:
        raise SystemExit("native instance validation failed")


run_native_validation()

for index, algorithm in enumerate(ALGORITHMS, 1):
    name = algorithm
    before = memory_pressure_snapshot(f"{name}_before")
    memory_events.append(before)
    out = EV / "results/solutions" / f"{name}.solution.json"
    sample = EV / "results/logs" / f"{name}.rss.jsonl"
    stdout_path = EV / "results/logs" / f"{name}.stdout.txt"
    stderr_path = EV / "results/logs" / f"{name}.stderr.txt"

    command = [
        str(SOLVER), "-i", str(INSTANCE), "-o", str(out),
        "--mode", "heuristic",
        "--algorithm", algorithm,
        "--instance-timeout", "31536000",
        "--algorithm-timeout", "31536000",
        "--kont-timeout", "31536000",
        "--threads-per-solver", "1",
        "--benchmark-jobs", "1",
        "--memory-limit-mib", "2147483647",
        "--seed", "2027",
        "--lns-iterations", "100000",
        "--lns-max-anchors", "20000",
        "--lns-max-move-anchors", "16",
        "--tsp-max-anchors", "20000",
        "--two-opt-passes", "12",
        "--exact-policy", "disabled",
        "--exact-max-candidates", "0",
        "--portfolio", "frederickson,mstc",
        "--tier", "all",
        "--repetitions", "1",
        "--output-dir", str(EV / "results"),
        "--log-level", "info",
        "--no-overwrite",
        "--no-official",
    ]
    (EV / "runner" / f"{name}.command.json").write_text(json.dumps({
        "algorithm": name,
        "argv": command,
        "text": text_command(command),
    }, indent=2) + "\n")

    started_wall = utc_now()
    code, stdout, stderr, limit_error, metrics = run_bounded_process_with_metrics(
        command, 31536000, 2147483647, sample
    )
    ended_wall = utc_now()
    stdout_path.write_text(stdout)
    stderr_path.write_text(stderr)
    after = memory_pressure_snapshot(f"{name}_after")
    memory_events.append(after)

    if sample.exists():
        peak_info = peak_sample_info(sample)
    else:
        peak_info = None

    config_path = Path(str(out) + ".config.json")
    result_path = Path(str(out) + ".result.json")
    solution = None
    if out.exists():
        solution = read_json(out)
        (EV / "results/solutions" / f"{name}.solution.sha256.txt").write_text(
            sha256(out) + "\n"
        )
    if config_path.exists():
        (EV / "results/solver-reports" / f"{name}.config.json").write_bytes(config_path.read_bytes())
    if result_path.exists():
        (EV / "results/solver-reports" / f"{name}.result.json").write_bytes(result_path.read_bytes())

    meta = solution.get("meta", {}) if isinstance(solution, dict) else {}
    result_report = read_json(result_path) if result_path.exists() else {}
    official_code = None
    official_stdout = ""
    official_stderr = ""
    official_metrics = None
    official_limit = None
    if solution is not None:
        official_sample = EV / "results/logs" / f"{name}.official-validation.rss.jsonl"
        official_command = [
            str(REPO / ".venv/bin/python"), "-B",
            str(REPO / "scripts/validate.py"),
            str(INSTANCE), str(out),
        ]
        (EV / "runner" / f"{name}.official-validation.command.json").write_text(
            json.dumps({"argv": official_command, "text": text_command(official_command)}, indent=2) + "\n"
        )
        official_code, official_stdout, official_stderr, official_limit, official_metrics = (
            run_bounded_process_with_metrics(
                official_command, 31536000, 2147483647, official_sample
            )
        )
        (EV / "results/official-validation" / f"{name}.official-validation.stdout.txt").write_text(official_stdout)
        (EV / "results/official-validation" / f"{name}.official-validation.stderr.txt").write_text(official_stderr)
        (EV / "results/official-validation" / f"{name}.official-validation.json").write_text(json.dumps({
            "algorithm": name,
            "command": text_command(official_command),
            "argv": official_command,
            "exit_code": official_code,
            "limit_error": official_limit,
            "peak_sample": peak_sample_info(official_sample),
            **official_metrics,
        }, indent=2) + "\n")

    makespan_value = None
    total_route_length = None
    tour_vertices = None
    route_length_per_cutter = None
    uid_ok = None
    if solution is not None:
        uid_ok = solution.get("instance_uid") == EXPECTED_UID
        try:
            makespan_value = makespan(solution)
            routes = solution["tours"]
            lengths = [tour_length(t) for t in routes]
            total_route_length = sum(lengths)
            tour_vertices = sum(len(t["x"]) for t in routes)
            route_length_per_cutter = {str(i): v for i, v in enumerate(lengths)}
        except Exception as error:
            meta["independent_metric_error"] = str(error)

    official_validation = "PASS" if official_code == 0 and official_limit is None else (
        "FAIL" if solution is not None else "NOT_RUN"
    )
    row = {
        "algorithm": name,
        "requested_algorithm": meta.get("requested_algorithm", name),
        "algorithm_implementation": meta.get("algorithm_implementation",
                                             result_report.get("algorithm_implementation")),
        "candidate_source": meta.get("candidate_source",
                                     result_report.get("candidate_source")),
        "official_validation": official_validation,
        "makespan": makespan_value,
        "total_route_length": total_route_length,
        "tour_vertices": tour_vertices,
        "route_length_per_cutter": route_length_per_cutter,
        "relative_excess_vs_best_heuristic_percent": None,
        "solver_wall_seconds": metrics["wall_seconds"],
        "solver_cpu_seconds": metrics["child_process_tree_cpu_seconds"],
        "solver_peak_rss_mib": (
            metrics["peak_process_tree_rss_bytes"] / 1024 / 1024
            if metrics["peak_process_tree_rss_bytes"] is not None else None
        ),
        "rss_sample_count": metrics["process_tree_rss_sample_count"],
        "process_count_peak": peak_info["process_count"] if peak_info else None,
        "peak_rss_processes": peak_info["owner_processes"] if peak_info else None,
        "official_validation_seconds": (
            official_metrics["wall_seconds"] if official_metrics else None
        ),
        "official_validation_peak_rss_mib": (
            official_metrics["peak_process_tree_rss_bytes"] / 1024 / 1024
            if official_metrics and official_metrics["peak_process_tree_rss_bytes"] is not None
            else None
        ),
        "official_validation_exit_code": official_code,
        "termination_reason": meta.get("termination_reason",
                                       result_report.get("termination_reason",
                                                         metrics["termination_reason"])),
        "fallback_algorithm": meta.get("fallback_algorithm"),
        "fallback_reason": meta.get("fallback_reason"),
        "execution_status": meta.get("execution_status",
                                     result_report.get("solver_completion_status")),
        "lns_iterations_completed": meta.get("lns_iterations_completed"),
        "lns_moves_accepted": meta.get("lns_moves_accepted"),
        "lns_candidates_evaluated": meta.get("lns_candidates_evaluated"),
        "lns_infeasible_candidates": meta.get("lns_infeasible_candidates"),
        "lns_termination_reason": meta.get("lns_termination_reason"),
        "lns_improved": meta.get("lns_improved"),
        "internal_validation_status": result_report.get("internal_validation_status"),
        "optimality_proved": meta.get("optimality_proved",
                                      result_report.get("optimality_proved")),
        "uid_match": uid_ok,
        "solution_sha256": sha256(out) if out.exists() else None,
        "solution_path": str(out) if out.exists() else None,
        "start_timestamp_utc": started_wall,
        "end_timestamp_utc": ended_wall,
        "exit_code": code,
        "limit_error": limit_error,
        "peak_sample": peak_info,
        "process_tree_resource_metrics": metrics,
        "official_validation_resource_metrics": official_metrics,
    }
    rows.append(row)

(EV / "memory-pressure-snapshots.json").write_text(json.dumps(memory_events, indent=2) + "\n")

valid = [r for r in rows if r["official_validation"] == "PASS" and r["makespan"] is not None]
if valid:
    best = min(r["makespan"] for r in valid)
    for r in rows:
        if r["makespan"] is not None:
            r["relative_excess_vs_best_heuristic_percent"] = (
                100.0 * (r["makespan"] - best) / best
            )

for r in rows:
    r["optimality_proved"] = False
    r["certified_optimum"] = None
    r["validated_lower_bound"] = None
    r["global_optimality_gap"] = None

(EV / "results.json").write_text(json.dumps({
    "experiment": "T0-HEURISTIC-BENCHMARK-01",
    "input_uid": EXPECTED_UID,
    "input_sha256": EXPECTED_SHA,
    "coverage_anchors": 9468,
    "algorithms": ALGORITHMS,
    "excluded_methods": {
        "ilp": "vertical-column surrogate optimization, not original closed-tour makespan",
        "ip-kont": "exact original-objective implementation unavailable",
    },
    "optimality_proved": False,
    "certified_optimum": None,
    "validated_lower_bound": None,
    "global_optimality_gap": None,
    "rows": rows,
}, indent=2) + "\n")

fields = [
    "algorithm","requested_algorithm","algorithm_implementation","candidate_source",
    "official_validation","makespan","relative_excess_vs_best_heuristic_percent",
    "solver_wall_seconds","solver_cpu_seconds","solver_peak_rss_mib","rss_sample_count",
    "official_validation_seconds","official_validation_peak_rss_mib",
    "termination_reason","fallback_reason","solution_path",
]
with (EV / "results.csv").open("w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
    writer.writeheader()
    writer.writerows(rows)

with (EV / "quality-ranking.csv").open("w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow(["rank","algorithm","makespan","relative_excess_vs_best_heuristic_percent","official_validation"])
    for rank, r in enumerate(sorted(valid, key=lambda x: x["makespan"]), 1):
        writer.writerow([rank,r["algorithm"],r["makespan"],r["relative_excess_vs_best_heuristic_percent"],r["official_validation"]])

with (EV / "runtime-ranking.csv").open("w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow(["rank","algorithm","solver_wall_seconds"])
    measured = [r for r in rows if r["solver_wall_seconds"] is not None]
    for rank, r in enumerate(sorted(measured, key=lambda x: x["solver_wall_seconds"]), 1):
        writer.writerow([rank,r["algorithm"],r["solver_wall_seconds"]])

with (EV / "memory-ranking.csv").open("w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow(["rank","algorithm","solver_peak_rss_mib","rss_sample_count"])
    measured = [r for r in rows if r["solver_peak_rss_mib"] is not None]
    for rank, r in enumerate(sorted(measured, key=lambda x: x["solver_peak_rss_mib"]), 1):
        writer.writerow([rank,r["algorithm"],r["solver_peak_rss_mib"],r["rss_sample_count"]])

if valid:
    best_row = min(valid, key=lambda x: x["makespan"])
else:
    best_row = None

summary_lines = [
    "# T0 Heuristic Benchmark Summary",
    "",
    f"- Input: `{EXPECTED_UID}`",
    f"- Input SHA-256: `{EXPECTED_SHA}`",
    f"- Coverage anchors: **9468**",
    f"- Requested runs: **15**",
    f"- Completed runs: **{sum(r['exit_code'] is not None for r in rows)}**",
    f"- Officially valid solutions: **{len(valid)}**",
    f"- Proven optimum: **false**",
]
if best_row:
    summary_lines += [
        f"- Best heuristic makespan: **{best_row['makespan']}** ({best_row['algorithm']})",
    ]
(EV / "summary.md").write_text("\n".join(summary_lines) + "\n")

equiv = [
    "# Algorithm Equivalence Analysis",
    "",
    "- `local`, `lns`, and `hybrid` use `single_cutter` termination in the shared LNS routine.",
    "- `lns` initializes from Frederickson, but the one-cutter LNS phase cannot relocate anchors.",
    "- `hybrid` compares its constructive portfolio and then cannot execute multi-cutter relocation.",
    "- `decompose` does not enter optional LNS for one cutter.",
    "- `stc` and `mstc` reduce to spanning-tree walking constructions for one cutter.",
    "- `region-partition` reduces to a boustrophedon route for one cutter.",
    "- `boustrophedon`, `stc`, `mstc`, and `region-partition` may share exact routes only if their construction metadata/routes coincide; route hashes and makespans below determine this.",
]
(EV / "algorithm-equivalence-analysis.md").write_text("\n".join(equiv) + "\n")
