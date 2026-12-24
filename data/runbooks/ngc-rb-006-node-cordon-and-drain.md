# Node Cordon and Drain

**Document ID:** NGC-RB-006
**Version:** 5
**Effective date:** 2026-10-01
**Owner:** Platform Operations (fictional)
**Status:** Synthetic — written for the GanakProof AI prototype. Not real operating procedure.

## 1. Definitions

- **Cordon:** mark the node unschedulable. Running jobs continue; no new jobs land.
- **Drain:** evict the running jobs so that the node is empty.

## 2. Approval

The on-call SRE approves every cordon and drain and records it in the incident. Draining more than 4 nodes of one pool at the same time needs the incident commander.

## 3. Grace Period Before a Drain

1. **Training jobs:** notify the tenant and give **30 minutes** to checkpoint. The grace period starts when the notice is sent, not when the alert fired.
2. **Inference services:** move replicas to healthy nodes first. If the service has at least 2 replicas elsewhere, drain without a grace period; if this node holds the only replica, give **15 minutes** and tell the account manager.
3. **Academic jobs:** notify through the status page and give 30 minutes.

## 4. Force Drain

After the grace period, jobs that have not stopped are evicted. A force drain **before** the grace period ends is allowed only when the fault is spreading (for example uncontained ECC errors on several GPUs) and needs the incident commander's approval.

## 5. Spare Capacity

Before draining, check the spare nodes gpu-s01 to gpu-s04 and the free capacity in the same pool, and record where the affected work can move.

## 6. Returning to Service

Uncordon only after the fix runbook's checks pass (burn-in, link test) and the on-call SRE approves. After an RMA, the infrastructure lead approves the return.

## Revision History

| Version | Effective | Change |
|---|---|---|
| 5 | 2026-10-01 | Inference single-replica grace period of 15 minutes added. |
| 4 | 2026-04-01 | Grace period starts at notice, not at alert. |
