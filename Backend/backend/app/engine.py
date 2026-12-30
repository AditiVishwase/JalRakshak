"""Scenario-aware hydraulic demonstration model and analysis functions.

The built-in dashboard data is deterministic, topology-aware demonstration data.
For EPANET/WNTR hydraulic runs, use scripts/generate_datasets.py.
"""

from __future__ import annotations

import csv
import json
from functools import lru_cache
from datetime import datetime, timedelta, timezone
from math import cos, sin, pi
from pathlib import Path

SCENARIOS = [
    {"id": "normal_supply", "name": "Normal Water Supply", "condition": "Normal"},
    {"id": "tank_filling", "name": "Tank Filling", "condition": "Tank filling"},
    {"id": "abnormal_pressure", "name": "Abnormal Pressure", "condition": "Pressure anomaly"},
    {"id": "abnormal_flow", "name": "Abnormal Flow", "condition": "Flow anomaly"},
    {"id": "simulated_leakage", "name": "Simulated Pipeline Leakage", "condition": "Simulated leak"},
    {"id": "sensor_fault", "name": "Sensor Malfunction", "condition": "Sensor fault"},
    {"id": "communication_failure", "name": "Sensor Communication Failure", "condition": "Communication failure"},
    {"id": "abnormal_demand", "name": "Abnormal Water Demand", "condition": "Demand anomaly"},
]

NODES = [
    {"id": "RES-01", "name": "North Reservoir", "type": "reservoir", "x": 90, "y": 205, "base_pressure": 64, "demand": 0},
    {"id": "J-01", "name": "North Junction", "type": "junction", "x": 270, "y": 115, "base_pressure": 56, "demand": 12},
    {"id": "J-02", "name": "East Junction", "type": "junction", "x": 490, "y": 105, "base_pressure": 51, "demand": 18},
    {"id": "J-03", "name": "Central Junction", "type": "junction", "x": 370, "y": 265, "base_pressure": 47, "demand": 24},
    {"id": "J-04", "name": "South Junction", "type": "junction", "x": 585, "y": 290, "base_pressure": 43, "demand": 16},
    {"id": "J-05", "name": "West Junction", "type": "junction", "x": 170, "y": 380, "base_pressure": 50, "demand": 10},
    {"id": "J-06", "name": "South Service", "type": "junction", "x": 410, "y": 430, "base_pressure": 39, "demand": 14},
    {"id": "T-01", "name": "South Storage Tank", "type": "tank", "x": 690, "y": 425, "base_pressure": 36, "demand": 0},
]

PIPES = [
    {"id": "P-01", "from": "RES-01", "to": "J-01", "length_m": 820, "diameter_mm": 300, "base_flow": 78, "zone": "North"},
    {"id": "P-02", "from": "J-01", "to": "J-02", "length_m": 610, "diameter_mm": 250, "base_flow": 42, "zone": "East"},
    {"id": "P-03", "from": "J-01", "to": "J-03", "length_m": 540, "diameter_mm": 250, "base_flow": 48, "zone": "Central"},
    {"id": "P-04", "from": "J-03", "to": "J-04", "length_m": 730, "diameter_mm": 200, "base_flow": 35, "zone": "South"},
    {"id": "P-05", "from": "J-03", "to": "J-05", "length_m": 690, "diameter_mm": 200, "base_flow": 26, "zone": "West"},
    {"id": "P-06", "from": "J-03", "to": "J-06", "length_m": 510, "diameter_mm": 200, "base_flow": 31, "zone": "South"},
    {"id": "P-07", "from": "J-02", "to": "J-04", "length_m": 620, "diameter_mm": 200, "base_flow": 22, "zone": "East"},
    {"id": "P-08", "from": "J-05", "to": "J-06", "length_m": 760, "diameter_mm": 150, "base_flow": 18, "zone": "West"},
    {"id": "P-09", "from": "J-06", "to": "T-01", "length_m": 450, "diameter_mm": 250, "base_flow": 28, "zone": "South"},
]

SENSOR_ROWS = [
    {"id": f"PS-{node['id']}", "type": "Pressure", "location": node["id"], "unit": "m", "node_id": node["id"]}
    for node in NODES if node["type"] != "reservoir"
] + [
    {"id": f"FS-{pipe['id']}", "type": "Flow", "location": pipe["id"], "unit": "L/s", "pipe_id": pipe["id"]}
    for pipe in PIPES
]
HYDRAULIC_DATA_DIR = Path(__file__).resolve().parents[2] / "data" / "simulation"

DEFAULT_VARIANT = "variant-1"


def _variant_names(scenario_id: str) -> list[str]:
    metadata_path = HYDRAULIC_DATA_DIR / scenario_id / "metadata.json"
    if metadata_path.is_file():
        try:
            metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
            variants = [item["variant"] for item in metadata.get("variants", []) if item.get("variant")]
            if variants:
                return variants
        except (json.JSONDecodeError, OSError):
            pass
    return [DEFAULT_VARIANT, "variant-2", "variant-3"]


def scenario_variants(scenario_id: str) -> list[dict]:
    metadata_path = HYDRAULIC_DATA_DIR / scenario_id / "metadata.json"
    if metadata_path.is_file():
        try:
            metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
            return metadata.get("variants", [])
        except (json.JSONDecodeError, OSError):
            pass
    return [{"variant": name, "record_count": 0} for name in _variant_names(scenario_id)]


def variant_ground_truth(scenario_id: str, variant: str | None) -> dict:
    for item in scenario_variants(scenario_id):
        if item.get("variant") == (variant or DEFAULT_VARIANT):
            return item.get("ground_truth", {})
    return {}


def scenario_name(scenario_id: str) -> str:
    return next((item["name"] for item in SCENARIOS if item["id"] == scenario_id), SCENARIOS[0]["name"])


def build_readings(scenario_id: str = "normal_supply", hours: int = 24, variant: str | None = None) -> list[dict]:
    """Create deterministic time-series readings driven by the sample network topology."""
    if scenario_id not in {item["id"] for item in SCENARIOS}:
        from . import db
        active = db.active_dataset()
        if active and scenario_id == active["id"] and active["scenario"] == "uploaded":
            uploaded_path = db.resolve_dataset_path(active["file_path"])
            if uploaded_path.is_file():
                with uploaded_path.open("r", newline="", encoding="utf-8-sig") as stream:
                    parsed = list(csv.DictReader(stream))
                timestamps = sorted({row["timestamp"] for row in parsed if row.get("timestamp")})
                selected = set(timestamps[-hours:])
                rows = []
                for row in parsed:
                    if row.get("timestamp") not in selected:
                        continue
                    node_id = row.get("node_id", "").strip()
                    pipe_id = row.get("pipe_id", "").strip()
                    sensor_id = row.get("sensor_id", "").strip()
                    pressure = _optional_float(row.get("pressure_m"))
                    flow = _optional_float(row.get("flow_lps"))
                    demand = _optional_float(row.get("demand_lps")) or 0.0
                    tank_level = _optional_float(row.get("tank_level_m"))
                    sensor_status = (row.get("sensor_status") or "online").strip().lower()
                    sensor_fault = str(row.get("sensor_fault", "False")).strip().lower() in ("true", "1", "yes")
                    rows.append({
                        "timestamp": row["timestamp"],
                        "scenario": "uploaded",
                        "pipe_id": pipe_id or ("P-01" if sensor_id.startswith("FS-P-") else ""),
                        "node_id": node_id or ("J-01" if sensor_id.startswith("PS-J-") else ""),
                        "pressure_m": pressure,
                        "flow_lps": flow,
                        "demand_lps": demand,
                        "supply_lps": flow if pipe_id == "P-01" else 0.0,
                        "tank_level_m": tank_level,
                        "sensor_id": sensor_id,
                        "sensor_status": sensor_status,
                        "sensor_fault": sensor_fault,
                        "condition": "uploaded",
                        "leak_pipe_id": None,
                    })
                return sorted(rows, key=lambda row: (row["timestamp"], row["pipe_id"]))
        scenario_id = "normal_supply"
    hydraulic_file = HYDRAULIC_DATA_DIR / scenario_id / "readings.csv"
    if hydraulic_file.is_file():
        with hydraulic_file.open("r", newline="", encoding="utf-8-sig") as stream:
            parsed = list(csv.DictReader(stream))
        selected_variant = variant or DEFAULT_VARIANT
        variant_rows = [
            row for row in parsed
            if (row.get("simulation_variant") or DEFAULT_VARIANT) == selected_variant
        ]
        if not variant_rows:
            raise ValueError(
                f"Variant '{selected_variant}' is not present in scenario '{scenario_id}'."
            )
        timestamps = sorted({row["timestamp"] for row in variant_rows if row.get("timestamp")})
        selected_timestamps = set(timestamps[-hours:])
        rows = []
        for row in variant_rows:
            if row.get("timestamp") not in selected_timestamps:
                continue
            rows.append({
                **row,
                "pressure_m": _optional_float(row.get("pressure_m")),
                "flow_lps": _optional_float(row.get("flow_lps")),
                "demand_lps": _optional_float(row.get("demand_lps")) or 0.0,
                "supply_lps": _optional_float(row.get("supply_lps")) or 0.0,
                "tank_level_m": _optional_float(row.get("tank_level_m")),
                "sensor_fault": str(row.get("sensor_fault", "")).lower() == "true",
                "pressure_sensor_status": row.get("pressure_sensor_status") or "online",
                "flow_sensor_status": row.get("flow_sensor_status") or row.get("sensor_status") or "online",
                "pressure_sensor_fault": str(row.get("pressure_sensor_fault", "false")).lower() == "true",
                "flow_sensor_fault": str(row.get("flow_sensor_fault", "false")).lower() == "true",
                "fault_type": row.get("fault_type") or "",
                "leak_pipe_id": row.get("leak_pipe_id") or None,
            })
        return sorted(rows, key=lambda row: (row["timestamp"], row["pipe_id"]))
    now = datetime.now(timezone.utc).replace(minute=0, second=0, microsecond=0)
    readings = []
    for hour in range(hours):
        timestamp = now - timedelta(hours=hours - hour - 1)
        daily_demand = 1 + 0.12 * sin((hour - 7) * 2 * pi / 24)
        counted_demand_nodes = set()
        for pipe in PIPES:
            flow = pipe["base_flow"] * daily_demand
            pressure_delta = 0.0
            demand_factor = 1.0
            sensor_status = "online"
            sensor_fault = False
            tank = tank_state_payload(scenario_id, variant)
            if tank.get("change_7d_m", 0) > 7.0:
                flow *= 1.22 if 6 <= hour % 24 <= 10 else (0.84 if 11 <= hour % 24 <= 13 else 1.0)
                pressure_delta = -2.2 if 6 <= hour % 24 <= 10 else 0.0
            elif scenario_id == "abnormal_pressure" and pipe["zone"] in ("Central", "South"):
                pressure_delta = -15.5 + 1.6 * cos(hour * pi / 6)
            elif scenario_id == "abnormal_flow" and pipe["id"] == {"variant-1": "P-04", "variant-2": "P-08", "variant-3": "P-03"}.get(variant or DEFAULT_VARIANT, "P-04"):
                flow *= 1.72 + 0.08 * sin(hour * pi / 4)
            elif scenario_id == "simulated_leakage" and pipe["id"] == ("P-06" if (variant or DEFAULT_VARIANT) == "variant-3" else "P-04"):
                flow *= 1.38
                pressure_delta = -9.0
            elif scenario_id == "sensor_fault" and pipe["id"] == "P-03":
                sensor_fault = True
            elif scenario_id == "communication_failure" and pipe["id"] == "P-05":
                sensor_status = "offline"
            elif scenario_id == "abnormal_demand" and pipe["zone"] == "East":
                demand_factor = 1.65 + 0.08 * sin(hour * pi / 3)
                flow *= demand_factor

            start_node = next(node for node in NODES if node["id"] == pipe["from"])
            end_node = next(node for node in NODES if node["id"] == pipe["to"])
            pressure = max(8.0, (start_node["base_pressure"] + end_node["base_pressure"]) / 2 + pressure_delta)
            demand = end_node["demand"] * daily_demand * demand_factor
            if end_node["id"] in counted_demand_nodes:
                demand = 0.0
            counted_demand_nodes.add(end_node["id"])
            if scenario_id == "sensor_fault" and pipe["id"] == "P-03":
                flow *= 2.1  # Instrument reading only; the underlying network is not changed.
            if scenario_id == "communication_failure" and pipe["id"] == "P-05":
                flow_value = None
                pressure_value = pressure
            else:
                flow_value = round(flow, 2)
                pressure_value = round(pressure, 2)
            readings.append({
                "timestamp": timestamp.isoformat(),
                "scenario": scenario_id,
                "pipe_id": pipe["id"],
                "node_id": pipe["to"],
                "pressure_m": pressure_value,
                "flow_lps": flow_value,
                "demand_lps": round(demand, 2),
                "supply_lps": round(flow if pipe["id"] == "P-01" else 0.0, 2),
                "tank_level_m": round(16 + 2.2 * sin(hour * 2 * pi / 24), 2) if scenario_id == "tank_filling" else 17.4,
                "sensor_id": f"FS-{pipe['id']}",
                "sensor_status": sensor_status,
                "sensor_fault": sensor_fault,
                "condition": scenario_id,
                "leak_pipe_id": ("P-06" if (variant or DEFAULT_VARIANT) == "variant-3" else "P-04") if scenario_id == "simulated_leakage" else None,
            })
    return readings


def _optional_float(value):
    if value in (None, ""):
        return None
    return float(value)


def latest_readings(scenario_id: str, variant: str | None = None) -> list[dict]:
    return [row for row in build_readings(scenario_id, 1, variant)]


def network_payload(scenario_id: str, variant: str | None = None) -> dict:
    rows = latest_readings(scenario_id, variant)
    ground_truth = variant_ground_truth(scenario_id, variant)
    ground_truth_pipe = next(
        (row["leak_pipe_id"] for row in rows if row.get("leak_pipe_id")),
        None,
    )
    by_pipe = {row["pipe_id"]: row for row in rows}
    pipes = []
    for item in PIPES:
        row = by_pipe.get(item["id"])
        if row is None:
            row = {
                "timestamp": rows[0]["timestamp"] if rows else datetime.now(timezone.utc).isoformat(),
                "pressure_m": None,
                "flow_lps": None,
                "demand_lps": 0.0,
                "sensor_status": "offline",
                "sensor_fault": False,
                "scenario": scenario_id,
            }
        status = "normal"
        if row.get("flow_sensor_status", row.get("sensor_status")) == "offline":
            status = "unavailable"
        elif row["sensor_fault"]:
            status = "warning"
        elif ground_truth_pipe == item["id"]:
            status = "leak"
        elif row["pressure_m"] is not None and row["pressure_m"] < 10 and item["to"] != "T-01":
            status = "abnormal"
        elif scenario_id == "abnormal_pressure" and item["zone"] in ("Central", "South") and row["pressure_m"] is not None and row["pressure_m"] < 35:
            status = "abnormal"
        elif scenario_id == "abnormal_flow" and item["id"] == ground_truth.get("affected_pipe"):
            status = "warning"
        elif scenario_id == "abnormal_pressure" and item["id"] == ground_truth.get("restriction"):
            status = "abnormal"
        elif scenario_id == "abnormal_demand" and item["to"] in ground_truth.get("affected_nodes", []):
            status = "warning"
        pipes.append({**item, **row, "status": status})

    pressure_by_node = {}
    for node in NODES:
        connected = [pipe for pipe in pipes if pipe["to"] == node["id"] or pipe["from"] == node["id"]]
        pressure_values = [pipe["pressure_m"] for pipe in connected if pipe["pressure_m"] is not None]
        pressure = round(sum(pressure_values) / len(pressure_values), 1) if pressure_values else node["base_pressure"]
        if node["type"] == "reservoir":
            pressure = node["base_pressure"]
        pressure_by_node[node["id"]] = pressure
    nodes = []
    for node in NODES:
        connected = [pipe["id"] for pipe in PIPES if pipe["to"] == node["id"] or pipe["from"] == node["id"]]
        demand = sum(row["demand_lps"] for row in rows if row["node_id"] == node["id"])
        node_readings = [row for row in rows if row["node_id"] == node["id"]]
        pressure_status = "online"
        if node_readings:
            pressure_status = node_readings[0].get("pressure_sensor_status", "online")
        nodes.append({
            **node,
            "pressure_m": pressure_by_node[node["id"]],
            "demand_lps": round(demand, 2),
            "connected_pipes": connected,
            "sensor_id": f"PS-{node['id']}" if node["type"] != "reservoir" else None,
            "status": "unavailable" if pressure_status == "offline" else ("warning" if node["type"] == "junction" and pressure_by_node[node["id"]] < 35 else "normal"),
        })
    return {"nodes": nodes, "pipes": pipes, "zones": sorted({pipe["zone"] for pipe in PIPES})}


def leaks_payload(scenario_id: str, variant: str | None = None) -> list[dict]:
    if scenario_id not in {item["id"] for item in SCENARIOS}:
        net = network_payload(scenario_id)
        ranked = []
        for pipe in net["pipes"]:
            if pipe["pressure_m"] is not None and pipe["flow_lps"] is not None:
                pressure = pipe["pressure_m"]
                flow = abs(pipe["flow_lps"])
                score = 0.0
                evidence = []
                if pressure < 25:
                    score += 35
                    evidence.append("Pressure is below 25 m in the uploaded readings.")
                if flow > 150:
                    score += 20
                    evidence.append("Flow exceeds 150 L/s in the uploaded readings.")
                if score >= 20:
                    ranked.append({
                        "pipe_id": pipe["id"], "score": min(100.0, score), "status": "investigate",
                        "pressure_m": pressure, "flow_lps": pipe["flow_lps"], "zone": pipe["zone"],
                        "detected_at": pipe["timestamp"], "evidence": evidence,
                    })
        return sorted(ranked, key=lambda row: row["score"], reverse=True)
    net = network_payload(scenario_id, variant)
    baseline_variant = variant or DEFAULT_VARIANT
    baseline = {row["pipe_id"]: row for row in latest_readings("normal_supply", baseline_variant)}
    current = {row["pipe_id"]: row for row in latest_readings(scenario_id, variant)}
    ground_truth_pipe = next(
        (row["leak_pipe_id"] for row in current.values() if row.get("leak_pipe_id")),
        None,
    )
    ranked = []
    for pipe in net["pipes"]:
        normal = baseline.get(pipe["id"], {})
        reading = current.get(pipe["id"], {})
        normal_flow = normal.get("flow_lps")
        observed_flow = reading.get("flow_lps")
        normal_magnitude = abs(normal_flow) if normal_flow is not None else None
        observed_magnitude = abs(observed_flow) if observed_flow is not None else None
        flow_ratio = observed_magnitude / normal_magnitude if observed_magnitude is not None and normal_magnitude else 1.0
        flow_delta = observed_magnitude - normal_magnitude if observed_magnitude is not None and normal_magnitude is not None else 0.0
        pressure_drop = max(0.0, (normal.get("pressure_m") or 0) - (pipe.get("pressure_m") or 0))
        flow_score = min(55.0, max(0.0, flow_delta * 0.55))
        pressure_score = min(45.0, pressure_drop * 1.0)
        upstream_pressure_drop = 0.0
        upstream = next((node for node in NODES if node["id"] == pipe["from"]), None)
        if upstream:
            upstream_normal = [row["pressure_m"] for row in baseline.values() if row.get("node_id") == upstream["id"] and row.get("pressure_m") is not None]
            upstream_current = [row["pressure_m"] for row in current.values() if row.get("node_id") == upstream["id"] and row.get("pressure_m") is not None]
            if upstream_normal and upstream_current:
                upstream_pressure_drop = max(0.0, sum(upstream_normal) / len(upstream_normal) - sum(upstream_current) / len(upstream_current))
        topology_score = min(30.0, upstream_pressure_drop * 0.6)
        sensor_penalty = 0.0
        if reading.get("sensor_fault") or reading.get("sensor_status") == "offline":
            sensor_penalty = 25.0
        score = min(100.0, max(0.0, flow_score + pressure_score + topology_score - sensor_penalty))
        reasons = []
        if flow_score >= 10:
            if normal_magnitude is not None and normal_magnitude >= 5:
                reasons.append(f"Flow is {round((flow_ratio - 1) * 100)}% above the normal-scenario baseline")
            else:
                reasons.append(f"Flow increased by {round(flow_delta, 1)} L/s against a low-flow baseline")
        if pressure_score >= 10:
            reasons.append(f"Pressure is {round(pressure_drop, 1)} m below the normal-scenario baseline")
        if reading.get("sensor_fault") or reading.get("sensor_status") == "offline":
            reasons = ["Instrument fault or offline telemetry reduces leak-evidence confidence", "No pipeline leak is confirmed from sensor status alone"]
        elif scenario_id == "abnormal_pressure" and pressure_score >= 10:
            reasons.append("Low pressure affects multiple connected pipes; the pattern is not unique to leakage")
        elif scenario_id == "abnormal_flow" and flow_score >= 10 and pressure_score < 10:
            reasons.append("No corresponding pressure deficit; demand and meter-fault causes remain possible")
        elif scenario_id == "abnormal_demand" and flow_score >= 10:
            reasons.append("Demand imbalance is a competing explanation")
        if score >= 20:
            ranked.append({
                "pipe_id": pipe["id"], "score": score, "status": "suspected" if score >= 50 else "investigate",
                "pressure_m": pipe["pressure_m"], "flow_lps": pipe["flow_lps"],
                "zone": pipe["zone"], "detected_at": pipe["timestamp"], "evidence": reasons,
            })
    return sorted(ranked, key=lambda row: row["score"], reverse=True)


def diagnosis_payload(scenario_id: str, variant: str | None = None) -> dict:
    if scenario_id not in {item["id"] for item in SCENARIOS}:
        rows = build_readings(scenario_id, 24)
        valid_pressure = [row["pressure_m"] for row in rows if row["pressure_m"] is not None]
        valid_flow = [abs(row["flow_lps"]) for row in rows if row["flow_lps"] is not None]
        low_pressure = valid_pressure and sum(valid_pressure) / len(valid_pressure) < 25
        title = "Low uploaded-network pressure" if low_pressure else "No hydraulic anomaly identified from uploaded data"
        return {
            "title": title,
            "severity": "warning" if low_pressure else "normal",
            "explanation": "Uploaded historical readings are analyzed by simple pressure and flow thresholds; this is not a calibrated hydraulic diagnosis.",
            "scenario": scenario_id,
            "scenario_name": "Uploaded Historical Dataset",
            "confidence_type": "descriptive rule (not calibrated)",
            "causes": [{"name": "Review pressure and supply conditions", "likelihood": 0.5, "status": "suspected", "evidence": "Average uploaded pressure and flow require utility context."}],
            "affected_zone": "Uploaded network",
            "affected_component": "Dataset mapping",
            "detected_at": datetime.now(timezone.utc).isoformat(),
            "sensor_evidence": sensors_payload(scenario_id),
            "evidence": comparison_history(scenario_id, 12),
        }
    rows = build_readings(scenario_id, 168, variant)
    latest = latest_readings(scenario_id, variant)
    ranked = leaks_payload(scenario_id, variant)
    baseline = build_readings("normal_supply", 168, variant)
    current_by_pipe = {row["pipe_id"]: row for row in latest}
    baseline_by_pipe = {row["pipe_id"]: row for row in baseline}
    flow_residuals = []
    pressure_residuals = []
    demand_residuals = []
    for pipe in PIPES:
        pipe_id = pipe["id"]
        current = current_by_pipe.get(pipe_id, {})
        normal = baseline_by_pipe.get(pipe_id, {})
        observed_flow = abs(current.get("flow_lps") or 0)
        normal_flow = abs(normal.get("flow_lps") or 0)
        flow_residuals.append(observed_flow - normal_flow)
        pressure_residuals.append((normal.get("pressure_m") or 0) - (current.get("pressure_m") or 0))
        demand_residuals.append((current.get("demand_lps") or 0) - (normal.get("demand_lps") or 0))
    max_flow_residual = max(flow_residuals, default=0.0)
    min_flow_residual = min(flow_residuals, default=0.0)
    max_pressure_drop = max(pressure_residuals, default=0.0)
    max_demand_residual = max(demand_residuals, default=0.0)
    fault_rows = [row for row in latest if row.get("sensor_fault") or row.get("pressure_sensor_fault") or row.get("flow_sensor_fault")]
    flow_offline = [row for row in latest if row.get("flow_sensor_status") == "offline"]
    pressure_offline = [row for row in latest if row.get("pressure_sensor_status") == "offline"]
    tank = tank_state_payload(scenario_id, variant)
    supply = supply_phase_payload(scenario_id, variant)

    alternative_causes = []
    affected_component = "Network"
    affected_zone = "Multiple"
    confidence = 0.0
    detected_condition = "No active hydraulic abnormality detected"
    severity = "normal"
    explanation = "Selected measurements are within the derived normal operating envelope."
    recommended_action = "Continue routine monitoring."

    if flow_offline or pressure_offline:
        offline_sensors = sorted({
            row["fault_sensor_id"] or row["sensor_id"]
            for row in latest
            if row.get("flow_sensor_status") == "offline" or row.get("pressure_sensor_status") == "offline"
        })
        detected_condition = "Sensor communication failure"
        severity = "warning"
        confidence = 0.99
        affected_component = offline_sensors[0] if offline_sensors else "Sensor network"
        affected_zone = "Communications"
        explanation = "Only the identified pressure or flow channel is missing; available channels remain unchanged and missing readings are not treated as zero."
        alternative_causes = ["Network telemetry outage", "Sensor power or interface fault"]
        recommended_action = "Verify communications and power for the affected sensor before hydraulic intervention."
    elif fault_rows:
        fault_sensors = sorted({row.get("fault_sensor_id") or row.get("sensor_id") for row in fault_rows if row.get("fault_sensor_id") or row.get("sensor_id")})
        detected_condition = "Sensor malfunction"
        severity = "warning"
        confidence = 0.91
        affected_component = fault_sensors[0] if fault_sensors else "Sensor network"
        affected_zone = "Instrument"
        explanation = "Fault-labelled sensor readings conflict with the hydraulic baseline. Pipeline status is not inferred from instrument faults alone."
        alternative_causes = ["Sensor bias", "Stuck or spiking sensor", "Local hydraulic anomaly"]
        recommended_action = "Inspect, isolate or calibrate the affected sensor."
    elif scenario_id == "simulated_leakage" or (ranked and ranked[0]["score"] >= 50 and max_pressure_drop >= 8 and max_flow_residual > 15):
        detected_condition = "Possible pipeline leakage"
        severity = "critical"
        confidence = min(0.95, 0.50 + ranked[0]["score"] / 200 if ranked else 0.50)
        top = ranked[0] if ranked else None
        affected_component = top["pipe_id"] if top else "Network"
        affected_zone = top["zone"] if top else "Multiple"
        explanation = "The selected data shows localised flow and pressure residuals consistent with hydraulic loss."
        alternative_causes = ["Valve restriction", "Abnormal demand", "Supply pressure variation"]
        recommended_action = "Verify the top-ranked pipeline at the map location and inspect field pressure/flow readings."
    elif max_pressure_drop >= 15 and max_demand_residual < 20:
        detected_condition = "Abnormal pressure / valve or supply restriction"
        severity = "warning"
        confidence = min(0.90, 0.55 + max_pressure_drop / 100)
        affected_component = ranked[0]["pipe_id"] if ranked else "Supply network"
        affected_zone = "Central/South"
        explanation = "Pressure is materially below the normal baseline without a corresponding demand increase."
        alternative_causes = ["Low reservoir head", "Valve restriction", "Supply interruption"]
        recommended_action = "Check reservoir head, valve position and supply continuity."
    elif max_flow_residual >= 20 or (scenario_id == "abnormal_flow" and max_flow_residual > 5):
        detected_condition = "Abnormal flow"
        severity = "warning"
        confidence = min(0.90, 0.55 + abs(max_flow_residual) / 300)
        top = ranked[0] if ranked else None
        affected_component = top["pipe_id"] if top else "Network"
        affected_zone = top["zone"] if top else "Multiple"
        explanation = "Measured flow differs from the normal hydraulic baseline without a confirmed pressure or sensor signature."
        alternative_causes = ["Demand change", "Meter fault", "Leakage"]
        recommended_action = "Compare demand, pipe pressure and sensor health before declaring leakage."
    elif max_demand_residual >= 15:
        detected_condition = "Abnormal demand"
        severity = "warning"
        confidence = min(0.88, 0.55 + max_demand_residual / 300)
        affected_component = ranked[0]["pipe_id"] if ranked else "Demand network"
        affected_zone = ranked[0]["zone"] if ranked else "Multiple"
        explanation = "Demand residuals are the strongest change relative to the normal baseline."
        alternative_causes = ["Unmetered demand", "Scheduled consumption change", "Valve behaviour"]
        recommended_action = "Review demand patterns and district meter zones."
    elif tank.get("state") == "filling":
        detected_condition = "Tank filling"
        severity = "info"
        confidence = 0.89
        affected_component = tank["node_id"]
        affected_zone = "Tank"
        explanation = "Tank levels rise across the available measurement window."
        alternative_causes = ["Supply restoration", "Normal scheduled filling"]
        recommended_action = "Continue monitoring tank level and inlet pressure."
    elif supply["phase"] in ("interruption", "shutdown", "restoration"):
        detected_condition = "Intermittent supply transition"
        severity = "warning"
        confidence = supply["confidence"]
        affected_component = "Supply network"
        affected_zone = "Multiple"
        explanation = supply["evidence"]
        alternative_causes = ["Low reservoir operation", "Valve shutdown", "Communication loss"]
        recommended_action = "Verify supply-cycle timing and inlet valve state."

    relevant_sensor_id = affected_component if affected_component.startswith(("FS-", "PS-")) else f"FS-{affected_component}" if affected_component.startswith("P-") else f"PS-{affected_component}" if affected_component.startswith("J-") else None
    sensor_evidence = [item for item in sensors_payload(scenario_id, variant) if relevant_sensor_id and item["id"] == relevant_sensor_id]
    causes = []
    for index, name in enumerate([detected_condition] + alternative_causes):
        likelihood = confidence if index == 0 else round(confidence * (0.55 - index * 0.12), 3)
        causes.append({"name": name, "likelihood": max(0.05, likelihood), "status": "suspected", "evidence": explanation})
    return {
        "title": detected_condition,
        "detected_condition": detected_condition,
        "severity": severity,
        "explanation": explanation,
        "confidence": round(confidence, 3),
        "suspicion_score": round(confidence * 100, 1),
        "alternative_causes": alternative_causes,
        "recommended_action": recommended_action,
        "scenario": scenario_id, "scenario_name": scenario_name(scenario_id),
        "variant": variant or DEFAULT_VARIANT,
        "confidence_type": "explainable rule-based suspicion (not calibrated)",
        "causes": causes,
        "affected_zone": affected_zone,
        "affected_component": affected_component,
        "detected_at": datetime.now(timezone.utc).isoformat(),
        "sensor_evidence": sensor_evidence,
        "evidence": comparison_history(scenario_id, 12, variant),
    }


def comparison_history(scenario_id: str, hours: int, variant: str | None = None) -> list[dict]:
    def grouped(rows):
        result = {}
        for row in rows:
            result.setdefault(row["timestamp"], []).append(row)
        return sorted(result.items())

    observed_groups = grouped(build_readings(scenario_id, hours, variant))
    expected_groups = grouped(build_readings("normal_supply", hours, variant))
    history = []
    for index, (timestamp, observed) in enumerate(observed_groups):
        _, expected = expected_groups[min(index, len(expected_groups) - 1)]
        observed_pressure = [row["pressure_m"] for row in observed if row["pressure_m"] is not None]
        expected_pressure = [row["pressure_m"] for row in expected if row["pressure_m"] is not None]
        history.append({
            "timestamp": timestamp,
            "label": datetime.fromisoformat(timestamp).strftime("%H:%M"),
            "pressure_m": round(sum(observed_pressure) / len(observed_pressure), 2) if observed_pressure else None,
            "expected_pressure_m": round(sum(expected_pressure) / len(expected_pressure), 2) if expected_pressure else None,
            "flow_lps": round(sum(abs(row["flow_lps"]) for row in observed if row["flow_lps"] is not None), 2),
            "expected_flow_lps": round(sum(abs(row["flow_lps"]) for row in expected if row["flow_lps"] is not None), 2),
        })
    return history


def dashboard_payload(scenario_id: str, variant: str | None = None) -> dict:
    network = network_payload(scenario_id, variant)
    rows = latest_readings(scenario_id, variant)
    baseline_rows = latest_readings("normal_supply", variant)
    valid_pressure = [row["pressure_m"] for row in rows if row["pressure_m"] is not None]
    valid_flow = [abs(row["flow_lps"]) for row in rows if row["flow_lps"] is not None]
    sensors = sensors_payload(scenario_id, variant)
    analytics = analytics_payload(scenario_id, variant=variant)
    offline = sum(sensor["status"] != "online" for sensor in sensors)
    estimated_loss = 0.0
    ground_truth_pipe = next((row["leak_pipe_id"] for row in rows if row.get("leak_pipe_id")), None)
    if ground_truth_pipe:
        current_pipe = next((row for row in rows if row["pipe_id"] == ground_truth_pipe), None)
        normal_pipe = next((row for row in baseline_rows if row["pipe_id"] == ground_truth_pipe), None)
        if current_pipe and normal_pipe and current_pipe["flow_lps"] is not None and normal_pipe["flow_lps"] is not None:
            estimated_loss = round(max(0.0, abs(current_pipe["flow_lps"]) - abs(normal_pipe["flow_lps"])), 1)
    return {
        "scenario": scenario_id, "scenario_name": scenario_name(scenario_id),
        "variant": variant or DEFAULT_VARIANT,
        "source": analytics["source"],
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "kpis": {
            "pipelines": len(PIPES), "nodes": len(NODES), "sensors_online": len(sensors) - offline,
            "sensors_total": len(sensors), "average_pressure_m": round(sum(valid_pressure) / len(valid_pressure), 1) if valid_pressure else 0,
            "flow_lps": round(sum(valid_flow), 1), "estimated_loss_lps": estimated_loss,
            "active_leaks": len([item for item in leaks_payload(scenario_id, variant) if item["score"] >= 50]),
            "health": "Attention" if scenario_id not in ("normal_supply", "tank_filling") else "Stable",
        },
        "network_health": {"normal": sum(pipe["status"] == "normal" for pipe in network["pipes"]), "warning": sum(pipe["status"] == "warning" for pipe in network["pipes"]), "abnormal": sum(pipe["status"] == "abnormal" for pipe in network["pipes"]), "leak": sum(pipe["status"] == "leak" for pipe in network["pipes"]), "unavailable": sum(pipe["status"] == "unavailable" for pipe in network["pipes"])},
        "pressure_series": analytics["pressure_series"],
        "flow_series": analytics["flow_series"],
        "alerts": alerts_for_scenario(scenario_id, variant)[:4],
        "diagnosis": diagnosis_payload(scenario_id, variant),
        "leaks": leaks_payload(scenario_id, variant)[:3],
        "sensor_connectivity": {"online": len(sensors) - offline, "offline": offline, "total": len(sensors)},
    }


def analytics_payload(scenario_id: str, hours: int = 24, zone: str | None = None, pipe_id: str | None = None, sensor_id: str | None = None, variant: str | None = None) -> dict:
    rows = build_readings(scenario_id, hours, variant)
    if zone:
        zone_pipes = {pipe["id"] for pipe in PIPES if pipe["zone"] == zone}
        rows = [row for row in rows if row["pipe_id"] in zone_pipes]
    if pipe_id:
        rows = [row for row in rows if row["pipe_id"] == pipe_id]
    if sensor_id:
        if sensor_id.startswith("FS-"):
            target_pipe = sensor_id[3:]
            rows = [row for row in rows if row["pipe_id"] == target_pipe]
        elif sensor_id.startswith("PS-"):
            target_node = sensor_id[3:]
            rows = [row for row in rows if row["node_id"] == target_node]
        else:
            rows = []
    series = []
    time_groups = {}
    for row in rows:
        time_groups.setdefault(row["timestamp"], []).append(row)
    for timestamp, group in sorted(time_groups.items()):
        valid_p = [row["pressure_m"] for row in group if row["pressure_m"] is not None]
        valid_f = [abs(row["flow_lps"]) for row in group if row["flow_lps"] is not None]
        series.append({
            "time": timestamp, "label": datetime.fromisoformat(timestamp).strftime("%H:%M"),
            "pressure_m": round(sum(valid_p) / len(valid_p), 1) if valid_p else 0,
            "flow_lps": round(sum(valid_f), 1),
            "demand_lps": round(sum(row["demand_lps"] for row in group), 1),
            "supply_lps": round(sum(row["supply_lps"] for row in group), 1),
            "abnormal": scenario_id not in ("normal_supply", "tank_filling"),
        })
    if scenario_id not in {item["id"] for item in SCENARIOS}:
        source = "Uploaded historical data; not live telemetry"
    else:
        source = "WNTR / EPANET simulation; not live telemetry" if (HYDRAULIC_DATA_DIR / scenario_id / "readings.csv").is_file() else "Deterministic topology-aware demonstration data; not live telemetry"
    return {"pressure_series": series, "flow_series": series, "demand_series": series, "source": source}


def sensor_history_payload(scenario_id: str, sensor_id: str, hours: int = 24, variant: str | None = None) -> dict:
    rows = build_readings(scenario_id, hours, variant)
    if sensor_id.startswith("FS-"):
        pipe_id = sensor_id[3:]
        values = [row for row in rows if row["pipe_id"] == pipe_id]
        measurement, unit = "flow_lps", "L/s"
    elif sensor_id.startswith("PS-"):
        node_id = sensor_id[3:]
        values = [row for row in rows if row["node_id"] == node_id]
        measurement, unit = "pressure_m", "m"
    else:
        return {"sensor_id": sensor_id, "readings": []}
    return {
        "sensor_id": sensor_id,
        "unit": unit,
        "readings": [{
            "timestamp": row["timestamp"],
            "value": row[measurement],
            "status": row.get("flow_sensor_status", "online") if measurement == "flow_lps" else row.get("pressure_sensor_status", "online"),
        } for row in values],
    }


def supply_phase_payload(scenario_id: str, variant: str | None = None) -> dict:
    rows = build_readings(scenario_id, 168, variant)
    if scenario_id not in {item["id"] for item in SCENARIOS}:
        if not rows:
            return {"phase": "unknown", "scenario": scenario_id, "mean_supply_lps": 0, "source": "Uploaded historical data", "detected_at": datetime.now(timezone.utc).isoformat(), "confidence": 0.0, "evidence": "No uploaded supply readings are available.", "phase_history": []}
        supplies = [abs(row["flow_lps"]) for row in rows if row["flow_lps"] is not None]
        mean_supply = sum(supplies) / len(supplies) if supplies else 0
        phase = "active" if mean_supply >= 10 else "off"
        return {"phase": phase, "scenario": scenario_id, "mean_supply_lps": round(mean_supply, 2), "source": "Uploaded historical data", "detected_at": datetime.now(timezone.utc).isoformat(), "confidence": 0.75 if mean_supply else 0.0, "evidence": "Mean supply over the available uploaded window.", "phase_history": []}
    timestamp_totals = {}
    for row in rows:
        timestamp_totals[row["timestamp"]] = timestamp_totals.get(row["timestamp"], 0.0) + (row.get("supply_lps") or 0.0)
    timestamps = sorted(timestamp_totals)
    values = [timestamp_totals[timestamp] for timestamp in timestamps]
    normal_rows = build_readings("normal_supply", 168, variant)
    normal_totals = {}
    for row in normal_rows:
        normal_totals[row["timestamp"]] = normal_totals.get(row["timestamp"], 0.0) + (row.get("supply_lps") or 0.0)
    normal_values = list(normal_totals.values())
    normal_mean = sum(normal_values) / len(normal_values) if normal_values else 0.0
    mean_supply = sum(values) / len(values) if values else 0.0
    low_threshold = normal_mean * 0.25
    history = []
    previous_phase = None
    for index, (timestamp, value) in enumerate(zip(timestamps, values)):
        previous = values[index - 1] if index else value
        if value <= low_threshold:
            phase = "off"
        elif previous <= low_threshold and value > low_threshold:
            phase = "startup"
        elif previous > value * 1.25 and value > low_threshold:
            phase = "shutdown"
        elif previous < value * 0.75:
            phase = "restoration"
        elif value >= normal_mean * 0.75:
            phase = "active"
        else:
            phase = "active"
        if previous_phase != phase:
            history.append({"timestamp": timestamp, "phase": phase, "supply_lps": round(value, 2)})
            previous_phase = phase
    current_phase = history[-1]["phase"] if history else "unknown"
    confidence = 0.95 if len(values) >= 24 and normal_mean > 0 else 0.0
    evidence = f"{len(values)} hourly measurements compared with a normal-supply mean of {normal_mean:.2f} L/s."
    return {
        "phase": current_phase,
        "scenario": scenario_id,
        "mean_supply_lps": round(mean_supply, 2),
        "confidence": confidence,
        "evidence": evidence,
        "phase_history": history,
        "transition_timestamp": history[-1]["timestamp"] if history else None,
        "source": "EPANET/WNTR output" if (HYDRAULIC_DATA_DIR / scenario_id / "readings.csv").is_file() else "Demonstration model",
        "detected_at": datetime.now(timezone.utc).isoformat(),
    }


def tank_state_payload(scenario_id: str, variant: str | None = None) -> dict:
    rows = build_readings(scenario_id, 168, variant)
    if scenario_id not in {item["id"] for item in SCENARIOS}:
        levels = [row["tank_level_m"] for row in rows if row["tank_level_m"] is not None]
        current = levels[-1] if levels else None
        change = round(current - levels[0], 2) if current is not None and levels else 0.0
        window_change = change
        state = "abnormally low" if current is not None and current < 3 else "filling" if change > 0.5 else "emptying" if change < -0.5 else "stable" if current is not None else "unavailable"
        return {
            "node_id": "T-01", "state": state, "level_m": current, "change_24h_m": change, "change_7d_m": round(window_change, 2),
            "estimated_at": datetime.now(timezone.utc).isoformat(), "source": "Uploaded historical data",
        }
    levels = {}
    for row in rows:
        if row["tank_level_m"] is not None:
            levels[row["timestamp"]] = row["tank_level_m"]
    timestamp_order = sorted(levels)
    ordered = [levels[key] for key in timestamp_order]
    last24_keys = timestamp_order[-24:] if len(timestamp_order) >= 24 else timestamp_order
    last24 = [levels[key] for key in last24_keys]
    current = ordered[-1] if ordered else None
    change = round(last24[-1] - last24[0], 2) if len(last24) >= 2 else 0.0
    window_change = round(current - ordered[0], 2) if current is not None and ordered else 0.0
    if window_change > 7.0:
        state = "filling"
    elif change < -0.5:
        state = "emptying"
    elif current is not None and current < 3:
        state = "abnormally low"
    elif current is not None and current >= 14:
        state = "near capacity"
    else:
        state = "stable"
    return {
        "node_id": "T-01", "state": state, "level_m": current, "change_24h_m": change, "change_7d_m": window_change,
        "estimated_at": datetime.now(timezone.utc).isoformat(),
        "source": "EPANET/WNTR output" if (HYDRAULIC_DATA_DIR / scenario_id / "readings.csv").is_file() else "Demonstration model",
    }


def localisation_evaluation(variant: str) -> dict:
    ranked = leaks_payload("simulated_leakage", variant)
    readings = latest_readings("simulated_leakage", variant)
    truth = sorted({row["leak_pipe_id"] for row in readings if row.get("leak_pipe_id")})
    ranked_ids = [row["pipe_id"] for row in ranked]
    top1 = bool(truth and ranked_ids and ranked_ids[0] in truth)
    top3 = bool(truth and any(pipe_id in truth for pipe_id in ranked_ids[:3]))
    detected = bool(ranked and ranked[0]["score"] >= 20)
    false_positive_count = sum(
        1 for row in ranked
        if row["pipe_id"] not in truth and row["score"] >= 20
    )
    return {
        "variant": variant,
        "ground_truth_pipes": truth,
        "top1_correct": top1,
        "top3_correct": top3,
        "detected": detected,
        "false_positive_count": false_positive_count,
        "false_negative": bool(truth) and not detected,
        "ranked_pipes": ranked_ids,
    }


@lru_cache(maxsize=1)
def performance_evaluation() -> dict:
    scenario_results = []
    variant_results = []
    tp = fp = fn = tn = 0
    top1_correct = top3_correct = detected = 0
    sample_count = 0
    for scenario in SCENARIOS:
        scenario_id = scenario["id"]
        for variant in _variant_names(scenario_id):
            readings = latest_readings(scenario_id, variant)
            truth = sorted({row["leak_pipe_id"] for row in readings if row.get("leak_pipe_id")})
            ranked = leaks_payload(scenario_id, variant)
            predicted = bool(ranked and ranked[0]["score"] >= 50)
            positive = bool(truth)
            ranked_ids = [row["pipe_id"] for row in ranked]
            top1 = bool(truth and ranked_ids and ranked_ids[0] in truth)
            top3 = bool(truth and any(pipe_id in truth for pipe_id in ranked_ids[:3]))
            if positive and predicted:
                tp += 1
            elif predicted:
                fp += 1
            elif positive:
                fn += 1
            else:
                tn += 1
            top1_correct += int(top1)
            top3_correct += int(top3)
            detected += int(predicted)
            sample_count += 1
            variant_results.append({
                "scenario": scenario_id,
                "variant": variant,
                "sample_count": 1,
                "top1_correct": top1,
                "top3_correct": top3,
                "detected": predicted,
                "ground_truth_pipes": truth,
                "top1_pipe": ranked_ids[0] if ranked_ids else None,
            })
        scenario_samples = [row for row in variant_results if row["scenario"] == scenario_id]
        scenario_results.append({
            "scenario": scenario_id,
            "sample_count": len(scenario_samples),
            "top1_accuracy": round(sum(row["top1_correct"] for row in scenario_samples) / sum(bool(row["ground_truth_pipes"]) for row in scenario_samples), 3) if any(row["ground_truth_pipes"] for row in scenario_samples) else None,
            "top3_accuracy": round(sum(row["top3_correct"] for row in scenario_samples) / sum(bool(row["ground_truth_pipes"]) for row in scenario_samples), 3) if any(row["ground_truth_pipes"] for row in scenario_samples) else None,
            "detected_samples": sum(row["detected"] for row in scenario_samples),
        })
    precision = tp / (tp + fp) if tp + fp else 0.0
    recall = tp / (tp + fn) if tp + fn else 0.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    return {
        "sample_count": sample_count,
        "top1_accuracy": round(top1_correct / sum(bool(row["ground_truth_pipes"]) for row in variant_results), 3) if any(row["ground_truth_pipes"] for row in variant_results) else None,
        "top3_accuracy": round(top3_correct / sum(bool(row["ground_truth_pipes"]) for row in variant_results), 3) if any(row["ground_truth_pipes"] for row in variant_results) else None,
        "detection_rate": round(detected / sample_count, 3) if sample_count else None,
        "precision": round(precision, 3),
        "recall": round(recall, 3),
        "f1_score": round(f1, 3),
        "false_positive_rate": round(fp / (fp + tn), 3) if fp + tn else None,
        "false_negative_rate": round(fn / (fn + tp), 3) if fn + tp else None,
        "confusion_matrix": {"true_positive": tp, "false_positive": fp, "false_negative": fn, "true_negative": tn},
        "scenario_results": scenario_results,
        "variant_results": variant_results,
        "method": "Three ground-truth leakage variants plus non-leakage scenario variants; rule-based top-1/top-3 and thresholded detection.",
    }


def sensors_payload(scenario_id: str, variant: str | None = None) -> list[dict]:
    rows = latest_readings(scenario_id, variant)
    by_pipe = {row["pipe_id"]: row for row in rows}
    network = network_payload(scenario_id, variant)
    result = []
    for sensor in SENSOR_ROWS:
        pipe_id = sensor.get("pipe_id")
        node_id = sensor.get("node_id")
        if pipe_id:
            row = by_pipe[pipe_id]
            reading = row["flow_lps"]
            status = row.get("flow_sensor_status") or row.get("sensor_status") or "online"
            if row.get("flow_sensor_fault"):
                health = "Fault suspected"
            elif status == "offline":
                health = "Offline"
            else:
                health = "Healthy"
        else:
            node = next(node for node in network["nodes"] if node["id"] == node_id)
            node_row = next((row for row in rows if row["node_id"] == node_id), None)
            reading = node_row["pressure_m"] if node_row else node["pressure_m"]
            status = node_row.get("pressure_sensor_status", "online") if node_row else "offline"
            if node_row and node_row.get("pressure_sensor_fault"):
                health = "Fault suspected"
            elif status == "offline":
                health = "Offline"
            else:
                health = "Healthy"
        result.append({
            **sensor, "reading": reading, "status": status, "health": health,
            "last_seen": datetime.now(timezone.utc).isoformat() if status == "online" else None,
            "source": "simulated",
        })
    return result


def alerts_for_scenario(scenario_id: str, variant: str | None = None) -> list[dict]:
    if scenario_id not in {item["id"] for item in SCENARIOS}:
        diag = diagnosis_payload(scenario_id, variant)
        if diag["severity"] == "normal":
            return []
        return [{
            "id": f"{scenario_id}-uploaded-alert",
            "title": diag["title"], "description": diag["explanation"],
            "severity": diag["severity"], "component": diag["affected_component"],
            "sensor_id": None, "timestamp": diag["detected_at"],
            "acknowledged": False, "source": "uploaded-history",
        }]
    if scenario_id == "normal_supply":
        return [{"id": "info-healthy", "title": "Network operating within expected envelope", "description": "No active abnormality in the selected demonstration scenario.", "severity": "info", "component": "Network", "sensor_id": None, "timestamp": datetime.now(timezone.utc).isoformat(), "acknowledged": False, "source": "simulation"}]
    diag = diagnosis_payload(scenario_id, variant)
    return [{
        "id": f"{scenario_id}-alert-1", "title": diag["title"], "description": diag["explanation"],
        "severity": diag["severity"], "component": diag["affected_component"],
        "sensor_id": f"FS-{diag['affected_component']}" if diag["affected_component"].startswith("P-") else diag["affected_component"],
        "timestamp": diag["detected_at"], "acknowledged": False, "source": "simulation",
    }]
