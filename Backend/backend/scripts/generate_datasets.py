"""Generate scenario CSVs from the included EPANET model using WNTR.

Faulty and missing measurements are applied after hydraulic simulation, keeping
instrument faults distinct from changes to the physical network.
"""
from __future__ import annotations

import csv
import json
import math
from datetime import datetime, timedelta, timezone
from pathlib import Path

try:
    import wntr
except ImportError as exc:
    raise SystemExit("WNTR is required. Install with: python -m pip install -r backend/requirements.txt") from exc

ROOT = Path(__file__).resolve().parents[2]
MODEL = ROOT / "data" / "networks" / "demo_network.inp"
OUT = ROOT / "data" / "simulation"
RAW = ROOT / "data" / "raw"
PROCESSED = ROOT / "data" / "processed"
SCENARIOS = [
    "normal_supply", "tank_filling", "abnormal_pressure", "abnormal_flow",
    "simulated_leakage", "sensor_fault", "communication_failure", "abnormal_demand",
]


VARIANTS = {
    "normal_supply": [
        {"reservoir_head_m": 98, "demand_factor": 1.00, "tank_init_m": 8},
        {"reservoir_head_m": 101, "demand_factor": 1.04, "tank_init_m": 9},
        {"reservoir_head_m": 95, "demand_factor": 0.96, "tank_init_m": 7},
    ],
    "tank_filling": [
        {"reservoir_head_m": 98, "demand_factor": 1.00, "tank_init_m": 3},
        {"reservoir_head_m": 101, "demand_factor": 0.98, "tank_init_m": 5},
        {"reservoir_head_m": 95, "demand_factor": 1.03, "tank_init_m": 2},
    ],
    "abnormal_pressure": [
        {"reservoir_head_m": 78, "demand_factor": 1.35, "restriction": "P-04"},
        {"reservoir_head_m": 82, "demand_factor": 1.20, "restriction": "P-06"},
        {"reservoir_head_m": 72, "demand_factor": 1.50, "restriction": "P-08"},
    ],
    "abnormal_flow": [
        {"reservoir_head_m": 98, "demand_factor": 1.75, "affected_pipe": "P-04"},
        {"reservoir_head_m": 101, "demand_factor": 0.55, "affected_pipe": "P-08"},
        {"reservoir_head_m": 95, "demand_factor": 1.45, "affected_pipe": "P-03"},
    ],
    "simulated_leakage": [
        {"reservoir_head_m": 98, "demand_factor": 1.05, "leak_node": "J-04", "leak_pipe": "P-04", "emitter": 0.25},
        {"reservoir_head_m": 101, "demand_factor": 1.10, "leak_node": "J-04", "leak_pipe": "P-04", "emitter": 0.45},
        {"reservoir_head_m": 95, "demand_factor": 1.00, "leak_node": "J-06", "leak_pipe": "P-06", "emitter": 0.70},
    ],
    "sensor_fault": [
        {"reservoir_head_m": 98, "demand_factor": 1.00, "fault_sensor": "FS-P-03", "fault_type": "stuck"},
        {"reservoir_head_m": 101, "demand_factor": 1.02, "fault_sensor": "PS-J-04", "fault_type": "bias"},
        {"reservoir_head_m": 95, "demand_factor": 0.98, "fault_sensor": "FS-P-07", "fault_type": "spike"},
    ],
    "communication_failure": [
        {"reservoir_head_m": 98, "demand_factor": 1.00, "offline_sensor": "FS-P-05", "offline_start": 140, "offline_hours": 28},
        {"reservoir_head_m": 101, "demand_factor": 1.02, "offline_sensor": "PS-J-04", "offline_start": 84, "offline_hours": 54},
        {"reservoir_head_m": 95, "demand_factor": 0.98, "offline_sensor": "FS-P-08", "offline_start": 12, "offline_hours": 8},
    ],
    "abnormal_demand": [
        {"reservoir_head_m": 98, "demand_factor": 1.60, "affected_nodes": ["J-02", "J-04"]},
        {"reservoir_head_m": 101, "demand_factor": 0.45, "affected_nodes": ["J-05", "J-06"]},
        {"reservoir_head_m": 95, "demand_factor": 1.35, "affected_nodes": ["J-01", "J-03"]},
    ],
}


def scenario_model(name: str, variant: dict):
    wn = wntr.network.WaterNetworkModel(str(MODEL))
    wn.options.time.duration = 168 * 3600
    wn.options.time.hydraulic_timestep = 3600
    wn.get_node("RES-01").base_head = variant["reservoir_head_m"]
    tank = wn.get_node("T-01")
    tank.init_level = variant.get("tank_init_m", tank.init_level)
    demand_factor = variant["demand_factor"]
    for node_id in wn.junction_name_list:
        junction = wn.get_node(node_id)
        junction.demand_timeseries_list[0].base_value *= demand_factor
    if name == "tank_filling":
        tank.init_level = min(tank.max_level - 1.0, variant.get("tank_init_m", tank.init_level))
    elif name == "abnormal_pressure":
        restricted = variant["restriction"]
        wn.get_link(restricted).minor_loss += 18.0
        for node_id in ("J-03", "J-04", "J-06"):
            wn.get_node(node_id).demand_timeseries_list[0].base_value *= 1.12
    elif name == "abnormal_flow":
        affected = variant["affected_pipe"]
        wn.get_link(affected).roughness *= 0.55
    elif name == "simulated_leakage":
        wn.get_node(variant["leak_node"]).emitter_coefficient = variant["emitter"]
    elif name == "abnormal_demand":
        for node_id in variant["affected_nodes"]:
            wn.get_node(node_id).demand_timeseries_list[0].base_value *= 1.45 if variant["demand_factor"] > 1 else 0.55
    return wn


def main() -> None:
    if not MODEL.is_file():
        raise SystemExit(f"EPANET model not found: {MODEL}")
    try:
        import wntr  # noqa: F401
    except ImportError:
        raise SystemExit("WNTR is not installed; see backend/requirements.txt.")
    now = datetime.now(timezone.utc).replace(minute=0, second=0, microsecond=0) - timedelta(hours=168)
    for name in SCENARIOS:
        scenario_dir = OUT / name
        scenario_dir.mkdir(parents=True, exist_ok=True)
        raw_dir = RAW / name
        processed_dir = PROCESSED / name
        raw_dir.mkdir(parents=True, exist_ok=True)
        processed_dir.mkdir(parents=True, exist_ok=True)
        fields = [
            "timestamp", "scenario", "simulation_variant", "node_id", "pipe_id",
            "pressure_m", "flow_lps", "demand_lps", "supply_lps", "tank_level_m",
            "reservoir_head_m", "sensor_id", "sensor_status", "sensor_fault",
            "fault_type", "fault_sensor_id", "condition", "leak_node_id",
            "leak_pipe_id", "leak_severity", "leak_start_time", "valve_restriction_factor",
            "communication_start_time", "communication_end_time",
            "pressure_sensor_status", "flow_sensor_status",
            "pressure_sensor_fault", "flow_sensor_fault",
        ]
        all_rows = []
        metadata_variants = []
        for variant_index, variant in enumerate(VARIANTS[name], start=1):
            wn = scenario_model(name, variant)
            results = wntr.sim.EpanetSimulator(wn).run_sim()
            if results.node["pressure"].shape[0] == 0:
                raise RuntimeError(f"WNTR returned no pressure results for {name} variant {variant_index}")
            node_pressure = results.node["pressure"]
            node_demand = results.node["demand"]
            link_flow = results.link["flowrate"]
            rows = []
            for seconds in node_pressure.index:
                stamp = (now + timedelta(seconds=int(seconds))).isoformat()
                hour_in_variant = int(seconds // 3600)
                counted_demand_nodes = set()
                supply_flow = abs(float(link_flow.loc[seconds, "P-01"])) * 1000
                for pipe in wn.pipe_name_list:
                    end = wn.get_link(pipe).end_node_name
                    pressure = float(node_pressure.loc[seconds, end])
                    flow = float(link_flow.loc[seconds, pipe]) * 1000
                    sensor_fault = False
                    fault_type = ""
                    fault_sensor_id = ""
                    sensor_status = "online"
                    sensor_id = f"FS-{pipe}"
                    pressure_sensor_status = "online"
                    flow_sensor_status = "online"
                    pressure_sensor_fault = False
                    flow_sensor_fault = False
                    pressure_sensor_id = f"PS-{end}"
                    flow_sensor_id = f"FS-{pipe}"

                    if name == "sensor_fault":
                        fault_sensor = variant["fault_sensor"]
                        if fault_sensor == flow_sensor_id:
                            flow_sensor_fault = True
                            sensor_fault = True
                            fault_type = variant["fault_type"]
                            fault_sensor_id = flow_sensor_id
                            sensor_id = flow_sensor_id
                            if fault_type == "stuck":
                                flow = 30.0
                            elif fault_type == "bias":
                                flow *= 1.25
                            elif fault_type == "spike" and 55 <= hour_in_variant <= 75:
                                flow *= 2.8
                        elif fault_sensor == pressure_sensor_id:
                            pressure_sensor_fault = True
                            sensor_fault = True
                            fault_type = variant["fault_type"]
                            fault_sensor_id = pressure_sensor_id
                            sensor_id = pressure_sensor_id
                            if fault_type == "bias":
                                pressure *= 1.20
                            elif fault_type == "spike" and 55 <= hour_in_variant <= 75:
                                pressure *= 1.45

                    communication_missing = False
                    communication_start = ""
                    communication_end = ""
                    if name == "communication_failure":
                        offline_sensor = variant["offline_sensor"]
                        start = variant["offline_start"]
                        end_hour = start + variant["offline_hours"]
                        if start <= hour_in_variant <= end_hour:
                            if offline_sensor == flow_sensor_id:
                                communication_missing = True
                                flow_sensor_status = "offline"
                                fault_sensor_id = flow_sensor_id
                                communication_start = (now + timedelta(hours=start)).isoformat()
                                communication_end = (now + timedelta(hours=end_hour)).isoformat()
                            elif offline_sensor == pressure_sensor_id:
                                communication_missing = True
                                pressure_sensor_status = "offline"
                                fault_sensor_id = pressure_sensor_id
                                communication_start = (now + timedelta(hours=start)).isoformat()
                                communication_end = (now + timedelta(hours=end_hour)).isoformat()
                    sensor_status = "offline" if flow_sensor_status == "offline" or pressure_sensor_status == "offline" else "online"


                    tank_level = float(node_pressure.loc[seconds, "T-01"])
                    demand = abs(float(node_demand.loc[seconds, end])) * 1000 if end in node_demand.columns else 0.0
                    if end in counted_demand_nodes:
                        demand = 0.0
                    counted_demand_nodes.add(end)

                    leak_node = variant.get("leak_node", "") if name == "simulated_leakage" else ""
                    leak_pipe = variant.get("leak_pipe", "") if name == "simulated_leakage" else ""
                    leak_severity = variant.get("emitter", "") if name == "simulated_leakage" else ""
                    leak_start = stamp if name == "simulated_leakage" else ""

                    rows.append({
                        "timestamp": stamp,
                        "scenario": name,
                        "simulation_variant": f"variant-{variant_index}",
                        "node_id": end,
                        "pipe_id": pipe,
                        "pressure_m": "" if pressure_sensor_status == "offline" else round(pressure, 4),
                        "flow_lps": "" if flow_sensor_status == "offline" else round(flow, 4),
                        "demand_lps": round(demand, 4),
                        "supply_lps": round(supply_flow, 4) if pipe == "P-01" else 0.0,
                        "tank_level_m": round(tank_level, 4),
                        "reservoir_head_m": round(variant["reservoir_head_m"], 4),
                        "sensor_id": fault_sensor_id if communication_missing else sensor_id,
                        "sensor_status": sensor_status,
                        "sensor_fault": sensor_fault or communication_missing,
                        "fault_type": "communication_failure" if communication_missing else fault_type,
                        "fault_sensor_id": fault_sensor_id,
                        "condition": name,
                        "leak_node_id": leak_node,
                        "leak_pipe_id": leak_pipe,
                        "leak_severity": leak_severity,
                        "leak_start_time": leak_start,
                        "valve_restriction_factor": 18.0 if name == "abnormal_pressure" else 0.0,
                        "communication_start_time": communication_start,
                        "communication_end_time": communication_end,
                        "pressure_sensor_status": pressure_sensor_status,
                        "flow_sensor_status": flow_sensor_status,
                        "pressure_sensor_fault": pressure_sensor_fault,
                        "flow_sensor_fault": flow_sensor_fault,
                    })
            raw_path = raw_dir / f"variant-{variant_index}.csv"
            with raw_path.open("w", newline="", encoding="utf-8") as stream:
                writer = csv.DictWriter(stream, fieldnames=fields)
                writer.writeheader()
                writer.writerows(rows)
            all_rows.extend(rows)
            metadata_variants.append({
                "variant": f"variant-{variant_index}",
                "record_count": len(rows),
                "reservoir_head_m": variant["reservoir_head_m"],
                "duration_hours": 168,
                "hydraulic_timestep_hours": 1,
                "ground_truth": variant,
            })

        combined_path = scenario_dir / "readings.csv"
        processed_path = processed_dir / "readings_processed.csv"
        with combined_path.open("w", newline="", encoding="utf-8") as stream:
            writer = csv.DictWriter(stream, fieldnames=fields)
            writer.writeheader()
            writer.writerows(all_rows)
        with processed_path.open("w", newline="", encoding="utf-8") as stream:
            writer = csv.DictWriter(stream, fieldnames=fields)
            writer.writeheader()
            writer.writerows(all_rows)

        metadata = {
            "dataset_name": name,
            "scenario": name,
            "source": "WNTR/EPANET EPANET hydraulic simulation",
            "network_model": "data/networks/demo_network.inp",
            "units": {
                "pressure_m": "metres of water",
                "flow_lps": "litres per second",
                "demand_lps": "litres per second",
                "tank_level_m": "metres",
                "reservoir_head_m": "metres",
            },
            "duration_hours_per_variant": 168,
            "variant_count": 3,
            "record_count": len(all_rows),
            "creation_date": datetime.now(timezone.utc).isoformat(),
            "raw_files": [str(path.relative_to(ROOT)).replace("\\", "/") for path in sorted(raw_dir.glob("variant-*.csv"))],
            "processed_file": str(processed_path.relative_to(ROOT)).replace("\\", "/"),
            "variants": metadata_variants,
        }
        with (scenario_dir / "metadata.json").open("w", encoding="utf-8") as stream:
            json.dump(metadata, stream, indent=2)
        print(f"{name}: {len(all_rows)} hydraulic records across 3 variants -> {combined_path.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
