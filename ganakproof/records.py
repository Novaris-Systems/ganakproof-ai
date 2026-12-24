"""Tabular records that are indexed for retrieval.

Adapted from gxproof-ai @ 87f16bc (gxproof/records.py), where each CSV row
became one chunk. GanakProof indexes two record sources:

- **Incidents** — one chunk per incident, keyed by its number
  (``incidents#INC-2026-0179``), so an on-call engineer can cite it.
- **Node history** — one chunk per node (``node-history#gpu-a17``), built
  from ``nodes.csv`` and every row of ``node_events.csv`` for that node, in
  date order. An engineer asks "what has happened to gpu-a17?", which no
  single event row answers.

The stored and cited text is a fixed rendering of the CSV fields; nothing is
summarised or reworded, so a citation can be checked against the CSV by eye.

Telemetry and tenants are deliberately *not* indexed: they are structured
lookups for the M2 workflow ("what was GPU 5's temperature the day before?"),
which a similarity search should not answer.
"""

from __future__ import annotations

import csv
import hashlib
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path

INCIDENT_FIELDS = ("incident_id", "opened_at", "node", "gpu", "xid", "error_class", "symptom", "tenant", "tenant_tier",
                   "jobs_affected", "severity", "actions", "runbook", "time_to_restore_h", "rma_id", "root_cause",
                   "recurrence_of")
NODE_FIELDS = ("node_id", "zone", "rack", "pool", "tenant_id", "gpus", "gpu_model", "commissioned", "driver_baseline")
EVENT_FIELDS = ("event_id", "date", "node", "event_type", "details", "reference")


@dataclass(frozen=True)
class RecordDoc:
    doc_id: str
    kind: str
    source: str
    title: str
    sha: str
    triples: list[tuple[int, str, str]]  # (ordinal, heading, text)
    keys: list[str]
    values: list[str]  # field values without labels — the embedding-only "values" alternative


def load_rows(path: Path, expected_fields: tuple[str, ...] | None = None) -> list[dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as fh:
        reader = csv.DictReader(fh)
        if expected_fields is not None and tuple(reader.fieldnames or ()) != expected_fields:
            raise ValueError(f"{path}: columns {reader.fieldnames} != expected {list(expected_fields)}")
        return [dict(row) for row in reader]


def _sha(*paths: Path) -> str:
    h = hashlib.sha256()
    for p in paths:
        h.update(p.read_bytes())
    return h.hexdigest()


def incident_heading(r: dict[str, str]) -> str:
    return f"{r['incident_id']} · {r['node']} · {r['error_class']} · {r['severity']}"


def incident_text(r: dict[str, str]) -> str:
    gpu = f", GPU {r['gpu']}" if r["gpu"] else ""
    xid = f", Xid {r['xid']}" if r["xid"] else ""
    return (
        f"Incident {r['incident_id']}, opened {r['opened_at']}, {r['severity']}.\n"
        f"Node {r['node']}{gpu}{xid}: {r['error_class']}.\n"
        f"Tenant: {r['tenant']} ({r['tenant_tier']}); jobs affected: {r['jobs_affected']}.\n"
        f"Symptom: {r['symptom']}\n"
        f"Actions: {r['actions']}\n"
        f"Runbook: {r['runbook']}. Time to restore: {r['time_to_restore_h']} h. RMA: {r['rma_id'] or 'none'}.\n"
        f"Root cause: {r['root_cause']}\n"
        f"Recurrence of: {r['recurrence_of'] or 'none'}"
    )


def incident_doc(data_dir: Path) -> RecordDoc | None:
    path = data_dir / "records" / "incidents.csv"
    if not path.exists():
        return None
    rows = load_rows(path, INCIDENT_FIELDS)
    triples = [(i, incident_heading(r), incident_text(r)) for i, r in enumerate(rows)]
    return RecordDoc("incidents", "incident", "records/incidents.csv", "Incident Register", _sha(path), triples,
                     [r["incident_id"] for r in rows], ["\n".join(r[f] for f in INCIDENT_FIELDS if r[f]) for r in rows])


def node_history_doc(data_dir: Path) -> RecordDoc | None:
    npath, epath = data_dir / "records" / "nodes.csv", data_dir / "records" / "node_events.csv"
    if not (npath.exists() and epath.exists()):
        return None
    nodes = load_rows(npath, NODE_FIELDS)
    events: dict[str, list[dict[str, str]]] = defaultdict(list)
    for e in load_rows(epath, EVENT_FIELDS):
        events[e["node"]].append(e)
    triples, keys, values = [], [], []
    for i, n in enumerate(nodes):
        evs = sorted(events.get(n["node_id"], []), key=lambda e: (e["date"], e["event_id"]))
        head = f"{n['node_id']} · rack {n['rack']} · {n['pool']} pool"
        lines = [
            f"Node {n['node_id']}: zone {n['zone']}, rack {n['rack']}, {n['pool']} pool"
            + (f", tenant {n['tenant_id']}" if n["tenant_id"] else "")
            + f"; {n['gpus']} × {n['gpu_model']}; commissioned {n['commissioned']}; driver baseline {n['driver_baseline']}.",
            "History:",
        ]
        lines += [f"- {e['date']} {e['event_type']}: {e['details']}" + (f" [{e['reference']}]" if e["reference"] else "")
                  for e in evs]
        triples.append((i, head, "\n".join(lines)))
        keys.append(n["node_id"])
        values.append("\n".join([*(n[f] for f in NODE_FIELDS if n[f]), *(f"{e['event_type']} {e['details']} {e['reference']}" for e in evs)]))
    return RecordDoc("node-history", "node_history", "records/nodes.csv + records/node_events.csv", "Node History",
                     _sha(npath, epath), triples, keys, values)


def record_documents(data_dir: Path) -> list[RecordDoc]:
    return [d for d in (incident_doc(data_dir), node_history_doc(data_dir)) if d is not None]
