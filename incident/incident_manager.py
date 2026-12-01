import sqlite3
from datetime import datetime, timezone
from uuid import uuid4

from incident.database import initialize_database


def determine_severity(metrics):
    if metrics["error_rate"] >= 20 or metrics["response_time_ms"] >= 2000 or metrics["active_db_connections"] >= 98:
        return "CRITICAL"
    if metrics["error_rate"] >= 10 or metrics["response_time_ms"] >= 1000 or metrics["cpu_usage"] >= 90 or metrics["active_db_connections"] >= 90:
        return "HIGH"
    if metrics["error_rate"] >= 5 or metrics["response_time_ms"] >= 700 or metrics["cpu_usage"] >= 80 or metrics["memory_usage"] >= 85 or metrics["active_db_connections"] >= 80:
        return "MEDIUM"
    return "LOW"


def create_incident(service, incident_type, severity, summary, db_path="db/incident.db"):
    initialize_database(db_path)
    with sqlite3.connect(db_path) as connection:
        existing = connection.execute(
            "SELECT incident_id FROM incidents WHERE service = ? AND incident_type = ? AND status IN ('OPEN', 'INVESTIGATING')",
            (service, incident_type),
        ).fetchone()
        if existing:
            return existing[0]
        incident_id = f"INC-{uuid4().hex[:8].upper()}"
        timestamp = datetime.now(timezone.utc).isoformat()
        connection.execute(
            "INSERT INTO incidents (incident_id, timestamp, service, incident_type, severity, status, summary) VALUES (?, ?, ?, ?, ?, 'OPEN', ?)",
            (incident_id, timestamp, service, incident_type, severity, summary),
        )
    return incident_id


def update_incident_status(incident_id, new_status, db_path="db/incident.db"):
    valid_statuses = {"OPEN", "INVESTIGATING", "RESOLVED", "CLOSED"}
    if new_status not in valid_statuses:
        raise ValueError(f"Status must be one of: {', '.join(sorted(valid_statuses))}")
    with sqlite3.connect(db_path) as connection:
        result = connection.execute("UPDATE incidents SET status = ? WHERE incident_id = ?", (new_status, incident_id))
        if result.rowcount == 0:
            raise ValueError(f"No incident found with ID {incident_id}")
