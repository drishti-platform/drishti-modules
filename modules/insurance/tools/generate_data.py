# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""insurance synthetic data generator

Seeded and deterministic: the same --seed and --start give the same files. Writes JSONL only
(one gzip file per kind and business date) into <out>/<domain>/<kind>/<kind>.<YYYY-MM-DD>.jsonl.gz, never more than
MAX_ROWS rows per file. Every row is synthetic: invented names and figures, no real person, patient or customer.

    python generate_data.py --out <module>/data/testdata --days 3 --seed 1
"""
import argparse, datetime as dt, gzip, json, os, random

DOMAIN = "insurance"
MAX_ROWS = 10000
SOURCE = "synthetic"


def write(out, kind, date, rows):
    if len(rows) > MAX_ROWS:
        raise SystemExit("%s %s: %d rows is above the %d-row cap for committed data" % (kind, date, len(rows), MAX_ROWS))
    d = os.path.join(out, DOMAIN, kind)
    os.makedirs(d, exist_ok=True)
    loaded = dt.datetime.combine(date, dt.time(6, 0)).isoformat() + "Z"
    with gzip.open(os.path.join(d, kind + "." + date.isoformat() + ".jsonl.gz"), "wt", encoding="utf-8", newline="\n") as f:
        for r in rows:
            r = dict(r, business_date=date.isoformat(), source=SOURCE, loaded_at=loaded)
            f.write(json.dumps(r, separators=(",", ":"), sort_keys=False) + "\n")
    return len(rows)


LINES = ["PROPERTY", "MOTOR", "LIABILITY", "MARINE", "HEALTH"]
PLACES = [("US", "US-NY"), ("US", "US-CA"), ("CA", "CA-ON"), ("GB", None), ("DE", None), ("FR", None)]
FIRST = ["Alex", "Sam", "Jordan", "Casey", "Riley", "Taylor", "Morgan", "Avery"]
LAST = ["Example", "Sample", "Testcase", "Fictional", "Placeholder", "Demoson"]


def quarter(d):
    return "%dQ%d" % (d.year, (d.month - 1) // 3 + 1)


def qindex(d):
    return d.year * 4 + (d.month - 1) // 3


def build(rnd, start, npol, ncl):
    pol, exp, cl, mv, tr = [], [], [], [], []
    for i in range(npol):
        no = "P%07d" % (1000000 + i)
        c, a1 = rnd.choice(PLACES)
        lob = rnd.choice(LINES)
        inc = dt.date(2023, 1, 1) + dt.timedelta(days=rnd.randrange(0, 1400))
        prem = round(rnd.uniform(300, 20000), 2)
        pol.append({"POLICY_ID": "INS-P-" + no, "POLICY_NO": no, "INSURED_NAME": "%s %s (synthetic)" % (rnd.choice(FIRST), rnd.choice(LAST)), "LINE_OF_BUSINESS": lob,
                    "BUSINESS_UNIT": "BU-" + lob[:3], "INCEPTION_DATE": inc.isoformat(), "EXPIRY_DATE": (inc + dt.timedelta(days=365)).isoformat(), "CURRENCY_CODE": "USD",
                    "GROSS_PREMIUM": prem, "SUM_INSURED": round(prem * rnd.uniform(40, 300), 0), "COUNTRY_ISO2": c, "ADMIN1_ISO": a1, "STATUS": "IN_FORCE"})
        exp.append({"EXPOSURE_ID": "INS-X-%s-01" % no, "POLICY_NO": no, "EXPOSURE_TYPE": {"PROPERTY": "BUILDING", "MOTOR": "VEHICLE", "MARINE": "VESSEL", "HEALTH": "PERSON_GROUP"}.get(lob, "LIABILITY"),
                    "DESCRIPTION": "synthetic risk", "INSURED_VALUE": pol[-1]["SUM_INSURED"], "DEDUCTIBLE": rnd.choice([250, 500, 1000, 5000]), "COUNTRY_ISO2": c, "ADMIN1_ISO": a1,
                    "POSTAL_ID": None, "LAT": None, "LON": None})
    treaties = [{"TREATY_ID": "INS-T-T%02d" % (i + 1), "NAME": "Synthetic treaty %d" % (i + 1), "TREATY_TYPE": rnd.choice(["QUOTA_SHARE", "SURPLUS", "EXCESS_OF_LOSS", "STOP_LOSS"]),
                 "REINSURER": "Fictional Re %d" % (i % 5 + 1), "LINE_OF_BUSINESS": LINES[i % 5], "INCEPTION_DATE": "2024-01-01", "EXPIRY_DATE": "2026-12-31",
                 "SHARE_PCT": rnd.choice([20.0, 30.0, 50.0, None]), "RETENTION": rnd.choice([100000, 250000, 500000]), "LIMIT": rnd.choice([1000000, 5000000]), "CURRENCY_CODE": "USD"} for i in range(20)]
    for i in range(ncl):
        p = rnd.choice(pol)
        no = "C%07d" % (2000000 + i)
        loss = dt.date.fromisoformat(p["INCEPTION_DATE"]) + dt.timedelta(days=rnd.randrange(1, 360))
        loss = min(loss, start - dt.timedelta(days=1))
        rep = min(start + dt.timedelta(days=60), loss + dt.timedelta(days=rnd.randrange(0, 40)))
        tre = [t for t in treaties if t["LINE_OF_BUSINESS"] == p["LINE_OF_BUSINESS"]]
        cl.append({"CLAIM_ID": "INS-C-" + no, "CLAIM_NO": no, "POLICY_NO": p["POLICY_NO"], "EXPOSURE_ID": "INS-X-%s-01" % p["POLICY_NO"], "CLAIMANT_REF": "K%08x" % rnd.getrandbits(32),
                   "LOSS_DATE": loss.isoformat(), "REPORTED_DATE": rep.isoformat(), "CLAIM_CAUSE": rnd.choice(["FIRE", "WATER", "COLLISION", "THEFT", "LIABILITY", "OTHER"]),
                   "STATUS": rnd.choice(["OPEN", "OPEN", "CLOSED"]), "CLOSED_DATE": None, "CAT_EVENT": None})
        total = rnd.uniform(500, 60000)
        n = rnd.randrange(2, 7)
        d = rep
        for j in range(n):
            d = d + dt.timedelta(days=rnd.randrange(5, 120))
            if d >= start + dt.timedelta(days=60):
                break
            typ = rnd.choice(["PAID_INDEMNITY", "PAID_INDEMNITY", "PAID_EXPENSE", "RESERVE_CHANGE"])
            mv.append({"MOVEMENT_ID": "INS-M-%s-%02d" % (no, j + 1), "CLAIM_NO": no, "MOVEMENT_DATE": d.isoformat(), "MOVEMENT_TYPE": typ,
                       "AMOUNT": round(total / n * rnd.uniform(0.5, 1.5) * (1 if typ != "RESERVE_CHANGE" else rnd.choice([-1, 1])), 2), "CURRENCY_CODE": "USD",
                       "TREATY_ID": tre[0]["TREATY_ID"] if tre and rnd.random() < 0.3 else None, "_LOB": p["LINE_OF_BUSINESS"], "_LOSS": loss})
    return pol, exp, cl, mv, treaties


def triangle(mv, upto):
    cells = {}
    for m in mv:
        d = dt.date.fromisoformat(m["MOVEMENT_DATE"])
        if d > upto:
            continue
        dev = qindex(d) - qindex(m["_LOSS"])
        for basis in ("INCURRED",) + (("PAID",) if m["MOVEMENT_TYPE"].startswith("PAID") else ()):
            k = (m["_LOB"], quarter(m["_LOSS"]), dev, basis)
            c = cells.setdefault(k, [0.0, set()])
            c[0] += m["AMOUNT"]; c[1].add(m["CLAIM_NO"])
    rows = []
    for (lob, ap, dev, basis), (amt, cl) in sorted(cells.items()):   # cumulate along development
        pass
    by = {}
    for (lob, ap, dev, basis), (amt, cl) in cells.items():
        by.setdefault((lob, ap, basis), {})[dev] = (amt, len(cl))
    for (lob, ap, basis), devs in sorted(by.items()):
        run = 0.0; cnt = 0
        for dev in range(0, max(devs) + 1):
            a, n = devs.get(dev, (0.0, 0))
            run += a; cnt += n
            rows.append({"CELL_ID": "INS-L-%s-%s-%d-%s" % (lob, ap, dev, basis), "LINE_OF_BUSINESS": lob, "ACCIDENT_PERIOD": ap, "DEVELOPMENT_PERIOD": dev, "BASIS": basis,
                         "AMOUNT": round(run, 2), "CLAIM_COUNT": cnt, "CURRENCY_CODE": "USD"})
    return rows


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--out", required=True); ap.add_argument("--days", type=int, default=3); ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--start", default="2026-12-01"); ap.add_argument("--policies", type=int, default=2000); ap.add_argument("--claims", type=int, default=800)
    a = ap.parse_args()
    rnd = random.Random(a.seed)
    start = dt.date.fromisoformat(a.start)
    pol, exp, cl, mv, tre = build(rnd, start, a.policies, a.claims)
    for k in range(a.days):
        d = start + dt.timedelta(days=k)
        if k % 30 == 0:
            write(a.out, "policy", d, pol); write(a.out, "exposure", d, exp); write(a.out, "claim", d, cl); write(a.out, "treaty", d, tre)
        day_mv = [{kk: v for kk, v in m.items() if not kk.startswith("_")} for m in mv if (m["MOVEMENT_DATE"] == d.isoformat()) or (k == 0 and m["MOVEMENT_DATE"] < d.isoformat())]   # the first file carries the opening history
        write(a.out, "claim-movement", d, day_mv)
        if k % 30 == 0:
            write(a.out, "loss-triangle", d, triangle(mv, d))


if __name__ == "__main__":
    main()
