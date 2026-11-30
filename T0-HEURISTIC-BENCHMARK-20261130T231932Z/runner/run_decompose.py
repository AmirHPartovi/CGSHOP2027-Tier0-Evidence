#!/usr/bin/env python3
import csv
import hashlib
import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

REPO = Path("/Users/amirpartovi/Desktop/Codes/cgshop2027")
EV = Path("/Users/amirpartovi/Desktop/CGSHOP2027-Tier0-Evidence/T0-HEURISTIC-BENCHMARK-20261130T231932Z")
SOLVER = EV / "build/release/bin/solver"
INSTANCE = REPO / "data/instances/ics39603_9468_1l5.instance.json"
EXPECTED_SHA = "1bfe30ac59bdc1079d9fa8237626c01b4022af8010916a2d14bb0b2bd5aeb9c8"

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
    result = {"timestamp_utc": utc_now(), "label": label}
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


def peak_sample_info(sample_path):
    rows = []
    if not sample_path.exists():
        return None
    with sample_path.open("r", encoding="utf-8") as f:
        for line in f:
            if line.strip():
                rows.append(json.loads(line))
    if not rows:
        return None
    peak = max(rows, key=lambda r: r["aggregate_rss_kib"])
    owners = sorted(peak.get("processes", []), key=lambda p: p["rss_kib"], reverse=True)
    return {
        "timestamp_unix": peak["timestamp_unix"],
        "elapsed_seconds": peak["elapsed_seconds"],
        "aggregate_rss_kib": peak["aggregate_rss_kib"],
        "process_count": peak["process_count"],
        "owner_processes": owners[:10],
    }


if sha256(INSTANCE) != EXPECTED_SHA:
    raise SystemExit("input SHA-256 mismatch")

before = memory_pressure_snapshot("decompose_before")
out = EV / "results/solutions/decompose.solution.json"
sample = EV / "results/logs/decompose.rss.jsonl"
command = [
    str(SOLVER), "-i", str(INSTANCE), "-o", str(out),
    "--mode", "decompose",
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
(EV / "runner/decompose.command.json").write_text(json.dumps({
    "algorithm": "decompose",
    "argv": command,
    "text": text_command(command),
}, indent=2) + "\n")

started_wall = utc_now()
code, stdout, stderr, limit_error, metrics = run_bounded_process_with_metrics(
    command, 31536000, 2147483647, sample
)
ended_wall = utc_now()
(EV / "results/logs/decompose.stdout.txt").write_text(stdout)
(EV / "results/logs/decompose.stderr.txt").write_text(stderr)
after = memory_pressure_snapshot("decompose_after")
peak = peak_sample_info(sample)

config_path = Path(str(out) + ".config.json")
result_path = Path(str(out) + ".result.json")
if config_path.exists():
    (EV / "results/solver-reports/decompose.config.json").write_bytes(config_path.read_bytes())
if result_path.exists():
    (EV / "results/solver-reports/decompose.result.json").write_bytes(result_path.read_bytes())

solution = json.loads(out.read_text()) if out.exists() else None
meta = solution.get("meta", {}) if isinstance(solution, dict) else {}
result_report = json.loads(result_path.read_text()) if result_path.exists() else {}

official_code = None
official_stdout = ""
official_stderr = ""
official_metrics = None
official_limit = None
if solution is not None:
    official_sample = EV / "results/logs/decompose.official-validation.rss.jsonl"
    official_command = [
        str(REPO / ".venv/bin/python"), "-B",
        str(REPO / "scripts/validate.py"),
        str(INSTANCE), str(out),
    ]
    (EV / "runner/decompose.official-validation.command.json").write_text(
        json.dumps({"argv": official_command, "text": text_command(official_command)}, indent=2) + "\n"
    )
    official_code, official_stdout, official_stderr, official_limit, official_metrics = (
        run_bounded_process_with_metrics(
            official_command, 31536000, 2147483647, official_sample
        )
    )
    (EV / "results/official-validation/decompose.official-validation.stdout.txt").write_text(official_stdout)
    (EV / "results/official-validation/decompose.official-validation.stderr.txt").write_text(official_stderr)
    (EV / "results/official-validation/decompose.official-validation.json").write_text(json.dumps({
        "algorithm": "decompose",
        "command": text_command(official_command),
        "argv": official_command,
        "exit_code": official_code,
        "limit_error": official_limit,
        "peak_sample": peak_sample_info(official_sample),
        **official_metrics,
    }, indent=2) + "\n")
    (EV / "results/solutions/decompose.solution.sha256.txt").write_text(sha256(out) + "\n")

makespan_value = makespan(solution) if solution is not None else None
lengths = [tour_length(t) for t in solution["tours"]] if solution is not None else None
row = {
    "algorithm": "decompose",
    "requested_algorithm": meta.get("requested_algorithm", "decompose"),
    "algorithm_implementation": meta.get("algorithm_implementation",
                                         result_report.get("algorithm_implementation")),
    "candidate_source": meta.get("candidate_source",
                                 result_report.get("candidate_source")),
    "official_validation": "PASS" if official_code == 0 and official_limit is None else "FAIL",
    "makespan": makespan_value,
    "total_route_length": sum(lengths) if lengths is not None else None,
    "tour_vertices": sum(len(t["x"]) for t in solution["tours"]) if solution is not None else None,
    "route_length_per_cutter": {str(i): v for i, v in enumerate(lengths)} if lengths is not None else None,
    "relative_excess_vs_best_heuristic_percent": None,
    "solver_wall_seconds": metrics["wall_seconds"],
    "solver_cpu_seconds": metrics["child_process_tree_cpu_seconds"],
    "solver_peak_rss_mib": (
        metrics["peak_process_tree_rss_bytes"] / 1024 / 1024
        if metrics["peak_process_tree_rss_bytes"] is not None else None
    ),
    "rss_sample_count": metrics["process_tree_rss_sample_count"],
    "process_count_peak": peak["process_count"] if peak else None,
    "peak_rss_processes": peak["owner_processes"] if peak else None,
    "official_validation_seconds": official_metrics["wall_seconds"] if official_metrics else None,
    "official_validation_peak_rss_mib": (
        official_metrics["peak_process_tree_rss_bytes"] / 1024 / 1024
        if official_metrics and official_metrics["peak_process_tree_rss_bytes"] is not None else None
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
    "optimality_proved": False,
    "certified_optimum": None,
    "validated_lower_bound": None,
    "global_optimality_gap": None,
    "uid_match": solution.get("instance_uid") == "ics39603_9468_1l5" if solution else None,
    "solution_sha256": sha256(out) if out.exists() else None,
    "solution_path": str(out) if out.exists() else None,
    "start_timestamp_utc": started_wall,
    "end_timestamp_utc": ended_wall,
    "exit_code": code,
    "limit_error": limit_error,
    "peak_sample": peak,
    "process_tree_resource_metrics": metrics,
    "official_validation_resource_metrics": official_metrics,
}

existing = json.loads((EV / "results.json").read_text())
existing["rows"].append(row)
existing["algorithms"].append("decompose")
memory_path = EV / "memory-pressure-snapshots.json"
memory = json.loads(memory_path.read_text()) if memory_path.exists() else []
memory.extend([before, after])
memory_path.write_text(json.dumps(memory, indent=2) + "\n")

valid = [r for r in existing["rows"] if r["official_validation"] == "PASS" and r["makespan"] is not None]
if valid:
    best = min(r["makespan"] for r in valid)
    for r in existing["rows"]:
        if r["makespan"] is not None:
            r["relative_excess_vs_best_heuristic_percent"] = 100.0 * (r["makespan"] - best) / best
(EV / "results.json").write_text(json.dumps(existing, indent=2) + "\n")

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
    writer.writerows(existing["rows"])

with (EV / "quality-ranking.csv").open("w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow(["rank","algorithm","makespan","relative_excess_vs_best_heuristic_percent","official_validation"])
    for rank, r in enumerate(sorted(valid, key=lambda x: x["makespan"]), 1):
        writer.writerow([rank,r["algorithm"],r["makespan"],r["relative_excess_vs_best_heuristic_percent"],r["official_validation"]])

with (EV / "runtime-ranking.csv").open("w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow(["rank","algorithm","solver_wall_seconds"])
    measured = [r for r in existing["rows"] if r["solver_wall_seconds"] is not None]
    for rank, r in enumerate(sorted(measured, key=lambda x: x["solver_wall_seconds"]), 1):
        writer.writerow([rank,r["algorithm"],r["solver_wall_seconds"]])

with (EV / "memory-ranking.csv").open("w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow(["rank","algorithm","solver_peak_rss_mib","rss_sample_count"])
    measured = [r for r in existing["rows"] if r["solver_peak_rss_mib"] is not None]
    for rank, r in enumerate(sorted(measured, key=lambda x: x["solver_peak_rss_mib"]), 1):
        writer.writerow([rank,r["algorithm"],r["solver_peak_rss_mib"],r["rss_sample_count"]])

if valid:
    best_row = min(valid, key=lambda x: x["makespan"])
    best_text = f"- Best heuristic makespan: **{best_row['makespan']}** ({best_row['algorithm']})"
else:
    best_text = "- Best heuristic makespan: unavailable"
(EV / "summary.md").write_text(
    "# T0 Heuristic Benchmark Summary\n\n"
    "- Input: `ics39603_9468_1l5`\n"
    "- Input SHA-256: `1bfe30ac59bdc1079d9fa8237626c01b4022af8010916a2d14bb0b2bd5aeb9c8`\n"
    "- Coverage anchors: **9468**\n"
    "- Requested runs: **15**\n"
    f"- Completed runs: **{sum(r['exit_code'] is not None for r in existing['rows'])}**\n"
    f"- Officially valid solutions: **{len(valid)}**\n"
    "- Proven optimum: **false**\n"
    f"{best_text}\n"
)
