"""Names of the synthetic scenarios supported by the simulator."""

SCENARIOS = (
    "normal",
    "db_exhaustion",
    "cpu_spike",
    "memory_leak",
    "traffic_spike",
    "deployment_failure",
)

SCENARIO_DESCRIPTIONS = {
    "normal": "Typical Payment API activity",
    "db_exhaustion": "Database connections fill up and requests time out",
    "cpu_spike": "Resource-intensive work drives CPU usage up",
    "memory_leak": "Memory usage rises gradually over time",
    "traffic_spike": "Request volume rises; a failure is not assumed",
    "deployment_failure": "Errors begin after a simulated deployment",
}
