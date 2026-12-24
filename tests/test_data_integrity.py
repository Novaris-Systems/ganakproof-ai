"""The synthetic corpus is internally consistent and matches its generator."""

from __future__ import annotations

import csv
import json
import subprocess
import sys
from pathlib import Path

from ganakproof.config import REPO_ROOT

DATA = REPO_ROOT / "data"


def _rows(name: str) -> list[dict[str, str]]:
    with (DATA / "records" / name).open(encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def test_generator_reproduces_the_committed_records() -> None:
    r = subprocess.run([sys.executable, str(REPO_ROOT / "scripts" / "generate_synthetic_data.py"), "--check"],
                       capture_output=True, text=True)
    assert r.returncode == 0, r.stderr


def test_references_resolve() -> None:
    nodes = {r["node_id"] for r in _rows("nodes.csv")}
    incidents = _rows("incidents.csv")
    ids = {r["incident_id"] for r in incidents}
    runbooks = {p.stem[:10].upper() for p in (DATA / "runbooks").glob("ngc-rb-*.md")}
    assert len(runbooks) == 12
    for r in incidents:
        assert r["node"] in nodes
        assert r["runbook"] in runbooks, r["runbook"]
        assert not r["recurrence_of"] or r["recurrence_of"] in ids
    for e in _rows("node_events.csv"):
        assert e["node"] in nodes
        assert not e["reference"].startswith("INC-") or e["reference"] in ids
    rmas = [r["rma_id"] for r in incidents if r["rma_id"]]
    assert len(rmas) == len(set(rmas))
    assert rmas == sorted(rmas)  # numbered in date order


def test_question_sets_reference_real_sources() -> None:
    ids = {r["incident_id"] for r in _rows("incidents.csv")}
    nodes = {r["node_id"] for r in _rows("nodes.csv")}
    docs = {p.stem for p in (DATA / "runbooks").glob("*.md")}
    for name in ("m1_sample_questions.json", "m1_holdout_questions.json"):
        for case in json.loads((REPO_ROOT / "evals" / name).read_text(encoding="utf-8"))["cases"]:
            assert case["source_kind"] in ("runbook", "incident", "node_history")
            for e in case["expected"]:
                if "§" in e:
                    assert e.split("§")[0] in docs, e
                elif e.startswith("incidents#"):
                    assert e.split("#")[1] in ids, e
                else:
                    assert e.startswith("node-history#") and e.split("#")[1] in nodes, e


def test_no_real_provider_names_in_the_corpus() -> None:
    import re

    text = "\n".join(p.read_text(encoding="utf-8") for p in DATA.rglob("*") if p.is_file()).lower()
    for name in ("yotta", "e2e networks", "neysa", "nxtgen", "aws", "azure", "coreweave", "lambda labs"):
        assert not re.search(rf"\b{re.escape(name)}\b", text), name
