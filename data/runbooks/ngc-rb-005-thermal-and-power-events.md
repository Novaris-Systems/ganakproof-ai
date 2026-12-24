# Thermal and Power Events

**Document ID:** NGC-RB-005
**Version:** 3
**Effective date:** 2026-05-01
**Owner:** Platform Operations with Facilities (fictional)
**Status:** Synthetic — written for the GanakProof AI prototype. Not real operating procedure.

## 1. Thresholds

| Reading | Threshold | Action |
|---|---|---|
| GPU temperature | 85 °C or more for 10 minutes | Warning: check rack inlet temperature and fans |
| GPU temperature | 90 °C or more, or clocks throttled | Cordon the node; jobs slow down and may time out |
| Rack inlet air | above 27 °C | Call Facilities; do not schedule new jobs into the rack |
| Node power | power brake asserted, or one PSU failed | Node runs on reduced power; cordon and replace the PSU |

## 2. Thermal Steps

1. Compare the hot GPU with the other GPUs in the node and with the nodes above and below it. One hot GPU points to the GPU or its heatsink; a whole hot node points to fans; a hot rack points to airflow.
2. Racks R3 and R4 in zone A share a known airflow restriction behind the cable tray (Facilities ticket open). Nodes gpu-a09 to gpu-a12 in rack R3 run hotter; check the blanking panels first.
3. Fan or heatsink faults are fixed with the node drained; a single hot GPU that stays hot after cleaning goes to RMA.

## 3. Power Steps

1. A node with one failed PSU stays up on the other, but a second failure takes it down. Cordon it, let jobs finish within the grace period, and replace the PSU.
2. A rack-level power event is Sev 1: page the incident commander and Facilities.

## Revision History

| Version | Effective | Change |
|---|---|---|
| 3 | 2026-05-01 | Rack R3/R4 airflow note added. |
