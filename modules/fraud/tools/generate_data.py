# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""Seeded generator of the fraud module's synthetic test data (JSONL.gz only; no network, no key).

Customers are opaque hashed references, merchants are invented names, every score and disposition is a made-up value standing in for what a
fraud engine and its analysts would supply. Writes ``<out>/fraud/<kind>/<kind>.<YYYY-MM-DD>.jsonl.gz`` per business date; every table stays under 10,000 rows.

    python gen_fraud_sample.py [--out <folder>] [--end YYYY-MM-DD] [--days 14] [--seed 20261206]
"""
from __future__ import annotations

import argparse
import hashlib
import os
import sys
from datetime import timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools"))
from modgen_fin import CCY, COUNTRIES, FX_TO_USD, Gen, CORP, FIRST  # noqa: E402

DOMAIN = "fraud"
MODULE = Path(os.environ.get("DRISHTI_MODULE_DIR", Path(__file__).resolve().parent.parent))
TYPES = ["CARD_NOT_PRESENT", "ACCOUNT_TAKEOVER", "APPLICATION", "PAYMENT_SCAM", "CHECK"]
REGIONS = {"US": "NA", "CA": "NA", "MX": "NA", "GB": "EMEA", "DE": "EMEA", "FR": "EMEA", "NL": "EMEA", "CH": "EMEA", "SG": "APAC", "HK": "APAC", "IN": "APAC", "JP": "APAC", "BR": "LATAM"}
RULES = [("R-VEL-01", "Velocity: many attempts in an hour", "REVIEW"), ("R-GEO-02", "Country differs from last 30 days", "STEP_UP"), ("R-DEV-03", "New device on a known account", "STEP_UP"),
         ("R-AMT-04", "Amount above customer pattern", "REVIEW"), ("R-MER-05", "Merchant on the high-risk list", "DECLINE"), ("R-BIN-06", "Card range under attack", "DECLINE")]


def ts(d, r, hi=23):
    return f"{d.isoformat()}T{r.randint(0, hi):02d}:{r.randint(0, 59):02d}:{r.randint(0, 59):02d}Z"


def ref(n: int) -> str:
    return "H-" + hashlib.sha256(f"fraud-{n}".encode()).hexdigest()[:12]


def generate(out: Path, end: str = "2026-12-06", days: int = 14, seed: int = 20261206) -> dict:
    g = Gen(DOMAIN, out, seed, end, days)
    r = g.rng
    queues = [{"QUEUE_ID": f"FQU-{i:03d}", "NAME": n, "TEAM": t, "SKILL": s, "SLA_MINUTES": m, "ANALYST_COUNT": r.randint(3, 12)}
              for i, (n, t, s, m) in enumerate([("Card not present, high", "Cards", "senior", 30), ("Card not present, standard", "Cards", "standard", 240),
                                                  ("Account takeover", "Digital", "senior", 60), ("Application fraud", "Origination", "standard", 480),
                                                  ("Payment scams", "Payments", "senior", 120), ("Cheques", "Operations", "standard", 1440)], 1)]
    for d in (g.days[0], g.days[-1]):
        g.write("fraud-queue", d, queues)
    analysts = [f"FRA-{i:02d}" for i in range(1, 11)]
    reviewers = [f"FRR-{i:02d}" for i in range(1, 4)]
    ne = na = nh = 0
    confirmed = []
    for d in g.days:
        ev, al, hit = [], [], []
        for _ in range(r.randint(60, 90)):
            ne += 1
            c = r.choice(list(REGIONS))
            typ = g.pick(TYPES, [55, 15, 12, 12, 6])
            amt = g.amt(8, 6000)
            disp = g.pick(["GENUINE", "SUSPECTED", "UNDER_REVIEW", "CONFIRMED_FRAUD"], [70, 10, 10, 10])
            eid = f"FEV-{d:%Y%m%d}-{ne:05d}"
            row = {"EVENT_ID": eid, "EVENT_TYPE": typ, "CHANNEL": g.pick(["ONLINE", "MOBILE", "POS", "BRANCH", "CALL_CENTRE"], [40, 25, 20, 5, 10]), "REGION": REGIONS[c],
                   "CUSTOMER_REF": ref(r.randint(1, 400)), "CARD_LAST4": f"{r.randint(0, 9999):04d}" if typ == "CARD_NOT_PRESENT" else None, "OCCURRED_AT": ts(d, r),
                   "AMOUNT": amt, "CURRENCY": CCY[c], "AMOUNT_USD": round(amt * FX_TO_USD[CCY[c]], 2), "MERCHANT_NAME": f"{r.choice(FIRST)} {r.choice(CORP)}" if typ == "CARD_NOT_PRESENT" else None,
                   "COUNTRY_ISO2": c, "DISPOSITION": disp, "SCORE": round(r.uniform(5, 99), 1), "ENGINE": g.pick(["fraud-engine-a", "fraud-engine-b"]),
                   "LIST_ENTRY_REF": f"WLE-{r.randint(1, 60):05d}" if r.random() < 0.03 else None}
            ev.append(row)
            if disp != "GENUINE" or r.random() < 0.25:
                na += 1
                q = {"CARD_NOT_PRESENT": "FQU-001" if amt > 1500 else "FQU-002", "ACCOUNT_TAKEOVER": "FQU-003", "APPLICATION": "FQU-004", "PAYMENT_SCAM": "FQU-005", "CHECK": "FQU-006"}[typ]
                st = g.pick(["OPEN", "IN_REVIEW", "CLOSED_FRAUD", "CLOSED_GENUINE"], [20, 15, 30, 35]) if disp != "CONFIRMED_FRAUD" else g.pick(["IN_REVIEW", "CLOSED_FRAUD"], [20, 80])
                closed = st.startswith("CLOSED")
                aid = f"FAL-{na:06d}"
                k = r.randint(1, 3)
                al.append({"ALERT_ID": aid, "EVENT_ID": eid, "REGION": row["REGION"], "RAISED_AT": ts(d, r), "SCORE": row["SCORE"], "SEVERITY": g.pick(["LOW", "MEDIUM", "HIGH"], [40, 40, 20]),
                           "STATUS": st, "QUEUE_ID": q, "RULE_HITS": k, "ANALYST_ID": r.choice(analysts) if st != "OPEN" else None,
                           "REVIEWER_ID": r.choice(reviewers) if st == "CLOSED_FRAUD" else None})
                for rule, rname, act in r.sample(RULES, k):
                    nh += 1
                    hit.append({"HIT_ID": f"FRH-{nh:06d}", "ALERT_ID": aid, "RULE_ID": rule, "RULE_NAME": rname, "HIT_AT": row["OCCURRED_AT"], "WEIGHT": round(r.uniform(0.1, 1.0), 2), "ACTION": act})
            if disp == "CONFIRMED_FRAUD":
                confirmed.append((d, row))
        g.write("fraud-event", d, ev)
        g.write("fraud-alert", d, al)
        g.write("fraud-rule-hit", d, hit)
    cb, ls = {}, {}
    for i, (d, row) in enumerate(confirmed, 1):
        for j in range(1):
            ld = min(g.end, d + timedelta(days=r.randint(0, 4)))
            ls.setdefault(ld, []).append({"LOSS_ID": f"FLS-{i:06d}", "EVENT_ID": row["EVENT_ID"], "LOSS_TYPE": "GROSS", "AMOUNT_USD": row["AMOUNT_USD"], "BOOKED_ON": ld.isoformat(),
                                          "CATEGORY": row["EVENT_TYPE"]})
        if row["EVENT_TYPE"] == "CARD_NOT_PRESENT" and r.random() < 0.6:
            cd = min(g.end, d + timedelta(days=r.randint(1, 6)))
            cb.setdefault(cd, []).append({"CHARGEBACK_ID": f"FCB-{i:06d}", "EVENT_ID": row["EVENT_ID"], "REASON_CODE": g.pick(["FRAUD-10.4", "FRAUD-10.5", "NOT-RECOGNISED", "NOT-RECEIVED"]),
                                          "RECEIVED_ON": cd.isoformat(), "AMOUNT_USD": row["AMOUNT_USD"], "STATUS": g.pick(["RECEIVED", "REPRESENTED", "WON", "LOST"], [30, 20, 25, 25]),
                                          "DEADLINE_DATE": (cd + timedelta(days=30)).isoformat()})
    for kind, bag in (("fraud-loss", ls), ("fraud-chargeback", cb)):
        for d, rows in sorted(bag.items()):
            g.write(kind, d, rows)
    return g.count


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", default=os.environ.get("DRISHTI_FRAUD_OUT", str(MODULE / "data" / "testdata")))
    ap.add_argument("--end", default="2026-12-06")
    ap.add_argument("--days", type=int, default=14)
    ap.add_argument("--seed", type=int, default=20261206)
    a = ap.parse_args()
    for k, n in generate(Path(a.out), a.end, a.days, a.seed).items():
        print(f"{k}: {n} rows")


if __name__ == "__main__":
    main()
