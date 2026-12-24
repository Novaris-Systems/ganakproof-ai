# M1 retrieval check — sample questions

> GanakProof AI — public prototype, not for production use. Synthetic data only; not connected to any real cluster.

Generated 2026-12-24T18:37:15+00:00 · embedder `tfidf` · heading weight 2, record embedding `full`, ID boost 0.1 · offline, no API keys · pass = an acceptable source at rank 1–3 (top 5 retrieved).

**All sources searched together: 6/8 passed.** **Searched within the question's source type (`--kind`): 7/8 passed.**

| # | Question | Source type | Expected (any) | Rank, all sources | Rank, own source type | Top hit, all sources |
|---|---|---|---|---|---|---|
| H01 | What GPU temperature means we should cordon the node? | runbook | `ngc-rb-005-thermal-and-power-events§1` | 1 | 1 | `ngc-rb-005-thermal-and-power-events#001` (0.363) |
| H02 | How quickly must an enterprise tenant be told about an incident? | runbook | `ngc-rb-008-tenant-communication§1` | **not in top 5 — FAIL** | 3 | `ngc-rb-001-gpu-error-code-triage#005` (0.197) |
| H03 | What does Xid 63 mean and when should the GPU reset happen? | runbook | `ngc-rb-002-ecc-and-row-remapping§4` | 1 | 1 | `ngc-rb-002-ecc-and-row-remapping#004` (0.445) |
| H04 | What checks must pass after a GPU reset before the node goes back into service? | runbook | `ngc-rb-007-gpu-reset-and-node-reboot§3` | **not in top 5 — FAIL** | **not in top 5 — FAIL** | `ngc-rb-006-node-cordon-and-drain#006` (0.199) |
| H05 | Why does gpu-a09 keep overheating? | incident | `incidents#INC-2026-0165`<br>`incidents#INC-2026-0195`<br>`node-history#gpu-a09`<br>`ngc-rb-005-thermal-and-power-events§2` | 1 | 1 | `incidents#INC-2026-0165` (0.495) |
| H06 | Which node missed the September driver upgrade? | node_history | `node-history#gpu-a26`<br>`incidents#INC-2026-0223` | 1 | 1 | `incidents#INC-2026-0223` (0.263) |
| H07 | When is the weekly maintenance window? | runbook | `ngc-rb-010-maintenance-windows-and-change-freeze§1` | 1 | 1 | `ngc-rb-010-maintenance-windows-and-change-freeze#001` (0.218) |
| H08 | What do we do if a fabric link flaps more than three times in an hour? | runbook | `ngc-rb-004-nvlink-and-fabric-errors§3` | 1 | 1 | `ngc-rb-004-nvlink-and-fabric-errors#003` (0.435) |

## Failures

- **H02** (all sources) — returned: `ngc-rb-001-gpu-error-code-triage#005` (0.197), `00-about-this-knowledge-base#003` (0.162), `incidents#INC-2026-0115` (0.160), `incidents#INC-2026-0131` (0.160), `incidents#INC-2026-0076` (0.159)
- **H04** (all sources) — returned: `ngc-rb-006-node-cordon-and-drain#006` (0.199), `ngc-rb-009-rma-process#004` (0.134), `ngc-rb-007-gpu-reset-and-node-reboot#004` (0.062), `ngc-rb-007-gpu-reset-and-node-reboot#001` (0.049), `incidents#INC-2026-0223` (0.047)
