# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""Seeded generator of the asset-management module's synthetic test data (JSONL.gz only; no network, no key).

Funds, benchmarks, holdings, constituents, exposures, NAVs and performance figures are invented by a fixed-seed model; securities carry synthetic
identifiers and invented names. The NAVs and returns are made-up values standing in for what a fund-accounting and performance system would supply.
Writes ``<out>/assets/<kind>/<kind>.<YYYY-MM-DD>.jsonl.gz`` per business date; every table stays under 10,000 rows.

    python gen_asset_management_sample.py [--out <folder>] [--end YYYY-MM-DD] [--days 14] [--seed 20261206]
"""
from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools"))
from modgen_fin import Gen, FIRST, CORP  # noqa: E402

DOMAIN = "assets"
MODULE = Path(os.environ.get("DRISHTI_MODULE_DIR", Path(__file__).resolve().parent.parent))
SECTORS = ["TECHNOLOGY", "FINANCIALS", "HEALTHCARE", "ENERGY", "INDUSTRIALS", "CONSUMER", "UTILITIES", "MATERIALS", "GOVERNMENT"]
COUNTRIES = ["US", "CA", "GB", "DE", "FR", "JP", "CH", "AU"]
PERIODS = ["MTD", "QTD", "YTD", "1Y"]


def weights(r, n):
    w = [r.uniform(0.2, 1.0) for _ in range(n)]
    s = sum(w)
    out = [round(x * 100 / s, 4) for x in w]
    out[-1] = round(out[-1] + 100 - sum(out), 4)
    return out


def generate(out: Path, end: str = "2026-12-06", days: int = 14, seed: int = 20261206) -> dict:
    g = Gen(DOMAIN, out, seed, end, days)
    r = g.rng
    first, last = g.bdays()[0], g.bdays()[-1]
    bms = [{"BENCHMARK_ID": f"ABM-{i:03d}", "NAME": n, "PROVIDER": "Synthetic Index Provider", "ASSET_CLASS": a, "CURRENCY": c}
           for i, (n, a, c) in enumerate([("Synthetic World Equity Index", "EQUITY", "USD"), ("Synthetic Aggregate Bond Index", "FIXED_INCOME", "USD"), ("Synthetic Europe Equity Index", "EQUITY", "EUR"), ("Synthetic Cash Index", "MONEY_MARKET", "USD")], 1)]
    bm_for = {"EQUITY": ["ABM-001", "ABM-003"], "FIXED_INCOME": ["ABM-002"], "MULTI_ASSET": ["ABM-001"], "MONEY_MARKET": ["ABM-004"]}
    funds = []
    for i in range(1, 7):
        st = ["EQUITY", "EQUITY", "FIXED_INCOME", "MULTI_ASSET", "MONEY_MARKET", "FIXED_INCOME"][i - 1]
        funds.append({"FUND_ID": f"AFD-{i:04d}", "NAME": f"Synthetic {st.replace('_', ' ').title()} Fund {i}", "STRATEGY": st, "BASE_CURRENCY": "EUR" if i == 3 else "USD", "DOMICILE": g.pick(["IE", "LU", "US", "CA"]),
                      "INCEPTION_DATE": f"{r.randint(2008, 2022)}-{r.randint(1, 12):02d}-01", "BENCHMARK_ID": r.choice(bm_for[st]), "MANAGER_ID": f"AM-PM-{r.randint(1, 4):02d}", "STATUS": "OPEN"})
    secs = [{"id": f"SYN{r.randint(10**8, 10**9 - 1)}", "name": f"{r.choice(FIRST)} {r.choice(CORP)}", "sector": r.choice(SECTORS), "country": r.choice(COUNTRIES)} for _ in range(60)]
    for d in (first, last):
        g.write("am-benchmark", d, bms)
        g.write("am-fund", d, funds)
    hold, cons, expo, lt, perf = {}, {}, {}, {}, {}
    nh = nc = ne = np_ = nl = 0
    for d in (first, last):
        for f in funds:
            picks = r.sample(secs, 25)
            ws = weights(r, len(picks))
            mv = g.amt(200, 5000) * 1_000_000
            agg = {"SECTOR": {}, "COUNTRY": {}}
            for s, w in zip(picks, ws):
                nh += 1
                hold.setdefault(d, []).append({"HOLDING_ID": f"AHD-{nh:06d}", "FUND_ID": f["FUND_ID"], "AS_OF_DATE": d.isoformat(), "SECURITY_ID": s["id"], "SECURITY_NAME": s["name"],
                                               "ASSET_CLASS": "EQUITY" if f["STRATEGY"] == "EQUITY" else "BOND" if f["STRATEGY"] == "FIXED_INCOME" else g.pick(["EQUITY", "BOND"]), "SECTOR": s["sector"],
                                               "COUNTRY_ISO2": s["country"], "CURRENCY": f["BASE_CURRENCY"], "MARKET_VALUE": round(mv * w / 100, 2), "WEIGHT_PCT": w})
                agg["SECTOR"][s["sector"]] = agg["SECTOR"].get(s["sector"], 0) + w
                agg["COUNTRY"][s["country"]] = agg["COUNTRY"].get(s["country"], 0) + w
            for dim, bk in agg.items():
                for b, w in bk.items():
                    ne += 1
                    expo.setdefault(d, []).append({"EXPOSURE_ID": f"AEX-{ne:06d}", "FUND_ID": f["FUND_ID"], "AS_OF_DATE": d.isoformat(), "DIMENSION": dim, "BUCKET": b, "WEIGHT_PCT": round(w, 4), "VALUE": round(mv * w / 100, 2)})
            for p in PERIODS:
                np_ += 1
                fr = round(r.uniform(-4, 14), 2)
                br = round(fr - r.uniform(-2, 2), 2)
                perf.setdefault(d, []).append({"PERFORMANCE_ID": f"APF-{np_:06d}", "FUND_ID": f["FUND_ID"], "AS_OF_DATE": d.isoformat(), "PERIOD": p, "FUND_RETURN_PCT": fr, "BENCHMARK_RETURN_PCT": br,
                                               "ACTIVE_RETURN_PCT": round(fr - br, 2), "SOURCE_SYSTEM": "performance-system"})
        for b in bms:
            picks = r.sample(secs, 30)
            for s, w in zip(picks, weights(r, 30)):
                nc += 1
                cons.setdefault(d, []).append({"CONSTITUENT_ID": f"ABC-{nc:06d}", "BENCHMARK_ID": b["BENCHMARK_ID"], "AS_OF_DATE": d.isoformat(), "SECURITY_ID": s["id"], "WEIGHT_PCT": w})
        for i in (4,):
            for sub in (1, 3):
                nl += 1
                lt.setdefault(d, []).append({"LOOKTHROUGH_ID": f"ALT-{nl:05d}", "FUND_ID": funds[i - 1]["FUND_ID"], "AS_OF_DATE": d.isoformat(), "UNDERLYING_FUND_ID": funds[sub - 1]["FUND_ID"], "WEIGHT_PCT": round(r.uniform(20, 45), 2)})
    nav = 0
    base = {f["FUND_ID"]: (g.amt(200, 5000) * 1_000_000, g.amt(8, 80)) for f in funds}
    for d in g.bdays():
        rows = []
        for f in funds:
            v, u = base[f["FUND_ID"]]
            v = v * (1 + r.uniform(-0.006, 0.007))
            base[f["FUND_ID"]] = (v, u)
            nav += 1
            units = round(v / u, 4)
            rows.append({"NAV_ID": f"ANV-{f['FUND_ID'][4:]}-{d:%Y%m%d}", "FUND_ID": f["FUND_ID"], "AS_OF_DATE": d.isoformat(), "NAV_TOTAL": round(v, 2), "UNITS": units, "NAV_PER_UNIT": round(v / units, 4), "CURRENCY": f["BASE_CURRENCY"]})
        g.write("am-nav", d, rows)
    for kind, bag in (("am-holding", hold), ("am-benchmark-constituent", cons), ("am-exposure", expo), ("am-lookthrough", lt), ("am-performance", perf)):
        for d, rows in sorted(bag.items()):
            g.write(kind, d, rows)
    return g.count


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", default=os.environ.get("DRISHTI_ASSETS_OUT", str(MODULE / "data" / "testdata")))
    ap.add_argument("--end", default="2026-12-06")
    ap.add_argument("--days", type=int, default=14)
    ap.add_argument("--seed", type=int, default=20261206)
    a = ap.parse_args()
    for k, n in generate(Path(a.out), a.end, a.days, a.seed).items():
        print(f"{k}: {n} rows")


if __name__ == "__main__":
    main()
