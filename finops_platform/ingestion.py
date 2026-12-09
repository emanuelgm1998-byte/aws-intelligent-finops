"""Bounded local financial ingestion and a SQLite audit trail."""
import csv
import io
import json
import sqlite3
from datetime import datetime, timezone
from .safety import read_local
from .finance import reconcile


def ingest(path, root):
    content = read_local(path, root)
    if str(path).lower().endswith(".csv"):
        records = list(csv.DictReader(io.StringIO(content)))
    elif str(path).lower().endswith(".json"):
        records = json.loads(content, parse_float=str)
    else:
        raise ValueError("Supported financial inputs are CSV and JSON; Parquet adapter pending")
    if not isinstance(records, list) or len(records) > 50000:
        raise ValueError("Expected at most 50000 financial records")
    required = {"record_id", "currency", "cost_basis", "period", "data_source", "service", "cost"}
    for row in records:
        if not isinstance(row, dict) or not required.issubset(row):
            raise ValueError("Financial record schema incomplete")
        if row["currency"] not in {"USD", "EUR", "GBP", "CLP"}:
            raise ValueError("Unsupported currency")
        if row["cost_basis"] not in {"unblended", "amortized", "net", "synthetic"}:
            raise ValueError("Unsupported cost basis")
        if row["data_source"] not in {"synthetic", "provided"}:
            raise ValueError("Untrusted financial provenance")
    return records, reconcile(records)


def persist(database, report):
    with sqlite3.connect(database) as connection:
        connection.execute("CREATE TABLE IF NOT EXISTS analysis (id INTEGER PRIMARY KEY, created_at TEXT NOT NULL, body TEXT NOT NULL)")
        cursor = connection.execute("INSERT INTO analysis(created_at,body) VALUES (?,?)",
                                    (datetime.now(timezone.utc).isoformat(), json.dumps(report, sort_keys=True)))
        return cursor.lastrowid
