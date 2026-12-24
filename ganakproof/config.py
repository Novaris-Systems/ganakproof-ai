"""Runtime configuration, loaded from environment variables / .env.

Copied from gxproof-ai @ 87f16bc (gxproof/config.py; originally adapted from aeroproof-ai @ 4e4e560); see
docs/decisions/0001-engine-reuse.md. Changes: GANAKPROOF_ prefix, a single
data directory holding several source kinds instead of one policy folder.

Nothing here requires an API key. The defaults run fully offline so the
prototype can be exercised without credentials; the Anthropic path is
enabled only when ANTHROPIC_API_KEY is present and GANAKPROOF_LLM=anthropic.
"""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

REPO_ROOT = Path(__file__).resolve().parent.parent

BANNER = "GanakProof AI — public prototype, not for production use. Synthetic data only; not connected to any real cluster."


def _env(name: str, default: str) -> str:
    value = os.getenv(name)
    return value if value not in (None, "") else default


@dataclass(frozen=True)
class Settings:
    # Paths
    data_dir: Path = field(default_factory=lambda: Path(_env("GANAKPROOF_DATA_DIR", str(REPO_ROOT / "data"))))
    db_path: Path = field(
        default_factory=lambda: Path(_env("GANAKPROOF_DB_PATH", str(REPO_ROOT / ".ganakproof" / "index.sqlite")))
    )

    # Chunking (markdown sources; CSV records are one chunk per row)
    chunk_chars: int = field(default_factory=lambda: int(_env("GANAKPROOF_CHUNK_CHARS", "900")))
    chunk_overlap: int = field(default_factory=lambda: int(_env("GANAKPROOF_CHUNK_OVERLAP", "150")))

    # Embeddings: "tfidf" (local, no key) or "voyage" (needs VOYAGE_API_KEY)
    embedder: str = field(default_factory=lambda: _env("GANAKPROOF_EMBEDDER", "tfidf"))
    voyage_model: str = field(default_factory=lambda: _env("VOYAGE_MODEL", "voyage-3"))

    # LLM: "none" (extractive, no key) or "anthropic" (needs ANTHROPIC_API_KEY)
    llm: str = field(default_factory=lambda: _env("GANAKPROOF_LLM", "none"))
    anthropic_model: str = field(default_factory=lambda: _env("ANTHROPIC_MODEL", "claude-sonnet-5-5"))
    max_tokens: int = field(default_factory=lambda: int(_env("GANAKPROOF_MAX_TOKENS", "900")))

    # Retrieval
    top_k: int = field(default_factory=lambda: int(_env("GANAKPROOF_TOP_K", "5")))
    min_score: float = field(default_factory=lambda: float(_env("GANAKPROOF_MIN_SCORE", "0.05")))
    # Added to the cosine score of chunks that contain a record identifier named in the
    # query (incident, RMA, change or runbook number, or a node name). 0 disables it.
    # Default chosen from scripts/m1_ablation.py; see docs/architecture/m1-retrieval.md.
    id_boost: float = field(default_factory=lambda: float(_env("GANAKPROOF_ID_BOOST", "0.1")))

    # Indexing (changing these needs a re-ingest)
    # How many times the section heading is repeated in the embedded text (field weighting).
    heading_weight: int = field(default_factory=lambda: int(_env("GANAKPROOF_HEADING_WEIGHT", "2")))
    # "full": embed the cited rendering of a CSV record, field labels included;
    # "values": embed only the field values (labels such as "Root cause:" are left out).
    record_embed: str = field(default_factory=lambda: _env("GANAKPROOF_RECORD_EMBED", "full"))
    # Drop markdown chunks that hold only a document's header block (ID, version, owner).
    skip_metadata: bool = field(default_factory=lambda: _env("GANAKPROOF_SKIP_METADATA", "1") == "1")
    # Index each runbook's "Revision History" section (1) or leave it out (0).
    index_revision_history: bool = field(default_factory=lambda: _env("GANAKPROOF_INDEX_REVISION_HISTORY", "1") == "1")
    # How many times the document title is prepended to each chunk's embedded text (0 = not at all).
    title_weight: int = field(default_factory=lambda: int(_env("GANAKPROOF_TITLE_WEIGHT", "0")))


def get_settings() -> Settings:
    return Settings()
