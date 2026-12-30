from __future__ import annotations

import csv
import io
import json
import math
import os
import uuid
from datetime import datetime, timezone
from pathlib import Path

from fastapi import Depends, FastAPI, File, HTTPException, Query, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, Response
from pydantic import BaseModel

from . import db, engine, dataset_validation

ROOT = Path(__file__).resolve().parents[2]
DATA_ROOT = db.DATA_DIR
SIMULATION_DIR = DATA_ROOT / "simulation"
UPLOAD_DIR = DATA_ROOT / "raw" / "uploads"
MAX_UPLOAD_BYTES = 15 * 1024 * 1024


class DatasetMapping(BaseModel):
    timestamp: str = "timestamp"
    node_id: str | None = "node_id"
    pipe_id: str | None = "pipe_id"
    sensor_id: str | None = "sensor_id"
    pressure_m: str | None = "pressure_m"
    flow_lps: str | None = "flow_lps"
    demand_lps: str | None = "demand_lps"
    tank_level_m: str | None = "tank_level_m"
    pressure_unit: str = "m"
    flow_unit: str = "L/s"
    demand_unit: str = "L/s"
    tank_unit: str = "m"
    sensor_status: str | None = "sensor_status"
    sensor_fault: str | None = "sensor_fault"
    fault_type: str | None = "fault_type"
    simulation_variant: str | None = "simulation_variant"
    condition: str | None = "condition"
    leak_pipe_id: str | None = "leak_pipe_id"
    sensor_type: str | None = "sensor_type"
    pressure_sensor_status: str | None = "pressure_sensor_status"
    flow_sensor_status: str | None = "flow_sensor_status"
    pressure_sensor_fault: str | None = "pressure_sensor_fault"
    flow_sensor_fault: str | None = "flow_sensor_fault"

app = FastAPI(title="JALRAKSHAK API", version="1.0.0", description="Scenario-aware water network monitoring and diagnosis API.")
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        origin.strip()
        for origin in os.environ.get(
            "JALRAKSHAK_CORS_ORIGINS",
            "http://localhost:5173,http://127.0.0.1:5173,http://localhost:5174,http://127.0.0.1:5174,http://localhost:5175,http://127.0.0.1:5175",
        ).split(",")
        if origin.strip()
    ],
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)


@app.exception_handler(ValueError)
async def value_error_handler(request, exc: ValueError) -> dict:
    return JSONResponse(status_code=400, content={"detail": str(exc)})


def prepare_builtin_datasets() -> None:
    SIMULATION_DIR.mkdir(parents=True, exist_ok=True)
    for scenario in engine.SCENARIOS:
        rows = engine.build_readings(scenario["id"], 24)
        demo_target = SIMULATION_DIR / f"{scenario['id']}.csv"
        if not demo_target.exists():
            with demo_target.open("w", newline="", encoding="utf-8") as stream:
                writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
                writer.writeheader()
                writer.writerows(rows)
        hydraulic_target = SIMULATION_DIR / scenario["id"] / "readings.csv"
        has_hydraulic_output = hydraulic_target.is_file()
        metadata_target = SIMULATION_DIR / scenario["id"] / "metadata.json"
        if has_hydraulic_output:
            with hydraulic_target.open("r", newline="", encoding="utf-8") as stream:
                record_count = sum(1 for _ in csv.reader(stream)) - 1
        else:
            record_count = len(rows)
        metadata = {}
        if metadata_target.is_file():
            try:
                metadata = json.loads(metadata_target.read_text(encoding="utf-8"))
                record_count = metadata.get("record_count", record_count)
            except json.JSONDecodeError:
                metadata = {}
        db.record_dataset({
            "id": scenario["id"], "name": scenario["name"], "scenario": scenario["id"],
            "source": "WNTR / EPANET hydraulic simulation (sensor faults applied post-simulation)" if has_hydraulic_output else "Deterministic topology-aware demonstration model (not EPANET output or live telemetry)",
            "record_count": record_count,
            "created_at": datetime.now(timezone.utc).isoformat(),
            "file_path": str(hydraulic_target if has_hydraulic_output else demo_target), "status": "ready",
            "mapping": metadata.get("units"),
            "provenance": {"type": "WNTR/EPANET simulation" if has_hydraulic_output else "Synthetic demonstration", "network_model": "data/networks/demo_network.inp", "source_file": str(hydraulic_target.relative_to(ROOT)).replace("\\", "/") if has_hydraulic_output else str(demo_target.relative_to(ROOT)).replace("\\", "/"), "version": 1},
        })
    if db.active_dataset() is None:
        db.activate_dataset("normal_supply")


@app.on_event("startup")
def startup() -> None:
    db.initialize()
    prepare_builtin_datasets()


@app.get("/api/health")
def health() -> dict:
    return {"status": "ok", "service": "jalrakshak-api", "data_mode": "simulation", "timestamp": datetime.now(timezone.utc).isoformat()}




@app.get("/api/scenarios")
def scenarios() -> list[dict]:
    return [
        {
            **scenario,
            "variants": engine.scenario_variants(scenario["id"]),
        }
        for scenario in engine.SCENARIOS
    ]


def validated_scenario(scenario: str = Query("normal_supply")) -> str:
    known = {item["id"] for item in engine.SCENARIOS}
    dataset = db.get_dataset(scenario) if scenario not in known else None
    if scenario not in known and not dataset:
        raise HTTPException(status_code=400, detail=f"Unknown scenario '{scenario}'.")
    if dataset and dataset["status"] not in ("validated", "active"):
        raise HTTPException(status_code=400, detail="Dataset is not validated and cannot be selected.")
    return scenario


@app.get("/api/dashboard")
def dashboard(scenario: str = Depends(validated_scenario), variant: str = Query(engine.DEFAULT_VARIANT)) -> dict:
    return engine.dashboard_payload(scenario, variant)


@app.get("/api/network")
def network(scenario: str = Depends(validated_scenario), variant: str = Query(engine.DEFAULT_VARIANT)) -> dict:
    return engine.network_payload(scenario, variant)


@app.get("/api/diagnosis")
def diagnosis(scenario: str = Depends(validated_scenario), variant: str = Query(engine.DEFAULT_VARIANT)) -> dict:
    return engine.diagnosis_payload(scenario, variant)


@app.get("/api/leaks")
def leaks(scenario: str = Depends(validated_scenario), variant: str = Query(engine.DEFAULT_VARIANT)) -> list[dict]:
    return engine.leaks_payload(scenario, variant)


@app.get("/api/leaks/evaluation")
def leak_evaluation(variant: str = Query(engine.DEFAULT_VARIANT)) -> dict:
    if variant not in engine._variant_names("simulated_leakage"):
        raise HTTPException(status_code=400, detail=f"Unknown variant '{variant}'.")
    return engine.localisation_evaluation(variant)


@app.get("/api/leaks/performance")
def leak_performance() -> dict:
    return engine.performance_evaluation()


@app.get("/api/analytics")
def analytics(
    scenario: str = Depends(validated_scenario),
    hours: int = Query(24, ge=1, le=168),
    zone: str | None = None,
    pipe_id: str | None = None,
    sensor_id: str | None = None,
    variant: str = Query(engine.DEFAULT_VARIANT),
) -> dict:
    if zone and zone not in {pipe["zone"] for pipe in engine.PIPES}:
        raise HTTPException(status_code=400, detail="Unknown supply zone.")
    if pipe_id and pipe_id not in {pipe["id"] for pipe in engine.PIPES}:
        raise HTTPException(status_code=400, detail="Unknown pipeline.")
    if sensor_id and sensor_id not in {sensor["id"] for sensor in engine.SENSOR_ROWS}:
        raise HTTPException(status_code=400, detail="Unknown sensor.")
    return engine.analytics_payload(scenario, hours=hours, zone=zone, pipe_id=pipe_id, sensor_id=sensor_id, variant=variant)


@app.get("/api/sensors")
def sensors(scenario: str = Depends(validated_scenario), variant: str = Query(engine.DEFAULT_VARIANT)) -> list[dict]:
    return engine.sensors_payload(scenario, variant)


@app.get("/api/sensors/{sensor_id}/history")
def sensor_history(sensor_id: str, scenario: str = Depends(validated_scenario), hours: int = Query(24, ge=1, le=168), variant: str = Query(engine.DEFAULT_VARIANT)) -> dict:
    if sensor_id not in {sensor["id"] for sensor in engine.SENSOR_ROWS}:
        raise HTTPException(status_code=404, detail="Sensor not found.")
    return engine.sensor_history_payload(scenario, sensor_id, hours, variant)


@app.get("/api/intelligence/supply-phase")
def supply_phase(scenario: str = Depends(validated_scenario), variant: str = Query(engine.DEFAULT_VARIANT)) -> dict:
    return engine.supply_phase_payload(scenario, variant)


@app.get("/api/intelligence/tank-state")
def tank_state(scenario: str = Depends(validated_scenario), variant: str = Query(engine.DEFAULT_VARIANT)) -> dict:
    return engine.tank_state_payload(scenario, variant)


@app.get("/api/alerts")
def alerts(scenario: str = Depends(validated_scenario), variant: str = Query(engine.DEFAULT_VARIANT)) -> list[dict]:
    acknowledgements = db.acknowledged_alerts()
    result = engine.alerts_for_scenario(scenario, variant)
    for alert in result:
        if alert["id"] in acknowledgements:
            alert["acknowledged"] = True
            alert["acknowledged_at"] = acknowledgements[alert["id"]]
    return result


@app.post("/api/alerts/{alert_id}/acknowledge")
def acknowledge(alert_id: str) -> dict:
    db.acknowledge_alert(alert_id, datetime.now(timezone.utc).isoformat())
    return {"id": alert_id, "acknowledged": True}


@app.get("/api/datasets")
def datasets() -> list[dict]:
    return db.list_datasets()


@app.get("/api/datasets/active")
def active_dataset() -> dict:
    active = db.active_dataset()
    if not active:
        raise HTTPException(status_code=404, detail="No active dataset.")
    return active


@app.get("/api/datasets/activation-history")
def dataset_activation_history() -> list[dict]:
    return db.activation_history()


@app.post("/api/datasets/{dataset_id}/activate")
def activate_dataset(dataset_id: str, mapping: DatasetMapping) -> dict:
    dataset = db.get_dataset(dataset_id)
    if not dataset:
        raise HTTPException(status_code=404, detail="Dataset not found.")
    path = db.resolve_dataset_path(dataset["file_path"])
    if not path.is_file():
        raise HTTPException(status_code=404, detail="Dataset file is unavailable.")
    mapping_dict = mapping.model_dump(exclude_none=True)
    unit_mapping = {
        "pressure_m": mapping_dict.pop("pressure_unit", "m"),
        "flow_lps": mapping_dict.pop("flow_unit", "L/s"),
        "demand_lps": mapping_dict.pop("demand_unit", "L/s"),
        "tank_level_m": mapping_dict.pop("tank_unit", "m"),
    }
    supported_units = {
        "pressure_m": {"m", "metre", "metres", "meter", "meters", "bar", "bar(g)", "barg", "kpa", "kpa_g", "psi", "psig"},
        "flow_lps": {"l/s", "lps", "litres/s", "liters/s", "m3/h", "m3/hr", "m3_per_hour", "l/min", "lpm"},
        "demand_lps": {"l/s", "lps", "litres/s", "liters/s", "m3/h", "m3/hr", "m3_per_hour", "l/min", "lpm"},
        "tank_level_m": {"m", "metre", "metres", "meter", "meters", "cm", "centimeter", "centimeters"},
    }
    for field, unit in unit_mapping.items():
        if unit.strip().lower() not in supported_units[field]:
            raise HTTPException(status_code=400, detail=f"Unsupported unit '{unit}' for {field}.")
    with path.open("r", newline="", encoding="utf-8-sig") as stream:
        reader = csv.DictReader(stream)
        source_columns = {column.strip().lower(): column for column in (reader.fieldnames or [])}
        rows = list(reader)
    source_mapping = {}
    for canonical, source in mapping_dict.items():
        if source:
            normalized_source = source.strip().lower()
            if normalized_source not in source_columns:
                raise HTTPException(status_code=400, detail=f"Mapped column '{source}' is not present in the uploaded CSV.")
            source_mapping[canonical] = source_columns[normalized_source]
    if "timestamp" not in source_mapping:
        raise HTTPException(status_code=400, detail="Timestamp mapping is required.")

    processed_dir = DATA_ROOT / "processed" / "uploads"
    processed_dir.mkdir(parents=True, exist_ok=True)
    processed_path = processed_dir / f"{dataset_id}.csv"
    canonical_fields = [
        "timestamp", "scenario", "node_id", "pipe_id", "sensor_id",
        "pressure_m", "flow_lps", "demand_lps", "tank_level_m",
        "sensor_status", "sensor_fault", "fault_type", "simulation_variant",
        "condition", "leak_pipe_id", "supply_lps", "sensor_type",
        "pressure_sensor_status", "flow_sensor_status",
        "pressure_sensor_fault", "flow_sensor_fault",
    ]
    seen = set()
    with processed_path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=canonical_fields)
        writer.writeheader()
        for row in rows:
            timestamp_value = row.get(source_mapping["timestamp"], "").strip()
            canonical = {
                "timestamp": timestamp_value,
                "scenario": "uploaded",
                "node_id": row.get(source_mapping.get("node_id", ""), "").strip() if source_mapping.get("node_id") else "",
                "pipe_id": row.get(source_mapping.get("pipe_id", ""), "").strip() if source_mapping.get("pipe_id") else "",
                "sensor_id": row.get(source_mapping.get("sensor_id", ""), "").strip() if source_mapping.get("sensor_id") else "",
                "pressure_m": row.get(source_mapping.get("pressure_m", ""), "").strip() if source_mapping.get("pressure_m") else "",
                "flow_lps": row.get(source_mapping.get("flow_lps", ""), "").strip() if source_mapping.get("flow_lps") else "",
                "demand_lps": row.get(source_mapping.get("demand_lps", ""), "").strip() if source_mapping.get("demand_lps") else "",
                "tank_level_m": row.get(source_mapping.get("tank_level_m", ""), "").strip() if source_mapping.get("tank_level_m") else "",
                "sensor_status": row.get(source_mapping.get("sensor_status", ""), "").strip() if source_mapping.get("sensor_status") else "online",
                "sensor_fault": row.get(source_mapping.get("sensor_fault", ""), "").strip() if source_mapping.get("sensor_fault") else "False",
                "fault_type": row.get(source_mapping.get("fault_type", ""), "").strip() if source_mapping.get("fault_type") else "",
                "simulation_variant": row.get(source_mapping.get("simulation_variant", ""), "").strip() if source_mapping.get("simulation_variant") else "variant-1",
                "condition": row.get(source_mapping.get("condition", ""), "").strip() if source_mapping.get("condition") else "uploaded",
                "leak_pipe_id": row.get(source_mapping.get("leak_pipe_id", ""), "").strip() if source_mapping.get("leak_pipe_id") else "",
                "supply_lps": "",
                "sensor_type": row.get(source_mapping.get("sensor_type", ""), "").strip() if source_mapping.get("sensor_type") else "",
                "pressure_sensor_status": row.get(source_mapping.get("pressure_sensor_status", ""), "").strip() if source_mapping.get("pressure_sensor_status") else "online",
                "flow_sensor_status": row.get(source_mapping.get("flow_sensor_status", ""), "").strip() if source_mapping.get("flow_sensor_status") else "online",
                "pressure_sensor_fault": row.get(source_mapping.get("pressure_sensor_fault", ""), "").strip() if source_mapping.get("pressure_sensor_fault") else "False",
                "flow_sensor_fault": row.get(source_mapping.get("flow_sensor_fault", ""), "").strip() if source_mapping.get("flow_sensor_fault") else "False",
            }
            def convert_measurement(field: str, unit: str) -> None:
                raw = canonical[field]
                if not raw:
                    return
                try:
                    number = float(raw)
                except ValueError:
                    return
                normalized_unit = unit.strip().lower()
                if field == "pressure_m" and normalized_unit in ("bar", "bar(g)", "barg"):
                    number *= 10.197162129779
                elif field == "pressure_m" and normalized_unit in ("kpa", "kpa_g"):
                    number *= 0.1019716213
                elif field == "pressure_m" and normalized_unit in ("psi", "psig"):
                    number *= 0.7030695796
                elif field in ("flow_lps", "demand_lps") and normalized_unit in ("m3/h", "m3/hr", "m3_per_hour"):
                    number *= 0.2777777778
                elif field in ("flow_lps", "demand_lps") and normalized_unit in ("l/min", "lpm"):
                    number /= 60.0
                elif field == "tank_level_m" and normalized_unit in ("cm", "centimeter"):
                    number /= 100.0
                canonical[field] = f"{number:.6f}"
            convert_measurement("pressure_m", unit_mapping["pressure_m"])
            convert_measurement("flow_lps", unit_mapping["flow_lps"])
            convert_measurement("demand_lps", unit_mapping["demand_lps"])
            convert_measurement("tank_level_m", unit_mapping["tank_level_m"])
            key = (canonical["timestamp"], canonical["node_id"], canonical["pipe_id"], canonical["sensor_id"])
            if key in seen:
                raise HTTPException(status_code=400, detail="Duplicate timestamp/component records remain after activation mapping.")
            seen.add(key)
            writer.writerow(canonical)

    validation = dataset_validation.validate_csv(processed_path)
    if not validation["valid"]:
        raise HTTPException(status_code=400, detail={"errors": validation["errors"], "warnings": validation["warnings"]})
    activated = db.activate_dataset(dataset_id, source_mapping)
    activated["file_path"] = str(processed_path)
    db.record_dataset({
        **activated,
        "status": "active",
        "active": True,
        "mapping": source_mapping,
        "file_path": str(processed_path),
    })
    return db.get_dataset(dataset_id)


@app.get("/api/datasets/{dataset_id}/preview")
def dataset_preview(dataset_id: str, limit: int = Query(20, ge=1, le=100)) -> dict:
    dataset = db.get_dataset(dataset_id)
    if not dataset:
        raise HTTPException(status_code=404, detail="Dataset not found.")
    path = db.resolve_dataset_path(dataset["file_path"])
    if not path.is_file():
        raise HTTPException(status_code=404, detail="Dataset file is unavailable.")
    with path.open("r", newline="", encoding="utf-8-sig") as stream:
        reader = csv.DictReader(stream)
        rows = [row for _, row in zip(range(limit), reader)]
        columns = reader.fieldnames or []
    return {"dataset": dataset, "columns": columns, "rows": rows}


@app.get("/api/datasets/{dataset_id}/export")
def dataset_export(dataset_id: str) -> Response:
    dataset = db.get_dataset(dataset_id)
    if not dataset:
        raise HTTPException(status_code=404, detail="Dataset not found.")
    path = db.resolve_dataset_path(dataset["file_path"])
    if not path.is_file():
        raise HTTPException(status_code=404, detail="Dataset file is unavailable.")
    return Response(path.read_bytes(), media_type="text/csv", headers={"Content-Disposition": f'attachment; filename="{dataset_id}.csv"'})


@app.post("/api/datasets/upload")
async def upload_dataset(file: UploadFile = File(...)) -> dict:
    if not file.filename or Path(file.filename).suffix.lower() != ".csv":
        raise HTTPException(status_code=400, detail="Upload a .csv file.")
    content = await file.read(MAX_UPLOAD_BYTES + 1)
    if len(content) > MAX_UPLOAD_BYTES:
        raise HTTPException(status_code=413, detail="CSV file exceeds the 15 MB limit.")
    try:
        text = content.decode("utf-8-sig")
        reader = csv.DictReader(io.StringIO(text))
        normalized_headers = [column.strip().lower() for column in (reader.fieldnames or [])]
        if len(normalized_headers) != len(set(normalized_headers)):
            raise HTTPException(status_code=400, detail="CSV has duplicate column names after case and whitespace normalization.")
        if "timestamp" not in normalized_headers:
            timestamp_candidates = [column for column in normalized_headers if "time" in column or "date" in column]
            if not timestamp_candidates:
                raise HTTPException(status_code=400, detail="CSV must include a timestamp or date/time column.")
        UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
        dataset_id = f"upload-{uuid.uuid4().hex[:10]}"
        target = UPLOAD_DIR / f"{dataset_id}.csv"
        target.write_bytes(content)
        rows = list(csv.DictReader(io.StringIO(text)))
        if not rows:
            target.unlink(missing_ok=True)
            raise HTTPException(status_code=400, detail="CSV contains no data rows.")
        validation = {
            "valid": True,
            "rows": len(rows),
            "columns": normalized_headers,
            "missing_required_columns": [],
            "duplicate_records": 0,
            "invalid_rows": 0,
            "invalid_network_ids": [],
            "missing_values": {},
            "communication_loss_rows": sum(
                1 for row in rows
                if any(str(value).strip().lower() in ("offline", "communication_failure") for value in row.values())
            ),
            "errors": [],
            "warnings": ["Uploaded columns must be mapped before activation."],
        }
        created = datetime.now(timezone.utc).isoformat()
        dataset = {
            "id": dataset_id, "name": Path(file.filename).stem[:100],
            "scenario": "uploaded", "source": f"User upload: {Path(file.filename).name}",
            "record_count": validation["rows"], "created_at": created,
            "file_path": str(target), "status": "validated",
            "provenance": {"type": "User utility measurement upload", "original_filename": Path(file.filename).name, "version": 1},
        }
        db.record_dataset(dataset)
        return {
            **dataset, "columns": validation["columns"],
            "validation": validation,
        }
    except UnicodeDecodeError:
        raise HTTPException(status_code=400, detail="CSV must be UTF-8 encoded.")


@app.get("/api/datasets/{dataset_id}/metadata")
def dataset_metadata(dataset_id: str) -> dict:
    dataset = db.get_dataset(dataset_id)
    if not dataset:
        raise HTTPException(status_code=404, detail="Dataset not found.")
    return {**dataset, "measurement_units": {"pressure_m": "m", "flow_lps": "L/s", "demand_lps": "L/s"}, "network_model": "data/networks/demo_network.inp", "methodology": "See data/README.md for scenario provenance and limitations."}

