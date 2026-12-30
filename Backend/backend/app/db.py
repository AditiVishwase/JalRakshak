from __future__ import annotations

import sqlite3
import os
import json
from datetime import datetime, timezone
from contextlib import closing
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = Path(os.environ.get("JALRAKSHAK_DATA_DIR", ROOT / "data")).resolve()
DB_PATH = DATA_DIR / "jalrakshak.sqlite3"


def connect() -> sqlite3.Connection:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def _portable_path(path: str | Path | None) -> str | None:
    if not path:
        return None
    resolved = Path(path)
    if not resolved.is_absolute():
        resolved = (ROOT / resolved).resolve()
    try:
        return resolved.relative_to(ROOT).as_posix()
    except ValueError:
        return str(resolved)


def resolve_dataset_path(path: str | None) -> Path:
    if not path:
        return ROOT
    resolved = Path(path)
    if not resolved.is_absolute():
        resolved = ROOT / resolved
    return resolved.resolve()


def initialize() -> None:
    with closing(connect()) as connection:
        try:
            connection.execute("""
                CREATE TABLE IF NOT EXISTS datasets (
                    id TEXT PRIMARY KEY,
                    name TEXT NOT NULL,
                    scenario TEXT NOT NULL,
                    source TEXT NOT NULL,
                    record_count INTEGER NOT NULL,
                    created_at TEXT NOT NULL,
                    file_path TEXT,
                    status TEXT NOT NULL DEFAULT 'ready',
                    mapping TEXT,
                    active INTEGER NOT NULL DEFAULT 0,
                    provenance TEXT,
                    version INTEGER NOT NULL DEFAULT 1
                )
            """)
            columns = {row[1] for row in connection.execute("PRAGMA table_info(datasets)").fetchall()}
            if "mapping" not in columns:
                connection.execute("ALTER TABLE datasets ADD COLUMN mapping TEXT")
            if "active" not in columns:
                connection.execute("ALTER TABLE datasets ADD COLUMN active INTEGER NOT NULL DEFAULT 0")
            if "provenance" not in columns:
                connection.execute("ALTER TABLE datasets ADD COLUMN provenance TEXT")
            if "version" not in columns:
                connection.execute("ALTER TABLE datasets ADD COLUMN version INTEGER NOT NULL DEFAULT 1")
            connection.execute("""
                CREATE TABLE IF NOT EXISTS alert_acknowledgements (
                    alert_id TEXT PRIMARY KEY,
                    acknowledged_at TEXT NOT NULL
                )
            """)
            connection.execute("""
                CREATE TABLE IF NOT EXISTS activation_history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    dataset_id TEXT NOT NULL,
                    activated_at TEXT NOT NULL,
                    mapping TEXT
                )
            """)
            connection.commit()
        except sqlite3.Error:
            connection.rollback()
            raise


def record_dataset(dataset: dict) -> None:
    with closing(connect()) as connection:
        try:
            existing = connection.execute("SELECT id, created_at, active FROM datasets WHERE id = ?", (dataset["id"],)).fetchone()
            created_at = existing["created_at"] if existing and not dataset.get("created_at") else dataset.get("created_at")
            active = 1 if dataset.get("active") or (existing and existing["active"]) else 0
            connection.execute(
                """INSERT OR REPLACE INTO datasets
                   (id, name, scenario, source, record_count, created_at, file_path, status, mapping, active, provenance, version)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (dataset["id"], dataset["name"], dataset["scenario"], dataset["source"],
                 dataset["record_count"],                  created_at or datetime.now(timezone.utc).isoformat(),
                 _portable_path(dataset.get("file_path")),
                 dataset.get("status", "ready"),
                 json.dumps(dataset.get("mapping")) if dataset.get("mapping") else None,
                 active,
                 json.dumps(dataset.get("provenance")) if dataset.get("provenance") else None,
                 dataset.get("version", 1)),
            )
            connection.commit()
        except sqlite3.Error:
            connection.rollback()
            raise


def list_datasets() -> list[dict]:
    with closing(connect()) as connection:
        rows = connection.execute("SELECT * FROM datasets ORDER BY created_at DESC").fetchall()
    datasets = []
    for row in rows:
        item = dict(row)
        item["active"] = bool(item.get("active"))
        item["mapping"] = json.loads(item["mapping"]) if item.get("mapping") else None
        item["file_path"] = _portable_path(item.get("file_path"))
        item["provenance"] = json.loads(item["provenance"]) if item.get("provenance") else None
        datasets.append(item)
    return datasets


def get_dataset(dataset_id: str) -> dict | None:
    with closing(connect()) as connection:
        row = connection.execute("SELECT * FROM datasets WHERE id = ?", (dataset_id,)).fetchone()
    if not row:
        return None
    item = dict(row)
    item["active"] = bool(item.get("active"))
    item["mapping"] = json.loads(item["mapping"]) if item.get("mapping") else None
    item["file_path"] = _portable_path(item.get("file_path"))
    item["provenance"] = json.loads(item["provenance"]) if item.get("provenance") else None
    return item


def activate_dataset(dataset_id: str, mapping: dict | None = None) -> dict:
    with closing(connect()) as connection:
        try:
            row = connection.execute("SELECT id, status FROM datasets WHERE id = ?", (dataset_id,)).fetchone()
            if not row:
                raise LookupError("Dataset not found.")
            if row["status"] not in ("ready", "validated", "active"):
                raise ValueError("Dataset is not validated and cannot be activated.")
            connection.execute("UPDATE datasets SET active = 0")
            connection.execute(
                "UPDATE datasets SET active = 1, status = 'active', mapping = ? WHERE id = ?",
                (json.dumps(mapping) if mapping else None, dataset_id),
            )
            connection.execute(
                "INSERT INTO activation_history (dataset_id, activated_at, mapping) VALUES (?, ?, ?)",
                (dataset_id, datetime.now(timezone.utc).isoformat(), json.dumps(mapping) if mapping else None),
            )
            connection.commit()
        except sqlite3.Error:
            connection.rollback()
            raise
    item = get_dataset(dataset_id)
    if not item:
        raise LookupError("Dataset not found after activation.")
    return item


def active_dataset() -> dict | None:
    with closing(connect()) as connection:
        row = connection.execute("SELECT * FROM datasets WHERE active = 1 LIMIT 1").fetchone()
    if not row:
        return None
    item = dict(row)
    item["active"] = True
    item["mapping"] = json.loads(item["mapping"]) if item.get("mapping") else None
    item["file_path"] = _portable_path(item.get("file_path"))
    item["provenance"] = json.loads(item["provenance"]) if item.get("provenance") else None
    return item


def acknowledge_alert(alert_id: str, timestamp: str) -> None:
    with closing(connect()) as connection:
        try:
            connection.execute(
                "INSERT OR REPLACE INTO alert_acknowledgements (alert_id, acknowledged_at) VALUES (?, ?)",
                (alert_id, timestamp),
            )
            connection.commit()
        except sqlite3.Error:
            connection.rollback()
            raise


def acknowledged_alerts() -> dict[str, str]:
    with closing(connect()) as connection:
        rows = connection.execute("SELECT alert_id, acknowledged_at FROM alert_acknowledgements").fetchall()
    return {row["alert_id"]: row["acknowledged_at"] for row in rows}


def activation_history(dataset_id: str | None = None) -> list[dict]:
    with closing(connect()) as connection:
        if dataset_id:
            rows = connection.execute(
                "SELECT dataset_id, activated_at, mapping FROM activation_history WHERE dataset_id = ? ORDER BY id DESC",
                (dataset_id,),
            ).fetchall()
        else:
            rows = connection.execute(
                "SELECT dataset_id, activated_at, mapping FROM activation_history ORDER BY id DESC"
            ).fetchall()
    result = []
    for row in rows:
        item = dict(row)
        item["mapping"] = json.loads(item["mapping"]) if item.get("mapping") else None
        result.append(item)
    return result
