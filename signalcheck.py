#!/usr/bin/env python3
"""Validate and summarise a numeric time-series CSV; export a plot."""
import argparse
import csv
import math
import statistics
from pathlib import Path


def read_series(path: Path, time_column: str, value_column: str):
    times, values = [], []
    with path.open("r", newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        if not reader.fieldnames:
            raise ValueError("CSV is empty or has no header row.")
        missing = [name for name in (time_column, value_column) if name not in reader.fieldnames]
        if missing:
            raise ValueError(f"Missing column(s): {', '.join(missing)}. Found: {reader.fieldnames}")
        for line_number, row in enumerate(reader, start=2):
            time_value = (row.get(time_column) or "").strip()
            raw = (row.get(value_column) or "").strip()
            if not time_value or not raw:
                continue
            try:
                numeric = float(raw)
            except ValueError:
                raise ValueError(f"Non-numeric value on CSV line {line_number}: {raw!r}")
            if not math.isfinite(numeric):
                raise ValueError(f"Non-finite value on CSV line {line_number}: {raw!r}")
            times.append(time_value)
            values.append(numeric)
    if len(values) < 3:
        raise ValueError("Need at least three valid observations.")
    return times, values


def summarize(times, values, threshold_sigma=2.5):
    if len(values) != len(times):
        raise ValueError("Times and values must have the same length.")
    if len(values) < 3:
        raise ValueError("Need at least three valid observations.")
    if not all(math.isfinite(float(value)) for value in values):
        raise ValueError("Values must all be finite numbers.")
    mean = statistics.mean(values)
    stdev = statistics.stdev(values)
    changes = [values[i] - values[i-1] for i in range(1, len(values))]
    change_mean = statistics.mean(changes)
    change_sd = statistics.stdev(changes) if len(changes) > 1 else 0.0
    flags = []
    for i, change in enumerate(changes, start=1):
        if change_sd > 0 and abs(change - change_mean) > threshold_sigma * change_sd:
            flags.append({
                "index": i,
                "time": times[i],
                "previous": values[i-1],
                "value": values[i],
                "change": change,
            })
    return {
        "count": len(values),
        "mean": mean,
        "median": statistics.median(values),
        "stdev": stdev,
        "minimum": min(values),
        "maximum": max(values),
        "change_mean": change_mean,
        "change_stdev": change_sd,
        "flags": flags,
    }


def save_plot(times, values, output: Path, value_column: str):
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError as exc:
        raise RuntimeError("Matplotlib is required for plotting. Install with: pip install -r requirements.txt") from exc
    fig, ax = plt.subplots(figsize=(10, 4.8))
    ax.plot(range(len(values)), values, marker="o", markersize=3, linewidth=1.4)
    ax.set_title(f"Time series: {value_column}")
    ax.set_xlabel("Observation index (CSV row order)")
    ax.set_ylabel(value_column)
    ax.grid(True, alpha=0.25)
    # Use fewer timestamp labels for readability.
    step = max(1, len(times) // 8)
    positions = list(range(0, len(times), step))
    ax.set_xticks(positions)
    ax.set_xticklabels([times[i] for i in positions], rotation=35, ha="right")
    fig.tight_layout()
    fig.savefig(output, dpi=160)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv_file", type=Path)
    parser.add_argument("--time-column", default="timestamp")
    parser.add_argument("--value-column", default="value")
    parser.add_argument("--threshold-sigma", type=float, default=2.5)
    parser.add_argument("--plot", type=Path, default=Path("signalcheck_plot.png"))
    args = parser.parse_args()
    if args.threshold_sigma <= 0:
        parser.error("--threshold-sigma must be positive.")
    try:
        times, values = read_series(args.csv_file, args.time_column, args.value_column)
        result = summarize(times, values, args.threshold_sigma)
        save_plot(times, values, args.plot, args.value_column)
    except (OSError, ValueError, RuntimeError) as exc:
        parser.error(str(exc))
    print("SIGNALCHECK SUMMARY")
    print(f"Observations: {result['count']}")
    print(f"Mean / median: {result['mean']:.4f} / {result['median']:.4f}")
    print(f"Sample standard deviation: {result['stdev']:.4f}")
    print(f"Range: {result['minimum']:.4f} to {result['maximum']:.4f}")
    print(f"Flagged large changes: {len(result['flags'])}")
    for flag in result["flags"]:
        print(f"  row-index={flag['index']} time={flag['time']} change={flag['change']:.4f}")
    print(f"Plot saved to: {args.plot}")
    print("Flags are exploratory prompts for inspection, not proof of an anomaly or cause.")


if __name__ == "__main__":
    main()
