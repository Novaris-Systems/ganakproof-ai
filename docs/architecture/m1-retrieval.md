# M1 — Retrieval with cited answers over runbooks, incidents and node history

**Status:** built and tested offline (no API keys). **Done-when not met: 7/10** sample questions return the right source at rank 1–3 (first run 6/10). Held-out questions, never used for tuning: 6/8 with all sources, 7/8 within the question's source type. The Anthropic and Voyage paths are wired but not run with real keys.

## What it does

An on-call engineer asks a question ("A node just logged Xid 79, what first?", "Has gpu-b05 had GPUs replaced under RMA?"). GanakProof returns the most relevant passages, each with a citation the engineer can open:

| Source | Kind | One chunk per | Citation |
|---|---|---|---|
| 12 runbooks (`data/runbooks/`) | `runbook` | section | `ngc-rb-003-gpu-fallen-off-the-bus#002` |
| Incident register (250) | `incident` | incident | `incidents#INC-2026-0240` |
| Node history (68 nodes) | `node_history` | node: master data plus every event in date order | `node-history#gpu-b05` |

Telemetry and tenants are not indexed: they are structured lookups for M2 (BR-04, BR-06), which a similarity search should not answer.

## Engine

Copied from GxProof AI (ADR 0001). Changes:

- `records.py` builds the incident and node-history documents.
- Identifier boost: incident, RMA, change and runbook numbers, and **node names**. Unlike GxProof's equipment codes, a node name narrows a search to that node's few dozen records, which is what a question about one node needs. Xid codes are not boosted; they recur across many records.
- Glossary for GPU operations (`data/glossary.json`): "fell off the bus" ↔ Xid 79, DBE ↔ uncorrectable ECC, RMA ↔ return to vendor, and so on. It changes only the embedded text, never the cited text.
- System prompt for the Claude path: answers only from the passages, a citation on every sentence, and never states that a cordon, drain, reset, RMA or notice has been or should be executed without approval.

## How M1 was measured

The 10 sample questions and 8 held-out questions, with their acceptable sources, were committed (`346a4e4`) before any retrieval code ran. An expected entry `doc§N` accepts any chunk in section N of that runbook; record entries are exact.

| Run | Sample, all sources | Sample, own type | Held-out, all sources | Held-out, own type |
|---|---|---|---|---|
| First run: inherited GxProof settings | 6/10 | 6/10 | 6/8 | 7/8 |
| **Chosen: skip header chunks, no title prefix** | **7/10** | **7/10** | **6/8** | **7/8** |

Two changes were made after the first run:

1. **Header chunks dropped.** A runbook's header block (Document ID, Version, Owner) became a chunk of its own that carried the title words but no procedure. It did not change the pass count on its own.
2. **Title prefix removed from the embedded text.** Short chunks, such as a revision-history table or a two-line "Exceptions" section, were dominated by the runbook title and outranked the section that answers. The [ablation](../../evals/results/m1-ablation.md) tried 16 combinations of header skipping, revision-history indexing, heading weight and title weight. Ten of the 16 reached 7/10 (all sources); none reached more. Among the two candidates that change only one thing from the inherited settings, this one had the higher MRR on the sample set (0.695 against 0.653). The held-out set was then run once and did not move (6/8 both before and after).

## What still fails, and why

- **Q01** "A node just logged Xid 79. What are the first things on-call should do?" The answer, NGC-RB-003 §2 "First Actions", never repeats "Xid 79". Sections and incidents that do mention it rank higher.
- **Q03** "How long do training tenants get to checkpoint before we drain a node?" Several runbooks' first-action lists mention the checkpoint grace period. The section that defines it (NGC-RB-006 §3) comes 4th.
- **Q07** "Can we power-cycle a node during the year-end change freeze?" The revision-history row ("fault remediation on drained nodes allowed during freeze") and §4 "Exceptions" outrank §3, which says what is allowed. §3 is 5th.
- **Held-out H02 and H04:** the right section is about a different word ("notice" against "told"; "burn-in" against "checks must pass").

These are wording gaps that keyword search cannot bridge. This is the same ceiling YantraProof M1 reached.

## Options to meet the done-when (owner's decision)

1. **Dense embeddings via the Voyage path** (wired; needs the owner's `VOYAGE_API_KEY`), measured on a fresh third question set.
2. **Accept 7/10 as a documented limit for M1**, and move on to M2, where the workflow attaches the applicable runbook by error code (the triage table in NGC-RB-001 §3) rather than by similarity.

## Not in M1

The incident workflow, approval gate, audit log and telemetry reader are M2. The 25 scored incidents are M3.
