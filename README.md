# GanakProof AI

Governed GPU incident and capacity copilot — an independent initiative by Novaris Systems.

> **Status: public prototype, not a client delivery. Not for production use.** All data is synthetic: "Nilgiri GPU Cloud" is a fictional GPU cloud, and every runbook, node, tenant, incident and number in this repository is invented for it. Not connected to any real cluster. Built in milestones; each milestone is a reviewed pull request.

GanakProof AI turns a GPU alert into a cited triage plan: the probable fault class, the runbook steps that apply, a cordon and drain plan, the affected tenants and their SLA exposure, an RMA draft and a tenant notice. Nothing executes until the on-call SRE approves it. It is the fourth vertical in the "Proof" series after AeroProof AI, GxProof AI and YantraProof AI, and reuses their engine ([ADR 0001](docs/decisions/0001-engine-reuse.md)).

| Component | Milestone | State |
|---|---|---|
| Retrieval with cited answers over runbooks, past incidents and node history | M1 | **Built; done-when not met.** 7/10 sample questions at rank 1–3 (first run 6/10); held-out 6/8. Owner decision needed ([design note](docs/architecture/m1-retrieval.md)) |
| Incident workflow, approval gate, append-only audit log, telemetry reader | M2 | Planned |
| Evaluation harness over 25 scripted incidents | M3 | Planned |
| Public walkthrough page | M4 | Planned |

## M1 result

| Question set | All sources | Within the question's source type (`--kind`) |
|---|---|---|
| 10 sample questions (gate) | **7/10**: Q01, Q03 and Q07 fail | 7/10 |
| 8 held-out questions | 6/8: H02, H04 fail | 7/8 |

Tables: [final run](evals/results/m1-retrieval-check.md) · [first run](evals/results/m1-retrieval-check-first-run.md) · [held-out](evals/results/m1-holdout-check.md) · [ablation](evals/results/m1-ablation.md). The design note explains why the remaining questions fail: they are wording gaps that keyword search cannot bridge.

## Quick start

Requires Python 3.10+. No API keys are needed.

```bash
git clone https://github.com/Novaris-Systems/ganakproof-ai.git
cd ganakproof-ai
python -m venv .venv && source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt

python -m ganakproof ingest
python -m ganakproof status
python -m ganakproof search "uncorrectable ECC error drain" --kind runbook
python -m ganakproof ask "Has gpu-b05 had GPUs replaced under RMA?" --trace-dir traces/
python -m ganakproof search "NVLink errors gpu-b21" --kind incident
python -m ganakproof check                               # the M1 gate; writes evals/results/
python -m pytest -q
```

To answer with Claude instead of returning passages verbatim: run `pip install anthropic`, copy `.env.example` to `.env`, and set `GANAKPROOF_LLM=anthropic` and your `ANTHROPIC_API_KEY`. The system prompt restricts answers to the retrieved passages and requires a citation on every sentence. It never presents a cordon, drain, reset, RMA or notice as done or decided. This path is wired but has not been run with a key.

## Repository layout

```
ganakproof/                 application package (engine copied from GxProof AI; see NOTICE.md)
data/runbooks/              12 synthetic runbooks + about-this-knowledge-base
data/records/               incidents (250), node_events, nodes (68), tenants (7), telemetry_daily (90 days × 64 nodes)
data/glossary.json          GPU-operations aliases used for retrieval expansion
scripts/generate_synthetic_data.py   seeded generator for data/records; CI checks the files match it
scripts/m1_ablation.py      every indexing option on the sample questions
evals/                      M1 sample and held-out questions; results/ committed (first run included)
docs/                       requirements, design note per milestone, decisions
tests/                      pytest suite (offline)
```

## Responsible use and boundaries

- Synthetic data only. Nilgiri GPU Cloud, its tenants, nodes and incidents are invented, and no real provider's runbooks or tickets were copied. GPU driver error codes are used with their publicly documented meaning, simplified.
- Decision support, not authority. From M2, no cordon, drain, reset, reboot, tenant notice or RMA happens without the named approver.
- Evaluation failures are published, not only passes.

## Project ownership

[Novaris Systems](https://novarissystems.in) · Project Owner: Ruba Anwar, Founder & Brand Director
