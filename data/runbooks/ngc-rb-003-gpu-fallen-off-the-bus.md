# GPU Fallen Off the Bus (Xid 79) and PCIe Errors

**Document ID:** NGC-RB-003
**Version:** 3
**Effective date:** 2026-09-01
**Owner:** Platform Operations (fictional)
**Status:** Synthetic — written for the GanakProof AI prototype. Not real operating procedure.

## 1. Symptom

The node logs Xid 79 and the GPU disappears from the device list. Jobs on that GPU hang or fail; multi-GPU training jobs on the node usually fail with communication timeouts.

## 2. First Actions

1. Cordon the node (NGC-RB-006). Do not try to reload the driver: a GPU that has fallen off the bus does not come back without a power cycle.
2. Notify the affected tenants within the times in NGC-RB-008 and give training jobs the checkpoint grace period.
3. Drain the node.
4. Power-cycle the node from its baseboard controller (cold reboot, NGC-RB-007). A warm reboot is not enough.

## 3. After the Power Cycle

- If all 8 GPUs come back: run the 30-minute burn-in; check the PCIe link width and speed of every GPU. Return to service only with the on-call SRE's approval.
- If the GPU does not come back: keep the node cordoned and open an RMA (NGC-RB-009).

## 4. Repeat Rule

A second Xid 79 on the **same GPU** within 30 days means a hardware fault: reseat the GPU and its riser during the drain, and if it happens a third time within 90 days, raise an RMA without waiting for the GPU to fail outright. Note the earlier incident numbers in the new incident.

## 5. What Not to Do

Do not return the node to service on the same day without the burn-in, even if the GPU reappears after the reboot.

## Revision History

| Version | Effective | Change |
|---|---|---|
| 3 | 2026-09-01 | Third occurrence in 90 days triggers RMA; reseat on second occurrence. |
| 2 | 2026-03-01 | Cold power cycle made mandatory. |
