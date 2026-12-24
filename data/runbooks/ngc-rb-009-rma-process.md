# RMA Process

**Document ID:** NGC-RB-009
**Version:** 2
**Effective date:** 2026-07-01
**Owner:** Infrastructure (fictional)
**Status:** Synthetic — written for the GanakProof AI prototype. Not real operating procedure.

## 1. When to Raise an RMA

- Row remapping failed (Xid 64), or the repeat rule in NGC-RB-002 §5 is met.
- A GPU does not return after a cold power cycle, or the third Xid 79 within 90 days (NGC-RB-003 §4).
- NVLink errors return after a reset (baseboard, NGC-RB-004 §2).
- A GPU that stays hot after cleaning (NGC-RB-005 §2).

## 2. Evidence the Ticket Must Include

1. Node, GPU index, GPU or baseboard serial number.
2. Every error code with timestamps, and the incident numbers of earlier occurrences.
3. Telemetry for the 24 hours before the fault: temperature, power, ECC counters.
4. What was tried: resets, reboots, reseats, burn-in results.

## 3. Approval

The **infrastructure lead** approves every RMA before it is sent to the vendor. The on-call SRE drafts it.

## 4. While the Part Is Away

The node stays cordoned. If the vendor sends an advance replacement, swap the part in the next maintenance window. Target turnaround: 10 business days. The returned node needs burn-in and the infrastructure lead's approval before it goes back into service.

## Revision History

| Version | Effective | Change |
|---|---|---|
| 2 | 2026-07-01 | Repeat-rule RMAs added; telemetry window required in the ticket. |
