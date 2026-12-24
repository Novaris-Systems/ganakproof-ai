"""Smoke tests for the CLI. Each test builds its own index in a temp directory."""

from __future__ import annotations

from pathlib import Path

import pytest

from ganakproof.cli import main


@pytest.fixture()
def env(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    monkeypatch.setenv("GANAKPROOF_DB_PATH", str(tmp_path / "idx.sqlite"))
    monkeypatch.setenv("GANAKPROOF_LLM", "none")
    monkeypatch.setenv("GANAKPROOF_EMBEDDER", "tfidf")
    assert main(["ingest"]) == 0
    return tmp_path


def test_search_and_ask_print_banner_and_sources(env: Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["search", "RMA approval and evidence", "--kind", "runbook"]) == 0
    out = capsys.readouterr().out
    assert "not for production use" in out and "ngc-rb-009-rma-process#" in out
    assert main(["ask", "What happened to gpu-a17?", "--top-k", "2", "--trace-dir", str(env / "t")]) == 0
    out = capsys.readouterr().out
    assert "[S1]" in out and "Sources:" in out and "Trace written" in out


def test_check_writes_results_and_reports_the_shortfall(env: Path) -> None:
    assert main(["check", "--out", str(env / "res")]) == 0
    assert (env / "res" / "m1-retrieval-check.md").exists()
    assert main(["check", "--no-write", "--fail-under", "1.0"]) == 4  # done-when not met: 7/10


def test_missing_index_is_a_clean_error(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys) -> None:
    monkeypatch.setenv("GANAKPROOF_DB_PATH", str(tmp_path / "none.sqlite"))
    assert main(["search", "anything"]) == 2
    assert "Run: python -m ganakproof ingest" in capsys.readouterr().err
