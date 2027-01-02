# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""Seeded generator of the aml module's synthetic test data (JSONL.gz only; no network, no key).

Every person and entity is fictitious (invented name pairs), every figure is invented by a fixed-seed model, and every score, rating and
alert is a made-up value standing in for what a monitoring engine would supply. Writes
``<out>/aml/<kind>/<kind>.<YYYY-MM-DD>.jsonl.gz``, one file per business date; every table stays under 10,000 rows.

    python generate_data.py [--out <folder>] [--end YYYY-MM-DD] [--days 14] [--seed 20261206]
"""
from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools"))
from modgen_fin import CCY, COUNTRIES, FX_TO_USD, Gen  # noqa: E402

DOMAIN = "aml"
MODULE = Path(os.environ.get("DRISHTI_MODULE_DIR", Path(__file__).resolve().parent.parent))
REGION = {"US": "NA", "CA": "NA", "MX": "NA", "GB": "EMEA", "DE": "EMEA", "FR": "EMEA", "NL": "EMEA", "CH": "EMEA", "AE": "EMEA", "ZA": "EMEA",
          "SG": "APAC", "HK": "APAC", "IN": "APAC", "JP": "APAC", "BR": "LATAM"}
SCENARIOS = ["STRUCTURING", "RAPID_MOVEMENT", "HIGH_RISK_JURISDICTION", "CASH_INTENSIVE", "DORMANT_REACTIVATION", "WATCHLIST_NAME_HIT", "ROUND_AMOUNTS"]
HIGH_RISK = ["AE", "ZA", "MX", "BR"]


def ts(day, rng) -> str:
    return f"{day.isoformat()}T{rng.randint(6, 21):02d}:{rng.randint(0, 59):02d}:00Z"


def generate(out: Path, end: str = "2026-12-06", days: int = 14, seed: int = 20261206) -> dict:
    g = Gen(DOMAIN, out, seed, end, days)
    r = g.rng
    first, last = g.days[0], g.days[-1]
    # customers
    customers = []
    for i in range(1, 61):
        person = r.random() < 0.7
        c = r.choice(COUNTRIES[:11] if r.random() < 0.85 else COUNTRIES)
        customers.append({"CUSTOMER_ID": f"ACU-{i:06d}", "NAME": g.person() if person else g.company(), "CUSTOMER_TYPE": "PERSON" if person else "ENTITY",
                          "COUNTRY_ISO2": c, "REGION": REGION[c], "SEGMENT": g.pick(["RETAIL", "SME", "CORPORATE", "PRIVATE"], [50, 25, 18, 7]),
                          "ONBOARDED_ON": f"{r.randint(2009, 2026)}-{r.randint(1, 12):02d}-{r.randint(1, 28):02d}",
                          "RISK_RATING": g.pick(["LOW", "MEDIUM", "HIGH"], [60, 30, 10]), "RATING_DATE": f"2026-{r.randint(1, 11):02d}-{r.randint(1, 28):02d}",
                          "PEP_FLAG": r.random() < 0.05, "PARTY_REF": f"PARTY-SYN-{i:05d}" if r.random() < 0.6 else None,
                          "DATE_OF_BIRTH": f"{r.randint(1950, 2002)}-{r.randint(1, 12):02d}-{r.randint(1, 28):02d}" if person else None})
    # accounts
    accounts = []
    for c in customers:
        for j in range(r.choice([1, 2, 2, 3])):
            n = len(accounts) + 1
            accounts.append({"ACCOUNT_ID": f"AAC-{n:07d}", "CUSTOMER_ID": c["CUSTOMER_ID"], "ACCOUNT_TYPE": g.pick(["CURRENT", "SAVINGS", "CARD", "LOAN", "TRADE"], [45, 25, 15, 5, 10]),
                             "CURRENCY": CCY[c["COUNTRY_ISO2"]], "OPENED_ON": c["ONBOARDED_ON"], "STATUS": g.pick(["ACTIVE", "DORMANT", "CLOSED"], [85, 10, 5]),
                             "BRANCH_COUNTRY": c["COUNTRY_ISO2"], "ACCOUNT_NUMBER": f"{r.randint(10**9, 10**10 - 1)}"})
    for d in (first, last):
        g.write("aml-customer", d, customers)
        g.write("aml-account", d, accounts)
    cust_by_id = {c["CUSTOMER_ID"]: c for c in customers}
    acc_by_cust: dict[str, list] = {}
    for a in accounts:
        acc_by_cust.setdefault(a["CUSTOMER_ID"], []).append(a)
    # transactions
    cps = [g.company() for _ in range(25)]
    seq = 0
    for d in g.days:
        rows = []
        for _ in range(r.randint(70, 110) if d.weekday() < 5 else r.randint(20, 40)):
            a = r.choice(accounts)
            seq += 1
            typ = g.pick(["CASH_IN", "CASH_OUT", "WIRE_IN", "WIRE_OUT", "CARD", "TRANSFER"], [10, 10, 12, 12, 40, 16])
            cc = r.choice(COUNTRIES) if typ.startswith("WIRE") else a["BRANCH_COUNTRY"]
            amount = g.amt(20, 9500 if typ in ("CARD", "CASH_IN", "CASH_OUT") else 180000)
            rows.append({"TXN_ID": f"ATX-{d:%Y%m%d}-{seq:05d}", "ACCOUNT_ID": a["ACCOUNT_ID"], "TXN_TS": ts(d, r), "TXN_TYPE": typ,
                         "DIRECTION": "IN" if typ.endswith("_IN") else "OUT", "AMOUNT": amount, "CURRENCY": a["CURRENCY"],
                         "AMOUNT_USD": round(amount * FX_TO_USD[a["CURRENCY"]], 2), "COUNTERPARTY_NAME": r.choice(cps) if typ in ("WIRE_IN", "WIRE_OUT", "TRANSFER") else None,
                         "COUNTERPARTY_COUNTRY": cc if typ.startswith("WIRE") else None,
                         "CHANNEL": {"CASH_IN": "BRANCH", "CASH_OUT": "ATM", "WIRE_IN": "WIRE", "WIRE_OUT": "WIRE", "CARD": "CARD", "TRANSFER": "ONLINE"}[typ]})
        g.write("aml-transaction", d, rows)
    # cases, their alerts, decisions and reports (a case opens on a day and its alerts were raised on or before it)
    ana = [f"INV-{i:02d}" for i in range(1, 9)]
    sup = [f"SUP-{i:02d}" for i in range(1, 4)]
    alerts, cases, decisions, reports = {}, {}, {}, {}
    n_alert = 0
    for i in range(1, 25):
        c = r.choice(customers)
        day = r.choice(g.days[3:])
        cid = f"ACS-{i:06d}"
        status = g.pick(["OPEN", "UNDER_REVIEW", "ESCALATED", "PENDING_REPORT", "CLOSED"], [20, 30, 15, 10, 25])
        k = r.randint(1, 4)
        tot = 0.0
        for _ in range(k):
            n_alert += 1
            amt = g.amt(3000, 280000)
            tot += amt
            ad = r.choice([x for x in g.days if x <= day])
            a = r.choice(acc_by_cust[c["CUSTOMER_ID"]])
            alerts.setdefault(ad, []).append({"ALERT_ID": f"AAL-{n_alert:06d}", "CUSTOMER_ID": c["CUSTOMER_ID"], "ACCOUNT_ID": a["ACCOUNT_ID"], "REGION": c["REGION"],
                                              "SCENARIO": g.pick(SCENARIOS), "SCORE": round(r.uniform(55, 98), 1), "SEVERITY": g.pick(["MEDIUM", "HIGH", "CRITICAL"], [40, 45, 15]),
                                              "RAISED_AT": ts(ad, r), "STATUS": "LINKED_TO_CASE", "TXN_COUNT": r.randint(2, 40), "TOTAL_AMOUNT_USD": amt,
                                              "ENGINE": g.pick(["monitor-a", "monitor-b"]), "CASE_ID": cid,
                                              "LIST_ENTRY_REF": f"WLE-{r.randint(1, 60):05d}" if r.random() < 0.12 else None})
        closed = status == "CLOSED"
        outcome = g.pick(["NO_ACTION", "REPORT_FILED", "EXIT_RELATIONSHIP"], [45, 45, 10]) if closed else None
        cases.setdefault(day, []).append({"CASE_ID": cid, "CUSTOMER_ID": c["CUSTOMER_ID"], "REGION": c["REGION"], "OPENED_AT": ts(day, r), "OWNER_ID": r.choice(ana),
                                          "STATUS": status, "PRIORITY": g.pick(["LOW", "MEDIUM", "HIGH", "URGENT"], [15, 40, 35, 10]), "ALERT_COUNT": k,
                                          "TOTAL_AMOUNT_USD": round(tot, 2), "DUE_DATE": f"{day:%Y-%m}-{min(28, day.day + 14):02d}" if day.day < 14 else f"{(g.end):%Y-%m}-28",
                                          "CLOSED_AT": ts(g.end, r) if closed else None, "OUTCOME": outcome})
        # decisions: a maker, and a different checker once checked
        for step, dtype in enumerate(["REQUEST_INFO", "ESCALATE", "FILE_REPORT" if outcome == "REPORT_FILED" or status == "PENDING_REPORT" else "CLOSE_NO_ACTION"][:r.randint(1, 3)]):
            dd = min(g.end, day + __import__("datetime").timedelta(days=step))
            pending = status != "CLOSED" and step == 0 and r.random() < 0.4
            did = f"ADC-{sum(len(v) for v in decisions.values()) + 1:06d}"
            maker = r.choice(ana)
            decisions.setdefault(dd, []).append({"DECISION_ID": did, "CASE_ID": cid, "DECISION_TYPE": dtype, "MAKER_ID": maker, "MADE_AT": ts(dd, r),
                                                 "CHECKER_ID": None if pending else r.choice(sup), "CHECKED_AT": None if pending else f"{dd.isoformat()}T22:{r.randint(0, 59):02d}:00Z",
                                                 "DECISION_STATUS": "PENDING_CHECK" if pending else g.pick(["APPROVED", "APPROVED", "REJECTED"]),
                                                 "RATIONALE": f"Synthetic rationale {did}"})
            if dtype == "FILE_REPORT" and not pending:
                rid = f"ARP-{sum(len(v) for v in reports.values()) + 1:06d}"
                st = g.pick(["DRAFT", "PENDING_APPROVAL", "FILED", "ACKNOWLEDGED"], [10, 15, 45, 30])
                reports.setdefault(dd, []).append({"REPORT_ID": rid, "CASE_ID": cid, "REPORT_TYPE": "SAR" if c["COUNTRY_ISO2"] in ("US", "MX") else "STR",
                                                   "JURISDICTION": c["COUNTRY_ISO2"], "REGULATOR": "Synthetic financial intelligence unit",
                                                   "FILED_ON": dd.isoformat() if st in ("FILED", "ACKNOWLEDGED") else None, "STATUS": st, "PREPARER_ID": maker,
                                                   "APPROVER_ID": None if st in ("DRAFT",) else r.choice(sup), "REGULATOR_REF": f"SYN-REF-{rid[-6:]}" if st == "ACKNOWLEDGED" else None})
    # stand-alone alerts (no case)
    for _ in range(70):
        n_alert += 1
        c = r.choice(customers)
        ad = r.choice(g.days)
        a = r.choice(acc_by_cust[c["CUSTOMER_ID"]])
        alerts.setdefault(ad, []).append({"ALERT_ID": f"AAL-{n_alert:06d}", "CUSTOMER_ID": c["CUSTOMER_ID"], "ACCOUNT_ID": a["ACCOUNT_ID"], "REGION": c["REGION"],
                                          "SCENARIO": g.pick(SCENARIOS), "SCORE": round(r.uniform(30, 90), 1), "SEVERITY": g.pick(["LOW", "MEDIUM", "HIGH"], [40, 45, 15]),
                                          "RAISED_AT": ts(ad, r), "STATUS": g.pick(["OPEN", "IN_REVIEW", "CLOSED_NO_ACTION"], [30, 25, 45]), "TXN_COUNT": r.randint(1, 25),
                                          "TOTAL_AMOUNT_USD": g.amt(500, 90000), "ENGINE": g.pick(["monitor-a", "monitor-b"]),
                                          "LIST_ENTRY_REF": f"WLE-{r.randint(1, 60):05d}" if r.random() < 0.08 else None})
    # the reports are a snapshot on the last three business days: a kind dated only on a weekend is never found as of the business day
    weekdays = [d for d in g.days if d.weekday() < 5][-3:]
    filed = [dict(x, FILED_ON=min(x["FILED_ON"], weekdays[0].isoformat()) if x["FILED_ON"] else None) for _, rows in sorted(reports.items()) for x in rows]
    reports = {d: filed for d in weekdays}
    for kind, bag in (("aml-alert", alerts), ("aml-case", cases), ("aml-case-decision", decisions), ("aml-report", reports)):
        for d, rows in sorted(bag.items()):
            g.write(kind, d, rows)
    return g.count


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", default=os.environ.get("DRISHTI_AML_OUT", str(MODULE / "data" / "testdata")))
    ap.add_argument("--end", default="2026-12-06")
    ap.add_argument("--days", type=int, default=14)
    ap.add_argument("--seed", type=int, default=20261206)
    a = ap.parse_args()
    for k, n in generate(Path(a.out), a.end, a.days, a.seed).items():
        print(f"{k}: {n} rows")


if __name__ == "__main__":
    main()
