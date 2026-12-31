# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""Writes the module's synthetic test data, seeded (default seed 13): 300 counterparties (about 45 groups of connected counterparties, the rest
alone) with about 2,400 exposures of every type, Tier 1 capital, for two quarter ends (at a release cut: the last 10 business days and the two latest quarter ends, tools/sample_dates.py), and the ``large-exposures`` kind computed from them by the
module's own engine code. The same seed gives the same bytes. The names and figures are invented; nothing here is a bank's position.

On 2026-09-30: Maple Group (12 members) is 27.4 % of Tier 1 after mitigation, over its 25 % limit; Northbank AG, a G-SIB, is 18.9 % against
its tighter 20 % limit; the Province of Ontario is exempt (B-2 ¶14(f)) at 16.2 %; Atlas Energy (3 members) is 12.7 %; Pacific Rail Fund is
10.3 %. Harbour Logistics is large before mitigation only. A derivative's EAD is the SA-CCR sample's for its netting set (2026-12-18) when that
module's data is beside this one, so the figures are the same whether or not the SA-CCR module is installed.

    python modules/large_exposures_py/tools/generate_data.py [--seed 13] [--cut 2027-01-05]
"""
from __future__ import annotations

import argparse
import gzip
import json
import random
import shutil
import sys
from pathlib import Path

MODULE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(MODULE / "python"))
from large_exposures import engines, maths, report  # noqa: E402
from large_exposures.params import Rules  # noqa: E402
from large_exposures.records import counterparty_of, exposure_of  # noqa: E402
from large_exposures.schema import OUTPUTS  # noqa: E402
sys.path.insert(0, str(MODULE.parents[1] / "tools"))
import sample_dates  # noqa: E402

DOMAIN = "large_exposures_py"
DAYS = {"2026-06-30": (9_620_000_000.0, 0.93), "2026-09-30": (9_850_000_000.0, 1.0)}
SACCR = MODULE.parent / "sa_ccr_py" / "data" / "testdata" / "sa_ccr_py" / "saccr-ead"          # its newest date's figures are read
SOURCE = "large_exposures_py synthetic sample (seed {seed})"
CCF = ["COMMITMENT", "COMMITMENT", "COMMITMENT_UCC", "TRADE_LC", "TRANSACTION_CONTINGENT", "DIRECT_CREDIT_SUBSTITUTE", "NIF_RUF", "FORWARD_PURCHASE"]
WORDS = ["Aspen", "Birch", "Cedar", "Dogwood", "Elm", "Fir", "Ginkgo", "Hazel", "Iris", "Juniper", "Kestrel", "Larch", "Magnolia", "Nettle", "Oak",
         "Pine", "Quill", "Rowan", "Spruce", "Tamarack", "Umber", "Vale", "Willow", "Yarrow", "Zephyr", "Arbor", "Beacon", "Coast", "Delta", "Ember",
         "Fjord", "Granite", "Harbour", "Inlet", "Jasper", "Keel", "Lumen", "Meridian", "North", "Orchard", "Prairie", "Quarry", "Ridge", "Summit",
         "Tundra", "Upland", "Vista", "Wharf"]
TRADES = ["Holdings", "Logistics", "Foods", "Energy", "Metals", "Realty", "Capital", "Systems", "Health", "Telecom", "Retail", "Shipping", "Mining",
          "Forest Products", "Utilities", "Media", "Chemicals", "Airlines", "Insurance", "Pharma"]
NAICS = {"Holdings": "551112", "Logistics": "488510", "Foods": "311999", "Energy": "211120", "Metals": "331110", "Realty": "531120", "Capital": "523910",
         "Systems": "541512", "Health": "622110", "Telecom": "517111", "Retail": "455110", "Shipping": "483111", "Mining": "212210",
         "Forest Products": "321113", "Utilities": "221122", "Media": "516120", "Chemicals": "325199", "Airlines": "481111", "Insurance": "524126",
         "Pharma": "325412", "Rail": "482111", "Bank": "522110", "Government": "921130", "Fund": "525990", "Clearing": "522320"}


def write_jsonl(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with gzip.GzipFile(path, "wb", mtime=0) as g:
        for r in rows:
            g.write((json.dumps(r, ensure_ascii=False, separators=(",", ":")) + "\n").encode("utf-8"))


def lei(rnd: random.Random, stem: str) -> str:
    body = "".join(ch for ch in stem.upper() if ch.isalnum())[:8].ljust(8, "X")
    return f"5493{body}{rnd.randrange(10**8):08d}"


def saccr_sets() -> dict[str, list[tuple[str, float]]]:
    """The SA-CCR sample's netting sets by counterparty, with their EAD of its newest date (empty when that module's data is not beside this one)."""
    out: dict[str, list] = {}
    files = sorted(SACCR.glob("saccr-ead.*.jsonl.gz"))
    if files:
        with gzip.open(files[-1], "rt", encoding="utf-8") as f:
            for line in f:
                r = json.loads(line)
                if r.get("LEVEL") == "NETTING_SET":
                    out.setdefault(r["COUNTERPARTY_ID"], []).append((r["NETTING_SET_ID"], round(float(r["EAD"]), 2)))
    return out


def counterparties(rnd: random.Random) -> list[dict]:
    """The 300 counterparties: the designed ones first (CP-001 to CP-012 Maple, CP-201 to CP-212), then the rest in random groups or alone."""
    cps: dict[str, dict] = {}

    def add(i, name, kind, **v):
        cid = f"CP-{i:03d}"
        cps[cid] = {"COUNTERPARTY_ID": cid, "NAME": name, "LEI": lei(rnd, name) if rnd.random() < 0.85 else None, "SIB_STATUS": "NONE", "COUNTRY": "CA",
                    "INDUSTRY_SYSTEM": "NAICS 2022", "INDUSTRY_CODE": NAICS.get(kind, "551112"), **v}
    add(1, "Maple Group Holdings Inc.", "Holdings")
    add(2, "Maple Rail Ltd", "Rail", PARENT_ID="CP-001", VOTING_SHARE=0.82)
    add(3, "Maple Energy LP", "Energy", PARENT_ID="CP-001", REVENUE_SHARE=0.64)
    for i, (w, v) in enumerate(zip(["Logistics", "Realty", "Foods", "Metals", "Capital", "Systems", "Shipping"], [1.0, 0.75, 0.6, 0.9, 1.0, 0.55, 0.7]), 4):
        add(i, f"Maple {w} Inc.", w, PARENT_ID="CP-001", VOTING_SHARE=v)
    add(11, "Maple Forest Products Ltd", "Forest Products", PARENT_ID="CP-001", REVENUE_SHARE=0.52)
    add(12, "Maple Packaging Co.", "Retail", PARENT_ID="CP-001", DEPENDENCE_INDICATOR="69C",
        CONNECTION_NOTE="sells most of its output to Maple Foods; no ready buyer")
    rest = [i for i in range(13, 301) if not 201 <= i <= 212]
    add(201, "Northbank AG", "Bank", SIB_STATUS="GSIB", COUNTRY="DE")
    add(202, "Province of Ontario", "Government", EXEMPT_CODE="14F", INDUSTRY_CODE="921130")
    add(203, "Atlas Energy Corp", "Energy")
    add(204, "Atlas Pipelines Inc.", "Energy", PARENT_ID="CP-203", VOTING_SHARE=0.67)
    add(205, "Atlas Midstream LP", "Energy", PARENT_ID="CP-203", DEPENDENCE_INDICATOR="69C")
    add(206, "Pacific Rail Fund", "Fund")
    add(207, "Government of Canada", "Government", EXEMPT_CODE="14B")
    add(208, "Cedar Bank of Canada", "Bank", SIB_STATUS="DSIB")
    add(209, "Harbour Logistics Ltd", "Logistics")
    add(210, "Juniper Retail Inc.", "Retail", PARENT_ID="CP-203", VOTING_SHARE=0.30,
        CONNECTION_NOTE="Atlas holds a minority stake; no control or dependence")
    add(211, "Provincial Hydro Corp", "Utilities", PARENT_ID="CP-202", VOTING_SHARE=1.0)
    add(212, "Northern Clearing House", "Clearing")
    rnd.shuffle(rest)
    k = 0
    while k < len(rest):
        size = rnd.choice([1, 1, 1, 1, 2, 3, 4, 5, 6]) if k < 200 else 1
        members = sorted(rest[k:k + size])
        k += size
        word = WORDS[members[0] % len(WORDS)]
        for j, i in enumerate(members):
            trade = rnd.choice(TRADES)
            name = f"{word} {trade} {'Group' if j == 0 and size > 1 else 'Ltd'} {i:03d}"
            if j == 0 or size == 1:
                add(i, name, trade, SIB_STATUS="DSIB" if rnd.random() < 0.01 else "NONE")
            else:
                test = rnd.random()
                link = ({"VOTING_SHARE": round(rnd.uniform(0.51, 1.0), 2)} if test < 0.55 else {"REVENUE_SHARE": round(rnd.uniform(0.5, 0.9), 2)}
                        if test < 0.8 else {"CONTROL_INDICATOR": rnd.choice(["66B", "66C", "66E", "66F"])} if test < 0.92
                        else {"DEPENDENCE_INDICATOR": rnd.choice(["69B", "69D", "69G"])})
                add(i, name, trade, PARENT_ID=f"CP-{members[0]:03d}", **link)
    return [cps[c] for c in sorted(cps)]


#: the designed entities' targets after mitigation on 2026-09-30, as a fraction of Tier 1, split over their members
TARGETS = {"CP-001": 1_210_500_000.0, "CP-002": 644_200_000.0, "CP-003": 402_800_000.0, "CP-201": 1_861_650_000.0, "CP-202": 1_595_700_000.0,
           "CP-203": 700_000_000.0, "CP-204": 380_950_000.0, "CP-205": 170_000_000.0, "CP-206": 1_014_550_000.0, "CP-207": 450_000_000.0,
           "CP-208": 350_000_000.0, "CP-209": 640_250_000.0, "CP-210": 150_000_000.0, "CP-211": 210_000_000.0, "CP-212": 95_000_000.0}
MAPLE_REST = 441_400_000.0                                   # CP-004 to CP-012 together


def exposures(rnd: random.Random, cps: list[dict], day: str, tier1: float, scale: float, sets: dict) -> list[dict]:
    rules = Rules.load()
    ids = {c["COUNTERPARTY_ID"]: c for c in cps}
    targets = dict(TARGETS)
    weights = [rnd.uniform(0.5, 1.5) for _ in range(9)]
    for i, w in zip(range(4, 13), weights):                  # at least the member's derivatives and a loan; what is over comes off the parent's
        cid = f"CP-{i:03d}"
        targets[cid] = max(MAPLE_REST * w / sum(weights), sum(e for _, e in sets.get(cid, [])) + 5_000_000.0)
    targets["CP-001"] -= sum(targets[f"CP-{i:03d}"] for i in range(4, 13)) - MAPLE_REST
    rows: list[dict] = []

    def row(cid, etype, **v):
        r = {"EXPOSURE_ID": None, "COUNTERPARTY_ID": cid, "EXPOSURE_TYPE": etype, "BOOK": "TRADING" if etype == "TRADING" else "BANKING", **v}
        rows.append(r)
        return r

    def after(r) -> float:
        cpd = {c: counterparty_of(ids[c]) for c in {r["COUNTERPARTY_ID"], r.get("CRM_PROVIDER_ID")} if c}
        return maths.measure(exposure_of(r), cpd, rules).after

    for c in cps:
        cid = c["COUNTERPARTY_ID"]
        mine = []
        for ns, ead in sets.get(cid, []):
            mine.append(row(cid, "DERIVATIVE", NETTING_SET_ID=ns, EAD_SUPPLIED=ead))
        if cid in targets:                                                         # a designed counterparty: rows, then one that balances
            t = targets[cid] * (0.86 if cid <= "CP-003" and scale < 1 else 1.0 if cid <= "CP-012" else scale)
            if cid == "CP-002":
                mine.append(row(cid, "ON_BALANCE", AMOUNT=round(t * 0.5, 2), RESIDUAL_YEARS=4.0, CRM_TYPE="GUARANTEE", CRM_AMOUNT=120_000_000.0 * scale,
                                CRM_PROVIDER_ID="CP-201", CRM_ORIGINAL_YEARS=5.0, CRM_RESIDUAL_YEARS=4.0))
            if cid in ("CP-001", "CP-003", "CP-204"):
                mine.append(row(cid, "SFT", AMOUNT=round(t * 0.35, 2), CRM_TYPE="FINANCIAL_COLLATERAL", CRM_AMOUNT=round(t * 0.3, 2)))
                mine.append(row(cid, "OFF_BALANCE", AMOUNT=round(t * 0.4, 2), CCF_CATEGORY="COMMITMENT"))
            if cid == "CP-001":
                mine.append(row(cid, "ON_BALANCE", AMOUNT=round(t * 0.5, 2), RESIDUAL_YEARS=3.25, CRM_TYPE="FINANCIAL_COLLATERAL",
                                CRM_AMOUNT=round(t * 0.3, 2), CRM_PROVIDER_ID="CP-207", CRM_ORIGINAL_YEARS=2.0, CRM_RESIDUAL_YEARS=1.25))
            if cid == "CP-209":
                mine.append(row(cid, "SFT", AMOUNT=round(t * 1.6, 2), CRM_TYPE="FINANCIAL_COLLATERAL", CRM_AMOUNT=round(t * 0.9, 2)))
            if cid == "CP-201":
                t -= 120_000_000.0 * scale                                            # what Maple Rail's guarantee adds to it
                mine.append(row(cid, "TRADING", AMOUNT=round(t * 0.15, 2)))
            if cid == "CP-212":
                mine.append(row(cid, "CCP_CLEARING", AMOUNT=round(t * 2.0, 2), EXEMPT_CODE="14K"))
            if cid == "CP-206":
                mine.append(row(cid, "STRUCTURE", AMOUNT=round(t * 0.4, 2)))
            done = sum(after(r) for r in mine if not (r.get("EXEMPT_CODE") and not ids[cid].get("EXEMPT_CODE")))
            bal = t - done
            if bal < 0:
                raise SystemExit(f"{cid}: the designed rows already exceed its target by {-bal:,.0f}")
            row(cid, "ON_BALANCE", AMOUNT=round(bal, 2))
            continue
        base = rnd.lognormvariate(-6.2, 0.9) * tier1 * scale
        base = min(base, 0.022 * tier1)
        for _ in range(rnd.randint(4, 11)):
            etype = rnd.choices(["ON_BALANCE", "OFF_BALANCE", "SFT", "TRADING", "STRUCTURE"], [50, 25, 10, 10, 3])[0]
            amount = round(base * rnd.uniform(0.05, 0.4), 2)
            extra = {}
            if etype == "OFF_BALANCE":
                extra["CCF_CATEGORY"] = rnd.choice(CCF)
            if etype in ("ON_BALANCE", "SFT") and rnd.random() < 0.35:
                kind = "FINANCIAL_COLLATERAL" if etype == "SFT" else rnd.choice(["FINANCIAL_COLLATERAL", "GUARANTEE", "CREDIT_DERIVATIVE", "NETTING"])
                extra.update(CRM_TYPE=kind, CRM_AMOUNT=round(amount * rnd.uniform(0.2, 0.9), 2))
                if kind in ("GUARANTEE", "CREDIT_DERIVATIVE"):
                    extra["CRM_PROVIDER_ID"] = rnd.choice(["CP-208", "CP-207"])
                if rnd.random() < 0.25:
                    res = round(rnd.uniform(1, 7), 2)
                    extra.update(RESIDUAL_YEARS=res, CRM_ORIGINAL_YEARS=round(rnd.uniform(0.5, 5), 2), CRM_RESIDUAL_YEARS=round(rnd.uniform(0.1, res), 2))
                if rnd.random() < 0.03:
                    extra["CRM_ELIGIBLE"] = False
            row(cid, etype, AMOUNT=amount, **extra)
    d = day.replace("-", "")
    for n, r in enumerate(rows, 1):
        r["EXPOSURE_ID"] = f"LEE-{d}-{n:05d}"
    return rows


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--seed", type=int, default=13)
    ap.add_argument("--cut", help="the release date: the last 10 business days ending at it and the two latest quarter ends (also DRISHTI_CUT_DATE)")
    a = ap.parse_args(argv)
    cut = sample_dates.cut_date(a.cut)
    days = {d: d for d in DAYS}                                        # date to label (tools/sample_dates.py)
    if cut:
        older, newer = DAYS
        quarters = sample_dates.quarter_ends(cut)
        days = {d: newer for d in sample_dates.business_days(cut)}     # every day of the window holds the current book
        days.update({quarters[0]: older, quarters[1]: newer})
    out = MODULE / "data" / "testdata" / DOMAIN
    shutil.rmtree(out, ignore_errors=True)
    src = SOURCE.format(seed=a.seed)
    rnd = random.Random(a.seed)
    cps = counterparties(rnd)
    sets = saccr_sets()
    rules = Rules.load()
    for day, label in sorted(days.items()):
        tier1, scale = DAYS[label]
        stamp = {"business_date": day, "source": src}
        cp_rows = [{**{k: v for k, v in c.items() if v is not None}, **stamp} for c in cps]
        x_rows = [{**{k: v for k, v in x.items() if v is not None}, **stamp, "REPORTING_CCY": "CAD"}
                  for x in exposures(random.Random(f"{a.seed}-{label}"), cps, day, tier1, scale, sets)]
        cap = [{"CAPITAL_ID": "T1-BANK", "TIER1": tier1, "INSTITUTION_TYPE": "DSIB", "ENTITY_NAME": "Drishti Bank", "REPORTING_CCY": "CAD", **stamp}]
        for kind, rows in (("le-counterparties", cp_rows), ("le-exposures", x_rows), ("le-capital", cap)):
            write_jsonl(out / kind / f"{kind}.{day}.jsonl.gz", rows)
        c, p, xs = engines.book_of(cp_rows, x_rows, cap, day)
        run = maths.run(c, p, xs, rules)
        write_jsonl(out / "large-exposures" / f"large-exposures.{day}.jsonl.gz",
                    report.kind_rows(run, day, rules, f"{engines.SOURCE} from {src}", OUTPUTS["large-exposures"]))
        print(f"{day}: {len(cp_rows)} counterparties, {len(x_rows)} exposures; {run.large_count} at or above 10 %, {run.breaches} breach(es)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
