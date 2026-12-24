# Application-Caused GPU Errors (Xid 13, 31, 43)

**Document ID:** NGC-RB-012
**Version:** 2
**Effective date:** 2026-05-15
**Owner:** Platform Operations (fictional)
**Status:** Synthetic — written for the GanakProof AI prototype. Not real operating procedure.

## 1. What These Codes Usually Mean

Xid 13 (engine exception), Xid 31 (memory-management fault such as an illegal address) and Xid 43 (GPU stopped by the application) are almost always caused by the tenant's own code: an out-of-bounds access, a bad kernel, a library mismatch. The GPU itself is healthy.

## 2. What to Do

1. **Do not cordon or drain the node** for these codes alone.
2. Tell the tenant which job failed, with the error code and timestamp, through the normal support channel (not as an incident notice).
3. Record it as a tenant-workload event, not a hardware incident. It does not count as downtime for SLA credits (NGC-RB-011 §3).

## 3. When to Suspect the Hardware After All

Treat the GPU as suspect and go back to NGC-RB-001 if:

- the same error code appears on the **same GPU** in jobs of **two or more different tenants** within 7 days; or
- the code appears together with ECC errors, Xid 79 or Xid 74.

## Revision History

| Version | Effective | Change |
|---|---|---|
| 2 | 2026-05-15 | Two-tenant rule for suspecting hardware. |
