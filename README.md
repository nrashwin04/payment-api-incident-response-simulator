# Payment API Incident Response Simulator

A beginner-friendly, simulation-only Python proof of concept for detecting unusual Payment API behavior, tracking incidents, and demonstrating a human-approved response.

> **Safety:** This project uses synthetic data only. It does not connect to real services or perform real infrastructure actions.

## What it demonstrates

- Generates synthetic Payment API metrics and logs.
- Simulates database connection exhaustion, CPU spikes, memory pressure, traffic spikes, and deployment-related errors.
- Compares Isolation Forest anomaly detection with readable threshold rules.
- Evaluates predictions against labels from the synthetic scenarios.
- Saves incidents in SQLite, assigns severity with explicit rules, and prevents duplicate open incidents of the same type.
- Produces a short incident report and asks for approval before marking a simulated response complete.

## Quick start

In PowerShell, after cloning the repository, open its project folder and run:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

Run the presentation demo:

```powershell
python demo.py --scenario db_exhaustion
```

At the prompt, type `APPROVE` to simulate the response and mark the incident resolved. Press Enter to leave it investigating. This only updates the local SQLite record; it does not restart a real service.

To try another scenario:

```powershell
python demo.py --scenario traffic_spike --samples 60 --seed 7
```

Supported scenarios are `db_exhaustion`, `cpu_spike`, `memory_leak`, `traffic_spike`, and `deployment_failure`.

## Outputs

The demo writes files under `data/generated/`:

- `demo_metrics.csv` — generated metrics and anomaly results
- `demo_logs.csv` — synthetic log entries
- `demo_plot.png` — metric charts
- `incident_report.md` — summary and supporting evidence

Incidents are stored in `db/incident.db`.

## Run the simulator by itself

To generate data and a chart without running the incident workflow:

```powershell
python main.py --scenario normal
python main.py --scenario db_exhaustion
```

The simulator supports `normal` plus all five incident scenarios.

## Run checks

```powershell
python -m pytest -q
```

## How it works

```text
Synthetic metrics and logs
          ↓
Isolation Forest + threshold rules
          ↓
Severity rules and SQLite incident
          ↓
Evidence summary and recommendation
          ↓
Human approval
          ↓
Simulated status update
```

Isolation Forest learns patterns from generated normal samples. Its anomaly score is a relative unusualness score, not the probability that a real incident occurred. The demo combines detector flags, so it can produce false alarms; unusual metrics should be investigated rather than treated as proof of an outage.

## Learning roadmap

- **Blocks 0–1:** Setup and synthetic simulator
- **Block 2:** Anomaly detection and comparison with threshold rules
- **Block 3:** Severity rules and incident persistence
- **Block 4:** Investigation tools
- **Block 5:** Optional LLM investigation agent
- **Block 6:** Dashboard and approval flow
- **Block 7:** Broader checks and presentation improvements

Blocks 4–7 are planned work. This version is a command-line proof of concept; it does not yet include a Streamlit dashboard or a live LLM agent.
