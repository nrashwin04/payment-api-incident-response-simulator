"""Run the synthetic Payment API metrics and logs demo."""

import argparse
import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as pyplot

from simulator.incident_scenarios import SCENARIOS, SCENARIO_DESCRIPTIONS
from simulator.log_generator import generate_logs
from simulator.metrics_generator import generate_metrics


OUTPUT_FOLDER = Path("data") / "generated"


def write_csv(file_path, rows):
    """Write dictionaries with the same fields to a CSV file."""
    with file_path.open("w", newline="", encoding="utf-8") as output_file:
        writer = csv.DictWriter(output_file, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)


def create_plot(metric_rows, file_path):
    """Save a readable chart of the generated service metrics."""
    minutes = list(range(len(metric_rows)))
    charts = [
        ("cpu_usage", "CPU usage (%)", "tab:blue"),
        ("memory_usage", "Memory usage (%)", "tab:green"),
        ("response_time_ms", "Response time (ms)", "tab:red"),
        ("error_rate", "Error rate (%)", "tab:orange"),
        ("requests_per_minute", "Requests per minute", "tab:purple"),
        ("active_db_connections", "DB connections", "tab:brown"),
    ]

    figure, axes = pyplot.subplots(3, 2, figsize=(12, 9), sharex=True)
    for axis, (field, label, color) in zip(axes.flat, charts):
        axis.plot(minutes, [row[field] for row in metric_rows], color=color, linewidth=1.8)
        axis.set_title(label)
        axis.set_xlabel("Minute")
        axis.grid(True, alpha=0.25)

    figure.suptitle(f"Payment API — {metric_rows[0]['scenario'].replace('_', ' ').title()}")
    figure.tight_layout()
    figure.savefig(file_path, dpi=140)
    pyplot.close(figure)


def parse_arguments():
    parser = argparse.ArgumentParser(description="Generate synthetic Payment API metrics and logs.")
    parser.add_argument("--scenario", choices=SCENARIOS, default="normal", help="Which synthetic situation to simulate")
    parser.add_argument("--samples", type=int, default=60, help="Number of one-minute samples (minimum 2)")
    parser.add_argument("--seed", type=int, default=42, help="Random seed for repeatable values")
    return parser.parse_args()


def main():
    arguments = parse_arguments()
    try:
        metrics = generate_metrics(arguments.scenario, arguments.samples, arguments.seed)
    except ValueError as error:
        raise SystemExit(str(error)) from error

    logs = generate_logs(metrics)
    OUTPUT_FOLDER.mkdir(parents=True, exist_ok=True)
    write_csv(OUTPUT_FOLDER / "metrics.csv", metrics)
    write_csv(OUTPUT_FOLDER / "logs.csv", logs)
    create_plot(metrics, OUTPUT_FOLDER / "metrics_plot.png")

    print(f"Scenario: {arguments.scenario} — {SCENARIO_DESCRIPTIONS[arguments.scenario]}")
    print(f"Generated {len(metrics)} metric rows and {len(logs)} synthetic log entries.")
    print(f"Files saved in: {OUTPUT_FOLDER.resolve()}")


if __name__ == "__main__":
    main()
