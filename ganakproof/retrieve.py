"""Query the index and return traceable hits.

Copied from gxproof-ai @ 87f16bc (gxproof/retrieve.py; originally adapted from aeroproof-ai @ 4e4e560); see
docs/decisions/0001-engine-reuse.md. Change: optional ``kinds`` filter
(``runbook``, ``incident``, ``node_history``).
"""

from __future__ import annotations

import re
from typing import Sequence

from .config import Settings, get_settings
from .embeddings import load_embedder
from .glossary import expand
from .ingest import embedder_path
from .store import ChunkStore, Hit

KINDS = ("runbook", "incident", "node_history")

# Record identifiers an on-call engineer types: incident, RMA, change and runbook numbers, and
# node names. Unlike GxProof's equipment codes, a node name narrows a search to that node's own
# incidents and history (a few dozen records out of several hundred), which is what a question
# about one node needs. Xid codes are not boosted: they recur across many incidents and runbooks.
_IDENTIFIER = re.compile(
    r"(?<![A-Za-z0-9-])(INC-\d{4}-\d{4}|RMA-\d{4}-\d{4}|CHG-\d{4}-\d{3}|NGC-RB-\d{3}|gpu-[abs]\d{2})(?![A-Za-z0-9])",
    re.IGNORECASE,
)


def identifiers_in(text: str) -> list[str]:
    return list(dict.fromkeys((m.lower() if m.lower().startswith("gpu-") else m.upper()) for m in _IDENTIFIER.findall(text)))


class Retriever:
    def __init__(self, settings: Settings | None = None) -> None:
        self.settings = settings or get_settings()
        if not self.settings.db_path.exists():
            raise FileNotFoundError(
                f"Index not found at {self.settings.db_path}. Run: python -m ganakproof ingest"
            )
        self.store = ChunkStore(self.settings.db_path)
        indexed_with = self.store.get_meta("embedder")
        if indexed_with and indexed_with != self.settings.embedder:
            raise RuntimeError(
                f"Index was built with embedder '{indexed_with}' but GANAKPROOF_EMBEDDER='{self.settings.embedder}'. "
                "Re-run ingest or change the setting."
            )
        self.embedder = load_embedder(self.settings.embedder, embedder_path(self.settings))

    def search(
        self,
        query: str,
        top_k: int | None = None,
        min_score: float | None = None,
        kinds: Sequence[str] | None = None,
    ) -> list[Hit]:
        if kinds:
            unknown = set(kinds) - set(KINDS)
            if unknown:
                raise ValueError(f"Unknown source kind(s) {sorted(unknown)}; use {', '.join(KINDS)}")
        vec = self.embedder.embed([expand(query)])[0]
        return self.store.search(
            vec,
            top_k=top_k or self.settings.top_k,
            min_score=self.settings.min_score if min_score is None else min_score,
            kinds=kinds,
            boost_terms=identifiers_in(query),
            boost=self.settings.id_boost,
        )

    def close(self) -> None:
        self.store.close()
