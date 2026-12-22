# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""A row as the maths takes it: the one reading of a trade row and of a netting set's terms, for the lake's tables (``saccr-trades``,
``saccr-netting-sets``), the Playground's grid and the command line alike. A row that cannot be read is refused in words naming it."""
from __future__ import annotations

import math

from .maths import NettingSet, Trade

#: the columns of a trade row (the kind saccr-trades, without its system columns) in the order a grid shows them
TRADE_FIELDS = ("TRADE_ID", "ASSET_CLASS", "HEDGING_SET", "SUBCLASS", "REFERENCE", "IS_INDEX", "TRANSACTION_TYPE", "DIRECTION", "NOTIONAL",
                "START_YEARS", "END_YEARS", "MATURITY_YEARS", "EXERCISE_YEARS", "OPTION_TYPE", "BOUGHT_SOLD", "STRIKE", "UNDERLYING_PRICE", "SHIFT",
                "ATTACHMENT", "DETACHMENT", "MTM")
#: the columns of a netting set's terms (the kind saccr-netting-sets, without its system columns)
SET_FIELDS = ("NETTING_SET_ID", "COUNTERPARTY_ID", "MARGINED", "CLEARED", "THRESHOLD", "MTA", "NICA", "VM_HELD", "MPOR_DAYS", "MARGIN_FREQUENCY_DAYS",
              "DISPUTES", "ILLIQUID_COLLATERAL")
NUMBERS = {"NOTIONAL", "START_YEARS", "END_YEARS", "MATURITY_YEARS", "EXERCISE_YEARS", "STRIKE", "UNDERLYING_PRICE", "SHIFT", "ATTACHMENT", "DETACHMENT",
           "MTM", "THRESHOLD", "MTA", "NICA", "VM_HELD", "MPOR_DAYS", "MARGIN_FREQUENCY_DAYS", "DISPUTES"}
FLAGS = {"IS_INDEX", "MARGINED", "CLEARED", "ILLIQUID_COLLATERAL"}


class RecordError(ValueError):
    """A refusal in words: a row cannot be read (it names the row and the column)."""


def columns(row: dict) -> dict:
    """A row given with record fields (``asset-class``) or with column names (``ASSET_CLASS``), keyed by the column names."""
    return {str(k).upper().replace("-", "_"): v for k, v in row.items()}


def field(name: str) -> str:
    """A column's name as a field of a records parameter (``ASSET_CLASS`` is ``asset-class``)."""
    return name.lower().replace("_", "-")


def text(row: dict, key: str) -> str:
    v = row.get(key)
    return "" if v is None else str(v).strip().upper()


def number(row: dict, key: str, where: str, default: float = 0.0) -> float:
    v = row.get(key)
    if v is None or v == "":
        return default
    try:
        x = float(v)
    except (TypeError, ValueError):
        raise RecordError(f"{where}: {key} must be a number (found {v!r}) [SACCR-D16]") from None
    if not math.isfinite(x):
        raise RecordError(f"{where}: {key} must be a finite number (found {v!r}) [SACCR-D17]")
    return x


def flag(row: dict, key: str) -> bool:
    v = row.get(key)
    if isinstance(v, str):
        return v.strip().lower() in ("true", "yes", "y", "1")
    return bool(v)


def trade_of(row: dict, netting_set: str, where: str) -> Trade:
    r = columns(row)
    tid = str(r.get("TRADE_ID") or "").strip() or where
    ref = r.get("REFERENCE")
    return Trade(tid, netting_set, text(r, "ASSET_CLASS"), text(r, "HEDGING_SET"), text(r, "SUBCLASS"), "" if ref is None else str(ref).strip(),
                 flag(r, "IS_INDEX"), text(r, "TRANSACTION_TYPE") or "LINEAR", text(r, "DIRECTION") or "LONG", number(r, "NOTIONAL", where),
                 number(r, "START_YEARS", where), number(r, "END_YEARS", where), number(r, "MATURITY_YEARS", where), number(r, "EXERCISE_YEARS", where),
                 text(r, "OPTION_TYPE"), text(r, "BOUGHT_SOLD"), number(r, "STRIKE", where), number(r, "UNDERLYING_PRICE", where), number(r, "SHIFT", where),
                 number(r, "ATTACHMENT", where), number(r, "DETACHMENT", where), number(r, "MTM", where))


def set_of(row: dict, where: str = "the netting set") -> NettingSet:
    r = columns(row)
    ns = str(r.get("NETTING_SET_ID") or "").strip()
    if not ns:
        raise RecordError(f"{where}: give the netting set (NETTING_SET_ID) [SACCR-D18]")
    return NettingSet(ns, str(r.get("COUNTERPARTY_ID") or "").strip(), flag(r, "MARGINED"), flag(r, "CLEARED"), number(r, "THRESHOLD", where),
                      number(r, "MTA", where), number(r, "NICA", where), number(r, "VM_HELD", where), number(r, "MPOR_DAYS", where),
                      number(r, "MARGIN_FREQUENCY_DAYS", where, 1.0), int(number(r, "DISPUTES", where)), flag(r, "ILLIQUID_COLLATERAL"))


def set_row(ns: NettingSet) -> dict:
    """A netting set's terms as a row of SET_FIELDS."""
    return {"NETTING_SET_ID": ns.netting_set, "COUNTERPARTY_ID": ns.counterparty or None, "MARGINED": ns.margined, "CLEARED": ns.cleared,
            "THRESHOLD": ns.threshold, "MTA": ns.mta, "NICA": ns.nica, "VM_HELD": ns.vm, "MPOR_DAYS": ns.mpor_days,
            "MARGIN_FREQUENCY_DAYS": ns.margin_frequency, "DISPUTES": ns.disputes, "ILLIQUID_COLLATERAL": ns.illiquid}
