"""Create synthetic application log entries for generated metric rows."""

def generate_logs(metric_rows):
    """Return one short synthetic log entry for each metric row."""
    logs = []

    for row in metric_rows:
        scenario = row["scenario"]
        progress_note = ""

        if scenario == "db_exhaustion" and row["active_db_connections"] >= 90:
            level, message = "ERROR", "Database connection pool is near its configured maximum; request timed out."
        elif scenario == "cpu_spike" and row["cpu_usage"] >= 88:
            level, message = "WARN", "Resource-intensive payment calculation is using elevated CPU."
        elif scenario == "memory_leak" and row["memory_usage"] >= 82:
            level, message = "WARN", "Memory usage is high; performance may be degrading."
        elif scenario == "traffic_spike" and row["requests_per_minute"] >= 1200:
            level, message = "INFO", "Request volume is elevated; this observation alone does not confirm a failure."
        elif scenario == "deployment_failure" and row["error_rate"] >= 6:
            level, message = "ERROR", "Elevated API errors observed after the simulated deployment. Timing is evidence, not proof of cause."
        else:
            level, message = "INFO", "Payment API request completed normally."

        deployment_index = len(metric_rows) // 3
        if scenario == "deployment_failure" and row["timestamp"] == metric_rows[deployment_index]["timestamp"]:
            progress_note = " Simulated deployment completed."

        logs.append({
            "timestamp": row["timestamp"],
            "service": row["service"],
            "scenario": scenario,
            "level": level,
            "message": message + progress_note,
        })

    return logs
