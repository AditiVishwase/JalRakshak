import csv
import tempfile
import unittest
from pathlib import Path

from backend.app.dataset_validation import validate_csv
from backend.app import db


class DatasetManagementTests(unittest.TestCase):
    def setUp(self):
        db.initialize()

    def test_fresh_database_registers_activate_persists_and_acknowledges(self):
        with tempfile.TemporaryDirectory() as temp:
            old_data_dir = db.DATA_DIR
            old_db_path = db.DB_PATH
            db.DATA_DIR = Path(temp)
            db.DB_PATH = Path(temp) / "jalrakshak.sqlite3"
            try:
                db.initialize()
                db.record_dataset({
                    "id": "fresh-normal",
                    "name": "Fresh Normal",
                    "scenario": "normal_supply",
                    "source": "test",
                    "record_count": 10,
                    "created_at": "2026-12-30T00:00:00+00:00",
                    "file_path": "data/simulation/normal_supply/readings.csv",
                    "status": "ready",
                })
                activated = db.activate_dataset("fresh-normal")
                self.assertTrue(activated["active"])
                db.acknowledge_alert("fresh-alert", "2026-12-30T01:00:00+00:00")
                db.initialize()
                self.assertEqual(db.active_dataset()["id"], "fresh-normal")
                self.assertIn("fresh-alert", db.acknowledged_alerts())
            finally:
                db.DATA_DIR = old_data_dir
                db.DB_PATH = old_db_path

    def test_valid_csv_passes_validation(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "valid.csv"
            with path.open("w", newline="", encoding="utf-8") as stream:
                writer = csv.DictWriter(stream, fieldnames=[
                    "timestamp", "scenario", "node_id", "pipe_id", "pressure_m",
                    "flow_lps", "demand_lps", "tank_level_m", "sensor_id",
                    "sensor_status", "sensor_fault", "condition",
                ])
                writer.writeheader()
                writer.writerow({
                    "timestamp": "2026-12-30T10:00:00+00:00",
                    "scenario": "normal_supply",
                    "node_id": "J-01",
                    "pipe_id": "P-01",
                    "pressure_m": "48.2",
                    "flow_lps": "12.5",
                    "demand_lps": "11.0",
                    "tank_level_m": "8.0",
                    "sensor_id": "FS-P-01",
                    "sensor_status": "online",
                    "sensor_fault": "False",
                    "condition": "normal_supply",
                })
            report = validate_csv(path)
            self.assertTrue(report["valid"])
            self.assertEqual(report["duplicate_records"], 0)

    def test_duplicate_timestamp_record_is_flagged(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "duplicate.csv"
            with path.open("w", newline="", encoding="utf-8") as stream:
                writer = csv.DictWriter(stream, fieldnames=[
                    "timestamp", "scenario", "node_id", "pipe_id", "pressure_m",
                    "flow_lps", "demand_lps", "tank_level_m", "sensor_id",
                    "sensor_status", "sensor_fault", "condition",
                ])
                writer.writeheader()
                for _ in range(2):
                    writer.writerow({
                        "timestamp": "2026-12-30T10:00:00+00:00",
                        "scenario": "normal_supply",
                        "node_id": "J-01",
                        "pipe_id": "P-01",
                        "pressure_m": "48.2",
                        "flow_lps": "12.5",
                        "demand_lps": "11.0",
                        "tank_level_m": "8.0",
                        "sensor_id": "FS-P-01",
                        "sensor_status": "online",
                        "sensor_fault": "False",
                        "condition": "normal_supply",
                    })
            report = validate_csv(path)
            self.assertEqual(report["duplicate_records"], 1)

    def test_offline_missing_flow_is_preserved_not_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "offline.csv"
            with path.open("w", newline="", encoding="utf-8") as stream:
                writer = csv.DictWriter(stream, fieldnames=[
                    "timestamp", "scenario", "node_id", "pipe_id", "pressure_m",
                    "flow_lps", "demand_lps", "tank_level_m", "sensor_id",
                    "sensor_status", "sensor_fault", "condition", "fault_type",
                ])
                writer.writeheader()
                writer.writerow({
                    "timestamp": "2026-12-30T10:00:00+00:00",
                    "scenario": "communication_failure",
                    "node_id": "J-05",
                    "pipe_id": "P-05",
                    "pressure_m": "44.0",
                    "flow_lps": "",
                    "demand_lps": "9.0",
                    "tank_level_m": "8.0",
                    "sensor_id": "FS-P-05",
                    "sensor_status": "offline",
                    "sensor_fault": "True",
                    "condition": "communication_failure",
                    "fault_type": "communication_failure",
                })
            report = validate_csv(path)
            self.assertTrue(report["valid"])
            self.assertGreater(report["missing_values"]["flow_lps"], 0)
            self.assertGreater(report["communication_loss_rows"], 0)

    def test_invalid_network_id_is_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "invalid-id.csv"
            with path.open("w", newline="", encoding="utf-8") as stream:
                writer = csv.DictWriter(stream, fieldnames=[
                    "timestamp", "scenario", "node_id", "pipe_id", "pressure_m",
                    "flow_lps", "demand_lps", "tank_level_m", "sensor_id",
                    "sensor_status", "sensor_fault", "condition",
                ])
                writer.writeheader()
                writer.writerow({
                    "timestamp": "2026-12-30T10:00:00+00:00",
                    "scenario": "normal_supply",
                    "node_id": "NOT-A-NODE",
                    "pipe_id": "NOT-A-PIPE",
                    "pressure_m": "48.2",
                    "flow_lps": "12.5",
                    "demand_lps": "11.0",
                    "tank_level_m": "8.0",
                    "sensor_id": "FS-NOT-A-PIPE",
                    "sensor_status": "online",
                    "sensor_fault": "False",
                    "condition": "normal_supply",
                })
            report = validate_csv(path)
            self.assertFalse(report["valid"])
            self.assertIn("NOT-A-NODE", report["invalid_network_ids"])
            self.assertIn("NOT-A-PIPE", report["invalid_network_ids"])
