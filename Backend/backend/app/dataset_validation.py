from __future__ import annotations

import csv
import math
from datetime import datetime
from pathlib import Path

from . import engine


REQUIRED_COLUMNS = {
    "timestamp", "scenario", "node_id", "pipe_id", "pressure_m",
    "flow_lps", "demand_lps", "tank_level_m", "sensor_id",
    "sensor_status", "sensor_fault", "condition",
}

NUMERIC_COLUMNS = (
    "pressure_m", "flow_lps", "demand_lps", "supply_lps",
    "tank_level_m", "reservoir_head_m",
)


def validate_csv(path: str | Path) -> dict:
    path = Path(path)
    if not path.is_file():
        raise ValueError(f"Dataset file does not exist: {path}")
    if path.suffix.lower() != ".csv":
        raise ValueError("Dataset must be a CSV file.")
    try:
        with path.open("r", newline="", encoding="utf-8-sig") as stream:
            reader = csv.DictReader(stream)
            columns = reader.fieldnames or []
            rows = list(reader)
    except UnicodeDecodeError as exc:
        raise ValueError("CSV must be UTF-8 encoded.") from exc

    errors = []
    warnings = []
    normalized = [column.strip().lower() for column in columns]
    if len(normalized) != len(set(normalized)):
        errors.append("Duplicate column names after case and whitespace normalization.")
    missing_columns = sorted(REQUIRED_COLUMNS - set(normalized))
    if missing_columns:
        errors.append("Missing required columns: " + ", ".join(missing_columns))
    if not rows:
        errors.append("CSV contains no data rows.")

    seen = set()
    duplicate_count = 0
    invalid_rows = 0
    missing_counts = {field: 0 for field in NUMERIC_COLUMNS}
    invalid_ids = set()
    known_nodes = {node["id"] for node in engine.NODES}
    known_pipes = {pipe["id"] for pipe in engine.PIPES}
    known_sensors = {sensor["id"] for sensor in engine.SENSOR_ROWS}

    for line_number, row in enumerate(rows, start=2):
        timestamp = (row.get("timestamp") or "").strip()
        try:
            parsed = datetime.fromisoformat(timestamp.replace("Z", "+00:00"))
            if parsed.tzinfo is None:
                errors.append(f"Row {line_number}: timestamp must include a timezone offset.")
        except (AttributeError, ValueError):
            errors.append(f"Row {line_number}: invalid ISO-8601 timestamp.")

        node_id = (row.get("node_id") or "").strip()
        pipe_id = (row.get("pipe_id") or "").strip()
        if node_id and node_id not in known_nodes:
            invalid_ids.add(node_id)
        if pipe_id and pipe_id not in known_pipes:
            invalid_ids.add(pipe_id)
        sensor_id = (row.get("sensor_id") or "").strip()
        if sensor_id and sensor_id not in known_sensors:
            invalid_ids.add(sensor_id)

        key = (
            timestamp,
            row.get("simulation_variant", ""),
            node_id,
            pipe_id,
            row.get("sensor_id", ""),
        )
        if key in seen:
            duplicate_count += 1
        seen.add(key)

        row_invalid = False
        for field in NUMERIC_COLUMNS:
            value = (row.get(field) or "").strip()
            if value == "":
                missing_counts[field] += 1
                continue
            try:
                number = float(value)
            except ValueError:
                errors.append(f"Row {line_number}: {field} is not numeric.")
                row_invalid = True
                continue
            if not math.isfinite(number):
                errors.append(f"Row {line_number}: {field} is not finite.")
                row_invalid = True
            elif field in ("demand_lps", "supply_lps", "tank_level_m", "reservoir_head_m") and number < 0:
                errors.append(f"Row {line_number}: {field} cannot be negative.")
                row_invalid = True
        if row_invalid:
            invalid_rows += 1

        scenario = (row.get("scenario") or "").strip()
        condition = (row.get("condition") or "").strip()
        if scenario and scenario not in {item["id"] for item in engine.SCENARIOS} and scenario != "uploaded":
            warnings.append(f"Row {line_number}: unrecognized scenario label '{scenario}'.")
        if condition and condition != scenario:
            warnings.append(f"Row {line_number}: condition and scenario labels differ.")

        sensor_status = (row.get("sensor_status") or "").strip().lower()
        flow_value = (row.get("flow_lps") or "").strip()
        sensor_id = (row.get("sensor_id") or "").strip()
        pressure_status = (row.get("pressure_sensor_status") or "").strip().lower()
        flow_status = (row.get("flow_sensor_status") or "").strip().lower()
        if not pressure_status:
            pressure_status = "offline" if sensor_status == "offline" and sensor_id.startswith("PS-") else "online"
        if not flow_status:
            flow_status = "offline" if sensor_status == "offline" and sensor_id.startswith("FS-") else "online"
        pressure_value = (row.get("pressure_m") or "").strip()
        if flow_status == "offline" and flow_value:
            errors.append(f"Row {line_number}: offline sensor has a flow_lps value.")
            row_invalid = True
        if pressure_status == "offline" and pressure_value:
            errors.append(f"Row {line_number}: offline pressure sensor has a pressure_m value.")
            row_invalid = True

    if invalid_ids:
        errors.append("Invalid network IDs: " + ", ".join(sorted(invalid_ids)))
    if duplicate_count:
        warnings.append(f"{duplicate_count} duplicate timestamp/component records detected.")

    communication_rows = sum(
        1 for row in rows
        if (row.get("fault_type") or "").lower() == "communication_failure"
        or (row.get("sensor_status") or "").lower() == "offline"
    )
    if communication_rows:
        warnings.append(
            f"{communication_rows} rows intentionally represent communication loss or missing readings."
        )

    return {
        "valid": not errors,
        "rows": len(rows),
        "columns": normalized,
        "missing_required_columns": missing_columns,
        "duplicate_records": duplicate_count,
        "invalid_rows": invalid_rows,
        "invalid_network_ids": sorted(invalid_ids),
        "missing_values": missing_counts,
        "communication_loss_rows": communication_rows,
        "errors": errors,
        "warnings": warnings,
    }
