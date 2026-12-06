# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""Seeded generator of the payments module's synthetic test data (JSONL.gz only; no network, no key).

Payments, cut-offs, exceptions, fraud flags, daily flows and settlement positions are made up by a fixed-seed model; names are invented. The fraud
scores are made-up values standing in for what a fraud engine would supply. Writes ``<out>/payments/<kind>/<kind>.<YYYY-MM-DD>.jsonl.gz`` per business
date; every table stays under 10,000 rows.

    python gen_payments_sample.py [--out <folder>] [--end YYYY-MM-DD] [--days 14] [--seed 20261206]
"""
from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools"))
from modgen_fin import FX_TO_USD, Gen  # noqa: E402

DOMAIN = "payments"
MODULE = Path(os.environ.get("DRISHTI_MODULE_DIR", Path(__file__).resolve().parent.parent))
CUTOFFS = [("WIRE", "USD", "17:00", "America/New_York", "synthetic-wire-rtgs"), ("WIRE", "EUR", "16:00", "Europe/Berlin", "synthetic-eur-rtgs"), ("WIRE", "GBP", "15:30", "Europe/London", "synthetic-gbp-rtgs"),
           ("ACH", "USD", "14:15", "America/New_York", "synthetic-ach"), ("SEPA", "EUR", "15:00", "Europe/Berlin", "synthetic-sepa"), ("CHEQUE", "CAD", "12:00", "America/Toronto", "synthetic-cheque-clearing"),
           ("INSTANT", "USD", "23:59", "America/New_York", "synthetic-instant"), ("CARD", "USD", "23:00", "America/New_York", "synthetic-card-settlement")]
EXC = ["MISSED_CUTOFF", "REPAIR_NEEDED", "SANCTIONS_HOLD", "INSUFFICIENT_FUNDS", "DUPLICATE", "FORMAT_ERROR"]


def generate(out: Path, end: str = "2026-12-06", days: int = 14, seed: int = 20261206) -> dict:
    g = Gen(DOMAIN, out, seed, end, days)
    r = g.rng
    cut = [{"CUTOFF_ID": f"PCT-{rail}-{ccy}", "RAIL": rail, "CURRENCY": ccy, "CUTOFF_TIME": t, "TIME_ZONE": tz, "SETTLEMENT_SYSTEM": sysm, "BUSINESS_DAYS_ONLY": rail != "INSTANT"} for rail, ccy, t, tz, sysm in CUTOFFS]
    for d in (g.days[0], g.days[-1]):
        g.write("payment-cutoff", d, cut)
    n = nx = nf = 0
    ctry = ["US", "CA", "GB", "DE", "FR", "NL", "SG", "IN"]
    for d in g.days:
        pay, exc, flg, flows, sett = [], [], [], {}, {}
        for _ in range(r.randint(55, 85) if d.weekday() < 5 else r.randint(10, 25)):
            n += 1
            c = r.choice(cut)
            amt = g.amt(50, 900000)
            hh, mm = r.randint(6, 22), r.randint(0, 59)
            ch, cm = (int(x) for x in c["CUTOFF_TIME"].split(":"))
            late = (hh, mm) > (ch, cm)
            st = g.pick(["SETTLED", "SENT", "VALIDATED", "REJECTED", "RETURNED"], [80, 6, 4, 6, 4])
            fx = FX_TO_USD[c["CURRENCY"]]
            pid = f"PMT-{d:%Y%m%d}-{n:05d}"
            fscore = round(r.uniform(1, 99), 1)
            pay.append({"PAYMENT_ID": pid, "RAIL": c["RAIL"], "DIRECTION": g.pick(["OUT", "IN"], [65, 35]), "STATUS": st, "AMOUNT": amt, "CURRENCY": c["CURRENCY"], "AMOUNT_USD": round(amt * fx, 2),
                        "ORIGINATOR_NAME": g.company(), "BENEFICIARY_NAME": g.person() if r.random() < 0.5 else g.company(), "ORIGIN_COUNTRY": r.choice(ctry), "DEST_COUNTRY": r.choice(ctry),
                        "CHANNEL": g.pick(["ONLINE", "BRANCH", "HOST_TO_HOST", "API"], [45, 10, 30, 15]), "INITIATED_AT": f"{d.isoformat()}T{hh:02d}:{mm:02d}:00Z", "SETTLED_AT": f"{d.isoformat()}T23:30:00Z" if st == "SETTLED" else None,
                        "CUTOFF_ID": c["CUTOFF_ID"], "FRAUD_SCORE": fscore, "FRAUD_FLAG": fscore > 92})
            key = (c["RAIL"], c["CURRENCY"])
            f = flows.setdefault(key, [0, 0.0, 0, 0])
            f[0] += 1
            f[1] += amt * fx
            f[2] += st == "REJECTED"
            f[3] += st == "RETURNED"
            s = sett.setdefault(c["CUTOFF_ID"], [c["SETTLEMENT_SYSTEM"], c["CURRENCY"], 0.0, 0.0])
            s[2 if pay[-1]["DIRECTION"] == "IN" else 3] += amt * fx
            if late or st in ("REJECTED", "RETURNED") or r.random() < 0.03:
                nx += 1
                et = "MISSED_CUTOFF" if late else g.pick(EXC[1:])
                es = g.pick(["OPEN", "IN_REPAIR", "RESOLVED", "WRITTEN_OFF"], [30, 25, 40, 5])
                exc.append({"EXCEPTION_ID": f"PEX-{nx:06d}", "PAYMENT_ID": pid, "EXCEPTION_TYPE": et, "RAISED_AT": f"{d.isoformat()}T{min(23, hh + 1):02d}:{mm:02d}:00Z", "STATUS": es,
                            "OWNER_ID": f"PAY-OPS-{r.randint(1, 8):02d}", "AGE_HOURS": r.randint(1, 96), "RESOLUTION": "Repaired and resent (synthetic)" if es == "RESOLVED" else None})
            if fscore > 85:
                nf += 1
                flg.append({"FLAG_ID": f"PFF-{nf:06d}", "PAYMENT_ID": pid, "FLAG_SOURCE": g.pick(["fraud-engine-a", "fraud-engine-b"]), "SCORE": fscore, "REASON": g.pick(["NEW_BENEFICIARY", "UNUSUAL_AMOUNT", "UNUSUAL_COUNTRY", "VELOCITY"]),
                            "DISPOSITION": g.pick(["RELEASED", "HELD", "REJECTED", "UNDER_REVIEW"], [40, 20, 10, 30]), "FRAUD_ALERT_REF": f"FAL-{r.randint(1, 500):06d}" if r.random() < 0.3 else None})
        g.write("payment", d, pay)
        g.write("payment-exception", d, exc)
        g.write("payment-fraud-flag", d, flg)
        g.write("payment-flow", d, [{"FLOW_ID": f"PFL-{rail}-{ccy}-{d:%Y%m%d}", "FLOW_DATE": d.isoformat(), "RAIL": rail, "CURRENCY": ccy, "PAYMENT_COUNT": v[0], "VALUE_USD": round(v[1], 2), "REJECT_COUNT": v[2], "RETURN_COUNT": v[3],
                                    "STP_RATE_PCT": round(max(0.0, 100 - (v[2] + v[3]) * 100 / max(1, v[0]) - r.uniform(0, 3)), 2)} for (rail, ccy), v in sorted(flows.items())])
        g.write("payment-settlement", d, [{"SETTLEMENT_ID": f"PST-{cid[4:]}-{d:%Y%m%d}", "SETTLEMENT_DATE": d.isoformat(), "CUTOFF_ID": cid, "SYSTEM": v[0], "CURRENCY": v[1], "GROSS_IN_USD": round(v[2], 2),
                                          "GROSS_OUT_USD": round(v[3], 2), "NET_USD": round(v[2] - v[3], 2), "STATUS": "SETTLED" if d < g.end else "PENDING"} for cid, v in sorted(sett.items())])
    return g.count


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", default=os.environ.get("DRISHTI_PAYMENTS_OUT", str(MODULE / "data" / "testdata")))
    ap.add_argument("--end", default="2026-12-06")
    ap.add_argument("--days", type=int, default=14)
    ap.add_argument("--seed", type=int, default=20261206)
    a = ap.parse_args()
    for k, n in generate(Path(a.out), a.end, a.days, a.seed).items():
        print(f"{k}: {n} rows")


if __name__ == "__main__":
    main()
