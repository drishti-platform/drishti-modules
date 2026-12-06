# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""Seeded generator of the compliance-controls module's synthetic test data (JSONL.gz only; no network, no key).

Obligations (invented regulation names), controls, tests, findings, attestations and evidence references are made up by a fixed-seed model. Writes
``<out>/compliance/<kind>/<kind>.<YYYY-MM-DD>.jsonl.gz`` per business date; every table stays under 10,000 rows.

    python gen_compliance_controls_sample.py [--out <folder>] [--end YYYY-MM-DD] [--days 14] [--seed 20261206]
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

DOMAIN = "compliance"
MODULE = Path(os.environ.get("DRISHTI_MODULE_DIR", Path(__file__).resolve().parent.parent))
CATS = ["CONDUCT", "PRIVACY", "FINANCIAL_CRIME", "PRUDENTIAL", "REPORTING"]


def generate(out: Path, end: str = "2026-12-06", days: int = 14, seed: int = 20261206) -> dict:
    g = Gen(DOMAIN, out, seed, end, days)
    r = g.rng
    first, last = g.days[0], g.days[-1]
    owners = [f"CMP-OWN-{i:02d}" for i in range(1, 7)]
    testers = [f"CMP-TST-{i:02d}" for i in range(1, 5)]
    reviewers = [f"CMP-REV-{i:02d}" for i in range(1, 3)]
    obl = [{"OBLIGATION_ID": f"OBG-{i:04d}", "TITLE": f"Synthetic obligation {i:02d}: {g.pick(['record keeping', 'customer due diligence', 'complaints handling', 'data retention', 'regulatory reporting', 'capital reporting'])}",
            "SOURCE_REGULATION": f"Synthetic Act {r.randint(1, 9)}, section {r.randint(1, 60)}", "JURISDICTION": g.pick(["US", "CA", "GB", "EU"]), "CATEGORY": CATS[i % 5], "OWNER_ID": r.choice(owners),
            "EFFECTIVE_DATE": f"{r.randint(2012, 2026)}-{r.randint(1, 12):02d}-01", "STATUS": g.pick(["IN_FORCE", "IN_FORCE", "IN_FORCE", "PENDING"], [1, 1, 1, 1])} for i in range(1, 16)]
    ctl = [{"CONTROL_ID": f"CTL-{i:04d}", "TITLE": f"Synthetic control {i:02d}", "OBLIGATION_ID": obl[(i - 1) % 15]["OBLIGATION_ID"], "CONTROL_TYPE": g.pick(["PREVENTIVE", "DETECTIVE", "CORRECTIVE"], [45, 40, 15]),
            "FREQUENCY": g.pick(["DAILY", "WEEKLY", "MONTHLY", "QUARTERLY", "ANNUAL"], [10, 15, 30, 30, 15]), "OWNER_ID": r.choice(owners), "AUTOMATION": g.pick(["MANUAL", "AUTOMATED", "HYBRID"], [40, 35, 25]),
            "RISK_LEVEL": g.pick(["LOW", "MEDIUM", "HIGH"], [30, 50, 20]), "STATUS": g.pick(["ACTIVE", "ACTIVE", "ACTIVE", "RETIRED"], [1, 1, 1, 1])} for i in range(1, 31)]
    for d in (first, last):
        g.write("cc-obligation", d, obl)
        g.write("cc-control", d, ctl)
    tests, finds, atts, evs = {}, {}, {}, {}
    nt = nf = na = ne = 0
    for c in ctl:
        for _ in range(r.randint(1, 3)):
            nt += 1
            d = r.choice(g.days)
            res = g.pick(["PASS", "PASS_WITH_EXCEPTIONS", "FAIL", "NOT_TESTED"], [65, 15, 12, 8])
            sample = r.choice([10, 25, 40]) if res != "NOT_TESTED" else 0
            exc = 0 if res in ("PASS", "NOT_TESTED") else r.randint(1, 4)
            tid = f"TST-{nt:05d}"
            tester = r.choice(testers)
            tests.setdefault(d, []).append({"TEST_ID": tid, "CONTROL_ID": c["CONTROL_ID"], "TEST_DATE": d.isoformat(), "TESTER_ID": tester, "RESULT": res, "SAMPLE_SIZE": sample, "EXCEPTIONS_FOUND": exc,
                                            "REVIEWER_ID": r.choice(reviewers) if res != "NOT_TESTED" else None})
            if res in ("FAIL", "PASS_WITH_EXCEPTIONS") and r.random() < 0.8:
                nf += 1
                st = g.pick(["OPEN", "REMEDIATING", "CLOSED", "RISK_ACCEPTED"], [35, 30, 25, 10])
                finds.setdefault(d, []).append({"FINDING_ID": f"FND-{nf:05d}", "CONTROL_ID": c["CONTROL_ID"], "TEST_ID": tid, "RAISED_ON": d.isoformat(), "SEVERITY": "HIGH" if res == "FAIL" else g.pick(["LOW", "MEDIUM"]),
                                                "STATUS": st, "OWNER_ID": c["OWNER_ID"], "DUE_DATE": (d + timedelta(days=r.choice([30, 60, 90]))).isoformat(), "CLOSED_ON": last.isoformat() if st == "CLOSED" else None,
                                                "DESCRIPTION": f"Synthetic finding {nf:05d}"})
            if r.random() < 0.7:
                ne += 1
                evs.setdefault(d, []).append({"EVIDENCE_ID": f"EVD-{ne:05d}", "CONTROL_ID": c["CONTROL_ID"], "TEST_ID": tid, "EVIDENCE_TYPE": g.pick(["REPORT", "SCREENSHOT", "LOG_EXTRACT", "SIGNED_FORM"]),
                                              "STORAGE_REF": f"vault://synthetic/{tid}/{ne}", "SHA256": hashlib.sha256(f"c{ne}".encode()).hexdigest(), "COLLECTED_ON": d.isoformat()})
        if r.random() < 0.8:
            na += 1
            d = r.choice(g.days)
            atts.setdefault(d, []).append({"ATTESTATION_ID": f"ATT-{na:05d}", "CONTROL_ID": c["CONTROL_ID"], "ATTESTER_ID": c["OWNER_ID"], "PERIOD": "2026-Q4", "ATTESTED_ON": d.isoformat(),
                                           "STATEMENT": g.pick(["EFFECTIVE", "EFFECTIVE_WITH_EXCEPTIONS", "NOT_EFFECTIVE"], [75, 17, 8]), "STATUS": g.pick(["SUBMITTED", "ACCEPTED", "REJECTED"], [30, 62, 8]),
                                           "ACCEPTED_BY": f"CMP-REV-{r.randint(1, 2):02d}"})
    for kind, bag in (("cc-test", tests), ("cc-finding", finds), ("cc-attestation", atts), ("cc-evidence", evs)):
        for d, rows in sorted(bag.items()):
            g.write(kind, d, rows)
    return g.count


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", default=os.environ.get("DRISHTI_COMPLIANCE_OUT", str(MODULE / "data" / "testdata")))
    ap.add_argument("--end", default="2026-12-06")
    ap.add_argument("--days", type=int, default=14)
    ap.add_argument("--seed", type=int, default=20261206)
    a = ap.parse_args()
    for k, n in generate(Path(a.out), a.end, a.days, a.seed).items():
        print(f"{k}: {n} rows")


if __name__ == "__main__":
    main()
