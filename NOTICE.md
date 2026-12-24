# Provenance

GanakProof AI reuses the retrieval engine of GxProof AI (Novaris-Systems/gxproof-ai, commit 87f16bc, "M1"), which adapted it from AeroProof AI (Novaris-Systems/aeroproof-ai, commit 4e4e560). Same owner. Each module names its origin in its first lines.

| GanakProof module | Origin |
|---|---|
| `chunking.py`, `embeddings.py`, `glossary.py` | Copied; docstrings changed only |
| `config.py`, `store.py`, `rag.py`, `llm.py`, `cli.py`, `sample_check.py`, `retrieve.py`, `ingest.py` | Adapted: GANAKPROOF_ settings, runbook/incident/node-history kinds, node-name boost, SRE system prompt, section-level expected sources, header-chunk skipping, title weight |
| `records.py` | Rewritten: incident register and per-node history |

No text from any provider's runbooks, tickets or vendor documentation is included. The runbooks under `data/runbooks/` were written for this prototype.
