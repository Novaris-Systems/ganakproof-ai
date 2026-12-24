#!/usr/bin/env python3
"""Generate the synthetic records for the GanakProof AI prototype.

Everything this script writes is fictional. "Nilgiri GPU Cloud" is an
invented Indian GPU cloud; every node, tenant, incident, RMA number and
reading below is made up. No real provider's records, tickets or telemetry
were used. GPU driver error codes ("Xid") are used with their publicly
documented meaning, simplified.

Outputs (data/records/):
  nodes.csv            68 nodes: 64 in service + 4 spares
  tenants.csv          7 tenants with tiers and node ranges
  incidents.csv        past incidents, Jan–Dec 2026
  node_events.csv      node history: commissioning, upgrades, part swaps, RMAs
  telemetry_daily.csv  90 days of daily per-node readings (structured, for M2)

The output is deterministic (fixed seed). ``--check`` regenerates in memory
and fails if the committed files differ.

A few nodes are planted as "bad apples" because the demo and the later
evaluation depend on them: gpu-a17 (GPU 5 keeps falling off the bus),
gpu-b05 (row-remap failures, two RMAs), gpu-b21 (NVLink errors that return
after reset), gpu-a09 (rack R3 airflow) and gpu-a26 (firmware behind the
fleet baseline). Everything else is drawn from templates.
"""

from __future__ import annotations

import argparse
import csv
import io
import random
import sys
from datetime import date, datetime, timedelta
from pathlib import Path

SEED = 20261225
REPO = Path(__file__).resolve().parent.parent
OUT = REPO / "data" / "records"

# ---------------------------------------------------------------------------
# Fleet and tenants
# ---------------------------------------------------------------------------
TENANTS = [
    # id, name, tier, sla, pool, first, last, channel
    ("T01", "Saffronet Inference", "Enterprise inference", "99.9%", "inference", "gpu-b01", "gpu-b08", "Account manager"),
    ("T02", "Quillon Health AI", "Enterprise inference", "99.9%", "inference", "gpu-b09", "gpu-b16", "Account manager"),
    ("T03", "Brightloom AI", "Startup training", "99.5%", "training", "gpu-a01", "gpu-a12", "Email"),
    ("T04", "Northvane Robotics", "Startup training", "99.5%", "training", "gpu-a13", "gpu-a22", "Email"),
    ("T05", "Kestrelwing Labs", "Startup training", "99.5%", "training", "gpu-a23", "gpu-a32", "Email"),
    ("T06", "Vindhya Institute of Computational Research", "Academic", "best effort", "academic", "gpu-b17", "gpu-b24", "Status page"),
    ("T07", "Tapti University AI Lab", "Academic", "best effort", "academic", "gpu-b25", "gpu-b32", "Status page"),
]


def node_ids() -> list[str]:
    return [f"gpu-a{i:02d}" for i in range(1, 33)] + [f"gpu-b{i:02d}" for i in range(1, 33)]


def tenant_of(node: str) -> tuple:
    zone, n = node[4], int(node[5:])
    for t in TENANTS:
        if t[5][4] == zone and int(t[5][5:]) <= n <= int(t[6][5:]):
            return t
    raise ValueError(node)


def rack_of(node: str) -> str:
    if node.startswith("gpu-s"):
        return "R17"
    zone, n = node[4], int(node[5:])
    return f"R{(n - 1) // 4 + 1 + (0 if zone == 'a' else 8)}"


def pool_of(node: str) -> str:
    if node.startswith("gpu-s"):
        return "spare"
    return tenant_of(node)[4]


# ---------------------------------------------------------------------------
# Incident templates
# ---------------------------------------------------------------------------
# class: (xid, weight, symptom templates, actions, runbook, ttr range h, root causes, rma probability, severity)
CLASSES = {
    "Application fault (not hardware)": (
        ["13", "31", "43"], 24,
        ["Xid {xid} on GPU {gpu}; tenant job {job} exited with an illegal memory access.",
         "Xid {xid} on GPU {gpu} during job {job}; other jobs on the node unaffected."],
        "No cordon. Tenant told the failed job id and error code through support. Recorded as a tenant-workload event.",
        "NGC-RB-012", (0.0, 0.0),
        ["Out-of-bounds access in the tenant's custom kernel.", "Library version mismatch in the tenant's container.",
         "Tenant job ran out of GPU memory and the framework aborted."], 0.0, "Sev 3"),
    "High single-bit ECC rate": (
        ["92"], 12,
        ["Xid 92 on GPU {gpu}: {sbe} single-bit ECC errors in 24 h; no job failed."],
        "Watched for 3 days; drained in the Tuesday maintenance window; GPU reset applied pending remaps; burn-in passed.",
        "NGC-RB-002", (2.0, 4.0),
        ["Ageing HBM cells; remap applied at reset.", "Transient error burst; counters returned to baseline after reset."],
        0.05, "Sev 3"),
    "Uncorrectable ECC error": (
        ["48", "94", "95"], 10,
        ["Xid {xid} on GPU {gpu}; job {job} killed by an uncorrectable memory error.",
         "Xid {xid} on GPU {gpu}; {jobs} jobs on the node failed or hung."],
        "Cordoned; tenant notified; 30-minute checkpoint grace; drained; GPU reset; burn-in passed; returned to service.",
        "NGC-RB-002", (2.5, 7.0),
        ["Uncorrectable error in one HBM row; row remapped at reset.", "Memory fault cleared by reset; no recurrence in 14 days."],
        0.15, "Sev 2"),
    "Row remap pending": (
        ["63"], 7,
        ["Xid 63 on GPU {gpu}: row remap recorded, reset pending; no job affected."],
        "Reset planned and done in the next maintenance window after drain; burn-in passed.",
        "NGC-RB-002", (1.0, 3.0),
        ["Single row marked for replacement; remap applied at reset."], 0.0, "Sev 3"),
    "GPU fell off the bus": (
        ["79"], 8,
        ["Xid 79 on GPU {gpu}: GPU fell off the bus; {jobs} training jobs failed with communication timeouts.",
         "Xid 79 on GPU {gpu}; GPU missing from the device list."],
        "Cordoned; tenant notified; checkpoint grace; drained; cold power cycle from the baseboard controller; burn-in passed; returned to service.",
        "NGC-RB-003", (3.0, 8.0),
        ["PCIe link fault; GPU returned after cold power cycle.", "Riser card loosely seated; reseated during the drain."],
        0.1, "Sev 2"),
    "NVLink error": (
        ["74"], 6,
        ["Xid 74 on GPU {gpu} (NVLink); collective-communication timeout in job {job}.",
         "Two Xid 74 events within 24 h on GPU {gpu}; no job failed yet."],
        "Cordoned; tenant notified; drained; all GPUs reset; burn-in passed; returned to service.",
        "NGC-RB-004", (3.0, 6.0),
        ["Transient NVLink errors cleared by reset.", "NVLink errors cleared by reset; watched 7 days without recurrence."],
        0.05, "Sev 2"),
    "Fabric link flap": (
        [""], 10,
        ["RDMA fabric port on the node flapped {flaps} times in an hour; multi-node job {job} slowed."],
        "Cable reseated in the maintenance window; fabric bandwidth test passed; node stayed in service.",
        "NGC-RB-004", (0.5, 2.0),
        ["Loose fabric cable at the leaf switch.", "Faulty transceiver; replaced."], 0.0, "Sev 3"),
    "Thermal throttling": (
        [""], 6,
        ["GPU {gpu} reached {temp} °C with clocks throttled; jobs on the node slowed."],
        "Cordoned; jobs finished within grace; fan and heatsink checked; blanking panels fitted; returned to service.",
        "NGC-RB-005", (1.5, 5.0),
        ["Missing blanking panel disturbed rack airflow.", "Failed fan module in the node; replaced."], 0.0, "Sev 2"),
    "PSU failure": (
        [""], 4,
        ["One of the node's power supplies failed; node running on reduced power."],
        "Cordoned; jobs finished within grace; PSU replaced; returned to service.",
        "NGC-RB-005", (2.0, 6.0),
        ["Power supply unit failed; replaced under warranty."], 0.0, "Sev 2"),
    "GPU firmware timeout": (
        ["119", "120"], 5,
        ["Xid {xid} on GPU {gpu} (GPU firmware timeout); job {job} hung."],
        "Cordoned; drained; GPU reset; burn-in passed; returned to service.",
        "NGC-RB-007", (1.5, 4.0),
        ["Firmware timeout cleared by reset.", "Firmware timeout; node driver at fleet baseline, no further action."],
        0.0, "Sev 2"),
    "Node unreachable": (
        [""], 5,
        ["Node stopped responding; kernel panic on the console log; {jobs} jobs lost."],
        "Console log collected; cold power cycle; burn-in passed; returned to service.",
        "NGC-RB-007", (1.0, 3.5),
        ["Kernel panic in the network driver; fixed in the next driver baseline.", "Out-of-memory on the host; kubelet limits corrected."],
        0.0, "Sev 2"),
}

INCIDENT_FIELDS = ("incident_id", "opened_at", "node", "gpu", "xid", "error_class", "symptom", "tenant", "tenant_tier",
                   "jobs_affected", "severity", "actions", "runbook", "time_to_restore_h", "rma_id", "root_cause",
                   "recurrence_of")

# Planted incidents: (opened_at, node, gpu, xid, class, symptom, actions, runbook, ttr, rma, root cause, jobs)
PLANTED = [
    # gpu-a17: GPU 5 falls off the bus three times in 90 days -> RMA on the third (NGC-RB-003 §4)
    ("2026-09-14T03:12", "gpu-a17", "5", "79", "GPU fell off the bus",
     "Xid 79 on GPU 5: GPU fell off the bus; 2 training jobs failed with communication timeouts.",
     "Cordoned; tenant notified; checkpoint grace; drained; cold power cycle; all 8 GPUs returned; burn-in passed; returned to service.",
     "NGC-RB-003", 4.5, "", "GPU 5 returned after cold power cycle; cause not found.", 2),
    ("2026-10-22T21:40", "gpu-a17", "5", "79", "GPU fell off the bus",
     "Xid 79 on GPU 5 again; 3 training jobs failed. Second occurrence on the same GPU within 40 days.",
     "Cordoned; tenant notified; checkpoint grace; drained; GPU 5 and its riser reseated; cold power cycle; burn-in passed; returned to service.",
     "NGC-RB-003", 6.0, "", "Riser card for GPU 5 reseated; suspected intermittent PCIe contact.", 3),
    ("2026-11-30T11:05", "gpu-a17", "5", "79", "GPU fell off the bus",
     "Xid 79 on GPU 5 for the third time in 77 days; 2 training jobs failed.",
     "Cordoned; tenant notified; drained; cold power cycle; GPU 5 kept out of service; RMA raised for GPU 5 under the third-occurrence rule; node returned with 7 GPUs pending the replacement.",
     "NGC-RB-003", 9.5, "@a17", "Intermittent PCIe fault on GPU 5 board; RMA raised (third Xid 79 in 90 days).", 2),
    # gpu-b05: row-remap failure on GPU 2 (RMA), uncorrectable ECC then remap failure on GPU 6 (RMA)
    ("2026-10-08T14:20", "gpu-b05", "2", "64", "Row remap failure",
     "Xid 64 on GPU 2: row remapping failed, no spare rows left in the bank; inference replicas on GPU 2 restarted elsewhere.",
     "Cordoned; inference replicas moved to gpu-b06 and spare gpu-s01; drained; GPU 2 kept out of service; RMA raised; node returned with 7 GPUs.",
     "NGC-RB-002", 1.5, "@b05-2", "HBM bank on GPU 2 out of spare rows; GPU replaced under RMA.", 4),
    ("2026-11-20T02:55", "gpu-b05", "6", "95", "Uncorrectable ECC error",
     "Xid 95 on GPU 6: uncontained uncorrectable ECC error; 3 inference replicas on the GPU failed.",
     "Cordoned; replicas moved to healthy nodes; drained without grace (2+ replicas elsewhere); GPU reset; burn-in passed; returned to service.",
     "NGC-RB-002", 2.0, "", "Uncorrectable error in one HBM row; remapped at reset.", 3),
    ("2026-12-01T09:30", "gpu-b05", "6", "64", "Row remap failure",
     "Xid 64 on GPU 6: row remapping failed 11 days after the Xid 95 reset; replicas moved.",
     "Cordoned; replicas moved; drained; GPU 6 kept out of service; RMA raised (row-remap failure; uncorrectable errors within 14 days of reset); node returned with 7 GPUs.",
     "NGC-RB-002", 1.8, "@b05-6", "HBM on GPU 6 out of spare rows after repeated uncorrectable errors; GPU replaced under RMA.", 3),
    # gpu-b21: NVLink errors that come back after reset -> baseboard RMA
    ("2026-11-05T16:45", "gpu-b21", "3", "74", "NVLink error",
     "Xid 74 on GPU 3 (NVLink) three times in 2 hours; an academic multi-GPU job hung on a collective-communication timeout.",
     "Cordoned; status page updated; 30-minute grace; drained; all 8 GPUs reset; burn-in passed; returned to service.",
     "NGC-RB-004", 6.5, "", "NVLink errors cleared by reset at the time.", 1),
    ("2026-11-27T08:10", "gpu-b21", "3", "74", "NVLink error",
     "Xid 74 on GPUs 3 and 4 (NVLink) 22 days after the reset; two academic jobs failed.",
     "Cordoned; status page updated; drained; GPUs reset; NVLink errors returned during burn-in; node kept out of service; baseboard RMA raised.",
     "NGC-RB-004", 0.0, "@b21", "NVLink fault on the GPU baseboard; errors returned after reset; baseboard RMA.", 2),
    # gpu-a09: rack R3 airflow
    ("2026-08-19T15:30", "gpu-a09", "1", "", "Thermal throttling",
     "GPUs 1 and 2 reached 91 °C with clocks throttled; rack R3 inlet at 28 °C.",
     "Cordoned; jobs finished within grace; Facilities called; blanking panel behind the cable tray refitted; returned to service.",
     "NGC-RB-005", 3.0, "", "Rack R3 airflow restriction behind the cable tray.", 3),
    ("2026-10-03T13:15", "gpu-a09", "2", "", "Thermal throttling",
     "GPU 2 reached 90 °C with clocks throttled; rack R3 inlet at 27.5 °C again.",
     "Cordoned; jobs finished within grace; fans checked (normal); Facilities ticket reopened for rack R3 airflow; returned to service.",
     "NGC-RB-005", 2.5, "", "Rack R3 airflow restriction recurred; Facilities ticket reopened.", 2),
    # gpu-a26: firmware behind baseline
    ("2026-11-11T19:25", "gpu-a26", "0", "119", "GPU firmware timeout",
     "Xid 119 on GPU 0 (GPU firmware timeout); training job hung.",
     "Cordoned; drained; GPU reset; burn-in passed; returned to service.",
     "NGC-RB-007", 2.0, "", "Firmware timeout cleared by reset.", 1),
    ("2026-11-16T06:50", "gpu-a26", "4", "120", "GPU firmware timeout",
     "Xid 120 on GPU 4 five days after the last firmware timeout; job hung.",
     "Cordoned; drained; GPU reset; node found on the old driver baseline (missed the September upgrade); upgrade scheduled for the next maintenance window; burn-in passed.",
     "NGC-RB-007", 2.5, "", "Node missed the 2026-09-08 driver and firmware baseline; second firmware timeout in 7 days.", 1),
]

RMA_CAUSE = {
    "High single-bit ECC rate": "Single-bit error rate stayed high after the reset; GPU replaced under RMA.",
    "Uncorrectable ECC error": "Uncorrectable errors returned within 14 days of the reset; GPU replaced under RMA.",
    "GPU fell off the bus": "GPU did not return after the cold power cycle; GPU replaced under RMA.",
    "NVLink error": "NVLink errors returned after the reset; baseboard replaced under RMA.",
}

PLANTED_RMA: dict[str, str] = {}  # placeholder -> RMA number, filled when incidents are numbered

JOB_PREFIX = {"training": "train", "inference": "svc", "academic": "slurm"}


def make_incidents(rng: random.Random) -> list[dict]:
    nodes = node_ids()
    bad = {"gpu-a17", "gpu-b05", "gpu-b21", "gpu-a09", "gpu-a26"}
    classes = list(CLASSES)
    weights = [CLASSES[c][1] for c in classes]
    rows: list[dict] = []
    start, end = datetime(2026, 1, 3), datetime(2026, 12, 12)
    span = int((end - start).total_seconds() // 60)
    for _ in range(238):
        cls = rng.choices(classes, weights)[0]
        xids, _w, symptoms, actions, rb, (lo, hi), causes, rma_p, sev = CLASSES[cls]
        node = rng.choice([n for n in nodes if n not in bad])
        t = tenant_of(node)
        when = start + timedelta(minutes=rng.randrange(span))
        xid = rng.choice(xids)
        gpu = str(rng.randrange(8))
        jobs = 0 if cls in ("Row remap pending", "High single-bit ECC rate") else rng.randint(1, 4)
        job = f"{JOB_PREFIX[t[4]]}-{rng.randrange(10000, 99999)}"
        symptom = rng.choice(symptoms).format(xid=xid, gpu=gpu, job=job, jobs=max(jobs, 2), sbe=rng.randint(120, 480),
                                              flaps=rng.randint(4, 9), temp=rng.randint(90, 93))
        ttr = round(rng.uniform(lo, hi), 1) if hi else 0.0
        rma = ""
        cause = rng.choice(causes)
        if rng.random() < rma_p:
            rma = "pending"
            cause = RMA_CAUSE[cls]
            actions = actions.replace("returned to service.", "part kept out of service; RMA raised.")
        sev_eff = "Sev 1" if (t[2] == "Enterprise inference" and cls in ("GPU fell off the bus", "Uncorrectable ECC error", "Node unreachable") and jobs >= 3) else sev
        rows.append({"opened_at": when.strftime("%Y-%m-%dT%H:%M"), "node": node, "gpu": gpu if xid or cls in ("Thermal throttling",) else "",
                     "xid": xid, "error_class": cls, "symptom": symptom, "tenant": t[1], "tenant_tier": t[2],
                     "jobs_affected": str(jobs), "severity": sev_eff, "actions": actions, "runbook": rb,
                     "time_to_restore_h": f"{ttr:.1f}", "rma_id": rma, "root_cause": cause})
    for (opened, node, gpu, xid, cls, symptom, actions, rb, ttr, rma, cause, jobs) in PLANTED:
        t = tenant_of(node)
        sev = "Sev 2" if cls != "Row remap failure" or t[2] != "Enterprise inference" else "Sev 1"
        rows.append({"opened_at": opened, "node": node, "gpu": gpu, "xid": xid, "error_class": cls, "symptom": symptom,
                     "tenant": t[1], "tenant_tier": t[2], "jobs_affected": str(jobs), "severity": sev,
                     "actions": actions, "runbook": rb, "time_to_restore_h": f"{ttr:.1f}", "rma_id": rma,
                     "root_cause": cause})
    rows.sort(key=lambda r: (r["opened_at"], r["node"]))
    rma_seq = 0
    for i, r in enumerate(rows, start=1):
        r["incident_id"] = f"INC-2026-{i:04d}"
        if r["rma_id"]:
            rma_seq += 1
            final = f"RMA-2026-{rma_seq:04d}"
            if r["rma_id"].startswith("@"):
                PLANTED_RMA[r["rma_id"]] = final
            r["rma_id"] = final
    # recurrence: same node, same error class within 90 days -> earlier incident id
    last: dict[tuple[str, str], dict] = {}
    for r in rows:
        key = (r["node"], r["error_class"])
        prev = last.get(key)
        r["recurrence_of"] = ""
        if prev and r["error_class"] != "Application fault (not hardware)":
            gap = (datetime.fromisoformat(r["opened_at"]) - datetime.fromisoformat(prev["opened_at"])).days
            if gap <= 90:
                r["recurrence_of"] = prev["incident_id"]
        last[key] = r
    return [{k: r[k] for k in INCIDENT_FIELDS} for r in rows]


# ---------------------------------------------------------------------------
NODE_FIELDS = ("node_id", "zone", "rack", "pool", "tenant_id", "gpus", "gpu_model", "commissioned", "driver_baseline")
EVENT_FIELDS = ("event_id", "date", "node", "event_type", "details", "reference")
TENANT_FIELDS = ("tenant_id", "name", "tier", "sla_target", "pool", "nodes", "notification_channel")
TELEMETRY_FIELDS = ("date", "node", "util_avg_pct", "gpu_temp_max_c", "node_power_max_kw", "ecc_sbe", "ecc_dbe",
                    "xid_events", "row_remap_pending")


def make_nodes(rng: random.Random) -> list[dict]:
    rows = []
    for n in node_ids() + [f"gpu-s{i:02d}" for i in range(1, 5)]:
        zone = "spare" if n.startswith("gpu-s") else n[4].upper()
        commissioned = date(2025, 9, 1) + timedelta(days=(0 if zone == "A" else 60) + rng.randrange(0, 20))
        rows.append({"node_id": n, "zone": zone, "rack": rack_of(n), "pool": pool_of(n),
                     "tenant_id": "" if n.startswith("gpu-s") else tenant_of(n)[0], "gpus": "8",
                     "gpu_model": "H100-class SXM, 80 GB", "commissioned": commissioned.isoformat(),
                     "driver_baseline": "2026.1 (behind fleet baseline 2026.3)" if n == "gpu-a26" else "2026.3"})
    return rows


def make_events(nodes: list[dict], incidents: list[dict]) -> list[dict]:
    ev = []
    for n in nodes:
        ev.append((n["commissioned"], n["node_id"], "Commissioned", "Node commissioned; 72-hour burn-in passed on all 8 GPUs.", ""))
        ev.append(("2026-03-10", n["node_id"], "Driver and firmware upgrade", "Fleet baseline 2025.4 → 2026.1 in the maintenance window.", "CHG-2026-011"))
        if n["node_id"] != "gpu-a26":
            ev.append(("2026-09-08", n["node_id"], "Driver and firmware upgrade", "Fleet baseline 2026.1 → 2026.3 in the maintenance window.", "CHG-2026-047"))
        else:
            ev.append(("2026-09-08", n["node_id"], "Upgrade skipped", "Node held by tenant job past the window; 2026.3 upgrade not applied. Left on 2026.1.", "CHG-2026-047"))
    for r in incidents:
        if r["error_class"] == "Application fault (not hardware)":
            continue
        d = r["opened_at"][:10]
        gpu = f" GPU {r['gpu']}" if r["gpu"] else ""
        ev.append((d, r["node"], "Incident", f"{r['error_class']}{gpu}{' (Xid ' + r['xid'] + ')' if r['xid'] else ''}; restored in {r['time_to_restore_h']} h. {r['root_cause']}", r["incident_id"]))
        if r["rma_id"]:
            ev.append((d, r["node"], "RMA raised", f"RMA for{gpu or ' a part'} on {r['node']}: {r['root_cause']}", r["rma_id"]))
    extra = [
        ("2026-10-10", "gpu-b05", "Part replaced", "GPU 2 replaced with an advance replacement unit; burn-in passed; returned to service with 8 GPUs (infrastructure lead approval).", PLANTED_RMA["@b05-2"]),
        ("2026-12-02", "gpu-a17", "Part replaced", "GPU 5 replaced with an advance replacement unit in an emergency change; burn-in passed; returned with 8 GPUs (infrastructure lead approval).", PLANTED_RMA["@a17"]),
        ("2026-10-23", "gpu-a17", "Reseat", "GPU 5 and its riser card reseated during the drain after the second Xid 79.", ""),
        ("2026-11-28", "gpu-b21", "Out of service", "Node cordoned pending baseboard replacement; academic jobs moved to gpu-s03.", PLANTED_RMA["@b21"]),
        ("2026-11-12", "gpu-a09", "Facilities", "Rack R3 airflow ticket reopened; blanking panels and cable tray to be reworked.", "FAC-2026-031"),
    ]
    ev.extend(extra)
    ev.sort(key=lambda e: (e[0], e[1], e[2]))
    return [{"event_id": f"NE-{i:05d}", "date": d, "node": n, "event_type": t, "details": det, "reference": ref}
            for i, (d, n, t, det, ref) in enumerate(ev, start=1)]


def make_tenants() -> list[dict]:
    return [{"tenant_id": t[0], "name": t[1], "tier": t[2], "sla_target": t[3], "pool": t[4],
             "nodes": f"{t[5]} to {t[6]}", "notification_channel": t[7]} for t in TENANTS]


def make_telemetry(rng: random.Random, incidents: list[dict]) -> list[dict]:
    start = date(2026, 9, 2)
    by_day: dict[tuple[str, str], list[dict]] = {}
    for r in incidents:
        by_day.setdefault((r["opened_at"][:10], r["node"]), []).append(r)
    rows = []
    for d in range(90):
        day = start + timedelta(days=d)
        for n in node_ids():
            pool = pool_of(n)
            util = {"training": rng.uniform(72, 96), "inference": rng.uniform(38, 70), "academic": rng.uniform(25, 82)}[pool]
            temp = rng.uniform(68, 79) + (6 if n in ("gpu-a09", "gpu-a10", "gpu-a11", "gpu-a12") else 0)
            power = rng.uniform(5.2, 6.1) * (util / 90 if pool != "training" else 1)
            sbe = rng.choice([0, 0, 0, 1, 2, 3])
            dbe = 0
            remap = "no"
            if n == "gpu-b05" and day >= date(2026, 11, 10):
                sbe = rng.randint(140, 320)
            incs = by_day.get((day.isoformat(), n), [])
            for r in incs:
                if r["error_class"] in ("Uncorrectable ECC error",):
                    dbe += 1
                if r["error_class"] in ("Row remap pending", "Row remap failure"):
                    remap = "yes"
                if r["error_class"] == "High single-bit ECC rate":
                    sbe = max(sbe, 150)
                if r["error_class"] == "Thermal throttling":
                    temp = max(temp, 90.5)
            rows.append({"date": day.isoformat(), "node": n, "util_avg_pct": f"{util:.1f}", "gpu_temp_max_c": f"{temp:.1f}",
                         "node_power_max_kw": f"{power:.2f}", "ecc_sbe": str(sbe), "ecc_dbe": str(dbe),
                         "xid_events": str(sum(1 for r in incs if r["xid"])), "row_remap_pending": remap})
    return rows


# ---------------------------------------------------------------------------
def build() -> dict[str, tuple[tuple[str, ...], list[dict]]]:
    rng = random.Random(SEED)
    incidents = make_incidents(rng)
    nodes = make_nodes(rng)
    return {
        "nodes.csv": (NODE_FIELDS, nodes),
        "tenants.csv": (TENANT_FIELDS, make_tenants()),
        "incidents.csv": (INCIDENT_FIELDS, incidents),
        "node_events.csv": (EVENT_FIELDS, make_events(nodes, incidents)),
        "telemetry_daily.csv": (TELEMETRY_FIELDS, make_telemetry(rng, incidents)),
    }


def render(fields: tuple[str, ...], rows: list[dict]) -> str:
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=fields, lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
    return buf.getvalue()


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--check", action="store_true", help="fail if the committed files differ from the generator")
    args = ap.parse_args()
    out = {name: render(f, rows) for name, (f, rows) in build().items()}
    if args.check:
        bad = [n for n, text in out.items() if not (OUT / n).exists() or (OUT / n).read_text(encoding="utf-8") != text]
        if bad:
            print(f"Synthetic records differ from the generator: {', '.join(bad)}", file=sys.stderr)
            return 1
        print("Synthetic records match the generator.")
        return 0
    OUT.mkdir(parents=True, exist_ok=True)
    for n, text in out.items():
        (OUT / n).write_text(text, encoding="utf-8")
        print(f"wrote {n}: {text.count(chr(10)) - 1} rows")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
