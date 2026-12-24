# GanakProof AI — business requirements (public prototype)

Synthetic scenario: Nilgiri GPU Cloud (fictional), 64 GPU nodes × 8 H100-class GPUs on Kubernetes, tenants on enterprise-inference, startup-training and academic tiers.

| ID | Requirement | Milestone |
|---|---|---|
| BR-01 | Answer on-call questions from the runbooks, past incidents and node history, citing every source. | M1 |
| BR-02 | Search can be limited to one source type (runbook, incident, node history). | M1 |
| BR-03 | When the sources do not answer, say so instead of guessing. | M1 |
| BR-04 | For a GPU alert, propose the fault class with evidence (error code, telemetry window, node history, similar incidents). | M2 |
| BR-05 | Draft the ordered actions from the applicable runbook: notify → checkpoint grace → cordon → drain → reset, reboot or RMA. | M2 |
| BR-06 | List affected tenants and jobs with SLA-credit exposure, and spare capacity to move work to. | M2 |
| BR-07 | Draft the tenant notice and the RMA ticket. | M2 |
| BR-08 | No cordon, drain, reset, reboot, notice or RMA without the right approver (on-call SRE; incident commander; infrastructure lead for RMA); who, when and why recorded in an append-only, hash-chained audit log. | M2 |
| BR-09 | Respect change-freeze and maintenance-window rules. | M2 |
| BR-10 | Fleet view: recurring nodes and fault classes; idle capacity. | M2 |
| BR-11 | Evaluate on 25 scripted incidents (fault class, runbook, plan, SLA exposure, gate never bypassed); publish failures. | M3 |
| BR-12 | A public walkthrough page labelled "public prototype". | M4 |

## Guardrails

- Drafts only; every sentence traceable to a source.
- Not connected to any real cluster; synthetic data only; no real provider, tenant or vendor text.
- Banner on every output: "public prototype, not for production use".
