# About This Knowledge Base

**Document ID:** NGC-KB-000
**Status:** Synthetic — written for the GanakProof AI prototype. Not real operating procedure.

This folder holds the runbooks of **Nilgiri GPU Cloud**, a fictional Indian GPU cloud created by Novaris Systems for the GanakProof AI prototype. Nilgiri runs 64 GPU nodes (gpu-a01 to gpu-a32 in zone A, gpu-b01 to gpu-b32 in zone B), each with 8 H100-class GPUs joined by NVLink, on Kubernetes with a GPU operator, plus four spare nodes (gpu-s01 to gpu-s04). Zone A is the training pool; gpu-b01 to gpu-b16 are the inference pool; gpu-b17 to gpu-b32 are the shared academic pool.

Every runbook, node, tenant, incident, threshold and number in this repository is invented. None of it was copied from a real provider's procedures, a vendor's manual or a real incident report, and none of it should be used to operate a real cluster. GPU driver error codes ("Xid") are referred to by their publicly documented meaning, simplified for the prototype.

## Contents

- `runbooks/` — twelve runbooks: error-code triage; ECC and row remapping; GPU fallen off the bus; NVLink and fabric errors; thermal and power events; cordon and drain; GPU reset and node reboot; tenant communication; RMA; maintenance windows and change freeze; SLA credits; application-caused GPU errors.
- `records/` — past incidents, node history events, nodes, tenants and 90 days of daily telemetry (synthetic, from `scripts/generate_synthetic_data.py`).

## Roles

- **On-call SRE:** first responder; approves cordon, drain, GPU reset, node reboot and tenant notices for a single node.
- **Incident commander:** takes over when more than one node, more than one tenant tier, or an enterprise SLA breach is involved.
- **Infrastructure lead:** approves RMAs, change-freeze exceptions and returning a repaired node to service after an RMA.
- **Account manager:** sends enterprise tenant notices once the on-call SRE has approved the text.
