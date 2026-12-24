# Tenant Communication During Incidents

**Document ID:** NGC-RB-008
**Version:** 3
**Effective date:** 2026-09-15
**Owner:** Customer Success with Platform Operations (fictional)
**Status:** Synthetic — written for the GanakProof AI prototype. Not real operating procedure.

## 1. Notification Times (from first impact)

| Tier | First notice | Channel | Updates |
|---|---|---|---|
| Enterprise inference | within 15 minutes | Account manager by phone and email | every 30 minutes |
| Startup training | within 30 minutes | Email to the tenant's technical contact | every 60 minutes |
| Academic | within 2 hours | Status page | at resolution |

## 2. What a Notice Says

1. What is affected: node, number of GPUs, the tenant's job or service identifiers.
2. What we are doing now, and the checkpoint deadline if a drain is planned (NGC-RB-006).
3. When the next update will come.

A notice never states a root cause before it is confirmed, never promises a restore time we do not control, and never names another tenant.

## 3. Approval

The on-call SRE approves the text of every notice. Enterprise notices are sent by the account manager.

## 4. Closing Notice

At resolution: what happened in plain words, the time the service was restored, and whether an SLA credit applies (NGC-RB-011).

## Revision History

| Version | Effective | Change |
|---|---|---|
| 3 | 2026-09-15 | Enterprise updates every 30 minutes. |
