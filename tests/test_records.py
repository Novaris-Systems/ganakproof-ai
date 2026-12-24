"""Record rendering and node-history assembly."""

from __future__ import annotations

from ganakproof.config import REPO_ROOT
from ganakproof.records import incident_doc, node_history_doc, record_documents

DATA = REPO_ROOT / "data"


def test_incidents_are_one_chunk_per_row_keyed_by_number() -> None:
    d = incident_doc(DATA)
    assert d.kind == "incident" and len(d.triples) == 250
    i = d.keys.index("INC-2026-0240")
    heading, text = d.triples[i][1], d.triples[i][2]
    assert heading == "INC-2026-0240 · gpu-a17 · GPU fell off the bus · Sev 2"
    assert "Xid 79" in text and "RMA-2026-0014" in text and "Recurrence of: INC-2026-0202" in text


def test_node_history_gathers_every_event_in_date_order() -> None:
    d = node_history_doc(DATA)
    assert d.kind == "node_history" and len(d.keys) == 68  # 64 nodes + 4 spares
    text = d.triples[d.keys.index("gpu-b05")][2]
    assert text.index("Commissioned") < text.index("RMA-2026-0008") < text.index("RMA-2026-0015")
    assert "Part replaced" in text
    a26 = d.triples[d.keys.index("gpu-a26")][2]
    assert "Upgrade skipped" in a26 and "behind fleet baseline" in a26


def test_record_documents_lists_both_sources() -> None:
    assert [d.doc_id for d in record_documents(DATA)] == ["incidents", "node-history"]
