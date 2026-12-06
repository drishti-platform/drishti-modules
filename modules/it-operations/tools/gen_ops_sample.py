#!/usr/bin/env python3
# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""Seeded, deterministic generator of the it-operations module's synthetic data (JSONL only).

Writes ``<out>/ops/<kind>/<kind>.<YYYY-MM-DD>.jsonl.gz``: one JSON object per line, one small file per business date (docs/DATA_GUIDE.md,
"Loading"). Reference kinds (service, host, slo) are dated snapshots (the first and the last day of the window); series kinds are
written per day; incident and change rows are versioned (a later version replaces an earlier one as of its business date).

The output folder is never fixed: give ``--out`` or set DRISHTI_OPS_OUT. Profiles: sample (committed; every table under 10,000 rows),
small, standard (generated on demand, never committed). Everything is synthetic.

    python gen_ops_sample.py --profile sample --out <folder> [--end 2026-11-30] [--seed 20261130]
"""
from __future__ import annotations

import argparse
import gzip
import json
import math
import os
import random
import sys
from datetime import date, datetime, timedelta, timezone

PROFILES = {
    #            services hosts metric_hosts metric_days step_min incidents changes slo_days accounts
    "sample":   dict(services=12, hosts=24,  metric_hosts=6,  metric_days=3, step=15, incidents=60,  changes=50,  slo_days=30, accounts=3),
    "small":    dict(services=40, hosts=300, metric_hosts=20, metric_days=7, step=5,  incidents=400, changes=300, slo_days=90, accounts=6),
    "standard": dict(services=120, hosts=900, metric_hosts=60, metric_days=14, step=5, incidents=1500, changes=1200, slo_days=180, accounts=10),
}
SERVICE_NAMES = ["PAYMENTS", "LEDGER", "RISK-ENGINE", "PRICING", "CUSTOMER-API", "AUTH", "SEARCH", "NOTIFY", "REPORTING", "ETL", "GATEWAY", "DRISHTI-CLUSTER",
                 "BILLING", "CATALOGUE", "INVENTORY", "ORDERS", "SHIPPING", "RECS", "CHAT", "FEEDS"]
TEAMS = ["Platform", "Payments", "Data", "Risk", "Edge", "Growth"]
METRICS = [("cpu_pct", "pct"), ("mem_used_mb", "mb"), ("disk_used_gb", "gb"), ("load_1m", "count"), ("p95_latency_ms", "ms")]
SKUS = [("EC2", "ec2-m5-large", "hours", 0.096), ("EC2", "ec2-c5-xlarge", "hours", 0.17), ("S3", "s3-standard", "GB-month", 0.023), ("RDS", "rds-postgres-r5", "hours", 0.29),
        ("EBS", "ebs-gp3", "GB-month", 0.08), ("Lambda", "lambda-requests", "million", 0.2), ("CloudWatch", "cw-logs", "GB", 0.5), ("DataTransfer", "egress", "GB", 0.09)]
CAUSES = ["config", "capacity", "code", "dependency", "network", "data", "human"]
TITLES = ["Elevated error rate", "Slow responses", "Service unavailable", "Queue backlog growing", "Disk space low", "Certificate expiry", "Failed deployment", "Replication lag"]


def dump(path: str, rows) -> int:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    n = 0
    with gzip.open(path, "wt", encoding="utf-8", compresslevel=6) as f:
        for r in rows:
            f.write(json.dumps(r, separators=(",", ":"), ensure_ascii=False) + "\n")
            n += 1
    return n


def z(t: datetime) -> str:
    return t.strftime("%Y-%m-%dT%H:%M:%SZ")


def stamp(d: date, r: dict) -> dict:
    x = dict(r)
    x["business_date"] = d.isoformat()
    x["source"] = "synthetic"
    return x


class Gen:
    def __init__(self, profile: str, end: date, seed: int):
        self.p, self.end = PROFILES[profile], end
        self.r = random.Random(seed)
        p = self.p
        self.start = end - timedelta(days=p["slo_days"] - 1)
        self.mstart = end - timedelta(days=p["metric_days"] - 1)
        self.services = self.make_services()
        self.hosts = self.make_hosts()
        self.slos = self.make_slos()

    def make_services(self):
        r, out = self.r, []
        for i in range(self.p["services"]):
            base = SERVICE_NAMES[i % len(SERVICE_NAMES)]
            name = base if i < len(SERVICE_NAMES) else f"{base}-{i // len(SERVICE_NAMES) + 1}"
            deps = [{"SERVICE_ID": o["SERVICE_ID"]} for o in r.sample(out, min(len(out), r.randint(0, 3)))] if out else []
            out.append({"SERVICE_ID": "SVC-" + name, "NAME": name.replace("-", " ").title(), "OWNER_TEAM": TEAMS[i % len(TEAMS)], "TIER": str(1 + (i * 7 % 4)),
                        "ENVIRONMENT": "prod" if i % 5 else "uat", "DEPENDS_ON": deps, "VALID_FROM": "2026-01-01", "VALID_TO": None})
        return out

    def make_hosts(self):
        r, out = self.r, []
        drishti = [s for s in self.services if s["SERVICE_ID"] == "SVC-DRISHTI-CLUSTER"]
        for i in range(self.p["hosts"]):
            s = self.services[i % len(self.services)]
            role = None
            if s["SERVICE_ID"] == "SVC-DRISHTI-CLUSTER":
                role = ["server", "server", "console", "lake", "engine"][(i // len(self.services)) % 5]
            cloud = r.choice([None, "aws", "aws", "azure"])
            region = None if cloud is None else (r.choice(["us-east-1", "us-west-2", "eu-west-1"]) if cloud == "aws" else r.choice(["eastus", "westeurope"]))
            out.append({"HOST_ID": "HOST-APP-%02d" % (i + 1), "SERVICE_ID": s["SERVICE_ID"], "OS": r.choice(["Linux", "Linux", "Linux", "Windows"]),
                        "CPU_CORES": r.choice([4, 8, 16, 32]), "MEMORY_GB": float(r.choice([16, 32, 64, 128])), "DISK_GB": float(r.choice([200, 500, 1000])),
                        "CLOUD_PROVIDER": cloud, "REGION": region, "ZONE": None if region is None else region + r.choice("ab"),
                        "COUNTRY_ISO2": None if region is None else ("US" if region.startswith(("us", "east", "us-")) or region == "eastus" else "IE" if region == "eu-west-1" else "NL"),
                        "ROLE": role, "STATUS": "down" if i == 7 else ("maintenance" if i == 11 else "up")})
        return out

    def make_slos(self):
        out = []
        for s in self.services:
            name = s["SERVICE_ID"][4:]
            out.append({"SLO_ID": f"SLO-{name}-AVAIL", "SERVICE_ID": s["SERVICE_ID"], "NAME": "availability", "TARGET": 0.999 if int(s["TIER"]) <= 2 else 0.995, "WINDOW_DAYS": 28})
            out.append({"SLO_ID": f"SLO-{name}-LATENCY", "SERVICE_ID": s["SERVICE_ID"], "NAME": "latency", "TARGET": 0.99, "WINDOW_DAYS": 28})
        return out

    # -- series -----------------------------------------------------------------------------------------------------------------
    def metric_rows(self, d: date):
        step = self.p["step"]
        for h in self.hosts[: self.p["metric_hosts"]]:
            hr = random.Random(f"{h['HOST_ID']}-{d.isoformat()}")
            base = {"cpu_pct": hr.uniform(15, 55), "mem_used_mb": h["MEMORY_GB"] * 1024 * hr.uniform(0.3, 0.7), "disk_used_gb": h["DISK_GB"] * hr.uniform(0.2, 0.7),
                    "load_1m": h["CPU_CORES"] * hr.uniform(0.1, 0.5), "p95_latency_ms": hr.uniform(40, 220)}
            for m, unit in METRICS:
                for k in range(0, 24 * 60, step):
                    t = datetime(d.year, d.month, d.day, tzinfo=timezone.utc) + timedelta(minutes=k)
                    wave = 1 + 0.25 * math.sin((k / 1440.0 - 0.3) * 2 * math.pi)
                    v = base[m] * (wave if m != "disk_used_gb" else 1 + 0.002 * (d - self.mstart).days) * hr.uniform(0.95, 1.05)
                    if m == "cpu_pct":
                        v = min(v, 99.0)
                    ts = z(t)
                    yield stamp(d, {"ROW_ID": "MET-%s-%s-%s" % (h["HOST_ID"][5:], m, ts.replace("-", "").replace(":", "")), "HOST_ID": h["HOST_ID"], "METRIC": m,
                                    "TS_UTC": ts, "VALUE": round(v, 2), "UNIT": unit})

    def capacity_rows(self, d: date):
        step = self.p["step"]
        nodes = [("n1", 0.55), ("n2", 0.45), ("n3", 0.35)]
        limits = {"cpu": (100.0, "pct"), "heap": (4096.0, "mb"), "disk": (1000.0, "gb"), "lake_bytes": (800e9, "bytes"), "connections": (200.0, "count")}
        for n, load in nodes:
            nr = random.Random(f"cap-{n}-{d.isoformat()}")
            for res, (lim, unit) in limits.items():
                for k in range(0, 24 * 60, step):
                    t = datetime(d.year, d.month, d.day, tzinfo=timezone.utc) + timedelta(minutes=k)
                    wave = 1 + 0.2 * math.sin((k / 1440.0 - 0.3) * 2 * math.pi)
                    growth = 1 + 0.003 * (d - self.mstart).days if res in ("disk", "lake_bytes") else 1
                    used = lim * load * wave * growth * nr.uniform(0.92, 1.08) * (0.7 if res in ("disk", "lake_bytes") else 1)
                    ts = z(t)
                    yield stamp(d, {"ROW_ID": "CAPO-demo-%s-%s-%s" % (n, res, ts.replace("-", "").replace(":", "")), "INSTALL_ID": "demo", "NODE_ID": n, "RESOURCE": res,
                                    "TS_UTC": ts, "USED": round(min(used, lim * 0.99), 1), "LIMIT": lim, "UNIT": unit})

    # -- incidents and changes: versions written on the day they happen ------------------------------------------------------------
    def incident_versions(self):
        r = random.Random(self.r.random())
        days = self.p["slo_days"]
        out = {}
        for i in range(self.p["incidents"]):
            s = r.choice(self.services)
            opened = datetime.combine(self.start + timedelta(days=r.randint(0, days - 1)), datetime.min.time(), tzinfo=timezone.utc) + timedelta(minutes=r.randint(0, 1439))
            sev = r.choices([1, 2, 3, 4], [1, 3, 5, 4])[0]
            dur = timedelta(minutes=r.randint(10, 60 * (6 if sev <= 2 else 24)))
            mitigated, resolved = opened + dur * 0.6, opened + dur
            title, cause = r.choice(TITLES), r.choice(CAUSES)
            iid = "INC-%d" % (10001 + i)
            vers = [(opened, "open", None, 1), (mitigated, "mitigated", None, 2), (resolved, "resolved", resolved, 3)]
            if r.random() < 0.7:
                vers.append((resolved + timedelta(days=r.randint(0, 2)), "closed", resolved, 4))
            for t, state, res_at, v in vers:
                d = t.date()
                if d > self.end:
                    continue
                if v == 1 and state == "open" and d == self.end and False:
                    continue
                out.setdefault(d, []).append({"INCIDENT_ID": iid, "SERVICE_ID": s["SERVICE_ID"], "SEVERITY": sev, "STATE": state, "OPENED_AT": z(opened),
                                              "RESOLVED_AT": z(res_at) if res_at else None, "TITLE": title, "ROOT_CAUSE_CODE": cause if v >= 3 else None, "CHANGE_ID": None, "VERSION": v})
        return out

    def change_versions(self, incident_rows):
        r = random.Random(self.r.random())
        days = self.p["slo_days"]
        out, ids = {}, []
        for i in range(self.p["changes"]):
            s = r.choice(self.services)
            ps = datetime.combine(self.start + timedelta(days=r.randint(0, days - 1)), datetime.min.time(), tzinfo=timezone.utc) + timedelta(minutes=r.choice([60, 120, 180, 1080, 1200]))
            pe = ps + timedelta(minutes=r.choice([30, 60, 90]))
            typ = r.choices(["standard", "normal", "emergency"], [5, 4, 1])[0]
            fate = r.choices(["done", "failed", "rolled_back"], [17, 2, 1])[0]
            cid = "CHG-%d" % (2001 + i)
            ids.append((cid, s["SERVICE_ID"], ps, fate))
            vers = [(ps - timedelta(days=2), "planned", None, None, 1), (ps - timedelta(days=1), "approved", None, None, 2), (pe, fate, ps, pe, 3)]
            for t, state, a0, a1, v in vers:
                d = t.date()
                if d > self.end or d < self.start - timedelta(days=3):
                    continue
                out.setdefault(d, []).append({"CHANGE_ID": cid, "SERVICE_ID": s["SERVICE_ID"], "TYPE": typ, "STATE": state, "PLANNED_START": z(ps), "PLANNED_END": z(pe),
                                              "ACTUAL_START": z(a0) if a0 else None, "ACTUAL_END": z(a1) if a1 else None, "RISK": r.choice(["low", "medium", "high"]), "VERSION": v})
        return out, ids

    def link_incidents(self, inc, chg_ids):
        r = random.Random(self.r.random())
        bad = [c for c in chg_ids if c[3] in ("failed", "rolled_back")]
        pick = {}
        for d, rows in inc.items():
            for row in rows:
                if row["INCIDENT_ID"] not in pick:
                    cand = [c for c in bad if c[1] == row["SERVICE_ID"]]
                    pick[row["INCIDENT_ID"]] = r.choice(cand)[0] if cand and r.random() < 0.5 else None
                row["CHANGE_ID"] = pick[row["INCIDENT_ID"]]

    def slo_results(self):
        r = random.Random(self.r.random())
        out = {}
        for s in self.slos:
            w = s["WINDOW_DAYS"]
            tgt = s["TARGET"]
            bad_rate = (1 - tgt) * r.uniform(0.3, 1.6)
            daily = []
            for k in range(self.p["slo_days"] + w):
                tot = int(r.uniform(0.8, 1.2) * 1_000_000)
                dip = r.random() < 0.05
                good = int(tot * (1 - bad_rate * (r.uniform(0.2, 1.8) + (6 if dip else 0))))
                daily.append((good, tot))
            for k in range(self.p["slo_days"]):
                d = self.start + timedelta(days=k)
                win = daily[k + 1:k + 1 + w]
                g, t = sum(x[0] for x in win), sum(x[1] for x in win)
                out.setdefault(d, []).append({"ROW_ID": "SLOR-%s-%s" % (s["SLO_ID"][4:], d.strftime("%Y%m%d")), "SLO_ID": s["SLO_ID"], "RESULT_DATE": d.isoformat(),
                                              "GOOD_EVENTS": g, "TOTAL_EVENTS": t, "ATTAINMENT": round(g / t, 6)})
        return out

    def costs(self, d: date):
        r = random.Random(f"cost-{d.isoformat()}")
        n = self.p["accounts"]
        for a in range(n):
            acct = ["acct-prod", "acct-uat", "acct-data", "acct-sandbox", "acct-edge", "acct-sec", "acct-ml", "acct-ops", "acct-bi", "acct-dr"][a]
            for prov, sku, unit, price in SKUS:
                qty = r.uniform(10, 400) * (1.2 if d.isoweekday() < 6 else 0.8) * (3 if acct == "acct-prod" else 1)
                svc = None if r.random() < 0.15 else r.choice(self.services)["SERVICE_ID"]
                yield stamp(d, {"ROW_ID": f"COST-{acct}-{d.strftime('%Y%m%d')}-{sku}", "ACCOUNT_ID": acct, "USAGE_DATE": d.isoformat(), "SERVICE_ID": svc, "PROVIDER_SERVICE": prov,
                                "SKU": sku, "COST": round(qty * price, 2), "CURRENCY": "USD", "USAGE_QTY": round(qty, 2), "USAGE_UNIT": unit,
                                "TAGS": {"team": r.choice(TEAMS), "env": "prod" if acct == "acct-prod" else "nonprod"}})

    def plans(self):
        r = random.Random(self.r.random())
        for i in range(3):
            users = [50, 200, 450][i]
            yield {"PLAN_ID": "CAP-%04d" % (i + 1), "CREATED_AT": z(datetime(2026, 11, 20 + i * 4, 9, 30, tzinfo=timezone.utc)),
                   "INPUTS": {"Users": users, "Positions": users * 20000, "HistoryDays": 260, "EnginesOn": r.choice([2, 3, 5])},
                   "OUTPUTS": {"Cores": 8 + users // 25, "HeapGb": 4 + users // 60, "DiskGb": 200 + users, "Nodes": 1 + users // 200},
                   "WORKBOOK_REF": None}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--profile", choices=sorted(PROFILES), default="sample")
    ap.add_argument("--out", default=os.environ.get("DRISHTI_OPS_OUT"), help="the folder that receives ops/<kind>/<kind>.<date>.jsonl.gz (or DRISHTI_OPS_OUT)")
    ap.add_argument("--end", default="2026-11-30", help="the last business date")
    ap.add_argument("--seed", type=int, default=20261130)
    a = ap.parse_args(argv)
    if not a.out:
        print("gen_ops_sample: give --out FOLDER (or set DRISHTI_OPS_OUT): no output folder is fixed", file=sys.stderr)
        return 2
    g = Gen(a.profile, date.fromisoformat(a.end), a.seed)
    out = os.path.join(a.out, "ops")
    counts: dict[str, int] = {}

    def w(kind, d, rows):
        counts[kind] = counts.get(kind, 0) + dump(os.path.join(out, kind, f"{kind}.{d.isoformat()}.jsonl.gz"), rows)

    for kind, rows in (("service", g.services), ("machine", g.hosts), ("slo", g.slos)):
        for snap in (g.start, g.end):
            w(kind, snap, (stamp(snap, x) for x in rows))
    for k in range(g.p["metric_days"]):
        d = g.mstart + timedelta(days=k)
        w("metric-sample", d, g.metric_rows(d))
        w("capacity-observation", d, g.capacity_rows(d))
    inc = g.incident_versions()
    chg, ids = g.change_versions(inc)
    g.link_incidents(inc, ids)
    for d in sorted(inc):
        w("incident", d, (stamp(d, x) for x in inc[d]))
    for d in sorted(chg):
        w("change", d, (stamp(d, x) for x in chg[d]))
    for d, rows in sorted(g.slo_results().items()):
        w("slo-result", d, (stamp(d, x) for x in rows))
    for k in range(g.p["slo_days"]):
        d = g.start + timedelta(days=k)
        w("cloud-cost", d, g.costs(d))
    w("capacity-plan", g.end, (stamp(g.end, x) for x in g.plans()))
    for k, v in counts.items():
        print(f"{k:22s} {v:>10,d} rows")
    return 0


if __name__ == "__main__":
    sys.exit(main())
