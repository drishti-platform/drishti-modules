#!/usr/bin/env python3
# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""Reads a Drishti cluster's own health and capacity figures through its public admin API and writes JSONL for the it_operations module.

For each node named, one call to ``GET /api/v1/admin/health`` and one to ``GET /api/v1/admin/capacity/live`` (the same figures Admin shows; nothing
is read from the server's internals) become one ``host`` row, ``metric-sample`` rows (heap_used_mb, mem_used_mb, disk_used_gb, requests_per_s,
load_1m) and ``capacity-observation`` rows (cpu is not measured by the API and is skipped; heap, disk, lake_bytes when given, connections). Rows are
appended to ``<out>/ops/<kind>/<kind>.<UTC date>.jsonl`` (the loader reads plain ``.jsonl`` too); run it every minute or hour from the site's scheduler,
then load with ``drishti.py it_operations build``.

**Internal-only.** The figures belong to the cluster's owner: the output is never committed and must stay outside any repository.

Nothing is fixed: the nodes are ``--node ID=URL`` (repeatable) or DRISHTI_OPS_NODES (``id=url,id=url``); the API token is the environment variable
DRISHTI_API_TOKEN (a personal API token of an administrator; it is never printed or written); the output folder is ``--out`` or DRISHTI_OPS_OUT.

    python refresh_own_metrics.py --install demo --node n1=http://host-a:18480 --node n2=http://host-b:18791 --out <folder>
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.error
import urllib.request
from datetime import datetime, timezone

CONNECT_TIMEOUT_S = 10


def get(base: str, path: str, token: str) -> dict:
    req = urllib.request.Request(base.rstrip("/") + "/api/v1" + path, headers={"Authorization": f"Bearer {token}", "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=CONNECT_TIMEOUT_S) as r:        # nosec: the node's own address, given by the operator
        return json.loads(r.read().decode("utf-8"))


def rows_for(install: str, node: str, health: dict, live: dict, now: datetime) -> dict:
    """The rows one node gives: {kind: [row, ...]} (a pure function: tested without a server)."""
    ts = now.strftime("%Y-%m-%dT%H:%M:%SZ")
    day = now.strftime("%Y-%m-%d")
    compact = ts.replace("-", "").replace(":", "")
    srv = health.get("server") or {}
    lsrv = (live or {}).get("server") or {}
    disk = (live or {}).get("disk") or {}
    load = (live or {}).get("load") or {}
    host_id = "HOST-" + node.upper()
    status = {"UP": "up", "DEGRADED": "up", "DOWN": "down"}.get(str(health.get("status", "")).upper(), "up")
    sysf = {"business_date": day, "source": "own-cluster"}
    cores = srv.get("cpus") or lsrv.get("cpus")
    ram_mb = lsrv.get("ramMb")
    out = {"machine": [], "metric-sample": [], "capacity-observation": []}
    if cores:
        out["machine"].append({"HOST_ID": host_id, "SERVICE_ID": None, "OS": "Linux", "CPU_CORES": int(cores), "MEMORY_GB": round((ram_mb or 0) / 1024.0, 1),
                            "DISK_GB": round(disk["totalBytes"] / 1e9, 1) if disk.get("totalBytes") else None, "ROLE": "server", "STATUS": status, **sysf})

    def metric(name, unit, value):
        if value is not None:
            out["metric-sample"].append({"ROW_ID": f"MET-{node.upper()}-{name}-{compact}", "HOST_ID": host_id, "METRIC": name, "TS_UTC": ts, "VALUE": round(float(value), 2), "UNIT": unit, **sysf})

    def observe(res, used, limit, unit):
        if used is not None:
            out["capacity-observation"].append({"ROW_ID": f"CAPO-{install}-{node}-{res}-{compact}", "INSTALL_ID": install, "NODE_ID": node, "RESOURCE": res, "TS_UTC": ts,
                                                "USED": round(float(used), 2), "LIMIT": float(limit) if limit else None, "UNIT": unit, **sysf})

    heap_used = srv.get("heapUsedMb", lsrv.get("heapUsedMb"))
    heap_max = srv.get("heapMaxMb", lsrv.get("heapMaxMb"))
    rss = srv.get("rssMb", lsrv.get("rssMb"))
    free, total = disk.get("freeBytes"), disk.get("totalBytes")
    used_gb = round((total - free) / 1e9, 2) if total and free is not None else None
    metric("heap_used_mb", "mb", heap_used)
    metric("mem_used_mb", "mb", rss)
    metric("disk_used_gb", "gb", used_gb)
    metric("requests_per_s", "count", load.get("requestsPerSecond"))
    observe("heap", heap_used, heap_max, "mb")
    observe("disk", used_gb, round(total / 1e9, 2) if total else None, "gb")
    observe("connections", load.get("usersActive"), None, "count")
    if disk.get("foldersUsedBytes") is not None:
        observe("lake_bytes", disk["foldersUsedBytes"], None, "bytes")
    return out


def append(out_dir: str, rows: dict, now: datetime) -> int:
    n = 0
    for kind, rs in rows.items():
        if not rs:
            continue
        d = os.path.join(out_dir, "ops", kind)
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, f"{kind}.{now.strftime('%Y-%m-%d')}.jsonl"), "a", encoding="utf-8") as f:
            for r in rs:
                f.write(json.dumps(r, separators=(",", ":")) + "\n")
                n += 1
    return n


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--install", default="demo", help="the install's id (INSTALL_ID)")
    ap.add_argument("--node", action="append", default=[], help="ID=URL of a node's API base (repeatable); or DRISHTI_OPS_NODES")
    ap.add_argument("--out", default=os.environ.get("DRISHTI_OPS_OUT"), help="the output folder (or DRISHTI_OPS_OUT); keep it outside any repository")
    a = ap.parse_args(argv)
    nodes = list(a.node) or [x for x in (os.environ.get("DRISHTI_OPS_NODES") or "").split(",") if x.strip()]
    token = os.environ.get("DRISHTI_API_TOKEN")
    if not nodes or not a.out or not token:
        print("refresh_own_metrics: give at least one --node ID=URL (or DRISHTI_OPS_NODES), --out (or DRISHTI_OPS_OUT) and the environment variable DRISHTI_API_TOKEN", file=sys.stderr)
        return 2
    now = datetime.now(timezone.utc).replace(microsecond=0)
    rc, written = 0, 0
    for spec in nodes:
        node, _, base = spec.partition("=")
        if not base:
            print(f"refresh_own_metrics: {spec}: expected ID=URL", file=sys.stderr)
            return 2
        try:
            health = get(base, "/admin/health", token)
            try:
                live = get(base, "/admin/capacity/live", token)
            except urllib.error.HTTPError:
                live = {}
            written += append(a.out, rows_for(a.install, node.strip(), health, live, now), now)
        except (urllib.error.URLError, OSError, ValueError) as e:
            print(f"refresh_own_metrics: node {node}: {type(e).__name__}: {e}", file=sys.stderr)       # the token is never in the message
            rc = 1
    print(f"refresh_own_metrics: {written} row(s) appended under {a.out}/ops")
    return rc


if __name__ == "__main__":
    sys.exit(main())
