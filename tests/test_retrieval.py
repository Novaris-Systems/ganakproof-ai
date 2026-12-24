"""End-to-end retrieval over the real synthetic corpus (offline: TF-IDF, extractive).

The assertions encode the M1 result as published in evals/results/: 7 of 10
sample questions pass with the chosen settings, and the three known misses
stay misses. If retrieval changes, these tests say so and the published
results must be regenerated.
"""

from __future__ import annotations

import json
from dataclasses import replace

import pytest

from ganakproof.config import REPO_ROOT, Settings
from ganakproof.ingest import ingest
from ganakproof.llm import NOT_COVERED
from ganakproof.rag import ask
from ganakproof.retrieve import Retriever, identifiers_in
from ganakproof.sample_check import HOLDOUT_PATH, run_check


@pytest.fixture(scope="module")
def settings(tmp_path_factory: pytest.TempPathFactory) -> Settings:
    db = tmp_path_factory.mktemp("index") / "index.sqlite"
    s = Settings(data_dir=REPO_ROOT / "data", db_path=db, embedder="tfidf", llm="none", top_k=5, min_score=0.0)
    report = ingest(s)
    assert report.by_kind == {"runbook": 69, "incident": 250, "node_history": 68}
    return s


def test_m1_result_matches_the_published_one(settings: Settings) -> None:
    rep = run_check(settings)
    assert rep.passed == 7 and rep.passed_typed == 7
    assert {c.id for c in rep.cases if not c.passed} == {"Q01", "Q03", "Q07"}
    published = json.loads((REPO_ROOT / "evals" / "results" / "m1-retrieval-check.json").read_text(encoding="utf-8"))
    assert [(c["id"], c["rank"], c["rank_typed"]) for c in published["cases"]] == \
        [(c.id, c.rank, c.rank_typed) for c in rep.cases]


def test_holdout_result_matches_the_published_one(settings: Settings) -> None:
    rep = run_check(settings, HOLDOUT_PATH)
    published = json.loads((REPO_ROOT / "evals" / "results" / "m1-holdout-check.json").read_text(encoding="utf-8"))
    assert (rep.passed, rep.passed_typed) == (published["passed"], published["passed_typed"]) == (6, 7)


def test_node_names_and_record_numbers_are_identifiers() -> None:
    assert identifiers_in("history of gpu-B05 and INC-2026-0240, see RMA-2026-0014 and ngc-rb-003") == \
        ["gpu-b05", "INC-2026-0240", "RMA-2026-0014", "NGC-RB-003"]
    assert identifiers_in("Xid 79 on node 7") == []


def test_kind_filter_and_node_boost(settings: Settings) -> None:
    r = Retriever(settings)
    try:
        hits = r.search("what happened to gpu-b21", top_k=5, kinds=["incident", "node_history"])
        assert hits and all(h.chunk.kind in ("incident", "node_history") for h in hits)
        assert all("gpu-b21" in h.chunk.text for h in hits[:3])
        with pytest.raises(ValueError):
            r.search("x", kinds=["sop"])
    finally:
        r.close()


def test_ask_cites_and_refuses_when_nothing_matches(settings: Settings) -> None:
    t = ask("What is the SLA credit for an enterprise tenant?", settings, top_k=3)
    assert "[S1]" in t.answer and t.retrieved
    empty = ask("zzqx qqzx", replace(settings, min_score=0.05), top_k=3)
    assert NOT_COVERED in empty.answer or not empty.retrieved
