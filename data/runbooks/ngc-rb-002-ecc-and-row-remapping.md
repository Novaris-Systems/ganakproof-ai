# ECC Errors and Memory Row Remapping

**Document ID:** NGC-RB-002
**Version:** 3
**Effective date:** 2026-07-01
**Owner:** Platform Operations (fictional)
**Status:** Synthetic — written for the GanakProof AI prototype. Not real operating procedure.

## 1. Purpose

To handle GPU memory errors: correctable (single-bit), uncorrectable (double-bit, contained or uncontained) and row-remapping events.

## 2. Single-Bit Errors (Xid 92)

Single-bit errors are corrected by the hardware and do not stop jobs. Watch them in the daily telemetry. If a GPU logs more than 100 single-bit errors a day for 3 days in a row, schedule a drain in the next maintenance window (NGC-RB-010) and a GPU reset to apply any pending row remaps.

## 3. Uncorrectable Errors (Xid 48, Xid 94, Xid 95)

1. Cordon the node at once so that no new jobs land on it (NGC-RB-006).
2. Xid 94 (contained): only the job using the affected memory is killed. Notify that tenant; other jobs on the node may finish. Drain once they finish or at the end of the grace period.
3. Xid 48 or Xid 95 (uncontained): every job on that GPU is at risk. Notify tenants, give the checkpoint grace period and drain the node.
4. Reset the GPU after the drain (NGC-RB-007). A reset applies pending row remaps.
5. Run the 30-minute burn-in. Return the node to service only if it passes and the on-call SRE approves.

## 4. Row Remapping (Xid 63, Xid 64)

- **Xid 63 — remap recorded:** the memory row has been marked for replacement; it takes effect at the next GPU reset. Plan the reset in the next maintenance window unless uncorrectable errors are also present.
- **Xid 64 — remap failed:** the GPU has no spare rows left in that bank. The GPU must not return to service. Drain the node and raise an RMA for the GPU (NGC-RB-009).

## 5. Repeat Rule

A GPU that needs a row remap three times within 30 days, or that shows uncorrectable errors again within 14 days of a reset, is raised for RMA even if the last reset succeeded.

## 6. Evidence to Record

GPU index and serial, error codes with timestamps, ECC counters before and after reset, remapped-row counts, burn-in result.

## Revision History

| Version | Effective | Change |
|---|---|---|
| 3 | 2026-07-01 | Repeat rule tightened from 60 to 30 days after repeated returns of the same GPUs. |
| 2 | 2025-12-01 | Contained (Xid 94) and uncontained (Xid 95) handled separately. |
