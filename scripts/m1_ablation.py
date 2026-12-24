#!/usr/bin/env python3
"""Run the M1 check under each retrieval option, on the sample questions only.

Held-out questions are not used here; they are run once, after an option is
chosen. Writes evals/results/m1-ablation.md.
"""

from __future__ import annotations

import itertools
import sys
import tempfile
from dataclasses import replace
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from ganakproof.config import REPO_ROOT, get_settings  # noqa: E402
from ganakproof.ingest import ingest  # noqa: E402
from ganakproof.sample_check import run_check  # noqa: E402


def main() -> int:
    base = replace(get_settings(), embedder="tfidf", llm="none")
    rows = []
    grid = itertools.product([True, False], [True, False], [2, 1], [1, 0])
    for skip_meta, rev, hw, tw in grid:
        s = replace(base, db_path=Path(tempfile.mkdtemp()) / "i.sqlite", skip_metadata=skip_meta,
                    index_revision_history=rev, heading_weight=hw, title_weight=tw)
        ingest(s)
        rep = run_check(s)
        fails = [c.id for c in rep.cases if not c.passed]
        rows.append((skip_meta, rev, hw, tw, rep.passed, rep.passed_typed, ", ".join(fails) or "—"))
    lines = ["# M1 ablation — sample questions only", "",
             "TF-IDF, offline. Held-out questions are not used to choose an option.", "",
             "| Skip header chunks | Index revision history | Heading weight | Title weight | Pass, all sources | Pass, own type | Failing |",
             "|---|---|---|---|---|---|---|"]
    lines += [f"| {'yes' if a else 'no'} | {'yes' if b else 'no'} | {c} | {d} | {e}/10 | {f}/10 | {g} |" for a, b, c, d, e, f, g in rows]
    out = REPO_ROOT / "evals" / "results" / "m1-ablation.md"
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
