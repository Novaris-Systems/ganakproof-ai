# GPU Reset and Node Reboot

**Document ID:** NGC-RB-007
**Version:** 3
**Effective date:** 2026-08-01
**Owner:** Platform Operations (fictional)
**Status:** Synthetic — written for the GanakProof AI prototype. Not real operating procedure.

## 1. Choosing the Action

| Situation | Action |
|---|---|
| Uncorrectable ECC, pending row remap, firmware (GSP) timeout Xid 119/120 | GPU reset, node drained |
| NVLink errors | Reset all GPUs on the node |
| GPU fallen off the bus (Xid 79) | Cold power cycle from the baseboard controller |
| Node unreachable or kernel panic | Cold power cycle; collect the console log first |

## 2. Preconditions

- The node is cordoned and drained; no process holds a GPU.
- The on-call SRE has approved the action in the incident.
- During a change freeze, see NGC-RB-010 §3.

## 3. Burn-In After Any Reset or Reboot

Run the 30-minute stress and memory test on all 8 GPUs, then check: no new Xid, ECC counters unchanged, NVLink and PCIe links at full width and speed, temperatures within NGC-RB-005. A node that fails burn-in stays cordoned.

## 4. Firmware Errors (Xid 119, Xid 120)

A single firmware timeout is cleared by a GPU reset. Two on the same node within 7 days: check the driver and firmware versions against the fleet baseline; a node behind the baseline is updated in the next maintenance window.

## Revision History

| Version | Effective | Change |
|---|---|---|
| 3 | 2026-08-01 | Firmware error rule added. |
