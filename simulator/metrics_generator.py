"""Generate synthetic metric rows for a fictional Payment API."""

import random
from datetime import datetime, timedelta, timezone

from simulator.incident_scenarios import SCENARIOS


def generate_metrics(scenario="normal", samples=60, seed=42, start_time=None):
    """Return synthetic metrics sampled once per minute.

    Args:
        scenario: One of the names in ``SCENARIOS``.
        samples: Number of one-minute samples to generate.
        seed: Seed for repeatable pseudo-random values.
        start_time: Optional timestamp for repeatable tests or demos.
    """
    if scenario not in SCENARIOS:
        raise ValueError(f"Unknown scenario {scenario!r}. Choose from: {', '.join(SCENARIOS)}")
    if samples < 2:
        raise ValueError("samples must be at least 2 so a trend can be seen")

    randomizer = random.Random(seed)
    first_time = start_time or datetime.now(timezone.utc).replace(second=0, microsecond=0)
    rows = []

    for index in range(samples):
        progress = index / (samples - 1)
        cpu = randomizer.uniform(20, 55)
        memory = randomizer.uniform(40, 75)
        response_time = randomizer.uniform(80, 400)
        error_rate = randomizer.uniform(0, 3)
        requests_per_minute = randomizer.randint(100, 500)
        active_db_connections = randomizer.randint(20, 60)

        if scenario == "db_exhaustion" and progress >= 0.55:
            active_db_connections = randomizer.randint(90, 100)
            response_time = randomizer.uniform(900, 2500)
            error_rate = randomizer.uniform(8, 30)
        elif scenario == "cpu_spike" and progress >= 0.45:
            cpu = randomizer.uniform(88, 100)
            response_time = randomizer.uniform(500, 1500)
        elif scenario == "memory_leak":
            memory = min(98, 55 + (progress * 42) + randomizer.uniform(-2, 2))
            if memory >= 82:
                response_time = randomizer.uniform(450, 1200)
        elif scenario == "traffic_spike" and progress >= 0.45:
            requests_per_minute = randomizer.randint(1200, 2000)
            cpu = randomizer.uniform(50, 85)
            response_time = randomizer.uniform(150, 650)
            error_rate = randomizer.uniform(0, 4)
        elif scenario == "deployment_failure" and progress >= 0.6:
            response_time = randomizer.uniform(700, 1800)
            error_rate = randomizer.uniform(6, 22)

        rows.append({
            "timestamp": (first_time + timedelta(minutes=index)).isoformat(),
            "service": "Payment API",
            "scenario": scenario,
            "cpu_usage": round(cpu, 1),
            "memory_usage": round(memory, 1),
            "response_time_ms": round(response_time, 1),
            "error_rate": round(error_rate, 2),
            "requests_per_minute": requests_per_minute,
            "active_db_connections": active_db_connections,
        })

    return rows
