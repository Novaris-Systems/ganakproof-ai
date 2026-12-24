# SLA Credit Policy

**Document ID:** NGC-RB-011
**Version:** 2
**Effective date:** 2026-04-01
**Owner:** Customer Success (fictional)
**Status:** Synthetic — written for the GanakProof AI prototype. Not real operating procedure.

## 1. Measuring Availability

Availability is measured per tenant per calendar month on the tenant's reserved node-hours. Downtime starts at the first alert that affects the tenant's workload and ends when the workload is running again on healthy capacity. A 30-day month has 720 hours.

## 2. Credits

| Tier | Monthly availability | Credit (share of the month's fee for the affected reservation) |
|---|---|---|
| Enterprise inference (target 99.9%) | 99.0% to below 99.9% | 10% |
| Enterprise inference | 95.0% to below 99.0% | 25% |
| Enterprise inference | below 95.0% | 50% |
| Startup training (target 99.5%) | 99.0% to below 99.5% | 5% |
| Startup training | below 99.0% | 15% |
| Academic (best effort) | — | No credit; incident report on request |

Worked example: an enterprise reservation down for 3 hours in a 30-day month has 717 of 720 hours available, 99.58%, which falls in the 99.0% to below 99.9% band: a 10% credit.

## 3. Exclusions

Downtime inside an announced maintenance window, faults caused by the tenant's own workload (NGC-RB-012), and the checkpoint grace period the tenant was given do not count.

## 4. Claiming

The tenant claims within 30 days of the month end. Customer Success confirms the downtime from the incident records.

## Revision History

| Version | Effective | Change |
|---|---|---|
| 2 | 2026-04-01 | Startup tier bands added. |
