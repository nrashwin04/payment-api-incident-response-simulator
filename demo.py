#Run a presentation-ready, simulation-only incident walkthrough.

import argparse
from pathlib import Path

from incident.incident_manager import create_incident, determine_severity, update_incident_status
from main import create_plot, write_csv
from models.anomaly_detector import IsolationForestDetector, detect_with_thresholds, evaluate_predictions
from simulator.incident_scenarios import SCENARIOS, SCENARIO_DESCRIPTIONS
from simulator.log_generator import generate_logs
from simulator.metrics_generator import generate_metrics

OUTPUT = Path("data/generated")
INCIDENT_TYPES = {
    "db_exhaustion": "Database connection exhaustion",
    "cpu_spike": "CPU spike",
    "memory_leak": "Memory pressure",
    "traffic_spike": "Traffic spike",
    "deployment_failure": "Deployment-related errors",
}


def expected_anomaly(row, scenario):
    if scenario == "db_exhaustion":
        return row["active_db_connections"] >= 90
    if scenario == "cpu_spike":
        return row["cpu_usage"] >= 88
    if scenario == "memory_leak":
        return row["memory_usage"] >= 82
    if scenario == "traffic_spike":
        return row["requests_per_minute"] >= 1200
    if scenario == "deployment_failure":
        return row["error_rate"] >= 6
    return False


def main():
    parser = argparse.ArgumentParser(description="Presentation demo: synthetic metrics to an approved simulated response.")
    parser.add_argument("--scenario", choices=SCENARIOS, default="db_exhaustion")
    parser.add_argument("--samples", type=int, default=60)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    rows = generate_metrics(args.scenario, args.samples, args.seed)
    logs = generate_logs(rows)
    model = IsolationForestDetector(contamination=0.05, random_state=42)
    model.fit(generate_metrics("normal", samples=500, seed=100))
    forest = model.predict(rows)
    rules = detect_with_thresholds(rows)
    expected = [expected_anomaly(row, args.scenario) for row in rows]

    for index, row in enumerate(rows):
        row["is_anomaly"] = bool(forest[index]["is_anomaly"] or rules[index]["is_anomaly"])
        row["anomaly_score"] = forest[index]["anomaly_score"]
        row["threshold_reasons"] = "; ".join(rules[index]["reasons"])
        row["expected_anomaly"] = expected[index]

    flagged = [row for row in rows if row["is_anomaly"]]
    if not flagged:
        raise SystemExit("No unusual samples were flagged; no incident was created.")

    worst = max(flagged, key=lambda row: (row["error_rate"], row["response_time_ms"], row["active_db_connections"]))
    severity = determine_severity(worst)
    incident_type = INCIDENT_TYPES.get(args.scenario, "Service anomaly")
    summary = f"{len(flagged)} of {len(rows)} samples were flagged during {args.scenario.replace('_', ' ')} simulation."
    incident_id = create_incident("Payment API", incident_type, severity, summary)
    update_incident_status(incident_id, "INVESTIGATING")

    OUTPUT.mkdir(parents=True, exist_ok=True)
    write_csv(OUTPUT / "demo_metrics.csv", rows)
    write_csv(OUTPUT / "demo_logs.csv", logs)
    create_plot(rows, OUTPUT / "demo_plot.png")

    interesting_logs = [log for log in logs if log["level"] in {"WARN", "ERROR"}]
    evidence = [
        f"Database connections peaked at {max(row['active_db_connections'] for row in rows)}.",
        f"Response time peaked at {max(row['response_time_ms'] for row in rows):.1f} ms.",
        f"Error rate peaked at {max(row['error_rate'] for row in rows):.2f}%.",
    ]
    report_path = OUTPUT / "incident_report.md"
    report_path.write_text(
        "# Simulated Payment API Incident\n\n"
        f"- Incident: {incident_id}\n- Severity: {severity}\n- Status: INVESTIGATING\n"
        f"- Scenario: {SCENARIO_DESCRIPTIONS[args.scenario]}\n\n"
        f"## Summary\n{summary}\n\n## Evidence\n"
        + "".join(f"- {item}\n" for item in evidence)
        + "\n## Synthetic log clues\n"
        + "".join(f"- {log['level']}: {log['message']}\n" for log in interesting_logs[:5])
        + "\n## Hypothesis\nThis report summarizes the selected synthetic scenario; timing and correlated metrics are evidence, not proof of a real root cause.\n\n"
        "## Simulated recommendation\nReview the connection pool and recent service changes. No real infrastructure action was taken.\n",
        encoding="utf-8",
    )

    print("\n=== PAYMENT API INCIDENT DEMO (SYNTHETIC DATA) ===")
    print(f"Scenario: {args.scenario} — {SCENARIO_DESCRIPTIONS[args.scenario]}")
    print(f"Isolation Forest flagged: {sum(item['is_anomaly'] for item in forest)} samples")
    print(f"Threshold rules flagged: {sum(item['is_anomaly'] for item in rules)} samples")
    print(f"Combined flags: {len(flagged)} / {len(rows)}")
    print(f"Scenario check: {evaluate_predictions(expected, [row['is_anomaly'] for row in rows])}")
    print(f"Incident: {incident_id} | {severity} | INVESTIGATING")
    print("Evidence:")
    for item in evidence:
        print(f"  - {item}")
    print(f"Report and chart saved under: {OUTPUT.resolve()}")
    print("\nRecommended response: simulated service restart")
    approval = input("Type APPROVE to simulate this response, or press Enter to leave it investigating: ").strip()
    if approval == "APPROVE":
        update_incident_status(incident_id, "RESOLVED")
        print("Approved. Simulated restart was represented; incident status is RESOLVED. No real system was changed.")
    else:
        print("No response simulated. Incident remains INVESTIGATING.")


if __name__ == "__main__":
    main()

