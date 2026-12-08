"""Run Assignment 3 timings and create CSV/SVG result files."""

import argparse
import csv
import json
import math
import random
import statistics
import subprocess
import sys
import time
from pathlib import Path

from sorts import quicksort_basic, quicksort_improved


HERE = Path(__file__).resolve().parent
SIZES = [1_000 * (2**power) for power in range(7)]
INPUT_TYPES = ("random", "sorted", "duplicates")
CUTOFFS = (1, 4, 8, 16, 32, 64)


def make_values(input_type, size, seed):
    generator = random.Random(seed)
    if input_type == "sorted":
        return list(range(size))
    if input_type == "duplicates":
        return [generator.randrange(10) for _ in range(size)]
    return [generator.randrange(size * 10) for _ in range(size)]


def run_worker(algorithm, input_type, size, data_seed, pivot_seed, cutoff):
    values = make_values(input_type, size, data_seed)
    random.seed(pivot_seed)
    started = time.perf_counter()
    try:
        if algorithm == "basic":
            quicksort_basic(values)
        elif algorithm == "improved":
            quicksort_improved(values, cutoff=cutoff)
        elif algorithm == "sorted":
            values = sorted(values)
        else:
            raise ValueError(f"unknown algorithm: {algorithm}")
        status = "ok"
    except RecursionError:
        status = "RecursionError"
    elapsed = time.perf_counter() - started
    print(json.dumps({"status": status, "seconds": elapsed}))


def measure(algorithm, input_type, size, data_seed, pivot_seed, cutoff, timeout):
    command = [
        sys.executable,
        str(Path(__file__).resolve()),
        "--worker",
        algorithm,
        input_type,
        str(size),
        str(data_seed),
        str(pivot_seed),
        str(cutoff),
    ]
    try:
        result = subprocess.run(
            command, capture_output=True, text=True, check=True, timeout=timeout
        )
    except subprocess.TimeoutExpired:
        return "timeout", None

    outcome = json.loads(result.stdout)
    return outcome["status"], outcome["seconds"]


def summarize_trials(algorithm, input_type, size, data_seed, cutoff, repeats, timeout):
    trial_times = []
    status = "ok"
    for trial in range(repeats):
        trial_status, seconds = measure(
            algorithm,
            input_type,
            size,
            data_seed,
            data_seed + trial + 1,
            cutoff,
            timeout,
        )
        if seconds is not None:
            trial_times.append(seconds)
        if trial_status != "ok":
            status = trial_status
            break
    median = statistics.median(trial_times) if trial_times else None
    return status, median, trial_times


def write_main_benchmarks(repeats, timeout):
    rows = []
    for input_type in INPUT_TYPES:
        for size in SIZES:
            for algorithm in ("basic", "improved"):
                status, median, trial_times = summarize_trials(
                    algorithm,
                    input_type,
                    size,
                    302,
                    16,
                    repeats,
                    timeout,
                )
                rows.append(
                    {
                        "algorithm": algorithm,
                        "input_type": input_type,
                        "n": size,
                        "status": status,
                        "median_seconds": "" if median is None else f"{median:.8f}",
                        "trial_seconds": ";".join(f"{value:.8f}" for value in trial_times),
                    }
                )
                print(
                    f"{input_type:10} n={size:6} {algorithm:8} "
                    f"{status:14} {median if median is not None else '-'}"
                )

    output = HERE / "benchmark_results.csv"
    with output.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
    return rows


def write_cutoff_benchmarks(repeats, timeout):
    rows = []
    for cutoff in CUTOFFS:
        status, median, trial_times = summarize_trials(
            "improved", "random", 100_000, 7301, cutoff, repeats, timeout
        )
        rows.append(
            {
                "algorithm": "quicksort_improved",
                "cutoff": cutoff,
                "status": status,
                "median_seconds": "" if median is None else f"{median:.8f}",
                "trial_seconds": ";".join(f"{value:.8f}" for value in trial_times),
            }
        )
        print(f"cutoff={cutoff:2} {status:14} {median if median is not None else '-'}")

    status, median, trial_times = summarize_trials(
        "sorted", "random", 100_000, 7301, 0, repeats, timeout
    )
    rows.append(
        {
            "algorithm": "Python sorted",
            "cutoff": "",
            "status": status,
            "median_seconds": "" if median is None else f"{median:.8f}",
            "trial_seconds": ";".join(f"{value:.8f}" for value in trial_times),
        }
    )
    print(f"Python sorted {status:14} {median if median is not None else '-'}")

    output = HERE / "cutoff_results.csv"
    with output.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
    return rows


def svg_text(x, y, text, size=12, anchor="middle", weight="normal"):
    escaped = (
        str(text)
        .replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
    )
    return (
        f'<text x="{x}" y="{y}" text-anchor="{anchor}" '
        f'font-family="Arial, sans-serif" font-size="{size}" '
        f'font-weight="{weight}">{escaped}</text>'
    )


def write_runtime_graph(rows):
    width, height = 960, 820
    panel_height = 230
    colors = {"basic": "#c43c39", "improved": "#1769aa"}
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}">',
        '<rect width="100%" height="100%" fill="white"/>',
        svg_text(width / 2, 28, "Quicksort timings by input type (logarithmic seconds)", 18, weight="bold"),
    ]

    for panel_index, input_type in enumerate(INPUT_TYPES):
        top = 58 + panel_index * 250
        left, right, bottom = 100, 905, top + panel_height - 35
        selected = [
            row for row in rows
            if row["input_type"] == input_type and row["median_seconds"] != ""
        ]
        values = [float(row["median_seconds"]) for row in selected if float(row["median_seconds"]) > 0]
        low_log = min((math.log10(value) for value in values), default=-4)
        high_log = max((math.log10(value) for value in values), default=0)
        if high_log - low_log < 1:
            low_log -= 0.5
            high_log += 0.5
        low_log -= 0.15
        high_log += 0.15
        parts.append(svg_text(20, top + 18, input_type, 14, anchor="start", weight="bold"))
        parts.append(f'<line x1="{left}" y1="{top + 28}" x2="{left}" y2="{bottom}" stroke="#333"/>')
        parts.append(f'<line x1="{left}" y1="{bottom}" x2="{right}" y2="{bottom}" stroke="#333"/>')
        for tick in range(math.floor(low_log), math.ceil(high_log) + 1):
            y = bottom - (tick - low_log) / (high_log - low_log) * (bottom - top - 35)
            parts.append(f'<line x1="{left}" y1="{y:.1f}" x2="{right}" y2="{y:.1f}" stroke="#ddd"/>')
            parts.append(svg_text(left - 8, y + 4, f"10^{tick}", 10, anchor="end"))
        for index, size in enumerate(SIZES):
            x = left + index * (right - left) / (len(SIZES) - 1)
            parts.append(svg_text(x, bottom + 18, f"{size // 1000}k", 10))
        for algorithm in ("basic", "improved"):
            points = []
            crashes = []
            for index, size in enumerate(SIZES):
                row = next(
                    row for row in rows
                    if row["input_type"] == input_type
                    and row["n"] == size
                    and row["algorithm"] == algorithm
                )
                x = left + index * (right - left) / (len(SIZES) - 1)
                if row["median_seconds"] != "" and float(row["median_seconds"]) > 0:
                    value_log = math.log10(float(row["median_seconds"]))
                    y = bottom - (value_log - low_log) / (high_log - low_log) * (bottom - top - 35)
                    points.append((x, y))
                elif row["status"] != "ok":
                    crashes.append(x)
            if points:
                point_string = " ".join(f"{x:.1f},{y:.1f}" for x, y in points)
                parts.append(
                    f'<polyline points="{point_string}" fill="none" '
                    f'stroke="{colors[algorithm]}" stroke-width="2"/>'
                )
                for x, y in points:
                    parts.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4" fill="{colors[algorithm]}"/>')
            for x in crashes:
                y = top + 40
                parts.append(f'<path d="M{x-5},{y-5} L{x+5},{y+5} M{x+5},{y-5} L{x-5},{y+5}" stroke="{colors[algorithm]}" stroke-width="2"/>')

    parts.append('<line x1="370" y1="795" x2="400" y2="795" stroke="#c43c39" stroke-width="2"/>')
    parts.append(svg_text(435, 799, "Basic quicksort", 12, anchor="start"))
    parts.append('<line x1="570" y1="795" x2="600" y2="795" stroke="#1769aa" stroke-width="2"/>')
    parts.append(svg_text(635, 799, "Improved quicksort", 12, anchor="start"))
    parts.append('</svg>')
    (HERE / "runtime_by_input.svg").write_text("\n".join(parts), encoding="utf-8")


def write_cutoff_graph(rows):
    width, height = 800, 440
    left, right, top, bottom = 85, 760, 60, 350
    successes = [
        (row, float(row["median_seconds"]))
        for row in rows
        if row["median_seconds"] != ""
    ]
    maximum = max((seconds for _, seconds in successes), default=1)
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}">',
        '<rect width="100%" height="100%" fill="white"/>',
        svg_text(width / 2, 28, "100,000 random integers: cutoff and sorted comparison", 17, weight="bold"),
        f'<line x1="{left}" y1="{top}" x2="{left}" y2="{bottom}" stroke="#333"/>',
        f'<line x1="{left}" y1="{bottom}" x2="{right}" y2="{bottom}" stroke="#333"/>',
    ]
    for tick in range(6):
        seconds = maximum * tick / 5
        y = bottom - tick / 5 * (bottom - top)
        parts.append(f'<line x1="{left}" y1="{y:.1f}" x2="{right}" y2="{y:.1f}" stroke="#ddd"/>')
        parts.append(svg_text(left - 8, y + 4, f"{seconds:.3f}", 10, anchor="end"))
    labels = [str(cutoff) for cutoff in CUTOFFS] + ["sorted"]
    x_gap = (right - left) / len(labels)
    for index, label in enumerate(labels):
        x = left + (index + 0.5) * x_gap
        parts.append(svg_text(x, bottom + 20, label, 11))
        row = rows[index]
        if row["median_seconds"] != "":
            bar_height = float(row["median_seconds"]) / maximum * (bottom - top)
            parts.append(
                f'<rect x="{x - 22:.1f}" y="{bottom - bar_height:.1f}" '
                f'width="44" height="{bar_height:.1f}" fill="{"#1769aa" if index < len(CUTOFFS) else "#3b8c5a"}"/>'
            )
    parts.append(svg_text(24, (top + bottom) / 2, "seconds", 11))
    parts.append("</svg>")
    (HERE / "cutoff_comparison.svg").write_text("\n".join(parts), encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repeats", type=int, default=3)
    parser.add_argument("--timeout", type=float, default=5.0)
    parser.add_argument("--worker", nargs=6, metavar=("ALGORITHM", "TYPE", "N", "DATA_SEED", "PIVOT_SEED", "CUTOFF"))
    args = parser.parse_args()
    if args.worker:
        algorithm, input_type, size, data_seed, pivot_seed, cutoff = args.worker
        run_worker(algorithm, input_type, int(size), int(data_seed), int(pivot_seed), int(cutoff))
        return
    if args.repeats < 1 or args.timeout <= 0:
        parser.error("--repeats and --timeout must be positive")

    rows = write_main_benchmarks(args.repeats, args.timeout)
    cutoff_rows = write_cutoff_benchmarks(args.repeats, args.timeout)
    write_runtime_graph(rows)
    write_cutoff_graph(cutoff_rows)
    print("Wrote benchmark_results.csv, cutoff_results.csv, and two SVG graphs.")


if __name__ == "__main__":
    main()
