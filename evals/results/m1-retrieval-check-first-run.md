# M1 retrieval check — sample questions

> GanakProof AI — public prototype, not for production use. Synthetic data only; not connected to any real cluster.

Generated 2026-12-24T18:35:41+00:00 · embedder `tfidf` · heading weight 2, record embedding `full`, ID boost 0.1 · offline, no API keys · pass = an acceptable source at rank 1–3 (top 5 retrieved).

**All sources searched together: 6/10 passed.** **Searched within the question's source type (`--kind`): 6/10 passed.**

| # | Question | Source type | Expected (any) | Rank, all sources | Rank, own source type | Top hit, all sources |
|---|---|---|---|---|---|---|
| Q01 | A node just logged Xid 79. What are the first things on-call should do? | runbook | `ngc-rb-003-gpu-fallen-off-the-bus§2` | **not in top 5 — FAIL** | **not in top 5 — FAIL** | `ngc-rb-003-gpu-fallen-off-the-bus#003` (0.544) |
| Q02 | When does an uncorrectable ECC error mean we must drain the node rather than let the jobs finish? | runbook | `ngc-rb-002-ecc-and-row-remapping§3` | 1 | 1 | `ngc-rb-002-ecc-and-row-remapping#003` (0.376) |
| Q03 | How long do training tenants get to checkpoint before we drain a node? | runbook | `ngc-rb-006-node-cordon-and-drain§3` | **4 — FAIL** | **4 — FAIL** | `ngc-rb-003-gpu-fallen-off-the-bus#002` (0.249) |
| Q04 | What SLA credit does an enterprise inference tenant get for 3 hours of downtime in a month? | runbook | `ngc-rb-011-sla-credit-policy§2` | **not in top 5 — FAIL** | **not in top 5 — FAIL** | `ngc-rb-011-sla-credit-policy#005` (0.576) |
| Q05 | What evidence must an RMA ticket include, and who approves it? | runbook | `ngc-rb-009-rma-process§2`<br>`ngc-rb-009-rma-process§3` | 1 | 1 | `ngc-rb-009-rma-process#002` (0.354) |
| Q06 | Is Xid 13 a hardware fault that needs the node drained? | runbook | `ngc-rb-012-application-caused-gpu-errors§1`<br>`ngc-rb-012-application-caused-gpu-errors§2` | 1 | 1 | `ngc-rb-012-application-caused-gpu-errors#001` (0.430) |
| Q07 | Can we power-cycle a node during the year-end change freeze? | runbook | `ngc-rb-010-maintenance-windows-and-change-freeze§3` | **4 — FAIL** | **4 — FAIL** | `ngc-rb-010-maintenance-windows-and-change-freeze#004` (0.650) |
| Q08 | How many times has GPU 5 on gpu-a17 fallen off the bus, and what was done each time? | incident | `incidents#INC-2026-0179`<br>`incidents#INC-2026-0202`<br>`incidents#INC-2026-0240`<br>`node-history#gpu-a17` | 1 | 1 | `incidents#INC-2026-0179` (0.606) |
| Q09 | Has gpu-b05 had GPUs replaced under RMA? | node_history | `node-history#gpu-b05`<br>`incidents#INC-2026-0198`<br>`incidents#INC-2026-0242` | 1 | 1 | `incidents#INC-2026-0198` (0.383) |
| Q10 | How long did it take to restore gpu-b21 after the NVLink errors in November? | incident | `incidents#INC-2026-0212`<br>`incidents#INC-2026-0237`<br>`node-history#gpu-b21` | 1 | 1 | `incidents#INC-2026-0212` (0.512) |

## Failures

- **Q01** (all sources) — returned: `ngc-rb-003-gpu-fallen-off-the-bus#003` (0.544), `ngc-rb-003-gpu-fallen-off-the-bus#005` (0.527), `ngc-rb-003-gpu-fallen-off-the-bus#001` (0.447), `ngc-rb-003-gpu-fallen-off-the-bus#000` (0.438), `incidents#INC-2026-0160` (0.404)
- **Q03** (all sources) — returned: `ngc-rb-003-gpu-fallen-off-the-bus#002` (0.249), `ngc-rb-002-ecc-and-row-remapping#003` (0.239), `ngc-rb-004-nvlink-and-fabric-errors#002` (0.232), `ngc-rb-006-node-cordon-and-drain#003` (0.198), `incidents#INC-2026-0176` (0.198)
- **Q04** (all sources) — returned: `ngc-rb-011-sla-credit-policy#005` (0.576), `ngc-rb-011-sla-credit-policy#004` (0.561), `ngc-rb-011-sla-credit-policy#000` (0.513), `ngc-rb-008-tenant-communication#004` (0.508), `ngc-rb-011-sla-credit-policy#001` (0.498)
- **Q07** (all sources) — returned: `ngc-rb-010-maintenance-windows-and-change-freeze#004` (0.650), `ngc-rb-010-maintenance-windows-and-change-freeze#005` (0.611), `ngc-rb-010-maintenance-windows-and-change-freeze#002` (0.578), `ngc-rb-010-maintenance-windows-and-change-freeze#003` (0.572), `ngc-rb-010-maintenance-windows-and-change-freeze#000` (0.557)
