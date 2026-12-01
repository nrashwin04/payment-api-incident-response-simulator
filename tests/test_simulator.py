"""Learning checks for the synthetic simulator."""

from datetime import datetime, timezone

import pytest

from simulator.log_generator import generate_logs
from simulator.metrics_generator import generate_metrics


FIXED_START = datetime(2026, 1, 1, tzinfo=timezone.utc)


def test_same_seed_and_start_time_make_repeatable_metrics():
    first = generate_metrics("normal", samples=5, seed=7, start_time=FIXED_START)
    second = generate_metrics("normal", samples=5, seed=7, start_time=FIXED_START)

    assert first == second


def test_database_exhaustion_has_high_connections_and_errors():
    rows = generate_metrics("db_exhaustion", samples=10, start_time=FIXED_START)

    assert max(row["active_db_connections"] for row in rows[6:]) >= 90
    assert max(row["error_rate"] for row in rows[6:]) >= 8


def test_memory_leak_trends_upward():
    rows = generate_metrics("memory_leak", samples=20, start_time=FIXED_START)

    assert sum(row["memory_usage"] for row in rows[-5:]) / 5 > sum(row["memory_usage"] for row in rows[:5]) / 5


def test_traffic_spike_log_does_not_claim_a_confirmed_failure():
    rows = generate_metrics("traffic_spike", samples=10, start_time=FIXED_START)
    logs = generate_logs(rows)
    traffic_logs = [entry for entry in logs if "elevated" in entry["message"]]

    assert traffic_logs
    assert "does not confirm a failure" in traffic_logs[-1]["message"]


def test_unknown_scenario_is_explained():
    with pytest.raises(ValueError, match="Unknown scenario"):
        generate_metrics("real_production", start_time=FIXED_START)


def test_deployment_marker_comes_before_simulated_errors():
    rows = generate_metrics("deployment_failure", samples=10, start_time=FIXED_START)
    logs = generate_logs(rows)

    deployment_time = next(entry["timestamp"] for entry in logs if "deployment completed" in entry["message"])
    first_error_time = next(entry["timestamp"] for entry in logs if entry["level"] == "ERROR")

    assert deployment_time < first_error_time


def test_sample_count_must_be_at_least_two():
    with pytest.raises(ValueError, match="at least 2"):
        generate_metrics(samples=1, start_time=FIXED_START)
