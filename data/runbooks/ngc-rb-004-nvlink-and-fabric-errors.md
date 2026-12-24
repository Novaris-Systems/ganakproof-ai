# NVLink and Fabric Errors

**Document ID:** NGC-RB-004
**Version:** 2
**Effective date:** 2026-06-15
**Owner:** Platform Operations (fictional)
**Status:** Synthetic — written for the GanakProof AI prototype. Not real operating procedure.

## 1. Scope

NVLink errors between GPUs in one node (Xid 74), and flaps of the RDMA fabric links between nodes in the training pool.

## 2. NVLink (Xid 74)

1. A single Xid 74 with no job failure: record it and watch the node for 24 hours.
2. Two or more Xid 74 events within 24 hours, or any collective-communication timeout in a tenant job: cordon, notify, give the checkpoint grace period, drain and reset all GPUs on the node (NGC-RB-007).
3. If NVLink errors return after the reset, the fault is on the GPU baseboard: keep the node out of service and raise an RMA for the baseboard (NGC-RB-009). Expect a long restore — the baseboard is swapped as a unit.

## 3. Fabric Link Flaps

1. Identify the port and the switch from the fabric manager log.
2. Up to 3 flaps in an hour: reseat or replace the cable in the next maintenance window; the node stays in service.
3. More than 3 flaps in an hour, or a link that stays down: cordon the node; multi-node training jobs will fail on it. Replace the cable or the transceiver, then run a fabric bandwidth test before returning the node.

## 4. Impact Note

NVLink and fabric faults hit multi-GPU and multi-node training jobs hardest; single-GPU inference replicas often keep running. Check which tenants run multi-node jobs before deciding the notice wording.

## Revision History

| Version | Effective | Change |
|---|---|---|
| 2 | 2026-06-15 | Baseboard RMA after NVLink errors return post-reset. |
