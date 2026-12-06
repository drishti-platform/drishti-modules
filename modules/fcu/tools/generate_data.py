# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""Seeded generator of the fcu module's synthetic test data (JSONL.gz only; no network, no key).

Investigations, subjects (invented names), links, evidence, tasks, decisions and regulator reports are all made up by a fixed-seed model.
Writes ``<out>/fcu/<kind>/<kind>.<YYYY-MM-DD>.jsonl.gz`` per business date (the date the row was opened, taken or filed); every table stays under 10,000 rows.

    python gen_fcu_sample.py [--out <folder>] [--end YYYY-MM-DD] [--days 14] [--seed 20261206]
"""
from __future__ import annotations

import argparse
import hashlib
import os
import sys
from datetime import timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools"))
from modgen_fin import Gen  # noqa: E402

DOMAIN = "fcu"
MODULE = Path(os.environ.get("DRISHTI_MODULE_DIR", Path(__file__).resolve().parent.parent))
TYPES = ["FRAUD", "MONEY_LAUNDERING", "SANCTIONS_EVASION", "BRIBERY", "INSIDER", "CYBER_ENABLED"]
REGION = ["NA", "EMEA", "APAC", "LATAM"]
JUR = ["US", "CA", "GB", "DE", "SG"]


def ts(d, r):
    return f"{d.isoformat()}T{r.randint(7, 20):02d}:{r.randint(0, 59):02d}:00Z"


def generate(out: Path, end: str = "2026-12-06", days: int = 14, seed: int = 20261206) -> dict:
    g = Gen(DOMAIN, out, seed, end, days)
    r = g.rng
    leads = [f"FCU-INV-{i:02d}" for i in range(1, 7)]
    sup = [f"FCU-SUP-{i:02d}" for i in range(1, 3)]
    bag: dict[str, dict] = {k: {} for k in ("inv", "sub", "lnk", "evi", "tsk", "dec", "rep")}

    def add(kind, d, row):
        bag[kind].setdefault(d, []).append(row)

    ns = nl = ne = nt = nd = nr = 0
    for i in range(1, 19):
        d = r.choice(g.days)
        typ = g.pick(TYPES)
        st = g.pick(["INTAKE", "ACTIVE", "ON_HOLD", "CLOSED"], [10, 55, 10, 25])
        iid = f"FIV-{i:05d}"
        reg = r.choice(REGION)
        add("inv", d, {"INVESTIGATION_ID": iid, "TITLE": f"Synthetic matter {i:03d}", "INVESTIGATION_TYPE": typ, "STATUS": st, "PRIORITY": g.pick(["LOW", "MEDIUM", "HIGH", "URGENT"], [15, 40, 35, 10]),
                       "REGION": reg, "OPENED_ON": d.isoformat(), "LEAD_ID": r.choice(leads), "SOURCE_REF": g.pick([f"ACS-{r.randint(1, 24):06d}", f"FAL-{r.randint(1, 500):06d}", None]),
                       "ESTIMATED_LOSS_USD": g.amt(5000, 4000000) if r.random() < 0.7 else None, "CLOSED_ON": g.end.isoformat() if st == "CLOSED" else None,
                       "OUTCOME": g.pick(["NO_FURTHER_ACTION", "REFERRED_TO_AUTHORITY", "CUSTOMER_EXITED", "CONTROL_IMPROVED"]) if st == "CLOSED" else None})
        subs = []
        for _ in range(r.randint(2, 5)):
            ns += 1
            t = g.pick(["PERSON", "ENTITY", "ACCOUNT", "DEVICE"], [35, 30, 25, 10])
            sid = f"FSB-{ns:06d}"
            subs.append(sid)
            add("sub", d, {"SUBJECT_ID": sid, "INVESTIGATION_ID": iid, "SUBJECT_TYPE": t, "DISPLAY_NAME": g.person() if t == "PERSON" else g.company() if t == "ENTITY" else f"{t.title()} {ns:05d}",
                           "ROLE": g.pick(["SUBJECT", "WITNESS", "VICTIM", "ASSOCIATE"], [45, 15, 15, 25]), "IDENTIFIER_TYPE": {"PERSON": "NATIONAL_ID", "ENTITY": "LEI", "ACCOUNT": "ACCOUNT", "DEVICE": "DEVICE_ID"}[t],
                           "IDENTIFIER_VALUE": hashlib.sha256(f"s{ns}".encode()).hexdigest()[:14], "PARTY_REF": f"PARTY-SYN-{r.randint(1, 60):05d}" if t in ("PERSON", "ENTITY") and r.random() < .5 else None})
        for a, b in zip(subs, subs[1:] + subs[:1]):
            if a != b and r.random() < 0.8:
                nl += 1
                add("lnk", d, {"LINK_ID": f"FLK-{nl:06d}", "INVESTIGATION_ID": iid, "FROM_SUBJECT_ID": a, "TO_SUBJECT_ID": b,
                               "LINK_TYPE": g.pick(["OWNS", "DIRECTOR_OF", "PAID", "SHARES_DEVICE", "SHARES_ADDRESS", "RELATED_TO"]), "STRENGTH": round(r.uniform(0.2, 1.0), 2), "BASIS": "supplied by the analyst"})
        for _ in range(r.randint(1, 4)):
            ne += 1
            ed = min(g.end, d + timedelta(days=r.randint(0, 3)))
            add("evi", ed, {"EVIDENCE_ID": f"FEX-{ne:06d}", "INVESTIGATION_ID": iid, "EVIDENCE_TYPE": g.pick(["DOCUMENT", "STATEMENT", "TRANSACTION_EXTRACT", "SCREENSHOT", "DEVICE_IMAGE"]),
                            "DESCRIPTION": f"Synthetic item {ne}", "COLLECTED_AT": ts(ed, r), "COLLECTED_BY": r.choice(leads), "CUSTODIAN": r.choice(leads),
                            "SHA256": hashlib.sha256(f"e{ne}".encode()).hexdigest(), "STORAGE_REF": f"vault://synthetic/{iid}/{ne}", "STATUS": g.pick(["COLLECTED", "SEALED", "RELEASED"], [30, 60, 10])})
        for _ in range(r.randint(1, 3)):
            nt += 1
            td = min(g.end, d + timedelta(days=r.randint(0, 5)))
            add("tsk", td, {"TASK_ID": f"FTK-{nt:06d}", "INVESTIGATION_ID": iid, "TITLE": g.pick(["Interview subject", "Obtain statements", "Trace funds", "Review device image", "Brief legal"]),
                            "ASSIGNEE_ID": r.choice(leads), "DUE_DATE": (td + timedelta(days=r.randint(3, 20))).isoformat(), "STATUS": g.pick(["TODO", "DOING", "DONE"], [25, 30, 45])})
        pend = False
        for step, dt in enumerate(["ESCALATE", "FILE_REGULATOR_REPORT", "CLOSE"][:r.randint(1, 3)]):
            nd += 1
            dd = min(g.end, d + timedelta(days=step + 1))
            pend = r.random() < 0.25
            add("dec", dd, {"DECISION_ID": f"FDC-{nd:06d}", "INVESTIGATION_ID": iid, "DECISION_TYPE": dt, "MAKER_ID": r.choice(leads), "MADE_AT": ts(dd, r),
                            "CHECKER_ID": None if pend else r.choice(sup), "CHECKED_AT": None if pend else f"{dd.isoformat()}T21:{r.randint(0, 59):02d}:00Z",
                            "DECISION_STATUS": "PENDING_CHECK" if pend else g.pick(["APPROVED", "APPROVED", "REJECTED"]), "RATIONALE": f"Synthetic rationale {nd}"})
            if dt == "FILE_REGULATOR_REPORT":
                nr += 1
                stt = g.pick(["DRAFT", "PENDING_APPROVAL", "FILED", "ACKNOWLEDGED"], [15, 15, 40, 30])
                add("rep", dd, {"REPORT_ID": f"FRG-{nr:06d}", "INVESTIGATION_ID": iid, "REGULATOR": "Synthetic financial intelligence unit", "REPORT_TYPE": g.pick(["SAR", "STR", "FRAUD_NOTICE", "SANCTIONS_BREACH"]),
                                "JURISDICTION": r.choice(JUR), "DUE_DATE": (dd + timedelta(days=30)).isoformat(), "FILED_ON": dd.isoformat() if stt in ("FILED", "ACKNOWLEDGED") else None, "STATUS": stt,
                                "PREPARER_ID": r.choice(leads), "APPROVER_ID": None if stt == "DRAFT" else r.choice(sup), "REGULATOR_REF": f"SYN-REF-{nr:06d}" if stt == "ACKNOWLEDGED" else None})
    for key, kind in (("inv", "fcu-investigation"), ("sub", "fcu-subject"), ("lnk", "fcu-entity-link"), ("evi", "fcu-evidence"), ("tsk", "fcu-task"), ("dec", "fcu-decision"), ("rep", "fcu-regulator-report")):
        for d, rows in sorted(bag[key].items()):
            g.write(kind, d, rows)
    return g.count


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", default=os.environ.get("DRISHTI_FCU_OUT", str(MODULE / "data" / "testdata")))
    ap.add_argument("--end", default="2026-12-06")
    ap.add_argument("--days", type=int, default=14)
    ap.add_argument("--seed", type=int, default=20261206)
    a = ap.parse_args()
    for k, n in generate(Path(a.out), a.end, a.days, a.seed).items():
        print(f"{k}: {n} rows")


if __name__ == "__main__":
    main()
