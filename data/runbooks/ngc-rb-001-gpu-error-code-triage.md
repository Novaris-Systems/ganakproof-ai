# GPU Error-Code Triage

**Document ID:** NGC-RB-001
**Version:** 4
**Effective date:** 2026-08-01
**Owner:** Platform Operations (fictional)
**Status:** Synthetic — written for the GanakProof AI prototype. Not real operating procedure.

## 1. Purpose

To decide, within the first ten minutes of a GPU alert, which fault class it belongs to and which runbook applies. Triage classifies; it does not fix.

## 2. First Five Minutes

1. Acknowledge the alert and open an incident record.
2. Record the node, the GPU index, the error code (Xid) and its first and last timestamps from the node log.
3. List the tenant jobs running on the node and their tiers (see NGC-RB-008 for notification times).
4. Check whether the same node or the same GPU has had an incident in the last 30 days. A repeat changes the action (see each runbook's repeat rule).

## 3. Error-Code Classes

| Error code | Meaning (simplified) | Class | Runbook |
|---|---|---|---|
| Xid 79 | GPU has fallen off the bus | Hardware — PCIe / board | NGC-RB-003 |
| Xid 48 | Double-bit (uncorrectable) ECC error | Hardware — memory | NGC-RB-002 |
| Xid 94 | Contained uncorrectable ECC error | Hardware — memory | NGC-RB-002 |
| Xid 95 | Uncontained uncorrectable ECC error | Hardware — memory | NGC-RB-002 |
| Xid 63 | Row remapping recorded, reset pending | Hardware — memory | NGC-RB-002 |
| Xid 64 | Row remapping failed | Hardware — memory (RMA candidate) | NGC-RB-002, NGC-RB-009 |
| Xid 92 | High single-bit ECC error rate | Hardware — memory (watch) | NGC-RB-002 |
| Xid 74 | NVLink error | Hardware — interconnect | NGC-RB-004 |
| Xid 119, Xid 120 | GPU firmware (GSP) timeout or error | Firmware | NGC-RB-007 |
| Xid 13, Xid 31, Xid 43 | Engine exception, memory-management fault, GPU stopped by application | Usually application-caused | NGC-RB-012 |
| none — temperature or power alert | Thermal throttling, power brake, PSU fault | Facility / power | NGC-RB-005 |

## 4. Severity

- **Sev 1:** an enterprise inference tenant is down, or more than 2 nodes are affected. Page the incident commander.
- **Sev 2:** one node is out of service with tenant jobs affected.
- **Sev 3:** a warning class (Xid 92, Xid 63, single NVLink error) with no job affected.

## 5. What Triage Must Not Do

Triage never drains, reboots, resets or returns a node to service on its own. Every such action follows the class runbook and needs the on-call SRE's approval, recorded in the incident.

## Revision History

| Version | Effective | Change |
|---|---|---|
| 4 | 2026-08-01 | Xid 119/120 firmware class added; repeat check added to the first five minutes. |
| 3 | 2026-02-15 | Severity levels added. |
