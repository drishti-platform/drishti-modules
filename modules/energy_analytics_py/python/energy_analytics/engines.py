# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""The module's engines: one class per output kind, the entry points the module's functions.yaml lists as ``energy_analytics.engines:<Class>``.

Each class carries its facts as literals (kind, command word, the energy_markets tables it reads) and its first docstring line is what the
docs say it does: tools/functions_doc.py reads this file (without importing it) and writes the engines table of the README and GUIDE, and
tests/test_energy_analytics_py_engines.py proves the literals equal the registry the worker runs. The maths stays in the analytic modules."""
from __future__ import annotations

from . import correlation, duration, loadfit, mix, price_profile, storage, volatility
from .base import Context


class Engine:
    """A named analytic: ``run(ctx)`` returns the rows of its kind for the context's business date."""

    kind = ""
    word = ""
    reads: list[str] = []
    module = None

    @classmethod
    def run(cls, ctx: Context) -> list[dict]:
        return cls.module.build(ctx)


class PriceProfile(Engine):
    """Per hub, day and price type: average, peak, off-peak, minimum and maximum price and the hours above a threshold."""

    worked = "PriceProfile('hourly prices 1 to 24 on 2026-12-02') = 12.5"

    kind, word, reads, module = "price-profile", "PPROF", ["power-price", "energy-hub"], price_profile


class PriceVolatility(Engine):
    """Per hub: the rolling annualised volatility of the daily log changes of the daily average price."""

    worked = "PriceVolatility('daily average prices 100, 105, 110.25') = 0.0"

    kind, word, reads, module = "price-volatility", "PVOL", ["power-price"], volatility


class HubCorrelation(Engine):
    """The pairwise Pearson correlation of the hubs' daily average prices over a window."""

    worked = "HubCorrelation('hub A daily 10, 12, 11, 15, 14, 18', 'hub C the negatives') = -1.0"

    kind, word, reads, module = "hub-correlation", "HCORR", ["power-price"], correlation


class PriceDuration(Engine):
    """Per hub and month: the price duration curve at percentiles 0 to 100 and the share of hours at or above each level."""

    worked = "PriceDuration('hourly prices 0 to 24', 95) = 22.8"

    kind, word, reads, module = "price-duration", "PDUR", ["power-price"], duration


class MixShare(Engine):
    """Per operator area and day: each fuel's share of the generation and the area's low-carbon share."""

    worked = "MixShare('wind 300, gas 800, storage -200 MWh', 'wind') = 33.3333"

    kind, word, reads, module = "mix-share", "MIXSH", ["generation-mix", "energy-hub"], mix


class LoadPriceFit(Engine):
    """Per hub and month: the straight-line fit of the hourly price on the hourly load of the hub's area."""

    worked = "LoadPriceFit('price = 0.01 * load + 5') = 0.01"

    kind, word, reads, module = "load-price-fit", "LPFIT", ["power-price", "power-load", "energy-hub"], loadfit


class StorageBand(Engine):
    """The latest weekly gas storage of each region against the min, max and average of earlier years for the same week."""

    worked = "StorageBand('1000 Bcf against earlier years 900 and 1100') = 'WITHIN'"

    kind, word, reads, module = "storage-band", "SBAND", ["gas-storage"], storage


ENGINES = [PriceProfile, PriceVolatility, HubCorrelation, PriceDuration, MixShare, LoadPriceFit, StorageBand]
