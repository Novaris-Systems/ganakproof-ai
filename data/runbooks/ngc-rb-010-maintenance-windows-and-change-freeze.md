# Maintenance Windows and Change Freeze

**Document ID:** NGC-RB-010
**Version:** 2
**Effective date:** 2026-06-01
**Owner:** Platform Operations (fictional)
**Status:** Synthetic — written for the GanakProof AI prototype. Not real operating procedure.

## 1. Maintenance Window

Every Tuesday, 02:00–06:00 IST. Planned work that takes a node out of service — driver or firmware updates, cable replacements, PSU swaps, planned resets — happens in the window. Tenants are told 72 hours ahead.

## 2. Change Freeze

- The last 5 business days of every quarter.
- 20 December to 5 January.
- Any period announced for a tenant's launch.

During a freeze, no driver, firmware, Kubernetes or configuration change is made to the fleet.

## 3. What Is Allowed During a Freeze

Fault remediation on a node that is **already cordoned and drained** is allowed: GPU reset, cold power cycle, part swap. It is an emergency change and needs the incident commander's approval in the incident. Returning that node to service is allowed after burn-in. A reboot of a node that still runs tenant jobs is not allowed during a freeze unless the incident commander declares it necessary to stop a spreading fault.

## 4. Exceptions

Any other change during a freeze needs the infrastructure lead's written approval.

## Revision History

| Version | Effective | Change |
|---|---|---|
| 2 | 2026-06-01 | Fault remediation on drained nodes allowed during freeze. |
